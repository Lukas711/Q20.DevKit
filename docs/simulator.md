# BB10 Classic simulator · 模拟器预检

[English](#english) · [简体中文](#简体中文)

## English

**Use Q20.DevKit v1.3.2 or newer.** Both source and Skill archives include this tool. If the SDK is ready, generate TapBook using [Quick start](../QUICKSTART.md) and return with `cd "$Q20_DEVKIT"`. Otherwise prepare the SDK below first. You only need the generated app for project commands. No phone or development password is needed.

### What the VM can test

`simulator/q20sim.py` runs a BB10 10.3.1 Classic 720 × 720 guest in QEMU inside Docker or Podman. It packages your generated app as an x86 debug executable (`Qnx/Elf`) and forwards probe queries on loopback. Inspect state, UI nodes, logs and input events. Label results SIMULATOR-OBSERVED. See [S1](../evidence/simulator.md#english) and [S2](../evidence/simulator-v1.3.0.md#english).

The phone uses an ARM release shared library (`Qnx/Cascades`). [V4](../evidence/device-v1.3.1.md#english) covers physical startup of all four templates, a counter tap and process restart, successful HTTPS HEAD, actual Hub opening and ordinary in-place updates. For new applications verify hardware-specific ABI, installation, jailbreak behavior, Adreno graphics, timing, keyboard, trackpad, toolbar keys, radio, audio and real Hub/PIM actions as applicable. The guest logged `physical keyboard is not available`. **Never distribute `build/sim/*.x86.bar` or install it on a Q20.** Use `./q20 build` and `./q20 test` in the generated project for an ordinary ARM package.

### Host and files

Allow about 5 GB of disk space, four vCPUs and 8 GB RAM on x86_64 Linux. Install Docker or rootless Podman, `qemu-img` (Ubuntu `qemu-utils`), Python 3.9+ and the [BB10 build dependencies](build.md#english). Include the `blackberry-x86-qcc` mkspec, `blackberry-deploy`, `ntox86-gdb` and bundled JRE 1.7.

Supply an authorized Momentics/NDK 10.3.1 installation and `BlackBerry10Simulator.vmdk` for 10.3.1.995 with **all extents in the same directory**. Provide both locally. The kit does not fetch or bundle them. Review the SDK license prompt before use. [S1](../evidence/simulator.md#english) records the observed source and hashes without recommending a distributor. Copy the following directories from an installation or extract them from a trusted SDK image you have permission to use.

```bash
image="${SDK_IMAGE:?Set SDK_IMAGE to an authorized BB10 10.3.1 SDK image}"
root=$(docker run --rm "$image" bash -c 'dirname "$(dirname "$(dirname "$QNX_HOST")")"')
cid=$(docker create "$image")
mkdir -p ~/bb10-sdk/ndk ~/bb10-sdk/jre ~/bb10-sim-image
docker cp "$cid:$root/host_10_3_1_12" ~/bb10-sdk/ndk/
docker cp "$cid:$root/target_10_3_1_995" ~/bb10-sdk/ndk/
docker cp "$cid:$root/features/com.qnx.tools.jre.linux.x86_64_1.7.0.51/jre" ~/bb10-sdk/jre/
docker cp "$cid:$root/simulator_10_3_1_995" ~/bb10-sim-image/
docker rm "$cid"
sudo apt-get install -y libc6-i386 lib32stdc++6 lib32z1 qemu-utils
```

Set `BB10_NDK` and `BB10_JRE` following [Build](build.md#english), then run `./q20 doctor`. The VM lives outside the repo in `~/bb10-sim` by default. Override `Q20_SIM_HOME` with a dedicated path using letters, digits, dots, slashes, underscores and hyphens. S1 lacked `/dev/kvm`; [S2](../evidence/simulator-v1.3.0.md#english) later confirmed `Q20_SIM_ACCEL=kvm` on Fedora with Docker and Podman. Do not assume TCG snapshots transfer to KVM.

### Container engine on Fedora

Docker is the default. Q20.DevKit v1.3.1 and newer support rootless Podman with `Q20_SIM_ENGINE=podman`. A dedicated simulator directory is required for the private SELinux volume labels. The container uses host networking and preserves the host UID with `--userns=keep-id`. Keep all forwarded ports on loopback. When using Podman, substitute `podman` for `docker` in the SDK extraction examples.

```bash
export Q20_SIM_ENGINE=podman
export Q20_SIM_HOME="$HOME/bb10-sim-podman"
```

Set these variables consistently for setup, start, project commands and stop. Docker remains the default engine. If `engineAccess=false`, check `docker info` or `podman info` in your terminal. Choose a dedicated VM directory for each backend or accelerator to preserve snapshot compatibility.

### First boot

Run from the kit root. A fresh `doctor` will list missing runtime files, image and disk. Resolve Docker, `qemu-img`, SDK, x86 spec and gdb first. Online setup downloads uncached dependencies. An existing base disk is reused. Select an empty `Q20_SIM_HOME` to try another disk.

```bash
export Q20_DEVKIT="$PWD"
python3 simulator/q20sim.py doctor
python3 simulator/q20sim.py setup --vmdk ~/bb10-sim-image/simulator_10_3_1_995/BlackBerry10Simulator.vmdk
python3 simulator/q20sim.py doctor
python3 simulator/q20sim.py start
python3 simulator/q20sim.py wait --timeout 2400 && python3 simulator/q20sim.py save classic_ready
```

The `ready` field from `doctor` reports prerequisite checks. Confirm `./q20 doctor` also shows `deploy: true` before starting. Deployment is ready when `wait` returns `ready: true` for `Classic [720x720]` and a 10.3.1 OS. With a fast KVM boot, start can report profile=unconfirmed after sending the Classic menu selection and seeing startup services. Continue with wait for the actual profile. The default 480 seconds can expire during a software boot, so this example allows 2400 seconds. On timeout inspect `status` and repeat `wait`, then `save classic_ready` once ready. Saving leaves the VM running.

`setup` checks the SHA-256 pins in `simulator/pins.json` for qemus/qemu-vmvga v1.03 and DXVK native 2.7.1. It applies the one-byte PCnet `BCR18.DWIO` fix, verifies the patched hash, extracts DXVK under `usr/lib/`, builds `q20sim-runtime:vmvga-1.03` from `simulator/Dockerfile` and converts the disk to qcow2. `knownImage` compares only `BlackBerry10Simulator-s001.vmdk`. A mismatch does not block conversion. See [component notices](../THIRD_PARTY_NOTICES.md#english).

### Iterate

**Only when stopped with a saved snapshot**, start here. Skip this block immediately after first boot.

```bash
python3 "$Q20_DEVKIT/simulator/q20sim.py" start --snapshot classic_ready
python3 "$Q20_DEVKIT/simulator/q20sim.py" wait
```

From the kit root, switch to your project. Expect `deploy.running` and `deploy.versionVerified` to be true and `deploy.state` to be `ready`. Compare the counter in both `ui` dumps. Inspect the actual nodes before tapping if you changed the default standard layout. Use `load` only when ready to discard guest changes since the snapshot.

```bash
cd "$Q20_DEVKIT/../TapBook"
python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe
python3 "$Q20_DEVKIT/simulator/q20sim.py" state
python3 "$Q20_DEVKIT/simulator/q20sim.py" ui
python3 "$Q20_DEVKIT/simulator/q20sim.py" tap 168 132
python3 "$Q20_DEVKIT/simulator/q20sim.py" ui
python3 "$Q20_DEVKIT/simulator/q20sim.py" key spc
python3 "$Q20_DEVKIT/simulator/q20sim.py" logs
python3 "$Q20_DEVKIT/simulator/q20sim.py" slog2 --match tapbook
python3 "$Q20_DEVKIT/simulator/q20sim.py" gdb

python3 "$Q20_DEVKIT/simulator/q20sim.py" stop
```

`build/sim/latest.json`, `counter` and `probe.key` are separate from ARM outputs. Rebuild after editing source. Avoid competing probes by choosing distinct `--port` values at project creation or restoring a clean snapshot between apps. Keep logs, keys, snapshots and x86 packages local.

`tap` maps app coordinates (0–719) to the 816 × 840 frame by adding (48, 48). Pass `--frame` for system UI in full-frame coordinates.

### Template acceptance

After preparing a clean snapshot, generate the four projects with distinct probe ports. In each generated project, start with `q20sim.py run --probe` as above, then execute the matching test case. The script checks the Classic guest and the identity of the x86 probe. The standard case injects a counter tap. The network case expects blocked external HTTPS and a matching error label by default, and two successful HTTPS HEAD requests when the VM was started with `Q20_SIM_NET=open`. The Hub case writes synthetic guest data and verifies repeated publication, valid and conflicting card invocations and returns. Restore a clean snapshot when finished.

```bash
python3 "$Q20_DEVKIT/tests/accept_sim.py" standard
```

Use `minimal`, `network` or `hub` for those templates. See [S2](../evidence/simulator-v1.3.0.md#english) for live KVM measurements and limits.

### Open guest network (optional)

Newer than v1.3.2. Guest outbound access is restricted by default (`Q20_SIM_NET=restricted`). Open mode needs `Q20_SIM_NET=open` on a **cold boot** in a dedicated `Q20_SIM_HOME`, then its own snapshot. A snapshot saved after a restricted boot has no gateway or DNS (`ip_ok::error_no_ip_gateway`); a link bounce does not renew DHCP and guest `devuser` cannot change routes. Keep `Q20_SIM_NET=open` set when restarting from that snapshot. See [S3](../evidence/simulator-v1.3.2.md#english) for TCG observations.

```bash
export Q20_SIM_HOME="$HOME/bb10-sim-net"
export Q20_SIM_NET=open
python3 simulator/q20sim.py setup --vmdk ~/bb10-sim-image/simulator_10_3_1_995/BlackBerry10Simulator.vmdk
python3 simulator/q20sim.py start
python3 simulator/q20sim.py wait --timeout 2400 && python3 simulator/q20sim.py save classic_net
```

### Command reference

Invoke `python3 "$Q20_DEVKIT/simulator/q20sim.py"` with one of these commands.

| Command | Directory | Effect |
|---|---|---|
| `doctor` | Any | Check Docker, qemu-img, KVM availability, SDK, x86 spec, gdb, runtime, image, disk and snapshots. Inspect `missing` and `engineAccess` |
| `setup [--vmdk PATH]` | Any | Prepare runtime and convert the initial disk |
| `start [--snapshot TAG] [--fresh]` | Any | Cold boot selects Classic via menu 5 and reports `net`. **`--fresh` replaces the overlay and destroys all snapshots**. It cannot be combined with `--snapshot` |
| `wait [--timeout 480]` | Any | Poll `blackberry-deploy -listDeviceInfo`. During the first 1500 s of cold boot defer polling until `Startup Completed` |
| `status` | Any | Show container, QMP state, mode, `net`, snapshots, forwarded ports and last startup marker |
| `save [TAG]` / `load [TAG]` | Any | Save or restore RAM and disk in place. Default tag is `classic_ready` |
| `snapshots` / `stop` | Any | List snapshots or quit and remove the container |
| `screenshot FILE.png` | Any | QMP PNG capture. Check `live` before relying on it |
| `key QCODE...` / `tap X Y [--frame]` | Any | Send keyboard events or an absolute USB tablet tap |
| `vga` / `shell CMD` / `slog2 [--match T] [--lines N]` | Any | Read boot text, issue a guest command over loopback telnet or filter `slog2info` |
| `build [--probe]` | Project | Use `blackberry-x86-qcc` and `make -j4 debug`. Produce `build/sim/<NAME>.x86.bar` and unstripped `<NAME>.sym` |
| `deploy` / `run [--probe]` / `launch` | Project | Deploy the last build, build then deploy, or launch and check the process only. Probe deployments verify `appId`, `buildStamp` and `app.state`. Inspect `installResults` and `build/sim/deploy.log` |
| `env` / `state` / `ui` / `logs` / `routes` | Project | Query the matching probe over loopback. `--card` selects the Hub template card port |
| `cmd NAME [--card]` | Project | Run a whitelisted probe command such as `demo.click`, `hub.open`, `hub.reject`, `hub.close --card` or `hub.review` |
| `applog` | Project | Pull sandbox `logs/log` via `blackberry-deploy -getFile` |
| `gdb [--pid N]` | Project | Use loopback qconn and `ntox86-gdb` to list threads and run `bt 12` |

### Observed timings

S2 also measured KVM on Fedora with Docker and Podman: deployment readiness in approximately 2.5–3 minutes from a fresh boot, and snapshot wait around 0.4 s (after starting the container). See [S2](../evidence/simulator-v1.3.0.md#english).

S1 host: Ubuntu 24.04 x86_64, four vCPUs, 15 GB RAM, TCG without KVM or GPU. The earlier manual runs are controls. See [S1](../evidence/simulator.md#english) for individual measurements.

| Stage | Tool | Earlier manual run |
|---|---|---|
| Setup, including conversion | 29.6 s and 35.8 s with image cache on repeat | — |
| Select Classic | 41.1 s loaded, 41.5 s idle | Menu at ~33 s, boot at ~40 s |
| Idle cold boot | Final service at 407 s, startup at 1205 s, deploy ready at 1563 s (~26 min) | Startup in 1094–1216 s, deploy another 80–270 s |
| Earlier busy host | Startup at 1769 s, deploy at ~2207 s (~37 min) | — |
| Save / load in place | 8.8 s (680 MiB) / 3.0 s | 4.1 s (682 MiB) / 1.9 s |
| Snapshot boot | 8.0 s + 16.9 s waiting | QMP 8.5 s, telnet 12.7 s, deploy ~36 s |
| Four x86 probe builds | 4.0–5.5 s each | Cascades 7 s |
| Deploy including launch and probe | 56.9–116.1 s | 44–77 s |

The busy run included concurrent builds and the old five-second JVM polling interval. Current cold-boot gating avoided launching Java during early startup.

### Limits and troubleshooting

- Snapshot boot cannot restore host DXVK/SVGA3D surfaces. `screendump` and VNC can stay frozen while probes, input, logs and gdb work. For live frames cold boot and leave the container running. Safe Mode restored live frames but was about 20 times slower on TCG.
- Guest networking uses `restrict=on` by default, so external HTTPS is unavailable unless you opt into `Q20_SIM_NET=open` on a cold boot (see [Open guest network](#open-guest-network-optional) and [S3](../evidence/simulator-v1.3.2.md#english)). S1 checked Hub startup and the initial UI tree. S2 also exercised repeated synthetic guest publication and broker/card return. S3 observed successful HTTPS HEAD in open mode and a system-Hub tap inside the guest on a live TCG cold boot. V4 separately verified successful HTTPS HEAD and actual system Hub opening on Q20 jailbreak v4. The first `state --card` after `hub.open` or a Hub tap may need several seconds of retries under TCG. `wait` rejects other device profiles.
- Eight of eleven first installs took the ~16 KB mini-package path (9–31 s). Three retried a full BAR after `Failed to extract manifest from device`. Observed failures ended either with `rc=0`, no `result::` token and no installed app (S1), or with `rc=2` and `Error: unable to find result reply` where the immediate retry reported all files in sync (S3). Inspect `build/sim/deploy.log` before retrying `deploy` once. Require the final success token, running process and matching probe. The two earlier failures lacked raw logs.
- Generic QEMU 8.2 `vmware-svga` stalled at `START SERVICE: screen`. Keep `vmvga,3d=on,vgpu=9`, DXVK and Mesa llvmpipe. The guest PCnet driver expects `BCR18.DWIO` to survive soft reset. `restrict=on` remains the default; the earlier Slirp packet errors were not reproduced in the S3 open boot and their cause is unconfirmed.
- Keep `-accel tcg -cpu Nehalem -smp 1`. `-cpu max` halted at Runlevel 2 and two CPUs crashed early. The five-second menu near 33 s defaults to All-Touch 1280 × 768. `pmemsave` reads VGA text to select 5. Mount the VM home at the same absolute path inside Docker.
- Use qcow2 for live snapshots. Wait for `listDeviceInfo` even after `Startup Completed` while `dtm-up.sh` starts. Ignore the unreliable IP banner. Use the SDK Java deployer for the TLS 1.0 guest. Guest `devuser` lacks `printf`, `head` and `id`, so use built-in `echo` for delimiters.
- The SDK release branch hardcodes ARM `-mthumb` and `ntoarm-objcopy`. Use `make debug` for x86. If a first launch stops at a permission prompt, inspect and authorize it before tapping. Only use `tap 408 690 --frame` if the displayed control matches, then `launch`. The template runs did not trigger this prompt.

### Security

Keep all forwarded ports on `127.0.0.1`. Guest outbound access is off by default (`restrict=on`). `Q20_SIM_NET=open` gives the guest outbound access through the host network while forwards stay on loopback; enable it only for a network check. Telnet uses a fixed developer account. qconn (8000) and deployment (10443) lack strong authentication. QMP and VNC (`127.0.0.1:12`) give full VM control. Avoid shared hosts, use synthetic data and `stop` after testing. See [Security](../SECURITY.md#english).

## 简体中文

**使用 Q20.DevKit v1.3.2 或更新版本**。源码和 Skill 归档均含此工具。已备好 SDK 时，按[快速开始](../QUICKSTART.md)生成 TapBook，再用 `cd "$Q20_DEVKIT"` 返回。缺少 SDK 时先按下文准备，执行工程命令前再生成应用。无需手机或开发密码。

### 定位与边界

`simulator/q20sim.py` 提供可选的上机前预检流程：在没有真机或暂未申请设备授权时，于 Docker 或 Podman 内的 QEMU 启动 BB10 10.3.1 Classic 720×720 模拟器，构建生成工程的 x86 调试版并经回环端口复用探针查询。

模拟器运行 **x86 调试版 ELF（`Qnx/Elf`）**，真机运行 **ARM 发布版共享库（`Qnx/Cascades` `.so`）**。模拟器结果等级为 `SIMULATOR-OBSERVED`，见 [S1](../evidence/simulator.md#简体中文) 和 [S2](../evidence/simulator-v1.3.0.md#简体中文)。[V4](../evidence/device-v1.3.1.md#简体中文) 已在真机覆盖四模板启动、计数按钮点击与进程重启、成功的 HTTPS HEAD、真实 Hub 打开及普通包覆盖更新。新应用按需复验 ARM ABI、安装、越狱环境、Adreno GPU、真实性能、物理键盘、光学触控板、工具栏按键、音频、无线电及实际 Hub/PIM 动作。客体 `slog2` 显示 `physical keyboard is not available`。

`build/sim/*.x86.bar` 仅限模拟器使用，**禁止交付或安装到 Q20 真机**。正式交付路径始终是工程根目录的 `./q20 build` 与 `./q20 test`。

### 准备

宿主机需求：x86_64 Linux、Docker 或 rootless Podman、`qemu-img`（Ubuntu 包 `qemu-utils`）、Python 3.9+，以及按[构建](build.md#简体中文)准备好的 BB10 NDK（需包含 `blackberry-x86-qcc` mkspec、`blackberry-deploy`、`ntox86-gdb`）和随附 JRE 1.7。建议预留约 5 GB 磁盘、4 vCPU 与 8 GB 内存。

工具包**不包含、也不自动下载** BB10 SDK 或模拟器磁盘镜像，需由用户自行提供 10.3.1.995 的 `BlackBerry10Simulator.vmdk`（及同目录全部 extent 文件）。

SDK 与模拟器盘须来自你有权使用的 Momentics/NDK 10.3.1 安装或包含它的容器镜像。本项目不指定、不分发也不担保任何来源；本轮观测实际使用的来源和摘要只记在[观测记录](../evidence/simulator.md#简体中文)里，供复现核对。模拟器启动时会显示 BlackBerry SDK License Agreement 提示，使用前请自行确认授权。SDK 在容器镜像里时可以这样取出；本地安装则直接复制同名目录：

```bash
image="${SDK_IMAGE:?先把 SDK_IMAGE 设为你有权使用的、含 BB10 10.3.1 SDK 的容器镜像}"
root=$(docker run --rm "$image" bash -c 'dirname "$(dirname "$(dirname "$QNX_HOST")")"')
cid=$(docker create "$image")
mkdir -p ~/bb10-sdk/ndk ~/bb10-sdk/jre ~/bb10-sim-image
docker cp "$cid:$root/host_10_3_1_12" ~/bb10-sdk/ndk/
docker cp "$cid:$root/target_10_3_1_995" ~/bb10-sdk/ndk/
docker cp "$cid:$root/features/com.qnx.tools.jre.linux.x86_64_1.7.0.51/jre" ~/bb10-sdk/jre/
docker cp "$cid:$root/simulator_10_3_1_995" ~/bb10-sim-image/
docker rm "$cid"
sudo apt-get install -y libc6-i386 lib32stdc++6 lib32z1 qemu-utils
```

完成后设置 `BB10_NDK`、`BB10_JRE` 并运行 `./q20 doctor`。模拟器数据默认保存在仓库外的 `~/bb10-sim`，可通过环境变量 `Q20_SIM_HOME` 修改。S1 主机无 `/dev/kvm`，[S2](../evidence/simulator-v1.3.0.md#简体中文)已在 Fedora 使用 Docker 和 Podman 通过 `Q20_SIM_ACCEL=kvm` 运行验收。TCG 和 KVM 快照分别保存。

### Fedora 容器环境

默认使用 Docker。v1.3.1 及后续版本支持 rootless Podman（`Q20_SIM_ENGINE=podman`）。请为模拟器选择独立目录，Podman 会为挂载目录设置私有 SELinux 标签。容器使用主机网络及 `--userns=keep-id` 保留宿主 UID，转发端口仍仅绑定回环地址。若用 Podman 提取 SDK，上面的提取命令可将 `docker` 换为 `podman`。

```bash
export Q20_SIM_ENGINE=podman
export Q20_SIM_HOME="$HOME/bb10-sim-podman"
```

setup、start、工程命令与 stop 均使用同一组变量。Docker 仍为默认。若 `engineAccess=false`，先在终端检查 `docker info` 或 `podman info`。不同容器后端或加速器使用独立目录以保留快照兼容性。

### 一次性搭建

在工具包根目录执行。首次 `doctor` 报运行组件、镜像和磁盘缺失是正常现象。先补齐 Docker、`qemu-img`、SDK、x86 mkspec 和 gdb。`setup` 需要联网下载未缓存的依赖。已有基础盘会复用，换镜像请另设空的 `Q20_SIM_HOME`。路径请使用字母、数字、点、斜杠、下划线或连字符。

```bash
export Q20_DEVKIT="$PWD"
python3 simulator/q20sim.py doctor
python3 simulator/q20sim.py setup --vmdk ~/bb10-sim-image/simulator_10_3_1_995/BlackBerry10Simulator.vmdk
python3 simulator/q20sim.py doctor
python3 simulator/q20sim.py start
python3 simulator/q20sim.py wait --timeout 2400 && python3 simulator/q20sim.py save classic_ready
```

`doctor` 的 `ready` 只代表前置检查通过。启动前还要核对 `./q20 doctor` 的 `deploy: true`。`wait` 返回 `ready: true`、`model: Classic [720x720]` 和 10.3.1 系列系统版本才表示部署接口就绪。KVM 快速启动时，若已发送 Classic 选型且串口出现系统服务，start 可提前返回 profile=unconfirmed，继续 wait 核对实际机型。默认等待 480 秒，冷启动示例给 2400 秒。超时后用 `status` 查看进展，重跑 `wait`，成功后再 `save classic_ready`。保存后虚拟机仍在运行。

`setup` 具备幂等性，会按 `simulator/pins.json` 固定校验和执行以下操作：下载 `qemus/qemu-vmvga` v1.03 与 DXVK native 2.7.1 并校验 SHA-256；对 QEMU 二进制应用 1 字节 PCnet `BCR18.DWIO` 修补并校验产物哈希；解压 `usr/lib/` 下的 DXVK 运行库；基于 `simulator/Dockerfile` 构建运行镜像 `q20sim-runtime:vmvga-1.03`；将用户提供的 VMDK 转换为可快照的 `qcow2` 基础盘（仅比对 `BlackBerry10Simulator-s001.vmdk` 哈希作为已知镜像提示，不阻止转换）。相关来源与许可说明见[第三方组件](../THIRD_PARTY_NOTICES.md#简体中文)。

### 日常迭代

**仅在虚拟机已停止且已保存快照时**，运行下面两行。若刚完成首次搭建，直接跳到下一个代码块。

```bash
python3 "$Q20_DEVKIT/simulator/q20sim.py" start --snapshot classic_ready
python3 "$Q20_DEVKIT/simulator/q20sim.py" wait
```

从工具包根目录切回生成的工程。`run --probe` 会构建并部署，核对 `deploy.running` 和 `deploy.versionVerified` 为真、`deploy.state` 为 `ready`。对比两次 `ui` 的计数。坐标来自默认 standard 布局，界面改动后应先查节点。`load` 会丢弃快照之后的客体变更，按需使用。

```bash
cd "$Q20_DEVKIT/../TapBook"
python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe
python3 "$Q20_DEVKIT/simulator/q20sim.py" state
python3 "$Q20_DEVKIT/simulator/q20sim.py" ui
python3 "$Q20_DEVKIT/simulator/q20sim.py" tap 168 132
python3 "$Q20_DEVKIT/simulator/q20sim.py" ui
python3 "$Q20_DEVKIT/simulator/q20sim.py" key spc
python3 "$Q20_DEVKIT/simulator/q20sim.py" logs
python3 "$Q20_DEVKIT/simulator/q20sim.py" slog2 --match tapbook
python3 "$Q20_DEVKIT/simulator/q20sim.py" gdb

python3 "$Q20_DEVKIT/simulator/q20sim.py" stop
```

`build/sim/latest.json`、`counter`、`probe.key` 与 ARM 构建独立，源码变化后需重新构建。切换工程时注意探针端口冲突，使用不同的 `--port` 或先恢复干净快照。日志、密钥、快照和 x86 BAR 均只保留在本机。

`tap` 默认使用应用坐标（0–719），工具会自动加上 `(48, 48)` 偏移映射到 816×840 整帧；操作权限弹窗等系统界面时传 `--frame` 直接使用整帧坐标。

### 模板验收

准备干净快照后，使用不同探针端口生成四种工程。在各工程根目录按上文执行 `q20sim.py run --probe`，再运行对应验收用例。脚本核对 Classic 客体和 x86 探针身份。standard 模拟点击计数按钮；network 默认检查受限外网条件下的预期错误和界面反馈，若虚拟机以 `Q20_SIM_NET=open` 启动则执行两次成功的 HTTPS HEAD 请求；hub 写入合成客体数据，验证重复发布、合法及冲突卡片调用与返回。结束可恢复干净快照。

```bash
python3 "$Q20_DEVKIT/tests/accept_sim.py" standard
```

其余模板使用 `minimal`、`network` 或 `hub`。KVM 实测与边界见 [S2](../evidence/simulator-v1.3.0.md#简体中文)。

### 开放客体外网（可选）

v1.3.2 之后的新增功能。客体默认禁止出站（`Q20_SIM_NET=restricted`）。开放模式需要在独立的 `Q20_SIM_HOME` 用 `Q20_SIM_NET=open` 执行**冷启动**并单独保存快照；受限启动保存的快照没有网关与 DNS（`ip_ok::error_no_ip_gateway`），断开/重连网卡不会触发 DHCP 续租，客体 `devuser` 也无权修改路由。此后从该快照启动时仍须保持 `Q20_SIM_NET=open`。TCG 观测见 [S3](../evidence/simulator-v1.3.2.md#简体中文)。

```bash
export Q20_SIM_HOME="$HOME/bb10-sim-net"
export Q20_SIM_NET=open
python3 simulator/q20sim.py setup --vmdk ~/bb10-sim-image/simulator_10_3_1_995/BlackBerry10Simulator.vmdk
python3 simulator/q20sim.py start
python3 simulator/q20sim.py wait --timeout 2400 && python3 simulator/q20sim.py save classic_net
```

### 命令表

| 命令 | 作用域 | 行为 |
|---|---|---|
| `doctor` | 任意目录 | 检查 Docker、`qemu-img`、KVM、SDK、x86 mkspec、`ntox86-gdb`、运行库、镜像、磁盘与快照，查看 `missing` 和 `engineAccess` 字段 |
| `setup [--vmdk PATH]` | 任意目录 | 下载校验 QEMU/DXVK、修补 PCnet、构建运行镜像、转换 VMDK 为 `qcow2` |
| `start [--snapshot TAG] [--fresh]` | 任意目录 | 启动容器并报告 `net`；冷启动读取 VGA 文本缓冲并自动选菜单 `5`（Classic 720×720）；`--fresh` 重建叠加盘并清空快照，不能与 `--snapshot` 同用 |
| `wait [--timeout 480]` | 任意目录 | 等待 `blackberry-deploy -listDeviceInfo` 返回 `Classic [720x720]`；冷启动未达 `Startup Completed` 前（1500 s 内）跳过高频轮询 |
| `status` | 任意目录 | 查询容器状态、QMP 运行态、模式、`net`、快照列表、回环转发端口与最近 `Startup Completed` 行 |
| `save [TAG]` / `load [TAG]` | 任意目录 | 保存内存与磁盘快照或原地恢复（默认 `classic_ready`） |
| `snapshots` / `stop` | 任意目录 | 列出快照 / 干净退出并删除容器 |
| `screenshot FILE.png` | 任意目录 | 通过 QMP `screendump` 输出 PNG；快照启动模式返回 `live: false` 提示 |
| `key QCODE...` / `tap X Y [--frame]` | 任意目录 | 注入 QMP 键盘按键或 `usb-tablet` 绝对坐标点击 |
| `vga` / `shell CMD` / `slog2 [--match T] [--lines N]` | 任意目录 | 读早期 VGA 文本缓冲 / 回环 telnet 执行客体命令 / 读取并过滤 `slog2info` |
| `build [--probe]` | 工程根目录 | 用 `blackberry-x86-qcc` + `make -j4 debug` 构建 `build/sim/<NAME>.x86.bar` 与未剥离符号 `<NAME>.sym` |
| `deploy` / `run [--probe]` / `launch` | 工程根目录 | `launch` 仅启动并查询进程。`deploy` 安装并启动最近构建，`run` 先构建再部署。探针部署另核对 `appId`、`buildStamp`、`app.state`；`deploy` 将原始回执写入 `build/sim/deploy.log` 并返回 `installResults` |
| `env` / `state` / `ui` / `logs` / `routes` | 工程根目录 | 经回环转发访问探针 HTTP 接口（支持 `--card` 查询 Hub Card 端口） |
| `cmd NAME [--card]` | 工程根目录 | 执行探针白名单命令（如 `demo.click`、`hub.open`、`hub.reject`、`hub.close --card`、`hub.review`） |
| `applog` | 工程根目录 | 通过 `blackberry-deploy -getFile` 拉取沙盒 `logs/log` |
| `gdb [--pid N]` | 工程根目录 | 经回环 qconn 附着 `ntox86-gdb`，打印线程列表与 `bt 12` |

### 实测耗时

主机环境：Ubuntu 24.04 x86_64、4 vCPU、15 GB RAM、无 `/dev/kvm`、无 GPU（纯 TCG）。

| 阶段 | 本轮 `simulator/q20sim.py` 实测 | 同日早期手工流程参考 |
|---|---|---|
| `setup`（下载/修补/镜像缓存命中/VMDK 转换） | 29.6 s / 35.8 s（独立目录复测） | — |
| 冷启动至选中 `BB10Classic720x720` | 41.1 s（负载）/ 41.5 s（空闲） | ~33 s 出现菜单，~40 s 进入启动 |
| 空闲主机冷启动 `Startup Completed` | **1205 s（约 20.1 分钟）**，`END SERVICE final` 407 s | 1094–1216 s |
| 空闲主机冷启动至部署端口就绪 | **1563 s（约 26.1 分钟）**，比 `Startup Completed` 晚 358 s | 完成启动后 80–270 s |
| 负载主机冷启动 `Startup Completed`（早期） | 1769 s（并发构建与高频 `wait` 轮询） | — |
| 负载主机冷启动至部署端口就绪（早期） | ~2207 s（约 36.8 分钟，比 `Startup Completed` 晚 320–440 s） | — |
| `save classic_ready` | 8.8 s（680 MiB） | 4.1 s（682 MiB） |
| 原地 `load classic_ready` | 3.0 s | 1.9 s |
| `start --snapshot classic_ready` + `wait` | 8.0 s + 16.9 s（合计约 25 s） | QMP 8.5 s / telnet 12.7 s / deploy ~36 s |
| x86 探针构建（4 个模板） | 4.0–5.5 s | Cascades 7 s |
| 模拟器 `deploy`（含启动与探针核对） | 56.9–116.1 s | 44–77 s |

空闲主机冷启动与同日早期手工流程基本一致（~20 分钟到 `Startup Completed`，~26 分钟到部署端口就绪）。早先负载主机冷启动明显更慢，期间并发跑了 `tests/build.sh`、多次构建和旧版每 5 s 一次的 JVM 轮询；新版 `wait` 已确认在冷启动早期不拉起 `java` 部署器。

### 已知限制

- **快照冷启动后截图冻结**：`qemu-vmvga` 的 `savevm`/`loadvm` 不会跨冷进程序列化宿主机 DXVK/SVGA3D 表面表。快照冷启动后，客体逻辑、探针、输入注入、日志与 `gdb` 均正常，但 `screendump`/VNC 停留在快照前画面。需要实时截屏时请冷启动并保持容器常驻。
- **默认禁止外网**：`-netdev user` 默认启用 `restrict=on`，除非按上文[开放客体外网](#开放客体外网可选)使用 `Q20_SIM_NET=open` 冷启动（见 [S3](../evidence/simulator-v1.3.2.md#简体中文)）。
- **外设与服务边界**：未模拟光学触控板与工具栏按键，客体 `slog2` 报告物理键盘不可用。S1 验证 Hub 模板启动与 UI 树，S2 进一步验证合成数据重复发布及 broker/卡片返回，S3 另在开放外网模式观测到 HTTPS HEAD 成功，并在实时冷启动机观测到客体内真实系统 Hub 点击返回，V4 独立验证 Q20 越狱 v4 真机 HTTPS HEAD 成功与真实系统 Hub 打开。TCG 下 `hub.open` 或点击 Hub 后首次 `state --card` 需重试数秒。
- **Safe Mode 备选已放弃**：Safe Mode 在快照冷启动后可保持画面更新，但纯 TCG 启动慢约 20 倍，不适合日常迭代。
- **首次安装存在两条路径且回退偶发缺少回执**：`blackberry-deploy` 安装新包时存在两条路径——快路径发送约 16 KB mini 包（9–31 s，`result::success`）；回退路径在 `Failed to extract manifest from device` 后重发完整 BAR。在 11 次复测首装中，快路径 8 次全部成功，回退路径 3 次中有 1 次（`SimCheck`，S1）在处理完整包后无任何 `result::` 行并以 `rc=0` 静默退出（`listInstalledApps` 确认未安装）；S3 另观测到两例以 `rc=2` 退出并报 `Error: unable to find result reply`，立即重跑均报告 `All files already in sync` 并成功。遇到上述异常先检查 `build/sim/deploy.log`，再重跑一次 `deploy`，并核对最终回执与运行探针。
- **仅接受 Classic 720×720 配置**：`wait` 会拒绝其他机型配置。

### 参数为何如此（踩过的坑）

- **`vmvga,3d=on,vgpu=9` + DXVK + Mesa llvmpipe**：通用 QEMU 8.2 的 `vmware-svga` 会卡死在 `START SERVICE: screen`。
- **PCnet 1 字节修补与默认 `restrict=on`**：客体 `devn-pcnet.so` 期望软复位保留 `BCR18.DWIO`。`restrict=on` 仍为默认值；S3 开放外网冷启动全程未复现早期 Slirp `Failed to send packet` 报错（早期根因未确认）。
- **`-accel tcg -cpu Nehalem -smp 1`**：`-cpu max` 会在 Runlevel 2（`bbio`）内核 Halt；`-smp 2` 会在启动早期崩溃。
- **通过 `pmemsave` 读 VGA 文本缓冲选菜单**：启动约 33 s 处出现 5 s 窗口，默认启动 `All-Touch [1280x768]`，必须选择菜单 `5` 才是 Classic 720×720。QMP 写出文件位于容器内，因此 `Q20_SIM_HOME` 需按相同绝对路径挂载。
- **以 `listDeviceInfo` 为就绪信号**：状态栏“Getting IP...”不可靠，`Startup Completed` 后仍需等待 `dtm-up.sh` 就绪。
- **基础盘必须转为 `qcow2`**：对 VMDK 后端执行 `savevm` 会报不支持 live migration。
- **部署端口仅支持 TLS 1.0**：现代 `curl`/`openssl` 会握手失败，应使用 SDK 随附的 Java 版 `blackberry-deploy`。
- **客体 `devuser` 工具受限**：缺少 `printf`、`head`、`id`，因此 telnet 结束标记通过 shell 内建 `echo` 输出。
- **x86 构建须用 `make debug`**：SDK 的 `cascades10.prf` release 分支硬编码 `-mthumb` 与 `ntoarm-objcopy`，仅适用于 ARM。
- **首次启动权限弹窗**：应用申请权限时可能停在弹窗导致 `isAppRunning=false`，先确认画面、权限内容和授权范围，坐标吻合时才用 `tap 408 690 --frame` 确认，再 `launch`（本轮模板应用未触发该弹窗）。

### 安全

所有转发端口仅绑定 `127.0.0.1`。客体默认禁止外网（`restrict=on`）；开启 `Q20_SIM_NET=open` 后客体可通过宿主机网络出站，但转发端口仍仅限回环，仅在需要联网排查时开启。模拟器镜像内的 telnet 使用固定开发账户，qconn（8000）与部署端口（10443）均无强认证，QMP 套接字与 VNC（`127.0.0.1:12`）可完全控制虚拟机。不要改绑到其他网卡；避免在多用户共享主机上运行；使用完毕及时 `stop`。`setup` 会对下载文件做 SHA-256 校验后再修补。详见[安全说明](../SECURITY.md#简体中文)。
