# 模拟器预检（可选）

## 定位与边界

`simulator/q20sim.py` 提供可选的上机前预检流程：在没有真机或暂未申请设备授权时，于 Docker 内的 QEMU 启动 BB10 10.3.1 Classic 720×720 模拟器，构建生成工程的 x86 调试版并经回环端口复用探针查询。

模拟器运行的是 **x86 调试版 ELF（`Qnx/Elf`）**，真机运行的是 **ARM 发布版共享库（`Qnx/Cascades` `.so`）**。两者在架构、入口类型与编译选项上均不同。模拟器结果等级为 `SIMULATOR-OBSERVED`（见[证据 S1](../evidence/simulator.md)），**不是设备证据**，不能验证 ARM ABI、Adreno GPU、真实性能、物理键盘（客体 `slog2` 显示 `physical keyboard is not available`）、光学触控板、工具栏按键、音频、无线电、越狱环境或真机安装行为；Hub/PIM 实际交互也尚未在模拟器验证。

`build/sim/*.x86.bar` 仅限模拟器使用，**禁止交付或安装到 Q20 真机**。正式交付路径始终是工程根目录的 `./q20 build` 与 `./q20 test`。

## 准备

宿主机需求：x86_64 Linux、Docker、`qemu-img`（Ubuntu 包 `qemu-utils`）、Python 3.9+，以及按[构建](build.md)准备好的 BB10 NDK（需包含 `blackberry-x86-qcc` mkspec、`blackberry-deploy`、`ntox86-gdb`）和随附 JRE 1.7。建议预留约 5 GB 磁盘、4 vCPU 与 8 GB 内存。

工具包**不包含、也不自动下载** BB10 SDK 或模拟器磁盘镜像，需由用户自行提供 10.3.1.995 的 `BlackBerry10Simulator.vmdk`（及同目录全部 extent 文件）。

SDK 与模拟器盘须来自你有权使用的 Momentics/NDK 10.3.1 安装或包含它的容器镜像。本项目不指定、不分发也不担保任何来源；本轮观测实际使用的来源和摘要只记在[观测记录](../evidence/simulator.md)里，供复现核对。模拟器启动时会显示 BlackBerry SDK License Agreement 提示，使用前请自行确认授权。SDK 在容器镜像里时可以这样取出；本地安装则直接复制同名目录：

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

完成后设置 `BB10_NDK`、`BB10_JRE` 并运行 `./q20 doctor`。模拟器数据默认保存在仓库外的 `~/bb10-sim`，可通过环境变量 `Q20_SIM_HOME` 修改。`Q20_SIM_ACCEL=kvm` 可尝试启用 KVM，但在无 `/dev/kvm` 的测试主机上未验证，且不应假设 TCG 保存的快照能直接由 KVM 加载。

## 一次性搭建

在工具包根目录执行：

```bash
python3 simulator/q20sim.py doctor
python3 simulator/q20sim.py setup --vmdk ~/bb10-sim-image/simulator_10_3_1_995/BlackBerry10Simulator.vmdk
python3 simulator/q20sim.py start
python3 simulator/q20sim.py wait --timeout 480   # 纯 TCG 冷启动约 20–40 分钟，超时可重复执行
python3 simulator/q20sim.py save classic_ready
```

`setup` 具备幂等性，会按 `simulator/pins.json` 固定校验和执行以下操作：下载 `qemus/qemu-vmvga` v1.03 与 DXVK native 2.7.1 并校验 SHA-256；对 QEMU 二进制应用 1 字节 PCnet `BCR18.DWIO` 修补并校验产物哈希；解压 `usr/lib/` 下的 DXVK 运行库；基于 `simulator/Dockerfile` 构建运行镜像 `q20sim-runtime:vmvga-1.03`；将用户提供的 VMDK 转换为可快照的 `qcow2` 基础盘（仅比对 `BlackBerry10Simulator-s001.vmdk` 哈希作为已知镜像提示，不阻止转换）。相关来源与许可说明见[第三方组件](../THIRD_PARTY_NOTICES.md)。

## 日常迭代

