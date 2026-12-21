"""Q20.DevKit simulator helper | Optional loopback-only BB10 10.3.1 Classic simulator under QEMU. Never contacts a phone. Results are not device evidence."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
import zlib

KIT = Path(__file__).resolve().parents[1]
PINS = json.loads(Path(__file__).with_name("pins.json").read_text(encoding="utf-8"))
HOME = Path(os.getenv("Q20_SIM_HOME") or Path.home() / "bb10-sim").expanduser().resolve()
RUN, DISK, RUNTIME, CACHE = HOME / "run", HOME / "disk", HOME / "runtime", HOME / "cache"
CONTAINER, HOST = "q20sim", "127.0.0.1"
ENGINE = os.getenv("Q20_SIM_ENGINE", "docker")
FORWARDS = ((10080, 80), (10443, 443), (4455, 4455), (10022, 22), (10023, 23), (8000, 8000))
FRAME, OFFSET = (816, 840), (48, 48)
NS = "{http://www.qnx.com/schemas/application/1.0}"
PLATFORM = "BB10Classic720x720"
SIM_OUT = Path("build/sim")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_home():
    require(bool(re.fullmatch(r"[\w./-]+", str(HOME))), "Q20_SIM_HOME 路径只能包含字母、数字、下划线、点、斜杠或连字符")


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def apply_patch(data, offset, before, after):
    require(len(before) == len(after) and data[offset:offset + len(before)] == before, "指令不匹配，拒绝修补")
    return data[:offset] + after + data[offset + len(before):]


def decode_vga(data):
    return "\n".join(data[r * 160:(r + 1) * 160:2].decode("latin1").rstrip(" \x00") for r in range(25))


def boot_action(text, selected=False, guest_booting=False):
    if "PLATFORM:" in text:
        return "done" if "PLATFORM:" + PLATFORM in text else "wrong"
    # In a fast KVM boot the VGA platform marker can disappear before
    # pmemsave reads it. Only hand off after we sent the menu selection.
    if selected and guest_booting:
        return "booting"
    if "Please select device type" in text:
        return "choose"
    if "Press [Enter] to select which device" in text:
        return "enter"
    return "wait"


def ppm_to_png(data):
    m = re.match(rb"P6\s+(\d+)\s+(\d+)\s+(\d+)\s", data)
    require(m and m.group(3) == b"255", "不支持的截图格式")
    w, h = int(m.group(1)), int(m.group(2))
    body = data[m.end():]
    require(len(body) >= w * h * 3, "截图数据不完整")
    raw = b"".join(b"\0" + body[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(tag, payload):
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    return png, (w, h)


def strip_iac(chunk):
    text, reply, i = bytearray(), bytearray(), 0
    while i < len(chunk):
        if chunk[i] == 255 and i + 2 < len(chunk) and chunk[i + 1] in (251, 252, 253, 254):
            if chunk[i + 1] == 253:
                reply += bytes([255, 252, chunk[i + 2]])
            elif chunk[i + 1] == 251:
                reply += bytes([255, 254, chunk[i + 2]])
            i += 3
        else:
            text.append(chunk[i])
            i += 1
    return bytes(text), bytes(reply)


def device_info(output):
    info = dict(re.findall(r"^(?:\[n\])?(\w+):b?:(.*?)\r?$", output, re.M))
    require(info.get("modelname") == "Classic [720x720]" and info.get("scmbundle", "").startswith("10.3.1"),
            f"不是 Classic 720x720 模拟器配置（modelname={info.get('modelname')}），请 stop 后重新 start")
    return {
        "model": info["modelname"],
        "os": info["scmbundle"],
        "screen": info.get("screen_res"),
        "dpi": info.get("screen_dpi"),
        "devMode": info.get("dev_mode_enabled") == "true",
    }


def abs_coords(x, y, frame=False):
    fx, fy = (x, y) if frame else (x + OFFSET[0], y + OFFSET[1])
    require(0 <= fx < FRAME[0] and 0 <= fy < FRAME[1], "坐标超出 816x840 画面")
    return round(fx * 32767 / FRAME[0]), round(fy * 32767 / FRAME[1])


def has_forward(usernet, port):
    return bool(re.search(rf"HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+{int(port)}\s", usernet))


def check_tag(tag):
    require(bool(re.fullmatch(r"[A-Za-z0-9_]{1,32}", tag or "")), "快照名只能是 1–32 位字母、数字或下划线")
    return tag


def check_command(name):
    require(bool(re.fullmatch(r"[a-z][a-z0-9]*(\.[a-z][a-z0-9]*)+", name or "")), "探针命令名应为 demo.click 这类小写点分名称")
    return name


def sim_descriptor(root, name, probe, number):
    root.find(NS + "platformArchitecture").text = "x86"
    root.find(NS + "entryPointType").text = "Qnx/Elf"
    entries = [a for a in root.findall(NS + "asset") if a.get("entry") == "true"]
    require(len(entries) == 1, "入口 asset 必须唯一")
    entries[0].set("path", "o-g/" + name)
    entries[0].set("type", "Qnx/Elf")
    entries[0].text = name
    root.find(NS + "buildId").text = str(number)
    if probe and not any(p.text == "access_internet" for p in root.findall(NS + "permission")):
        ET.SubElement(root, NS + "permission").text = "access_internet"
    return root


def qemu_command(snapshot=None, accel="tcg", net="restricted"):
    require(accel in ("tcg", "kvm"), "Q20_SIM_ACCEL 只能是 tcg 或 kvm")
    require(net in ("restricted", "open"), "Q20_SIM_NET 只能是 restricted 或 open")
    restrict = "on" if net == "restricted" else "off"
    fwd = ",".join(f"hostfwd=tcp:{HOST}:{h}-:{g}" for h, g in FORWARDS)
    require(ENGINE in ("docker", "podman"), "Q20_SIM_ENGINE 只能是 docker 或 podman")
    cmd = [
        ENGINE, "run", "-d", "--name", CONTAINER, "--network=host",
        "--user", f"{os.getuid()}:{os.getgid()}",
        "--tmpfs", "/tmp:rw,exec,size=512m,mode=1777",
    ]
    if ENGINE == "podman":
        # Keep the host UID for the QMP socket and apply SELinux labels to the
        # dedicated simulator directory and its read-only runtime mounts.
        cmd += [
            "--userns=keep-id",
            "--volume", f"{HOME}:{HOME}:Z",
            "--volume", f"{RUNTIME}/dxvk:/dxvk:ro,Z",
            "--volume", f"{RUNTIME}/qemu-system-x86_64-pcnet:/opt/vmvga/qemu-system-x86_64:ro,Z",
        ]
    else:
        cmd += [
            "--mount", f"type=bind,src={HOME},dst={HOME}",
            "--mount", f"type=bind,src={RUNTIME}/dxvk,dst=/dxvk,readonly",
            "--mount", f"type=bind,src={RUNTIME}/qemu-system-x86_64-pcnet,dst=/opt/vmvga/qemu-system-x86_64,readonly",
        ]
    cmd += [
        "--env", "LD_LIBRARY_PATH=/opt/virgl13/usr/lib/x86_64-linux-gnu:/dxvk/usr/lib",
        "--env", "VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json",
        "--env", "MESA_SHADER_CACHE_DIR=/tmp/mesa-cache",
        "--env", "LP_NUM_THREADS=4",
    ]
    if accel == "kvm":
        cmd += ["--device", "/dev/kvm"]
    cmd += [
        PINS["runtimeImage"], "-L", "/usr/share/qemu", "-name", "Q20-Classic-Simulator",
        "-machine", "pc,vmport=on", "-accel", accel, "-cpu", "Nehalem", "-smp", "1", "-m", "2048",
        "-vga", "none", "-device", "vmvga,vgamem_mb=128,debug=off,3d=on,vgpu=9",
        "-drive", f"file={DISK}/classic.qcow2,if=ide,format=qcow2",
        "-netdev", f"user,id=net0,restrict={restrict},{fwd}", "-device", "pcnet,netdev=net0",
        "-usb", "-device", "usb-tablet", "-display", "none", "-vnc", f"{HOST}:12",
        "-qmp", f"unix:{RUN}/qmp.sock,server=on,wait=off", "-serial", f"file:{RUN}/serial.log",
        "-monitor", "none", "-D", f"{RUN}/qemu.log",
    ]
    return cmd + (["-loadvm", snapshot] if snapshot else [])


class Qmp:
    def __init__(self, timeout=60):
        require((RUN / "qmp.sock").exists(), "模拟器未运行，先执行 start")
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(timeout)
        self.sock.connect(str(RUN / "qmp.sock"))
        self.file = self.sock.makefile("rwb", buffering=0)
        self.file.readline()
        self("qmp_capabilities")

    def __call__(self, execute, arguments=None):
        msg = {"execute": execute}
        if arguments:
            msg["arguments"] = arguments
        self.file.write((json.dumps(msg) + "\n").encode("utf-8"))
        while True:
            line = self.file.readline()
            require(line, "QMP 连接已关闭")
            reply = json.loads(line)
            if "event" in reply:
                continue
            require("error" not in reply, f"QMP {execute}: {reply.get('error', {}).get('desc')}")
            return reply.get("return")

    def hmp(self, line):
        return self("human-monitor-command", {"command-line": line}) or ""

    def close(self):
        try:
            self.file.close()
        finally:
            self.sock.close()


def load_kit():
    return runpy.run_path(str(KIT / "q20"))


def deploy_tool(env, op, *extra, timeout=240):
    cmd = [env["QNX_HOST"] + "/usr/bin/blackberry-deploy", "-" + op, "-device", f"{HOST}:10443", *extra]
    p = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace", timeout=timeout)
    return p.returncode, p.stdout


def guest_shell(cmd, timeout=30.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2.0)
    try:
        s.connect((HOST, 10023))
        buf, stage = bytearray(), 0
        marker = "Q20SIM_DONE_771"
        t0 = time.monotonic()
        while time.monotonic() - t0 < timeout:
            try:
                chunk = s.recv(4096)
                if not chunk:
                    break
            except socket.timeout:
                if stage == 3 and marker.encode() in buf:
                    break
                continue
            text, reply = strip_iac(chunk)
            if reply:
                s.sendall(reply)
            if not text:
                continue
            buf += text
            if stage == 0 and b"login:" in buf:
                s.sendall(b"devuser\r\n")
                stage = 1
                buf.clear()
            elif stage == 1 and b"Password:" in buf:
                s.sendall(b"devuser\r\n")
                stage = 2
                buf.clear()
            elif stage == 2 and (b"$ " in buf or b"# " in buf or buf.rstrip().endswith((b"$", b"#"))):
                stage = 3
                buf.clear()
                full = (
                    "export PATH=/bin:/usr/bin:/sbin:/usr/sbin:/base/bin:/base/sbin:/base/usr/bin:/base/usr/sbin:$PATH; "
                    f"{cmd}; M=Q20SIM_DONE_; echo ${{M}}771\r\n"
                )
                s.sendall(full.encode("utf-8"))
            elif stage == 3 and marker.encode() in buf:
                lines = buf.decode("utf-8", errors="replace").replace("\r", "").splitlines()
                clean = [ln for ln in lines if "Q20SIM_DONE_" not in ln]
                if clean and cmd.strip()[:20] in clean[0]:
                    clean = clean[1:]
                return "\n".join(clean)
        raise ValueError("客体 shell 超时")
    finally:
        s.close()


def engine_accessible():
    if not shutil.which(ENGINE):
        return False
    try:
        p = subprocess.run([ENGINE, "info"], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=15)
        return p.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def container_running():
    if not shutil.which(ENGINE):
        return False
    p = subprocess.run([ENGINE, "ps", "--filter", f"name=^{CONTAINER}$", "--format", "{{.Names}}"],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    return p.returncode == 0 and CONTAINER in p.stdout.splitlines()


def image_present():
    p = subprocess.run([ENGINE, "image", "inspect", PINS["runtimeImage"]],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return p.returncode == 0


def parse_snapshot_tags(text):
    return re.findall(r"^(?:\d+|--)\s+(\S+)\s", text, re.M)


def list_snapshots():
    if container_running() and (RUN / "qmp.sock").exists():
        qmp = Qmp(timeout=30)
        try:
            return parse_snapshot_tags(qmp.hmp("info snapshots"))
        finally:
            qmp.close()
    overlay = DISK / "classic.qcow2"
    if overlay.is_file() and shutil.which("qemu-img"):
        p = subprocess.run(["qemu-img", "snapshot", "-l", str(overlay)],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        return parse_snapshot_tags(p.stdout) if p.returncode == 0 else []
    return []


def last_serial_line(patterns):
    log = RUN / "serial.log"
    if not log.is_file():
        return None
    found = None
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if any(p in line for p in patterns):
            found = re.sub(r"\x1b\[[0-9;]*m", "", line).replace("\r", "").strip()
    return found


def read_state():
    p = RUN / "state.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def ensure_forward(port):
    qmp = Qmp(timeout=30)
    try:
        usernet = qmp.hmp("info usernet")
        if not has_forward(usernet, port):
            out = qmp.hmp(f"hostfwd_add net0 tcp:{HOST}:{int(port)}-:{int(port)}").strip()
            require(out == "", f"端口转发失败: {out}")
    finally:
        qmp.close()


def send_qcode(qmp, code):
    qmp("send-key", {"keys": [{"type": "qcode", "data": code}], "hold-time": 80})
    time.sleep(0.3)


def fetch(url, dest, expected_sha256):
    if dest.is_file() and sha256_file(dest) == expected_sha256:
        return "cached"
    part = dest.with_name(dest.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "Q20.DevKit-simulator"})
    try:
        with urllib.request.urlopen(req, timeout=180) as resp, part.open("wb") as out:
            shutil.copyfileobj(resp, out)
        actual = sha256_file(part)
        require(actual == expected_sha256, f"{dest.name} SHA-256 不匹配（期望 {expected_sha256}，实际 {actual}）")
        part.replace(dest)
    except BaseException:
        part.unlink(missing_ok=True)
        raise
    return "downloaded"


def cmd_doctor(_args):
    kit = load_kit()
    env = kit["environment"]()
    try:
        kit["doctor"](env)
        sdk = "ok"
    except (ValueError, OSError) as err:
        sdk = str(err)
    x86_spec = (Path(env["QNX_TARGET"]) / "usr/share/qt4/mkspecs/blackberry-x86-qcc").is_dir()
    gdb = os.access(Path(env["QNX_HOST"]) / "usr/bin/ntox86-gdb", os.X_OK)
    engine_ok = shutil.which(ENGINE) is not None
    engine_access = engine_accessible()
    qemu_img_ok = shutil.which("qemu-img") is not None
    patched_path = RUNTIME / "qemu-system-x86_64-pcnet"
    qemu_ok = (CACHE / "qemu-system-x86_64").is_file()
    patched_ok = patched_path.is_file()
    dxvk_ok = (RUNTIME / "dxvk/usr/lib/libdxvk_d3d9.so").is_file()
    img_ok = engine_access and image_present()
    disk_ok = (DISK / "base.qcow2").is_file()
    checks = {
        ENGINE: engine_ok,
        "engineAccess": engine_access,
        "qemuImg": qemu_img_ok,
        "sdk": sdk == "ok",
        "x86Spec": x86_spec,
        "gdb": gdb,
        "qemu": qemu_ok,
        "patched": patched_ok,
        "dxvk": dxvk_ok,
        "image": img_ok,
        "disk": disk_ok,
    }
    missing = [k for k, v in checks.items() if not v]
    return {
        "engine": ENGINE,
        ENGINE: engine_ok,
        "engineAccess": engine_access,
        "qemuImg": qemu_img_ok,
        "kvm": os.path.exists("/dev/kvm"),
        "sdk": sdk,
        "x86Spec": x86_spec,
        "gdb": gdb,
        "home": str(HOME),
        "qemu": qemu_ok,
        "patched": patched_ok,
        "dxvk": dxvk_ok,
        "image": img_ok,
        "disk": disk_ok,
        "snapshots": list_snapshots(),
        "running": container_running(),
        "ready": not missing,
        "missing": missing,
    }


def cmd_setup(args):
    check_home()
    require(shutil.which(ENGINE), f"缺少 {ENGINE}")
    require(engine_accessible(), f"{ENGINE} info 失败，请检查容器服务与当前用户的访问权限")
    require(shutil.which("qemu-img"), "缺少 qemu-img，可安装 qemu-utils")
    for d in (RUN, DISK, RUNTIME, CACHE):
        d.mkdir(parents=True, exist_ok=True)
    result = {}
    qemu_cache = CACHE / "qemu-system-x86_64"
    dxvk_cache = CACHE / "dxvk-native.tar.gz"
    result["qemu"] = fetch(PINS["qemu"]["url"], qemu_cache, PINS["qemu"]["sha256"])
    result["dxvkArchive"] = fetch(PINS["dxvk"]["url"], dxvk_cache, PINS["dxvk"]["sha256"])

    pin = PINS["pcnetPatch"]
    patched_path = RUNTIME / "qemu-system-x86_64-pcnet"
    if patched_path.is_file() and sha256_file(patched_path) == pin["sha256"]:
        result["pcnetPatch"] = "cached"
    else:
        raw = qemu_cache.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == PINS["qemu"]["sha256"], "QEMU 缓存哈希不匹配")
        patched = apply_patch(raw, pin["offset"], bytes.fromhex(pin["before"]), bytes.fromhex(pin["after"]))
        require(hashlib.sha256(patched).hexdigest() == pin["sha256"], "修补后 QEMU 哈希不匹配")
        patched_path.write_bytes(patched)
        patched_path.chmod(0o755)
        result["pcnetPatch"] = "patched"

    dxvk_dest = RUNTIME / "dxvk"
    if (dxvk_dest / "usr/lib/libdxvk_d3d9.so").is_file():
        result["dxvk"] = "present"
    else:
        dxvk_dest.mkdir(parents=True, exist_ok=True)
        with tarfile.open(dxvk_cache, "r:gz") as tf:
            members = []
            for m in tf.getmembers():
                if not m.name.startswith("usr/lib/"):
                    continue
                require(".." not in Path(m.name).parts and not m.name.startswith("/"), f"非法压缩包路径: {m.name}")
                members.append(m)
            try:
                tf.extractall(dxvk_dest, members, filter="data")
            except TypeError:
                tf.extractall(dxvk_dest, members)
        require((dxvk_dest / "usr/lib/libdxvk_d3d9.so").is_file(), "DXVK 解压后缺少 libdxvk_d3d9.so")
        result["dxvk"] = "extracted"

    if image_present():
        result["image"] = "present"
    else:
        ctx = CACHE / "image"
        ctx.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(KIT / "simulator/Dockerfile", ctx / "Dockerfile")
        shutil.copyfile(qemu_cache, ctx / "qemu-system-x86_64")
        p = subprocess.run([ENGINE, "build", "-t", PINS["runtimeImage"], str(ctx)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1800)
        require(p.returncode == 0, f"{ENGINE} build 失败:\n{p.stdout[-2000:]}")
        result["image"] = "built"

    base = DISK / "base.qcow2"
    if base.is_file():
        result["disk"] = "present"
    else:
        require(args.vmdk, "首次准备缺少 --vmdk <BlackBerry10Simulator.vmdk>")
        vmdk = Path(args.vmdk).expanduser().resolve()
        require(vmdk.is_file(), f"找不到 VMDK: {vmdk}")
        expected_ext = PINS["simulator"]["observedExtentSha256"]
        known = True
        for name, expected in expected_ext.items():
            ext = vmdk.parent / name
            if not ext.is_file() or sha256_file(ext) != expected:
                known = False
        result["knownImage"] = known
        part = DISK / "base.qcow2.part"
        try:
            p = subprocess.run(["qemu-img", "convert", "-f", "vmdk", "-O", "qcow2", str(vmdk), str(part)],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1800)
            require(p.returncode == 0, f"qemu-img convert 失败:\n{p.stdout[-1500:]}")
            part.replace(base)
        except BaseException:
            part.unlink(missing_ok=True)
            raise
        result["disk"] = "converted"

    result["home"] = str(HOME)
    result["next"] = "start"
    return result


def cmd_start(args):
    check_home()
    require(not (args.snapshot and args.fresh), "--snapshot 与 --fresh 不能同时使用")
    require(not container_running(), "模拟器已在运行，先执行 stop")
    base = DISK / "base.qcow2"
    overlay = DISK / "classic.qcow2"
    require(base.is_file() and (RUNTIME / "qemu-system-x86_64-pcnet").is_file()
            and (RUNTIME / "dxvk/usr/lib/libdxvk_d3d9.so").is_file() and image_present(),
            "运行环境不完整，请先执行 setup")
    if args.fresh or not overlay.is_file():
        overlay.unlink(missing_ok=True)
        p = subprocess.run(["qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", str(base), str(overlay)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        require(p.returncode == 0, f"创建叠加盘失败:\n{p.stdout}")
    tag = None
    if args.snapshot:
        tag = check_tag(args.snapshot)
        require(tag in list_snapshots(), f"未找到快照 {tag}")
    subprocess.run([ENGINE, "rm", "-f", CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN / "qmp.sock").unlink(missing_ok=True)
    if not tag:
        (RUN / "serial.log").write_text("", encoding="utf-8")
    accel = os.getenv("Q20_SIM_ACCEL", "tcg")
    net = os.getenv("Q20_SIM_NET", "restricted")
    cmd = qemu_command(tag, accel, net)
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    require(p.returncode == 0, f"启动容器失败:\n{p.stdout}")
    t0 = time.monotonic()
    while not (RUN / "qmp.sock").exists():
        if time.monotonic() - t0 > 30:
            logs = subprocess.run([ENGINE, "logs", CONTAINER], stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True).stdout[-1200:]
            raise ValueError(f"等待 QMP 超时:\n{logs}")
        time.sleep(0.3)
    state = {"mode": "snapshot" if tag else "cold", "snapshot": tag, "net": net, "started": time.time()}
    (RUN / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    qmp = Qmp(timeout=30)
    try:
        if tag:
            st = qmp("query-status") or {}
            require(st.get("status") == "running", f"快照启动后状态异常: {st}")
            res = {"mode": "snapshot", "snapshot": tag, "net": net, "next": "wait"}
            if net == "open":
                res["note"] = "外网仅在开放模式冷启动（及其后保存的快照）中可用；受限启动保存的快照没有网关与 DNS"
            return res
        entered = chosen = False
        vga_path = RUN / "vga.bin"
        while time.monotonic() - t0 < 180:
            qmp("pmemsave", {"val": 0xB8000, "size": 4000, "filename": str(vga_path)})
            text = decode_vga(vga_path.read_bytes())
            act = boot_action(text, selected=chosen,
                              guest_booting=chosen and bool(last_serial_line(("START SERVICE:", "Startup Completed"))))
            if act == "enter" and not entered:
                send_qcode(qmp, "ret")
                entered = True
            elif act == "choose" and not chosen:
                send_qcode(qmp, "5")
                send_qcode(qmp, "ret")
                chosen = True
            elif act == "done":
                return {"mode": "cold", "profile": PLATFORM, "net": net, "seconds": round(time.monotonic() - t0, 1), "next": "wait"}
            elif act == "wrong":
                raise ValueError("启动了非 Classic 配置，stop 后重新 start")
            elif act == "booting":
                return {"mode": "cold", "profile": "unconfirmed",
                        "seconds": round(time.monotonic() - t0, 1), "next": "wait",
                        "note": "已发送 Classic 选型，客体启动中；wait 将核对实际机型"}
            time.sleep(0.4)
        require(chosen, "未捕获启动菜单，请 stop 后重试")
        return {"mode": "cold", "profile": "unconfirmed", "net": net, "seconds": round(time.monotonic() - t0, 1), "next": "wait"}
    finally:
        qmp.close()


def cmd_wait(args):
    kit = load_kit()
    env = kit["environment"]()
    t0 = time.monotonic()
    while time.monotonic() - t0 < args.timeout:
        state = read_state()
        started = state.get("started")
        if (state.get("mode") == "cold"
                and not last_serial_line(("Startup Completed",))
                and isinstance(started, (int, float))
                and time.time() - started < 1500):
            time.sleep(10)
            continue
        try:
            _rc, out = deploy_tool(env, "listDeviceInfo", timeout=60)
            if "modelname::" in out:
                return {"ready": True, "seconds": round(time.monotonic() - t0, 1), **device_info(out)}
        except subprocess.TimeoutExpired:
            pass
        time.sleep(10)
    started = read_state().get("started")
    elapsed = f"{int(time.time() - started)} s" if isinstance(started, (int, float)) else "未知"
    hint = last_serial_line(("Startup Completed", "START SERVICE")) or "无串口记录"
    raise ValueError(f"模拟器尚未就绪（已运行 {elapsed}，纯 TCG 冷启动约 20–40 分钟，可重复执行 wait）。最近进度: {hint}")


def cmd_status(_args):
    running = container_running()
    vm = None
    forwards = []
    if running and (RUN / "qmp.sock").exists():
        qmp = Qmp(timeout=15)
        try:
            vm = (qmp("query-status") or {}).get("status")
            forwards = [int(x) for x in re.findall(r"HOST_FORWARD\]\s+\d+\s+127\.0\.0\.1\s+(\d+)\s", qmp.hmp("info usernet"))]
        finally:
            qmp.close()
    st = read_state()
    return {
        "running": running,
        "vm": vm,
        "mode": st.get("mode"),
        "snapshot": st.get("snapshot"),
        "net": st.get("net", "restricted"),
        "snapshots": list_snapshots(),
        "forwards": forwards,
        "startup": last_serial_line(("Startup Completed",)),
    }


def cmd_save(args):
    tag = check_tag(args.tag)
    qmp = Qmp(timeout=300)
    try:
        out = qmp.hmp(f"savevm {tag}").strip()
        require(out == "", f"savevm 失败: {out}")
        return {"saved": tag, "snapshots": parse_snapshot_tags(qmp.hmp("info snapshots"))}
    finally:
        qmp.close()


def cmd_load(args):
    tag = check_tag(args.tag)
    qmp = Qmp(timeout=300)
    try:
        out = qmp.hmp(f"loadvm {tag}").strip()
        require(out == "", f"loadvm 失败: {out}")
        return {"loaded": tag, "vm": (qmp("query-status") or {}).get("status")}
    finally:
        qmp.close()


def cmd_snapshots(_args):
    return {"snapshots": list_snapshots()}


def cmd_stop(_args):
    if container_running() and (RUN / "qmp.sock").exists():
        try:
            qmp = Qmp(timeout=10)
            try:
                qmp("quit")
            finally:
                qmp.close()
            time.sleep(1)
        except (OSError, ValueError):
            pass
    subprocess.run([ENGINE, "rm", "-f", CONTAINER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"stopped": True}


def cmd_screenshot(args):
    check_home()
    ppm = RUN / "screen.ppm"
    qmp = Qmp(timeout=30)
    try:
        qmp("screendump", {"filename": str(ppm)})
    finally:
        qmp.close()
    png, (w, h) = ppm_to_png(ppm.read_bytes())
    ppm.unlink(missing_ok=True)
    out = Path(args.file)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(png)
    live = read_state().get("mode") == "cold"
    note = "实时画面" if live else "快照启动后宿主机截图停留在快照帧，请改用 state/ui 验证"
    return {"file": str(out), "width": w, "height": h, "live": live, "note": note}


def cmd_key(args):
    qmp = Qmp(timeout=30)
    try:
        for k in args.keys:
            send_qcode(qmp, k)
    finally:
        qmp.close()
    return {"keys": args.keys}


def cmd_tap(args):
    ax, ay = abs_coords(args.x, args.y, args.frame)
    qmp = Qmp(timeout=30)
    try:
        qmp("input-send-event", {"events": [
            {"type": "abs", "data": {"axis": "x", "value": ax}},
            {"type": "abs", "data": {"axis": "y", "value": ay}},
        ]})
        time.sleep(0.1)
        qmp("input-send-event", {"events": [{"type": "btn", "data": {"down": True, "button": "left"}}]})
        time.sleep(0.1)
        qmp("input-send-event", {"events": [{"type": "btn", "data": {"down": False, "button": "left"}}]})
    finally:
        qmp.close()
    return {"x": args.x, "y": args.y, "frame": args.frame, "abs": [ax, ay]}


def cmd_vga(_args):
    check_home()
    vga_path = RUN / "vga.bin"
    qmp = Qmp(timeout=20)
    try:
        qmp("pmemsave", {"val": 0xB8000, "size": 4000, "filename": str(vga_path)})
    finally:
        qmp.close()
    return {"text": decode_vga(vga_path.read_bytes())}


def cmd_shell(args):
    return {"output": guest_shell(args.command)}


def cmd_slog2(args):
    out = guest_shell("slog2info", timeout=45.0)
    lines = out.splitlines()
    if args.match:
        needle = args.match.lower()
        lines = [ln for ln in lines if needle in ln.lower()]
    return {"lines": lines[-args.lines:]}


def load_project(kit):
    cfg_path = Path("q20.json")
    require(cfg_path.is_file(), "请在生成的工程根目录运行")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    kit["validate"](cfg)
    return cfg


def load_sim_build(kit, cfg):
    latest = SIM_OUT / "latest.json"
    require(latest.is_file(), "请先执行 simulator/q20sim.py build")
    info = json.loads(latest.read_text(encoding="utf-8"))
    require(info["source"] == kit["fingerprint"](), "源文件已更改，请先重新 build")
    require(Path(info["bar"]).is_file(), "缺少模拟器 BAR 文件")
    return info


def probe_get(port, key, path, timeout=6):
    conn = http.client.HTTPConnection(HOST, port, timeout=timeout)
    try:
        conn.request("GET", path, headers={"X-Q20-Key": key})
        resp = conn.getresponse()
        require(resp.status == 200, f"探针 HTTP {resp.status}")
        return resp.read().decode("utf-8", errors="replace")
    finally:
        conn.close()


def verify_probe(cfg, info, card=False):
    require(info["probe"], "仅限 --probe 构建")
    port = cfg["port"] + int(card)
    ensure_forward(port)
    key = (SIM_OUT / "probe.key").read_text(encoding="utf-8").strip()
    ident = json.loads(probe_get(port, key, "/env"))
    require(ident.get("appId") == cfg["id"] and ident.get("buildStamp") == info["stamp"],
            "探针 ID 或构建标记不符")
    return port, key, ident


def cmd_build(args):
    kit = load_kit()
    cfg = load_project(kit)
    env = kit["environment"]()
    kit["doctor"](env)
    require((Path(env["QNX_TARGET"]) / "usr/share/qt4/mkspecs/blackberry-x86-qcc").is_dir(),
            "SDK 缺少 blackberry-x86-qcc mkspec")
    source = kit["fingerprint"]()
    name = cfg["name"]
    root = kit["descriptor"](cfg, "app/bar-descriptor.xml")
    SIM_OUT.mkdir(parents=True, exist_ok=True)
    counter = SIM_OUT / "counter"
    number = max(int(root.findtext(NS + "buildId")), int(counter.read_text()) + 1 if counter.exists() else 1)
    require(1 <= number <= 65535, "buildId 超界")
    stamp = f"s{number}_{time.time_ns()}"
    env.update(BB10_BUILD_STAMP=stamp, Q20_PROBE=str(cfg["port"] if args.probe else 0))
    log = SIM_OUT / "build.log"
    log.write_text("", encoding="utf-8")
    token = None
    with tempfile.TemporaryDirectory(prefix="q20sim-") as d:
        work = Path(d) / "app"
        shutil.copytree("app", work)
        if args.probe:
            token = secrets.token_hex(24)
            (work / "probe/key.hpp").write_text('#define Q20_KEY "' + token + '"\n', encoding="utf-8")
        desc = work / "bar-descriptor.xml"
        sim_descriptor(root, name, args.probe, number)
        ET.register_namespace("", NS[1:-1])
        ET.ElementTree(root).write(desc, encoding="utf-8", xml_declaration=True)

        def run(cmd):
            with log.open("a", encoding="utf-8") as f:
                f.write(" ".join(cmd) + "\n")
                f.flush()
                rc = subprocess.call(cmd, env=env, cwd=work, stdout=f, stderr=subprocess.STDOUT)
            require(rc == 0, f"{cmd[0]} 退出 {rc}，详见 {log}\n" + log.read_text(errors="replace")[-2400:])

        run(["qmake", "-spec", "blackberry-x86-qcc", "CONFIG+=simulator", "app.pro"])
        run(["make", "-j4", "debug"])
        bar_name = name + ".x86.bar"
        run(["blackberry-nativepackager", "-package", bar_name, "-devMode", desc.name])
        bar_src = work / bar_name
        with zipfile.ZipFile(bar_src) as z:
            require(z.testzip() is None, "BAR CRC 损坏")
            meta = dict(ln.split(": ", 1) for ln in z.read("META-INF/MANIFEST.MF").decode().splitlines() if ": " in ln)
            require(meta.get("Package-Name") == cfg["id"]
                    and meta.get("Package-Architecture") == "x86"
                    and meta.get("Entry-Point-Type") == "Qnx/Elf"
                    and meta.get("Application-Development-Mode") == "true",
                    "模拟器 BAR MANIFEST 不符")
            elf_bytes = z.read("native/" + name)
            elf_tmp = work / "check.elf"
            elf_tmp.write_bytes(elf_bytes)
            hdr = subprocess.check_output(["readelf", "-h", str(elf_tmp)], env=env, text=True)
            require("Intel 80386" in hdr, "模拟器入口不是 Intel 80386 ELF")
            version = meta["Package-Version"]
        require(source == kit["fingerprint"](), "构建中源文件改变，请重试")
        bar_out = SIM_OUT / bar_name
        shutil.copyfile(bar_src, bar_out)
        shutil.copyfile(work / "o-g" / name, SIM_OUT / (name + ".sym"))
    key_path = SIM_OUT / "probe.key"
    if args.probe:
        with key_path.open("w", encoding="utf-8") as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(token)
    else:
        key_path.unlink(missing_ok=True)
    counter.write_text(str(number), encoding="utf-8")
    info = {
        "id": cfg["id"],
        "version": version,
        "probe": bool(args.probe),
        "sha256": sha256_file(bar_out),
        "bar": str(bar_out),
        "stamp": stamp,
        "source": source,
        "arch": "x86",
        "note": "仅用于模拟器，不能交付或安装到 Q20",
    }
    (SIM_OUT / "latest.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return info


def install_result(rc, output):
    # SDK deployer may send a small mini-package first and fall back to the full BAR,
    # so more than one result:: line can appear; the last one is the final outcome,
    # and deploy verifies installation via launch, isAppRunning and probe identity.
    tokens = [t.strip() for t in re.findall(r"^result::([^\r\n]+)", output, re.M)]
    require(rc == 0 and tokens and tokens[-1] == "success",
            f"installApp 未确认成功 (rc={rc}, results={tokens})，原始回执见 build/sim/deploy.log")
    return tokens


def deploy_project(kit, cfg, info):
    env = kit["environment"]()
    t0 = time.monotonic()
    bar = info["bar"]
    SIM_OUT.mkdir(parents=True, exist_ok=True)
    log_path = SIM_OUT / "deploy.log"
    log_path.write_text("", encoding="utf-8")

    def run_op(op, timeout):
        op_t0 = time.monotonic()
        rc, out = deploy_tool(env, op, bar, timeout=timeout)
        elapsed = round(time.monotonic() - op_t0, 1)
        with log_path.open("a", encoding="utf-8") as f:
            f.write(f"== {op} rc={rc} seconds={elapsed}\n{out}")
            if out and not out.endswith("\n"):
                f.write("\n")
        return rc, out

    try:
        run_op("terminateApp", 90)
    except subprocess.TimeoutExpired:
        with log_path.open("a", encoding="utf-8") as f:
            f.write("== terminateApp timeout\n")
    rc, out = run_op("installApp", 240)
    install_tokens = install_result(rc, out)
    rc, out = run_op("launchApp", 120)
    try:
        pid = kit["parse_result"]("launchApp", rc, out)
    except ValueError as err:
        raise ValueError(f"{err}，原始回执见 build/sim/deploy.log") from None
    time.sleep(3)
    rc, out = run_op("isAppRunning", 60)
    try:
        running = kit["parse_result"]("isAppRunning", rc, out) == "true"
    except ValueError as err:
        raise ValueError(f"{err}，原始回执见 build/sim/deploy.log") from None
    require(running, "启动后进程未运行（首次启动的权限对话框：执行 tap --frame 408 690 后再 launch），原始回执见 build/sim/deploy.log")
    verified, state = False, None
    if info["probe"]:
        port = cfg["port"]
        ensure_forward(port)
        key = (SIM_OUT / "probe.key").read_text(encoding="utf-8").strip()
        for attempt in range(10):
            try:
                ident = json.loads(probe_get(port, key, "/env"))
                require(ident.get("appId") == cfg["id"] and ident.get("buildStamp") == info["stamp"],
                        "探针 ID 或构建标记不符")
                verified = True
                state = json.loads(probe_get(port, key, "/state")).get("app.state")
                require(state == "ready", f"应用状态 {state}")
                break
            except (OSError, http.client.HTTPException):
                if attempt == 9:
                    raise
                time.sleep(1)
    return {
        "pid": pid,
        "running": True,
        "versionVerified": verified,
        "state": state,
        "installResults": install_tokens,
        "seconds": round(time.monotonic() - t0, 1),
    }


def cmd_deploy(_args):
    kit = load_kit()
    cfg = load_project(kit)
    info = load_sim_build(kit, cfg)
    return deploy_project(kit, cfg, info)


def cmd_run(args):
    info = cmd_build(args)
    kit = load_kit()
    cfg = load_project(kit)
    res = deploy_project(kit, cfg, info)
    return {"build": info, "deploy": res}


def cmd_launch(_args):
    kit = load_kit()
    cfg = load_project(kit)
    info = load_sim_build(kit, cfg)
    env = kit["environment"]()
    rc, out = deploy_tool(env, "launchApp", info["bar"], timeout=120)
    pid = kit["parse_result"]("launchApp", rc, out)
    time.sleep(3)
    rc, out = deploy_tool(env, "isAppRunning", info["bar"], timeout=60)
    running = kit["parse_result"]("isAppRunning", rc, out) == "true"
    return {"pid": pid, "running": running}


def cmd_probe(args):
    if args.cmd == "cmd":
        check_command(args.name)
    kit = load_kit()
    cfg = load_project(kit)
    info = load_sim_build(kit, cfg)
    require(not args.card or cfg["template"] == "hub", "--card 只适用于 Hub 模板")
    port, key, ident = verify_probe(cfg, info, args.card)
    if args.cmd == "cmd":
        return json.loads(probe_get(port, key, "/cmd/" + args.name))
    if args.cmd == "env":
        return ident
    if args.cmd == "routes":
        return json.loads(probe_get(port, key, "/help"))
    if args.cmd == "logs":
        return {"log": probe_get(port, key, "/")}
    state = json.loads(probe_get(port, key, "/state"))
    if args.cmd == "state":
        return state
    require(state.get("app.state") == "ready", "界面未就绪，请查 state 和 logs")
    return json.loads(json.loads(probe_get(port, key, "/cmd/ui.dump"))["result"])


def cmd_applog(_args):
    kit = load_kit()
    cfg = load_project(kit)
    info = load_sim_build(kit, cfg)
    env = kit["environment"]()
    with tempfile.TemporaryDirectory(prefix="q20sim-log-") as d:
        dest = Path(d) / "app.log"
        cmd = [env["QNX_HOST"] + "/usr/bin/blackberry-deploy", "-device", f"{HOST}:10443",
               "-getFile", "logs/log", str(dest), "-package", info["bar"]]
        p = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, errors="replace", timeout=90)
        require(p.returncode == 0 and dest.is_file(), f"拉取 logs/log 失败:\n{p.stdout[-1000:]}")
        return {"log": dest.read_text(encoding="utf-8", errors="replace")}


def cmd_gdb(args):
    kit = load_kit()
    cfg = load_project(kit)
    env = kit["environment"]()
    name = cfg["name"]
    sym = SIM_OUT / (name + ".sym")
    require(sym.is_file(), "缺少调试符号文件，请先 build")
    pid = args.pid
    if not pid:
        out = guest_shell(f"pidin -p {name}", timeout=45.0)
        m = re.search(rf"^\s*(\d+)\s+\d+\s+\S*/{re.escape(name)}\s", out, re.M)
        require(m, f"未在客体进程中找到 {name}")
        pid = int(m.group(1))
    cmd = [
        env["QNX_HOST"] + "/usr/bin/ntox86-gdb", "-batch",
        "-ex", f"file {sym}",
        "-ex", f"target qnx {HOST}:8000",
        "-ex", f"attach {pid}",
        "-ex", "info threads",
        "-ex", "bt 12",
        "-ex", "detach",
        "-ex", "quit",
    ]
    p = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace", timeout=180)
    return {"pid": pid, "output": p.stdout}


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="检查宿主、镜像、SDK 与模拟器状态").set_defaults(func=cmd_doctor)
    p = sub.add_parser("setup", help="下载校验运行组件、修补 PCnet、构建镜像并转换 VMDK")
    p.add_argument("--vmdk", help="BlackBerry10Simulator.vmdk 路径")
    p.set_defaults(func=cmd_setup)

    p = sub.add_parser("start", help="启动 Classic 720x720 模拟器")
    p.add_argument("--snapshot", help="从指定快照启动")
    p.add_argument("--fresh", action="store_true", help="重建叠加盘（将清除全部快照）")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("wait", help="轮询等待部署端口就绪")
    p.add_argument("--timeout", type=int, default=480)
    p.set_defaults(func=cmd_wait)

    sub.add_parser("status", help="查看模拟器运行与转发状态").set_defaults(func=cmd_status)
    p = sub.add_parser("save", help="保存内存与磁盘快照")
    p.add_argument("tag", nargs="?", default="classic_ready")
    p.set_defaults(func=cmd_save)
    p = sub.add_parser("load", help="原地恢复快照")
    p.add_argument("tag", nargs="?", default="classic_ready")
    p.set_defaults(func=cmd_load)
    sub.add_parser("snapshots", help="列出快照").set_defaults(func=cmd_snapshots)
    sub.add_parser("stop", help="停止模拟器容器").set_defaults(func=cmd_stop)

    p = sub.add_parser("screenshot", help="通过 QMP 截取画面为 PNG")
    p.add_argument("file")
    p.set_defaults(func=cmd_screenshot)
    p = sub.add_parser("key", help="注入 QMP 键盘按键 qcode")
    p.add_argument("keys", nargs="+")
    p.set_defaults(func=cmd_key)
    p = sub.add_parser("tap", help="注入触屏点击（默认应用坐标 0..719）")
    p.add_argument("x", type=int)
    p.add_argument("y", type=int)
    p.add_argument("--frame", action="store_true", help="使用 816x840 整帧坐标")
    p.set_defaults(func=cmd_tap)

    sub.add_parser("vga", help="读取早期启动文本缓冲区").set_defaults(func=cmd_vga)
    p = sub.add_parser("shell", help="通过回环 telnet 执行客体命令")
    p.add_argument("command")
    p.set_defaults(func=cmd_shell)
    p = sub.add_parser("slog2", help="读取并过滤客体 slog2 日志")
    p.add_argument("--match")
    p.add_argument("--lines", type=int, default=80)
    p.set_defaults(func=cmd_slog2)

    for cname, chelp, fn in (
        ("build", "构建 x86 模拟器调试版 BAR", cmd_build),
        ("run", "构建并部署到模拟器", cmd_run),
    ):
        p = sub.add_parser(cname, help=chelp)
        p.add_argument("--probe", action="store_true", help="启用回环探针")
        p.set_defaults(func=fn)
    sub.add_parser("deploy", help="部署最近一次模拟器构建").set_defaults(func=cmd_deploy)
    sub.add_parser("launch", help="启动已安装的模拟器应用").set_defaults(func=cmd_launch)
    for cname, chelp in (
        ("env", "探针构建信息"), ("state", "探针状态"), ("ui", "探针界面树"),
        ("logs", "探针日志"), ("routes", "探针接口清单"),
    ):
        p = sub.add_parser(cname, help=chelp)
        p.add_argument("--card", action="store_true", help="查询 Hub Card 端口")
        p.set_defaults(func=cmd_probe)
    p = sub.add_parser("cmd", help="执行探针白名单命令（如 demo.click、hub.open）")
    p.add_argument("name")
    p.add_argument("--card", action="store_true", help="发往 Hub Card 端口")
    p.set_defaults(func=cmd_probe)
    sub.add_parser("applog", help="拉取应用沙盒 logs/log").set_defaults(func=cmd_applog)
    p = sub.add_parser("gdb", help="通过 qconn 附着 ntox86-gdb 获取线程与调用栈")
    p.add_argument("--pid", type=int)
    p.set_defaults(func=cmd_gdb)
    return parser


def main():
    require(ENGINE in ("docker", "podman"), "Q20_SIM_ENGINE 只能是 docker 或 podman")
    args = build_parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, TypeError, ET.ParseError,
            zipfile.BadZipFile, http.client.HTTPException, subprocess.TimeoutExpired) as err:
        print(json.dumps({"error": str(err)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
