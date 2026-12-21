"""Offline unit tests for the optional BB10 simulator helper. No docker, network, SDK or VM needed."""
import json
import os
from pathlib import Path
import re
import runpy
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET
import zlib

ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulator/q20sim.py"
sim = runpy.run_path(str(SIM_PATH))
kit = runpy.run_path(str(ROOT / "q20"))


class SimulatorTests(unittest.TestCase):
    def setUp(self):
        (ROOT / ".work").mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(dir=ROOT / ".work")
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)

    def test_doctor_without_docker(self):
        with mock.patch.dict(os.environ, {"PATH": "", "Q20_SIM_HOME": str(Path.cwd()), "Q20_SIM_ENGINE": "docker"}):
            result = runpy.run_path(str(SIM_PATH))["cmd_doctor"](None)
        self.assertFalse(result["ready"])
        self.assertIn("docker", result["missing"])
        self.assertFalse(result["running"])
        self.assertFalse(result["engineAccess"])
        self.assertEqual(result["snapshots"], [])

    def test_container_engine_inaccessible(self):
        with mock.patch("shutil.which", return_value="/usr/bin/docker"):
            with mock.patch("subprocess.run", return_value=mock.Mock(returncode=1)):
                self.assertFalse(sim["engine_accessible"]())
            with mock.patch("subprocess.run", side_effect=subprocess.TimeoutExpired("docker info", 15)):
                self.assertFalse(sim["engine_accessible"]())

    def test_pins(self):
        pins = json.loads((ROOT / "simulator/pins.json").read_text(encoding="utf-8"))
        for key in ("qemu", "dxvk"):
            self.assertRegex(pins[key]["sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(pins[key]["url"].startswith("https://github.com/"))
        patch = pins["pcnetPatch"]
        before = bytes.fromhex(patch["before"])
        after = bytes.fromhex(patch["after"])
        self.assertEqual(len(before), len(after))
        self.assertEqual(sum(a != b for a, b in zip(before, after)), 1)
        self.assertIs(type(patch["offset"]), int)
        self.assertRegex(patch["sha256"], r"^[0-9a-f]{64}$")

    def test_apply_patch(self):
        data = b"\x00" * 8 + b"\x7f\xff" + b"\x11" * 4
        out = sim["apply_patch"](data, 8, b"\x7f\xff", b"\xff\xff")
        self.assertEqual(sum(a != b for a, b in zip(data, out)), 1)
        self.assertEqual(out[8:10], b"\xff\xff")
        with self.assertRaises(ValueError):
            sim["apply_patch"](data, 8, b"\xaa\xbb", b"\xff\xff")

    def test_qemu_command(self):
        cmd = sim["qemu_command"]()
        for pair in (["-cpu", "Nehalem"], ["-smp", "1"], ["-accel", "tcg"]):
            idx = cmd.index(pair[0])
            self.assertEqual(cmd[idx:idx + 2], pair)
        netdev = cmd[cmd.index("-netdev") + 1]
        self.assertIn("restrict=on", netdev)
        forwards = re.findall(r"hostfwd=([^,]+)", netdev)
        self.assertTrue(forwards)
        for fwd in forwards:
            self.assertTrue(fwd.startswith("tcp:127.0.0.1:"))
        self.assertFalse(any("0.0.0.0" in part for part in cmd))
        self.assertNotIn("-loadvm", cmd)
        self.assertNotIn("/dev/kvm", cmd)
        snap = sim["qemu_command"](snapshot="t1")
        self.assertEqual(snap[-2:], ["-loadvm", "t1"])
        kvm = sim["qemu_command"](accel="kvm")
        self.assertIn("/dev/kvm", kvm)
        with self.assertRaises(ValueError):
            sim["qemu_command"](accel="hvf")
        open_cmd = sim["qemu_command"](net="open")
        open_netdev = open_cmd[open_cmd.index("-netdev") + 1]
        self.assertIn("restrict=off", open_netdev)
        for fwd in re.findall(r"hostfwd=([^,]+)", open_netdev):
            self.assertTrue(fwd.startswith("tcp:127.0.0.1:"))
        with self.assertRaises(ValueError):
            sim["qemu_command"](net="bridge")

    def test_podman_command(self):
        with mock.patch.dict(os.environ, {"Q20_SIM_HOME": str(Path.cwd()), "Q20_SIM_ENGINE": "podman"}):
            podman = runpy.run_path(str(SIM_PATH))
        cmd = podman["qemu_command"]()
        self.assertEqual(cmd[0], "podman")
        self.assertIn("--userns=keep-id", cmd)
        self.assertIn("--network=host", cmd)
        mounts = [cmd[i+1] for i, arg in enumerate(cmd) if arg == "--volume"]
        self.assertEqual(len(mounts), 3)
        self.assertTrue(mounts[0].endswith(":Z"))
        self.assertTrue(all(m.endswith(":ro,Z") for m in mounts[1:]))
        self.assertNotIn("--privileged", cmd)
        self.assertNotIn("label=disable", cmd)
        netdev = cmd[cmd.index("-netdev") + 1]
        self.assertIn("restrict=on", netdev)
        self.assertTrue(all(fwd.startswith("tcp:127.0.0.1:") for fwd in re.findall(r"hostfwd=([^,]+)", netdev)))

    def test_boot_menu_and_vga(self):
        self.assertEqual(sim["boot_action"](""), "wait")
        self.assertEqual(sim["boot_action"]("Press [Enter] to select which device to boot into."), "enter")
        both = "Press [Enter] to select which device to boot into.\nPlease select device type:"
        self.assertEqual(sim["boot_action"](both), "choose")
        self.assertEqual(sim["boot_action"]("PLATFORM:BB10Classic720x720\n"), "done")
        self.assertEqual(sim["boot_action"]("PLATFORM:BB10DevAlpha\n"), "wrong")

        buf = bytearray(b" \x07" * 2000)
        msg = b"Press [Enter] to select"
        for i, ch in enumerate(msg):
            buf[i * 2] = ch
            buf[i * 2 + 1] = 0x07
        decoded = sim["decode_vga"](bytes(buf))
        self.assertEqual(decoded.split("\n")[0], msg.decode("latin1"))
        self.assertEqual(len(decoded.split("\n")), 25)

    def test_boot_menu_marker_missed(self):
        self.assertEqual(sim["boot_action"]("", selected=True, guest_booting=True), "booting")
        self.assertEqual(sim["boot_action"]("", selected=False, guest_booting=True), "wait")
        self.assertEqual(sim["boot_action"]("", selected=True, guest_booting=False), "wait")
        self.assertEqual(sim["boot_action"]("PLATFORM:BB10DevAlpha", selected=True, guest_booting=True), "wrong")
        self.assertEqual(sim["boot_action"]("PLATFORM:BB10Classic720x720", selected=True, guest_booting=True), "done")

    def test_ppm_to_png(self):
        pixels = bytes([255, 0, 0, 0, 255, 0, 0, 0, 255, 10, 20, 30])
        png, size = sim["ppm_to_png"](b"P6\n2 2\n255\n" + pixels)
        self.assertEqual(size, (2, 2))
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(png[12:16], b"IHDR")
        w, h = struct.unpack(">II", png[16:24])
        self.assertEqual((w, h), (2, 2))
        pos = 8
        idat = b""
        while pos < len(png):
            length, tag = struct.unpack_from(">I4s", png, pos)
            if tag == b"IDAT":
                idat += png[pos + 8:pos + 8 + length]
            pos += 12 + length
        expected = b"\x00" + pixels[:6] + b"\x00" + pixels[6:]
        self.assertEqual(zlib.decompress(idat), expected)
        with self.assertRaises(ValueError):
            sim["ppm_to_png"](b"P6\n2 2\n255\n" + pixels[:5])

    def test_strip_iac(self):
        text, reply = sim["strip_iac"](bytes([255, 253, 24]) + b"login:")
        self.assertEqual(text, b"login:")
        self.assertEqual(reply, bytes([255, 252, 24]))
        text, reply = sim["strip_iac"](bytes([255, 251, 1]) + b"ok")
        self.assertEqual(text, b"ok")
        self.assertEqual(reply, bytes([255, 254, 1]))

    def test_device_info(self):
        sample = "\n".join([
            "modelname::Classic [720x720]",
            "scmbundle::10.3.1.995",
            "screen_res::720x720",
            "screen_dpi::295",
            "[n]dev_mode_enabled:b:true",
        ])
        info = sim["device_info"](sample)
        self.assertEqual(info["model"], "Classic [720x720]")
        self.assertEqual(info["os"], "10.3.1.995")
        self.assertEqual(info["screen"], "720x720")
        self.assertEqual(info["dpi"], "295")
        self.assertTrue(info["devMode"])
        with self.assertRaises(ValueError):
            sim["device_info"]("modelname::Z10 [768x1280]\nscmbundle::10.3.1.995\n")

    def test_coords_forward_tag(self):
        self.assertEqual(sim["abs_coords"](0, 0), sim["abs_coords"](48, 48, frame=True))
        with self.assertRaises(ValueError):
            sim["abs_coords"](800, 10)
        with self.assertRaises(ValueError):
            sim["abs_coords"](-1, 0, frame=True)
        guest_ip = "10." + "0.2.15"
        usernet = f"  TCP[HOST_FORWARD]  29       127.0.0.1  9099       {guest_ip}  9099     0     0\n"
        self.assertTrue(sim["has_forward"](usernet, 9099))
        self.assertFalse(sim["has_forward"](usernet, 9100))
        self.assertEqual(sim["check_tag"]("classic_ready"), "classic_ready")
        for bad in ("a b", "../x", ""):
            with self.assertRaises(ValueError):
                sim["check_tag"](bad)
        self.assertEqual(sim["check_command"]("demo.click"), "demo.click")
        self.assertEqual(sim["check_command"]("hub.open"), "hub.open")
        for bad in ("", "click", "a/b", "../x", "Demo.Click"):
            with self.assertRaises(ValueError):
                sim["check_command"](bad)
        hmp = "ID      TAG               VM_SIZE\n--      classic_ready     680 MiB 2026-12-20 10:45:43  0000:37:36.917  --\n"
        qimg = "ID        TAG               VM SIZE\n1         classic_ready     682 MiB 2026-12-20 08:42:48 00:25:34.116\n"
        self.assertEqual(sim["parse_snapshot_tags"](hmp), ["classic_ready"])
        self.assertEqual(sim["parse_snapshot_tags"](qimg), ["classic_ready"])

    def test_sim_descriptor(self):
        ns = kit["NS"]
        for kind in kit["KINDS"]:
            p = subprocess.run([sys.executable, str(ROOT / "q20"), "new", "Test", "--template", kind, "--target", kind],
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            cfg = json.loads((Path(kind) / "q20.json").read_text(encoding="utf-8"))
            xml_path = Path(kind) / "app/bar-descriptor.xml"
            before = xml_path.read_text(encoding="utf-8")
            root = kit["descriptor"](cfg, xml_path)
            out = sim["sim_descriptor"](root, "Test", True, 7)
            self.assertEqual(out.findtext(ns + "platformArchitecture"), "x86")
            self.assertEqual(out.findtext(ns + "entryPointType"), "Qnx/Elf")
            self.assertEqual(out.findtext(ns + "buildId"), "7")
            entries = [a for a in out.findall(ns + "asset") if a.get("entry") == "true"]
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0].get("path"), "o-g/Test")
            self.assertEqual(entries[0].get("type"), "Qnx/Elf")
            self.assertEqual(entries[0].text, "Test")
            perms = [e.text for e in out.findall(ns + "permission")]
            self.assertEqual(perms.count("access_internet"), 1)
            self.assertEqual(xml_path.read_text(encoding="utf-8"), before)

    def test_cli_gate(self):
        p = subprocess.run([sys.executable, str(SIM_PATH), "build"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn("error", json.loads(p.stderr))
        p2 = subprocess.run([sys.executable, str(SIM_PATH)], capture_output=True, text=True)
        self.assertEqual(p2.returncode, 2)

    def test_install_result(self):
        self.assertEqual(sim["install_result"](0, "result::success\n"), ["success"])
        self.assertEqual(sim["install_result"](0, "result::success\nresult::success\n"), ["success", "success"])
        self.assertEqual(
            sim["install_result"](0, "result::failure 881\nInfo: retry\nresult::success\n"),
            ["failure 881", "success"],
        )
        for rc, out in (
            (0, "Info: done\n"),
            (0, "result::success\nresult::failure 881\n"),
            (1, "result::success\n"),
        ):
            with self.assertRaisesRegex(ValueError, "deploy.log"):
                sim["install_result"](rc, out)

    def test_source_guard(self):
        text = SIM_PATH.read_text(encoding="utf-8")
        self.assertNotIn("BB10_" + "DEVICE", text)
        self.assertNotIn("BB10_" + "PASSWORD", text)
        self.assertEqual(sim["HOST"], "127.0.0.1")


if __name__ == "__main__":
    unittest.main()