```bash
python3 "$Q20_DEVKIT/simulator/q20sim.py" start --snapshot classic_ready
python3 "$Q20_DEVKIT/simulator/q20sim.py" wait

# 在生成的工程根目录运行（产物写入 build/sim/，不改动 build/latest.json 或 ARM 包）
python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe
python3 "$Q20_DEVKIT/simulator/q20sim.py" state
python3 "$Q20_DEVKIT/simulator/q20sim.py" ui
python3 "$Q20_DEVKIT/simulator/q20sim.py" tap 168 132
python3 "$Q20_DEVKIT/simulator/q20sim.py" key spc
python3 "$Q20_DEVKIT/simulator/q20sim.py" logs
python3 "$Q20_DEVKIT/simulator/q20sim.py" slog2 --match simcheck
python3 "$Q20_DEVKIT/simulator/q20sim.py" gdb

# 重置客体状态或关闭虚拟机
python3 "$Q20_DEVKIT/simulator/q20sim.py" load classic_ready
python3 "$Q20_DEVKIT/simulator/q20sim.py" stop
```

`tap` 默认使用应用坐标（0–719），工具会自动加上 `(48, 48)` 偏移映射到 816×840 整帧；操作权限弹窗等系统界面时传 `--frame` 直接使用整帧坐标。

## 命令表

| 命令 | 作用域 | 行为 |
|---|---|---|
| `doctor` | 任意目录 | 检查 Docker、`qemu-img`、KVM、SDK、x86 mkspec、`ntox86-gdb`、运行库、镜像、磁盘与快照，不抛异常 |
| `setup [--vmdk PATH]` | 任意目录 | 下载校验 QEMU/DXVK、修补 PCnet、构建运行镜像、转换 VMDK 为 `qcow2` |
| `start [--snapshot TAG] [--fresh]` | 任意目录 | 启动容器；冷启动读取 VGA 文本缓冲并自动选菜单 `5`（Classic 720×720）；`--fresh` 重建叠加盘并清空快照 |
| `wait [--timeout 480]` | 任意目录 | 等待 `blackberry-deploy -listDeviceInfo` 返回 `Classic [720x720]`；冷启动未达 `Startup Completed` 前（1500 s 内）跳过高频轮询 |
| `status` | 任意目录 | 查询容器状态、QMP 运行态、模式、快照列表、回环转发端口与最近 `Startup Completed` 行 |
| `save [TAG]` / `load [TAG]` | 任意目录 | 保存内存与磁盘快照或原地恢复（默认 `classic_ready`） |
| `snapshots` / `stop` | 任意目录 | 列出快照 / 干净退出并删除容器 |
| `screenshot FILE.png` | 任意目录 | 通过 QMP `screendump` 输出 PNG；快照启动模式返回 `live: false` 提示 |
| `key QCODE...` / `tap X Y [--frame]` | 任意目录 | 注入 QMP 键盘按键或 `usb-tablet` 绝对坐标点击 |
| `vga` / `shell CMD` / `slog2 [--match T] [--lines N]` | 任意目录 | 读早期 VGA 文本缓冲 / 回环 telnet 执行客体命令 / 读取并过滤 `slog2info` |
| `build [--probe]` | 工程根目录 | 用 `blackberry-x86-qcc` + `make -j4 debug` 构建 `build/sim/<NAME>.x86.bar` 与未剥离符号 `<NAME>.sym` |
| `deploy` / `run [--probe]` / `launch` | 工程根目录 | 安装启动模拟器包并核对进程与探针 `appId`、`buildStamp`、`app.state`；`deploy` 将原始回执写入 `build/sim/deploy.log` 并返回 `installResults` |
| `env` / `state` / `ui` / `logs` / `routes` | 工程根目录 | 经回环转发访问探针 HTTP 接口（支持 `--card` 查询 Hub Card 端口） |
| `applog` | 工程根目录 | 通过 `blackberry-deploy -getFile` 拉取沙盒 `logs/log` |
| `gdb [--pid N]` | 工程根目录 | 经回环 qconn 附着 `ntox86-gdb`，打印线程列表与 `bt 12` |

## 实测耗时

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

## 已知限制

