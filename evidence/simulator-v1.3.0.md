# S2 · v1.3.0 live simulator acceptance · 虚拟机运行验收

[English](#english) · [简体中文](#简体中文)

## English

2026-12-20. The v1.3.0 release tag is the baseline. The fixes to the simulator launcher and the additional acceptance script were merged after the v1.3.0 release and are included in v1.3.1. All observations in this record are SIMULATOR-OBSERVED unless explicitly described as host checks. No physical Q20 was contacted.

### Environment

- Fedora 45 x86_64, rootless Podman 6.2.1, SELinux enforcing, KVM available, 16 host logical CPUs and 30 GiB RAM. Guest configuration uses Nehalem, one vCPU and 2 GiB RAM.
- The official Docker 29.10.2 client and Engine were prepared separately. The original rootless startup failed because the execution environment disallowed the UID mapping. Podman was used for the first run. The owner subsequently installed and started Docker Engine. The automation process initially lacked the new docker group membership. After the owner authorized the existing account to access the Docker socket, the Docker 29.10.2 Engine ran the full second acceptance in a separate data directory.
- The disk was extracted locally from the exact S1 image digest. See [S1](simulator.md#english) for its provenance. The first VMDK extent matched SHA-256 `4f96b9aeff953100532c6637bae942bb26230d13bd532594bbcb46fe72ee347f`. All six extents and descriptor were present. `setup` reported knownImage=true and disk=converted.
- QEMU and DXVK matched the pins including the patched QEMU digest. The pinned Debian runtime built successfully after fully qualifying the registry name. Both runtime and disk remain local.
- Qt 4.8.6, BB10 host 10.3.1.12, target 10.3.1.995 and SDK JRE 1.7.0_51. Four independent x86 probes plus ordinary ARM builds were generated with distinct ports.

### Podman results

| Stage | Observation |
|---|---|
| Setup and doctor | Ready with no missing fields. QEMU forwarded ports 10080, 10443, 4455, 10022, 10023, 8000 and VNC 5912 bound to 127.0.0.1 |
| KVM cold boot | Classic profile selection in 6.8 s after container startup. Guest serial Startup Completed at 107.55 s. Wait confirmed Classic [720x720], 10.3.1.995, DPI 295 and devMode=true after 141.9 s of waiting |
| Snapshot | Saved classic_ready; qcow2 approximately 686 MiB after save. In-place load 0.249 s, wait 0.4 s. Stop and snapshot start 1.179 s, wait 0.4 s |
| Standard | Initial deploy 5.7 s. App identity, stamp, ready state and Chinese scene passed. Actual 816 × 840 screenshot showed counter 0. Injected tap changed it to 1. Termination and relaunch preserved 1. key, logs, uname, slog2, applog and gdb worked. GDB listed 13 threads and a backtrace; some shared library symbols unavailable |
| Minimal | Deploy 5.7 s, ready and expected greeting from the probe UI |
| Network | Deploy 5.6 s, ready. With egress restricted, one request finished with 119 roots, HTTP 0, Qt 3 and the matching UI label. External HTTPS success remains a hardware check |
| Hub | Deploy 5.6 s, ready. Two publications advanced hub.published to 1 and 2, with UDS return values 0. Three broker calls accepted valid data, rejected conflicting data, then accepted valid data. Each returned broker=0 and closed=1 with matching card UI. This covers synthetic guest publication and invocation; opening from the actual physical Hub remains a hardware check |
| Snapshot restart | After clean snapshot boot, standard app installed again in 5.7 s and counter was 0. Screenshot showed the old home screen and returned live=false, while probe UI correctly reported the app |
| ARM coexistence | Ordinary ARM packages continued to pass q20 test after x86 deployment |

### Docker results

The official Docker Engine 29.10.2 with overlayfs used the same verified VMDK and QEMU/DXVK pins. Setup rebuilt the Docker runtime from the pinned Debian image and converted a separate base disk. Doctor reported engineAccess=true and ready=true. All six fixed guest forwards and VNC 5912 listened on 127.0.0.1.

| Stage | Observation |
|---|---|
| First independent KVM cold boot | Guest serial Startup Completed at 106.52 s. The VGA platform marker was missed despite successful Classic selection. The old start fallback returned unconfirmed after 180.1 s. wait confirmed Classic [720x720], 10.3.1.995, DPI 295, devMode=true in 0.4 s |
| Standard | Deploy 5.6 s, ready, ID/stamp and counter tap passed |
| Minimal | Deploy 7.0 s, ready, greeting accepted |
| Network | Deploy 5.6 s. Restricted network case loaded 119 roots, completed with HTTP 0 / Qt 3 and matching UI |
| Hub | Deploy 5.7 s. Two UDS publications succeeded; broker/card valid, conflicting and valid cases matched their expected labels and returned broker=0 and closed=1 |
| Snapshot | Save classic_ready, in-place load and wait (0.4 s), stop, start from snapshot and wait (0.4 s), standard redeploy and tap all passed. Both VMs were stopped after acceptance |
| Original v1.3.0 archive | Verified the original eight release attachments against SHA256SUMS. Extracted the full archive and used its unchanged q20 and q20sim.py to generate, build and deploy ReleasedStandard from the Docker snapshot. Deployment took 5.7 s. Name, build stamp, UI, counter tap, process restart persistence, key, logs, uname, slog2, applog, GDB (13 threads and backtrace) and ordinary ARM q20 test passed |
| Cold-start fallback fix | A second independent cold boot confirmed Classic in 6.4 s; wait took 152.0 s and standard passed. Controlled fault injection hid the correct VGA marker; start returned unconfirmed in 8.4 s and handed off to wait instead of the old 180.1 s delay. wait confirmed Classic [720x720], BB10 10.3.1.995 after 151.8 s; minimal deployed in 5.7 s and passed acceptance. All test VMs were stopped. |

### Fixes and reproduction

HOST-TESTED. 39 offline tests passed, including 16 simulator unit tests. Both extracted distributions passed 14 core checks. The new live acceptance script passed all four cases after snapshot boot.

- Rootless Fedora Podman needs keep-id to preserve the host UID and private SELinux volume labels for the dedicated simulator directory. v1.3.1 accepts `Q20_SIM_ENGINE=podman`, with Docker as the default. Doctor checks engine access separately and setup stops before downloads if engine access fails. Keep all guest forwards on loopback. Use separate simulator data directories across backend or accelerator changes.
- Podman refused the short base image name without a TTY. The Dockerfile now uses the fully qualified pinned docker.io/amd64/debian reference.
- If a Classic menu selection has been sent and guest startup services appear in the serial log, start hands off without waiting for a transient VGA marker. It reports profile=unconfirmed until wait confirms the actual model. Explicitly wrong VGA profiles are still rejected.
- The new `tests/accept_sim.py` uses the loopback simulator client, checks the guest model/version and probe identity, and exercises the four template cases. It checks expected network failure under restricted guest networking and uses synthetic guest data for Hub. See the [simulator guide](../docs/simulator.md#english).

Other devices, stock firmware, physical input, radio, actual network service compatibility, hardware performance and the corrected physical Hub caller label are outside this record. Previous hardware observations retain their original versions.

## 简体中文

2026-12-20。以 v1.3.0 标签为基线，模拟器启动器修复及新增验收脚本在 v1.3.0 发布后合入，已纳入 v1.3.1。以下为 SIMULATOR-OBSERVED 虚拟机观测，另有明确标明的主机检查。本轮未连接 Q20 真机。

### 环境

- Fedora 45 x86_64、rootless Podman 6.2.1、SELinux enforcing、KVM 可用，宿主 16 逻辑 CPU 和 30 GiB 内存。客体使用 Nehalem、单 vCPU、2 GiB 内存。
- 另行准备官方 Docker 29.10.2 客户端及 Engine。首次以 rootless 启动时，当前执行环境禁止 UID 映射，首轮使用 Podman。随后设备所有者安装并启动 Docker Engine，当前自动化进程最初未取得新增 docker 组权限。所有者授权同一账户访问 Docker socket 后，使用独立运行目录完成 Docker 29.10.2 Engine 的第二轮验收。
- 从与 S1 完全相同摘要的镜像中在本地提取磁盘，来源见 [S1](simulator.md#简体中文)。VMDK 首 extent 的 SHA-256 匹配 `4f96b9aeff953100532c6637bae942bb26230d13bd532594bbcb46fe72ee347f`，六个 extent 和描述符均齐备。setup 返回 knownImage=true、disk=converted。
- QEMU、DXVK 与修补后 QEMU 的摘要均匹配 pins，补齐完整注册表名称后成功构建固定 Debian 基础运行镜像。运行镜像及磁盘仅保留本机。
- Qt 4.8.6、BB10 host 10.3.1.12、target 10.3.1.995、SDK JRE 1.7.0_51。使用独立端口生成四个 x86 探针及普通 ARM 包。

### Podman 实测结果

| 阶段 | 实测观测 |
|---|---|
| setup 和 doctor | ready 且无缺项。QEMU 转发端口 10080、10443、4455、10022、10023、8000 及 VNC 5912 均绑定 127.0.0.1 |
| KVM 冷启动 | 容器启动后 6.8 s 选中 Classic，客体串口 Startup Completed 为 107.55 s。wait 等待 141.9 s 后确认 Classic [720x720]、10.3.1.995、DPI 295、devMode=true |
| 快照 | 保存 classic_ready 后 qcow2 约 686 MiB；原地 load 0.249 s、wait 0.4 s；关闭后从快照启动 1.179 s、wait 0.4 s |
| standard | 首次部署 5.7 s，身份、构建标记、ready、中文界面树通过。实际 816 × 840 截图显示次数 0，模拟点击变为 1，终止进程并重新启动后仍为 1。key、logs、uname、slog2、applog 和 gdb 均可用；GDB 列出 13 个线程和调用栈，部分共享库符号不可用 |
| minimal | 部署 5.7 s，ready，探针界面树显示预期问候语 |
| network | 部署 5.6 s，ready。限制外网时单次请求结束，119 张根证书、HTTP 0、Qt 3 和匹配界面标签。外网 HTTPS 成功仍需真机验证 |
| hub | 部署 5.6 s，ready。两次发布使 hub.published 增为 1、2，UDS 返回值均为 0。三次 broker 调用对合法、冲突、合法载荷分别接受、拒绝、接受，卡片页面匹配且 broker=0、closed=1。此处为客体合成数据发布与调用，真实手机 Hub 入口仍应独立验收 |
| 快照重启 | 干净快照启动后 standard 再次部署 5.7 s，计数恢复为 0。截图停留在快照主屏并标记 live=false，探针界面树正确显示应用 |
| ARM 共存 | x86 部署后普通 ARM 包仍通过 q20 test |

### Docker 实测结果

官方 Docker Engine 29.10.2（overlayfs）使用相同已校验的 VMDK、QEMU、DXVK 固定摘要。setup 按固定 Debian 基础镜像重新构建 Docker 运行环境并转换另一份独立基础盘。doctor 显示 engineAccess=true、ready=true。六个固定客体转发端口及 VNC 5912 均监听 127.0.0.1。

| 阶段 | 实测观测 |
|---|---|
| 首次独立 KVM 冷启动 | 客体串口 Startup Completed 为 106.52 s。Classic 选型成功，但漏读短暂的 VGA 机型标记。旧 start 回退路径在 180.1 s 返回 unconfirmed。wait 在 0.4 s 内确认 Classic [720x720]、10.3.1.995、DPI 295、devMode=true |
| standard | 部署 5.6 s，ready、身份与构建标记、模拟点击计数通过 |
| minimal | 部署 7.0 s，ready，预期问候语通过 |
| network | 部署 5.6 s。受限网络用例加载 119 张根证书，HTTP 0 / Qt 3 及界面反馈符合预期 |
| hub | 部署 5.7 s。两次 UDS 发布成功；合法、冲突、合法的 broker/卡片调用分别匹配预期文字，均返回 broker=0、closed=1 |
| 快照 | 保存 classic_ready、原地 load 后 wait（0.4 s）、关闭、从快照启动后 wait（0.4 s）、标准模板重新部署及点击均通过。验收结束关闭虚拟机 |
| 原始 v1.3.0 归档 | 按 SHA256SUMS 校验原始八个发布附件，解压完整源码包，使用其原版 q20 和 q20sim.py 生成、编译 ReleasedStandard，并从 Docker 快照部署。部署 5.7 s。包身份、构建标记、界面树、模拟点击、进程重启持久化、key、logs、uname、slog2、applog、GDB（13 线程及调用栈）以及普通 ARM q20 test 通过 |
| 冷启动回退修复 | 新独立底盘正常启动 6.4 s 确认 Classic，wait 152.0 s 后部署就绪，标准模板通过。受控故障注入屏蔽正确 VGA 机型标记，start 8.4 s 返回 unconfirmed 并交给 wait，避免旧路径 180.1 s 空等；wait 等待 151.8 s 后确认 Classic [720x720]、10.3.1.995，minimal 部署 5.7 s 并通过验收。所有测试虚拟机已关闭。 |

### 修复与复现

HOST-TESTED。39 项离线测试通过，其中 16 项模拟器单测；两份解压归档各通过 14 项核心检查。新增运行验收脚本在快照启动后通过全部四种模板用例。

- Fedora rootless Podman 使用 keep-id 保留宿主 UID，并为专用运行目录设置私有 SELinux 标签。v1.3.1 支持 `Q20_SIM_ENGINE=podman`，默认仍为 Docker。doctor 单独检查引擎访问权限，若不可访问则 setup 在下载前结束。所有客体转发保持回环绑定，不同容器后端或加速器选用独立数据目录。
- Podman 无交互终端时拒绝短镜像名称，Dockerfile 改用固定摘要的完整 docker.io/amd64/debian 名称。
- 发出 Classic 选型后，若串口已出现客体启动服务记录，start 提前返回 profile=unconfirmed 并交给 wait 核对实际机型，避免漏读瞬时 VGA 标记后空等 180 s。若 VGA 明确显示其他机型仍拒绝。
- 新增 `tests/accept_sim.py`，使用回环模拟器客户端核对客体机型、版本和探针身份，复验四种模板。network 检查隔离网络下预期错误，Hub 使用客体合成数据。详见[模拟器指南](../docs/simulator.md#简体中文)。

其他机型、原厂系统、物理输入、无线电、实际联网兼容性、硬件性能以及修正后的真机 Hub 来源标签均不在本记录范围内。历史真机记录保留原版本。
