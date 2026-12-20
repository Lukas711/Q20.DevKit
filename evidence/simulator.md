# S1 · Simulator observations · 模拟器观测记录

[English](#english) · [简体中文](#简体中文)

## English

This record covers host and x86 observations only. It cannot count as DEVICE-VERIFIED. Local paths, private addresses, device IDs, PINs, process IDs and probe keys were removed. See the [reproduction guide](../docs/simulator.md#english).

### Environment and components

- 2026-12-20, kit 1.2.0 plus the then-unreleased simulator-integration changes.
- Ubuntu 24.04 x86_64 with Docker, four vCPUs, 15 GB RAM, no /dev/kvm or GPU. Ubuntu 32-bit dependencies were libc6-i386, lib32stdc++6 and lib32z1.
- The observed third-party image `accupara/bbndk:latest` (`sha256:91268df2ead23a6fa9c17b600ffc6e04bf6b38eaa97f6a48c2f59ffc221ae6d2`) contained host 10.3.1.12, target 10.3.1.995, Qt 4.8.6 and Java 1.7.0_51. It is unofficial and neither provided nor endorsed here. Verify your rights before use.
- `BlackBerry10Simulator-s001.vmdk` SHA-256 was `4f96b9aeff953100532c6637bae942bb26230d13bd532594bbcb46fe72ee347f`.
- `q20sim-runtime:vmvga-1.03` used Debian 13, libvirglrenderer1 1.3.0-1 and Mesa llvmpipe. [Runtime pins](../simulator/pins.json) record qemu-vmvga v1.03 (QEMU 11.1.1) `ce36d097fd0954ba64462decd0b6ffc2d5448dcb843b76f3c535bfa790c21599`, after the one-byte PCnet fix `a3000be09118c82075ecd381d9547a80065481d080a7f67803ba9560b70425dd`, and DXVK native 2.7.1 `bf0ebbc4bcdee52811b084abbedba51ccaaa304810ec633b76554e91957d2e20`.

### Results with simulator/q20sim.py

| Level | Case | Observation |
|---|---|---|
| HOST-TESTED | Offline suite | 12 new tests in tests/test_sim.py. All 35 passed, 91 files reviewed and 14 core tests passed in each extracted distribution |
| BUILD-VERIFIED | ARM matrix | After installing the three 32-bit packages, tests/build.sh built all eight ARMv7 BARs for minimal, standard, network and hub |
| BUILD-VERIFIED | x86 probes | Intel 80386 Qnx/Elf via build --probe. SimCheck 4.7 s, MinCheck 4.0 s, NetCheck 4.4 s, HubCheck 5.5 s |
| BUILD-VERIFIED | Coexistence | With build/sim/ present in SimCheck, `./q20 build && ./q20 test` still produced an ordinary probe=false ARM BAR |
| SIMULATOR-OBSERVED | Setup | Download, check, patch, extract, image build and qcow2 conversion took 29.6 s with knownImage=true. doctor ready=true. Separate directory with image cache took 35.8 s |
| SIMULATOR-OBSERVED | Idle cold boot | Isolated Q20_SIM_HOME. Classic selected at 41.5 s. No early Java deployer. END SERVICE final at 406.88 s, Startup Completed at 1205.07 s, deployment ready at 1563 s (~26.1 min) |
| SIMULATOR-OBSERVED | Earlier busy cold boot | pmemsave selected BB10Classic720x720 at 41.1 s. Final service at 981.86 s, startup at 1769.04 s. Concurrent tests/build.sh, four x86 builds, one ARM build and polling every 5 s |
| SIMULATOR-OBSERVED | Busy deployment | NoHttpResponseException around 2093 s. At ~2207 s (36.8 min) wait reported ready, Classic [720x720], 10.3.1.995, 720x720, DPI 295 and devMode=true |
| SIMULATOR-OBSERVED | Snapshot | save classic_ready 8.8 s (680 MiB), load in place 3.0 s. Fixing the `--` snapshot ID pattern restored snapshots/status output |
| SIMULATOR-OBSERVED | SimCheck, standard | Deploy succeeded on retry in 80.2 s. env, state, routes and ui showed Qt 4.8.6 and ready. tap 168 132 changed 次数 0 to 次数 1. Logs, key spc, live 816 × 840 PNG, uname (x86pc_BB10Classic720x720 x86), slog2 (physical keyboard unavailable), applog (empty with in-memory logging), gdb (13 threads and stack) worked |
| SIMULATOR-OBSERVED | MinCheck | 91.4 s, ready, 你好，MinCheck |
| SIMULATOR-OBSERVED | NetCheck | First install failed. Manual retry synced a 15870-byte mini-BAR. Next deploy 56.9 s, ready, network.started=0, 等待请求 and 检查 example.org |
| SIMULATOR-OBSERVED | HubCheck | 106.9 s, ready, hub.card=0, hub.published=0, 本地演示 and 创建 Hub 测试账户和条目 |
| SIMULATOR-OBSERVED | Snapshot boot | 8.0 s start plus 16.9 s wait. SimCheck deployed in 100.0 s with ready and a UI tree. Screenshot live=false, frozen at the earlier 10:39 AM home screen |
| SIMULATOR-OBSERVED | Eleven first installs | Seven snapshot runs FlakeA–G gave one success each (six mini transfers ~15.9 KB in 9–14 s, one full 403838 B in 50 s). On a clean cold boot NetCheck 70.6 s and HubCheck 84.4 s used the fast path. MinCheck 116.1 s succeeded on fallback. SimCheck failed, then installed in 26.9 s on retry and launched with isAppRunning=true. HubCheck still held port 9099 so the probe returned 403 |
| FAILED | Silent fallback | Early SimCheck and NetCheck errors lacked raw receipts. The captured SimCheck run below ended at Processing with rc=0 and no result tokens. listInstalledApps confirmed absence. The earlier double-result hypothesis was unconfirmed |
| UNVERIFIED | External HTTPS and Hub | Restricted guest networking. No HEAD request, account publication or card invocation attempted |
| UNVERIFIED | Hardware | No KVM, physical keyboard, optical trackpad or toolbar-key checks. No hardware equivalence established |

Redacted SimCheck receipt with package suffix removed.

```text
== terminateApp rc=0 seconds=25.0
result::Invalid
== installApp rc=0 seconds=79.2
Info: Obtained qconn connection
Info: Sending request: INSTALL
Info: Action: Install
Info: File size: 15870
Info: Processing 15870 bytes
Info: Begin device to host file sync
Info: Failed to extract manifest from device
Info: Sending request: INSTALL
Info: Action: Install
Info: File size: 403843
Info: Processing 403843 bytes
```

### Earlier manual controls on the same day

| Level | Case | Result |
|---|---|---|
| SIMULATOR-OBSERVED | Cold | Startup 1094–1216 s. Deployment ready 80–270 s later |
| SIMULATOR-OBSERVED | Snapshot | savevm 4.1 s (682 MiB). Cold -loadvm reached QMP at 8.5 s, telnet at 12.7 s and deploy at ~36 s. In-place loadvm 1.86 s |
| SIMULATOR-OBSERVED | Deploy and launch | 44–77 s. Installing mini-bar failed, sync optimization disabled still allowed installation |
| FAILED | Generic QEMU 8.2 vmware-svga | Stalled at START SERVICE: screen |
| FAILED | CPU | -cpu max halted at Runlevel 2 (bbio). -smp 2 crashed early |
| FAILED | VMDK savevm | Live migration unsupported |
| FAILED | Safe Mode | Live frames after snapshot boot but TCG boot ~20 times slower |
| FAILED | x86 release make | cascades10.prf supplied -mthumb, rejected by x86 GCC 4.6.3 |
| FAILED | Modern curl/openssl | TLS 1.0 guest handshake failed |
| FAILED | Guest devuser | Missing printf, head and id broke the early telnet delimiter |

These results establish startup and initial UI across four x86 templates. The detailed interaction and debugger checks were on SimCheck. They establish no Q20 hardware, jailbreak, ARMv7, security or performance claims.

## 简体中文

[复现指南](../docs/simulator.md#简体中文) · 本记录仅包含 x86 模拟器与主机观测结果，**不是真机证据**，不能替代 `DEVICE-VERIFIED`。已去除本机路径、内网地址、设备标识/PIN、进程号与临时探针密钥。

### 环境与组件

- 日期：2026-12-20
- 工具包版本：1.2.0 + 未发布 `simulator-integration` 改动
- 宿主机：Ubuntu 24.04 x86_64，4 vCPU，15 GB RAM，无 `/dev/kvm`，无 GPU，Docker 可用
- 32 位宿主依赖（Ubuntu 包）：`libc6-i386`、`lib32stdc++6`、`lib32z1`
- SDK 与模拟器来源：第三方公开镜像 `accupara/bbndk:latest`（摘要 `sha256:91268df2ead23a6fa9c17b600ffc6e04bf6b38eaa97f6a48c2f59ffc221ae6d2`），含 host 10.3.1.12、target 10.3.1.995、Qt 4.8.6、Java 1.7.0_51。这是本次观测的事实来源，不是官方渠道，本项目不分发也不担保，使用前自行确认授权
- 模拟器盘校验：`BlackBerry10Simulator-s001.vmdk` SHA-256 为 `4f96b9aeff953100532c6637bae942bb26230d13bd532594bbcb46fe72ee347f`
- 运行镜像：`q20sim-runtime:vmvga-1.03`（Debian 13 基础镜像、`libvirglrenderer1` 1.3.0-1、Mesa llvmpipe）
- 下载与修补校验：`qemu-vmvga` v1.03（QEMU 11.1.1，`ce36d097fd0954ba64462decd0b6ffc2d5448dcb843b76f3c535bfa790c21599`），PCnet 1 字节修补后 `a3000be09118c82075ecd381d9547a80065481d080a7f67803ba9560b70425dd`，DXVK native 2.7.1（`bf0ebbc4bcdee52811b084abbedba51ccaaa304810ec633b76554e91957d2e20`）

### 本轮 `simulator/q20sim.py` 实测结果

| 等级 | 项目 | 观测结果 |
|---|---|---|
| HOST-TESTED | 离线单测与工具门禁 | 新增 `tests/test_sim.py`（12 项），`bash tests/offline.sh` 全套通过（35 项单测、91 个源码文件检查、两份归档各自 14 项核心测试） |
| BUILD-VERIFIED | ARM 模板矩阵（`tests/build.sh`） | Ubuntu 24.04 安装上述三个 32 位包后，minimal/standard/network/hub 共 8 个 ARMv7 BAR 全部构建通过 |
| BUILD-VERIFIED | x86 探针构建（`q20sim.py build --probe`） | `SimCheck`（standard）4.7 s、`MinCheck`（minimal）4.0 s、`NetCheck`（network）4.4 s、`HubCheck`（hub）5.5 s，均生成 `Qnx/Elf` Intel 80386 BAR |
| BUILD-VERIFIED | 与 ARM 构建共存 | `SimCheck` 目录存在 `build/sim/` 后，执行 `./q20 build && ./q20 test` 仍正常输出 `probe=false` 的 ARM BAR |
| SIMULATOR-OBSERVED | `setup` 与 `doctor` | `setup` 29.6 s 完成下载、校验、修补、解压、镜像构建与 VMDK→`qcow2` 转换（`knownImage: true`）；`doctor` 返回 `ready: true`；独立目录复测 `setup` 35.8 s（镜像缓存命中） |
| SIMULATOR-OBSERVED | 空闲冷启动与 `wait` 门控 | 在独立目录 `Q20_SIM_HOME`（主机空闲）实测：`start` 41.5 s 确认 `BB10Classic720x720`；早期阶段检查 `java` 进程数为 0（确认新版 `wait` 未提前拉起部署器）；`END SERVICE final` 406.88 s，`Startup Completed` 1205.07 s；部署端口于启动后 **1563 s（约 26.1 分钟）**就绪 |
| SIMULATOR-OBSERVED | 负载冷启动与自动选型（早期） | `start` 41.1 s 通过 `pmemsave` 捕获菜单并确认 `BB10Classic720x720`；`END SERVICE final` 981.86 s，`Startup Completed` 1769.04 s |
| SIMULATOR-OBSERVED | 负载部署端口就绪（早期） | 启动后约 2093 s 时 `blackberry-deploy -listDeviceInfo` 仍报 `NoHttpResponseException`；约 2207 s（36.8 分钟）时 `wait` 返回 `ready: true`（`Classic [720x720]`、`10.3.1.995`、`720x720`、DPI 295、`devMode: true`）。期间并发执行了 `tests/build.sh`、4 个 x86 与 1 个 ARM 构建以及每 5 s 一次的 `wait` 轮询 |
| SIMULATOR-OBSERVED | 快照保存与原地恢复 | `save classic_ready` 8.8 s（680 MiB）；修复 `info snapshots` 的 `--` ID 正则后 `snapshots`/`status` 正确列出 `classic_ready`；原地 `load classic_ready` 3.0 s |
| SIMULATOR-OBSERVED | `SimCheck`（standard）全链路 | `deploy` 80.2 s（首次安装异常后重试通过）；`env`/`state`/`routes`/`ui` 均通过（`qtVersion: 4.8.6`、`app.state: ready`）；`tap 168 132` 将界面树从 `次数 0` 更新为 `次数 1`；`logs`、`key spc`、实时 816×840 `screenshot`、`shell "uname -a"`（`x86pc_BB10Classic720x720 x86`）、`slog2 --match simcheck`（记录 `physical keyboard is not available`）、`applog`（返回空串，模板默认用内存探针）、`gdb`（13 线程与调用栈）均通过 |
| SIMULATOR-OBSERVED | `MinCheck`（minimal） | `deploy` 91.4 s，`state: ready`，UI 树显示 `你好，MinCheck` |
| SIMULATOR-OBSERVED | `NetCheck`（network） | 首次 `installApp` 失败（见下）；手动重跑 `installApp` 后成功（15870 字节 mini-bar 同步）；再次 `deploy` 56.9 s，`state: ready`、`network.started: "0"`，UI 树显示 `等待请求` 与按钮 `检查 example.org` |
| SIMULATOR-OBSERVED | `HubCheck`（hub） | `deploy` 106.9 s，`state: ready`、`hub.card: "0"`、`hub.published: "0"`，UI 树显示 `本地演示` 与按钮 `创建 Hub 测试账户和条目` |
| SIMULATOR-OBSERVED | 快照冷启动路径 | `start --snapshot classic_ready` 8.0 s + `wait` 16.9 s（约 25 s 就绪）；`SimCheck` `deploy` 100.0 s 并返回 `ready` 与 UI 树；`screenshot` 返回 `live: false`，图像停留在快照前主屏（10:39 AM） |
| SIMULATOR-OBSERVED | 首装路径统计与复现（11 次） | 快照机 7 次新包首装（`FlakeA–G`）均 1 条 `result::success`（6 次快路径 ~15.9 KB / 9–14 s，1 次回退完整包 403838 B / 50 s）；洁净冷启动机 4 次新包首装中 `NetCheck`（70.6 s）与 `HubCheck`（84.4 s）走快路径成功，`MinCheck`（116.1 s）走回退完整包成功，`SimCheck` 走回退完整包并静默退出（见下 FAILED）。重跑 `SimCheck` 后 `installApp`（26.9 s，`result::success`）、`launchApp`、`isAppRunning=true` 通过（未停 `HubCheck` 导致 9099 探针返回 403） |
| FAILED | `installApp` 回退时 `rc=0` 静默退出 | 早期 `SimCheck` 与 `NetCheck` 首次 `deploy` 报 `installApp 未确认成功 (rc=0)`（当时无原始回执）。洁净冷启动复测捕获 `SimCheck` 完整回执：`terminateApp` 为 `Invalid`；`installApp` 经 `File size: 15870` → `Failed to extract manifest from device` → `File size: 403843` → `Processing 403843 bytes` 后无任何 `result::` 行且以 `rc=0` 退出（`results=[]`），`listInstalledApps` 确认未安装。先前“回退打印两条 `result::`”的假设未获证实，真实复现案例是 0 条 `result::` |
| UNVERIFIED | `NetCheck` 联网请求 | 因 `-netdev user,restrict=on` 无外网访问，未点击测试 HTTPS HEAD |
| UNVERIFIED | `HubCheck` 发布与卡片 | 仅验证启动与初始 UI 树，未触发本地账户发布与 Hub 卡片调用 |
| UNVERIFIED | KVM 加速 | 测试主机无 `/dev/kvm`，`Q20_SIM_ACCEL=kvm` 未验证 |
| UNVERIFIED | 触控板、工具栏按键与真机等价性 | 模拟器无物理键盘与触控板硬件，未验证 |

首装回退静默退出的脱敏回执节选（`SimCheck`，已去除包后缀）：

```text
== terminateApp rc=0 seconds=25.0
result::Invalid
== installApp rc=0 seconds=79.2
Info: Obtained qconn connection
Info: Sending request: INSTALL
Info: Action: Install
Info: File size: 15870
Info: Processing 15870 bytes
Info: Begin device to host file sync
Info: Failed to extract manifest from device
Info: Sending request: INSTALL
Info: Action: Install
Info: File size: 403843
Info: Processing 403843 bytes
```

### 同日早期手工流程（对照记录）

以下数字来自同日较早的手工启动脚本测试，与本轮 `q20sim.py` 结果分开记录：

| 等级 | 项目 | 观测结果 |
|---|---|---|
| SIMULATOR-OBSERVED | 冷启动耗时 | `Startup Completed` 1094–1216 s；部署端口在启动完成后 80–270 s 就绪 |
| SIMULATOR-OBSERVED | 快照耗时 | `savevm` 4.1 s（682 MiB）；冷启动 `-loadvm` 后 QMP 8.5 s、telnet 12.7 s、deploy ~36 s；原地 `loadvm` 1.86 s |
| SIMULATOR-OBSERVED | 部署与热迭代 | `deploy`+启动 44–77 s；`Installing mini-bar failed, sync optimization disabled` 不影响安装运行 |
| FAILED | 通用 QEMU 8.2 `vmware-svga` | 启动卡死在 `START SERVICE: screen` |
| FAILED | `-cpu max` / `-smp 2` | `-cpu max` 在 Runlevel 2（`bbio`）内核 Halt；`-smp 2` 启动早期崩溃 |
| FAILED | VMDK 后端直接 `savevm` | 报错不支持 live migration |
| FAILED | Safe Mode 保持实时截图 | 快照冷启动后画面可更新，但纯 TCG 启动慢约 20 倍，已放弃 |
| FAILED | `make`（release）构建 x86 | `cascades10.prf` 传入 `-mthumb`，x86 GCC 4.6.3 不识别 |
| FAILED | 现代 `curl`/`openssl` 连部署端口 | 客体仅支持 TLS 1.0，握手失败 |
| FAILED | 客体 `devuser` 使用 `printf`/`head`/`id` | 工具不存在，导致早期 telnet 结束标记卡住 |

### 适用边界

本记录仅证明 Q20.DevKit 四种模板生成的 x86 调试版可在上述 Linux 主机的 QEMU 模拟器内完成编译、部署、启动和初始界面树查询。基础交互、`slog2` 与 `gdb` 采集详测针对 SimCheck。它不构成对 BlackBerry Classic Q20 真机、越狱 v4 环境、ARMv7 包行为、性能或安全性的任何验证。