- **快照冷启动后截图冻结**：`qemu-vmvga` 的 `savevm`/`loadvm` 不会跨冷进程序列化宿主机 DXVK/SVGA3D 表面表。快照冷启动后，客体逻辑、探针、输入注入、日志与 `gdb` 均正常，但 `screendump`/VNC 停留在快照前画面。需要实时截屏时请冷启动并保持容器常驻。
- **无外网访问**：`-netdev user` 启用了 `restrict=on`，客体无法访问外部网络，`network` 模板的 HTTPS 请求无法在模拟器中联调成功。
- **外设与服务边界**：未模拟光学触控板与工具栏按键，客体 `slog2` 报告物理键盘不可用；`hub` 模板仅验证启动与 UI 树，未验证真实发布与卡片调用。
- **Safe Mode 备选已放弃**：Safe Mode 在快照冷启动后可保持画面更新，但纯 TCG 启动慢约 20 倍，不适合日常迭代。
- **首次安装存在两条路径且偶发静默退出**：`blackberry-deploy` 安装新包时存在两条路径——快路径发送约 16 KB mini 包（9–31 s，`result::success`）；回退路径在 `Failed to extract manifest from device` 后重发完整 BAR。在 11 次复测首装中（快照机 7 次、洁净冷启动机 4 次），快路径 8 次全部成功，回退路径 3 次中有 1 次（`SimCheck`）在处理完整包后无任何 `result::` 行并以 `rc=0` 静默退出（`listInstalledApps` 确认未安装），重跑一次 `deploy` 后成功。早先 `SimCheck` 与 `NetCheck` 的两次 `installApp 未确认成功 (rc=0)` 当时未保留原始输出，现在工具已按最后一条 `result::` 判定并把原始回执写入 `build/sim/deploy.log`，同时通过启动与探针核对结果。
- **仅接受 Classic 720×720 配置**：`wait` 会拒绝其他机型配置。

## 参数为何如此（踩过的坑）

- **`vmvga,3d=on,vgpu=9` + DXVK + Mesa llvmpipe**：通用 QEMU 8.2 的 `vmware-svga` 会卡死在 `START SERVICE: screen`。
- **PCnet 1 字节修补 + `restrict=on`**：客体 `devn-pcnet.so` 期望软复位保留 `BCR18.DWIO`；`restrict=on` 可避免 Slirp 报 `Failed to send packet`。
- **`-accel tcg -cpu Nehalem -smp 1`**：`-cpu max` 会在 Runlevel 2（`bbio`）内核 Halt；`-smp 2` 会在启动早期崩溃。
- **通过 `pmemsave` 读 VGA 文本缓冲选菜单**：启动约 33 s 处出现 5 s 窗口，默认启动 `All-Touch [1280x768]`，必须选择菜单 `5` 才是 Classic 720×720。QMP 写出文件位于容器内，因此 `Q20_SIM_HOME` 需按相同绝对路径挂载。
- **以 `listDeviceInfo` 为就绪信号**：状态栏“Getting IP...”不可靠，`Startup Completed` 后仍需等待 `dtm-up.sh` 就绪。
- **基础盘必须转为 `qcow2`**：对 VMDK 后端执行 `savevm` 会报不支持 live migration。
- **部署端口仅支持 TLS 1.0**：现代 `curl`/`openssl` 会握手失败，应使用 SDK 随附的 Java 版 `blackberry-deploy`。
- **客体 `devuser` 工具受限**：缺少 `printf`、`head`、`id`，因此 telnet 结束标记通过 shell 内建 `echo` 输出。
- **x86 构建须用 `make debug`**：SDK 的 `cascades10.prf` release 分支硬编码 `-mthumb` 与 `ntoarm-objcopy`，仅适用于 ARM。
- **首次启动权限弹窗**：应用申请权限时可能停在弹窗导致 `isAppRunning=false`，可通过 `tap --frame 408 690` 确认后再 `launch`（本轮模板应用未触发该弹窗）。

## 安全

所有转发端口仅绑定 `127.0.0.1`。模拟器镜像内的 telnet 使用固定开发账户，qconn（8000）与部署端口（10443）均无强认证，QMP 套接字与 VNC（`127.0.0.1:12`）可完全控制虚拟机。不要改绑到其他网卡；避免在多用户共享主机上运行；使用完毕及时 `stop`。`setup` 会对下载文件做 SHA-256 校验后再修补。详见[安全说明](../SECURITY.md)。
