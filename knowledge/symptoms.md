# Troubleshooting · 按症状排查

[English](#english) · [简体中文](#简体中文)

## English

Start with the most discriminating check. See the [evidence map](../evidence/source-map.md#english). FAILED marks a failed control under the recorded conditions. SUPERSEDED marks a replaced approach.

| Symptom | First checks and fixes | Evidence |
|---|---|---|
| qmake Bad system call | Run doctor on an allowed host, inspect the 32-bit loader and check Qt 4.8.6 | D1, V1 |
| Packager UnsupportedOperationException | Check JRE path and PATH order, then doctor and build | D1 |
| Invalid asset path | Check case, .so placement and stray x86 files | [Build](../docs/build.md#english), D1 |
| Build id is too big | Use a small buildId. Keep timestamps in macros. Inspect the manifest version suffix | C1 |
| Install success but old UI | Compare version suffix, previous process termination and env stamp. Preserve data. Uninstall-first was superseded | D2, C1 |
| PID then no process or logs | Use `readelf --dyn-syms -W` for GLOBAL DEFAULT main, keep --no-undefined, defer QDir until Application | P1, FAILED |
| Running but port refused | Check ordinary versus probe, prompts, port conflicts, suspension and card port | [Device](../docs/device.md#english), P1, T2 |
| Probe 403 | Check build/probe.key against the last installed project, then env. Never copy another key | V1 |
| qml-error or black screen | Read logs, verify native/assets/main.qml, imports, context timing, root and setScene. native/main.qml failed | V1 |
| Garbled Chinese or one line | Set both QTextCodec defaults first and enable multiLine. Compare ui and actual display | D3 |
| Missing signals or spinner | Inspect connect, qualified SIGNAL/SLOT types, slots, moc and HEADERS. Count callbacks | B2, D3 |
| Scene without frames | attachAll just after setScene, handle AbstractPane separately and read ui again | P1 |
| Narrow UI or ignored height | Check Fill at each level, fixed widths and measured frame. Button height follows the theme | [UI](../docs/ui.md#english), D3, V1 |
| Trackpad moves but presses twice or never | Attach TrackpadHandler to the focus path once, use Press and check bubbling and native activation | A1 |
| Backspace navigates or pinyin fires shortcuts | Suppress global letters and Backspace while editing. Read text on send | T1, C3 |
| Push fails or Back still pops | Push an unparented Page. Physical Back acknowledgement may still allow NavigationPane to pop | D3, B1 |
| Blank shorter page or lost list focus | Reset ScrollView offset, subtract overlays and defer revealing the selection | A1, D3 |
| Crash or stale translations | Keep the scene, refresh semantic keys and test widths in both languages | D4 |
| First network click is slow | Compare network.prepareMs and totalMs on two requests. Keep root loading on a worker | V2 |
| All HTTPS fails or startup stalls | Count default and system roots. Load system roots off-thread, install before creating QNAM | [Runtime](../docs/runtime.md#english), B1, T2 |
| No updates on resume | Compare PID and heartbeat delta, reconnect and resync | T2, A2 |
| Settings vanish after rename | Inspect QSettings::fileName(), organization and manifest name, then migrate | T2 |
| Audio stalls or seek produces noise | Inspect unread bytes, 206, Content-Range, old callbacks and readyRead-only waits | A2 |
| Sound without moving video | Put FWC inside Container, bind the matching window and retest without long text | B1 |
| FM available but creation returns 12 | Both calls failed. The project used network radio | A2, FAILED |
| Hub review says caller=other | Check last.received. If unchanged open from Hub and return without rerunning hub. If advanced with VIEW, match and completion, check for the 1.1 suffix issue. The corrected caller label passed the V4 physical retest | [Retest](../docs/acceptance.md#english), V3, V4 |
| Long press works but tap NoTarget=1 | Keep the data filter and add an exact pim URI filter | C1 |
| Hub opens home or overwrites a draft | Parse attributes, match account and item, clear pooled state and reload next time | C1, C2 |
| Hub actions missing after reinstall | Register actions before update. Accounts still try update first | C2, SUPERSEDED |
| Notification InvalidRequest 2 or no vibration | Check post_notification and OS/app policy. Verify physical feedback independently | C2 |

### Simulator (S1, S2, S3)

See [setup](../docs/simulator.md#english) and [measurements](../evidence/simulator.md#english). These checks concern the guest only.

| Symptom | First checks and fixes |
|---|---|
| Engine installed but doctor reports engineAccess=false | Check docker info or podman info and current session access to the engine |
| Fast KVM boot reports profile=unconfirmed | Once menu selection is sent and guest services start, run wait to verify the actual Classic 720 × 720 profile. v1.3.1 avoids the old 180 s fallback delay |
| No q20sim.py | Use v1.3.2 or newer. Check that simulator/q20sim.py is present |
| `START SERVICE: screen` stalls | Generic vmware-svga lacks the required 3D backend. Use qemu-vmvga with 3d=on,vgpu=9, DXVK and Mesa llvmpipe |
| Runlevel 2 bbio hangs, peer not authenticated | -cpu max halted the kernel and -smp 2 crashed early. Keep -accel tcg -cpu Nehalem -smp 1 |
| Wrong model or 1280 × 768 | The five-second menu near 33 s defaulted to another profile. Read VGA via pmemsave and select 5. Confirm Classic [720x720] with wait |
| Early NoHttpResponseException or peer not authenticated | dtm-up.sh can lag startup by minutes. Inspect status and repeat wait for listDeviceInfo |
| No address or Slirp Failed to send packet | Use setup for the PCnet BCR18.DWIO fix; `restrict=on` remains the default. The packet error was not reproduced in the S3 open boot (cause unconfirmed) |
| savevm reports no VMDK live migration | setup converts the base to qcow2. Save snapshots on the overlay |
| Frozen screenshot after snapshot boot | Host DXVK/SVGA3D surfaces were lost. Use state and ui. Cold boot and keep running for live frames |
| First install unconfirmed (`rc=0` or `rc=2`) | Read build/sim/deploy.log. Observed fallbacks ended at Processing with `rc=0` and no result token (not installed) or `rc=2` with `Error: unable to find result reply` (rerun reported all files in sync). Retry deploy once after inspection, checking the final result and running probe |
| Install succeeded but isAppRunning=false | Inspect any first-run permission prompt. Only after confirming its meaning and location, use `tap 408 690 --frame` and launch |
| x86 rejects -mthumb | The SDK release branch is ARM-only. Use make -j4 debug for Qnx/Elf |
| shell never returns | Guest devuser lacks printf, head and id. Delimit with shell echo |
| curl or openssl handshake fails | Guest deploy supports TLS 1.0 only. Use the SDK Java blackberry-deploy |
| VM probe 403 | Another app may own 9099. Check the project, build/sim/probe.key and app port. Restore a clean snapshot if appropriate |
| `state --card` resets right after `hub.open` or a Hub tap | The card process takes several seconds to start under TCG (~7–16 s in S3). Retry `state --card` |
| External HTTPS fails | Guest egress is restricted by default. For a simulator check, cold boot a dedicated `Q20_SIM_HOME` with `Q20_SIM_NET=open` (restricted snapshots lack gateway and DNS). Endpoint acceptance still needs authorized hardware (S3) |

### Scope

Headless services lack standalone v4 evidence. Historical run_when_backgrounded observations cannot promise survival after close (T2, A2). The x86 debug ELF can exercise logic and UI trees. Use the ARM Qnx/Cascades path via q20 for physical deployment. Input, jailbreak behavior, performance and installation still need hardware (D1, S1). APKs, firmware and third-party BARs fall outside the native evidence.

## 简体中文

各行先给最有区分力的检查。代码对应[证据地图](../evidence/source-map.md#简体中文)。FAILED 指在列出的条件下失败；SUPERSEDED 指后续证据改变了做法。

| 症状 | 优先检查与修复 | 验证与证据 |
|---|---|---|
| qmake 直接 Bad system call | 宿主允许的环境重跑 doctor，检查 32 位加载器 | Qt 4.8.6 版本输出。D1、V1 |
| 打包器 UnsupportedOperationException | 检查 JRE 路径和 PATH 顺序 | doctor 再 build，D1 |
| Invalid asset path | 检查大小写、.so 搬运和 x86 混入 | [构建](../docs/build.md#简体中文)，D1 |
| Build id is too big | 时间戳只用作宏，buildId 用小整数 | 解包 Manifest，看版本末段。C1 |
| 安装 success 却是旧 UI | 核对版本末段、是否先停旧进程、env 构建标记 | 保留数据更新，旧版先卸载策略 SUPERSEDED，D2、C1 |
| launch 返回 PID，随后无进程无日志 | readelf --dyn-syms -W 检查 main 是否 GLOBAL DEFAULT，保留 --no-undefined；Application 之前别碰 QDir | P1，FAILED |
| 进程在，端口拒绝 | 排除普通包、权限弹窗、端口冲突、后台冻结、主应用与卡片端口混淆 | [设备](../docs/device.md#简体中文)，P1、T2 |
| 探针 403 | 对照当前工程 build/probe.key 和设备上最后一次安装。不要复制别的工程的 key | 同一包 env 成功，V1 |
| qml-error 或黑屏 | 先查 logs，确认 ZIP 是 native/assets/main.qml，再查 import、上下文注册时序、根类型和 setScene | 旧 native/main.qml 路径 FAILED，V1 |
| 中文乱码或 Label 只有一行 | main 首先设两个 QTextCodec，Label 开 multiLine | ui 输出中英文、换行与实屏对照，D3 |
| 信号不触发、列表转圈 | 检查 connect 返回、SIGNAL/SLOT 的全限定名及 slots 声明、moc 和 HEADERS | 验证事件次数，B2、D3 |
| 场景存在，frame 全空 | setScene 后立即 attachAll，根 AbstractPane 单独处理 | 重读 ui，P1 |
| 横向缩成半屏、按钮高度不听设置 | 逐层查 Fill、固定宽度与真实 frame。原生按钮按主题布局 | [界面](../docs/ui.md#简体中文)，D3、V1 |
| 触控板方向有，按下无效或双击 | 挂 TrackpadHandler 到焦点节点，Press 一次，检查默认激活与冒泡 | A1 |
| 退格跳页、拼音触发快捷键 | 输入态屏蔽全局字母/退格，发送时读 text | T1、C3 |
| push 无反应，返回仍 pop | push 前检查 Page 无父对象；物理返回回执不保证截断 NavigationPane | D3、B1 |
| 切短页黑屏、焦点跑出列表 | 重置共享 ScrollView 偏移，实际视口减去覆盖行，延后揭示选中项 | A1、D3 |
| 切语言崩溃或局部旧文字 | 保留场景，按语义键原位重标，重测双语宽度 | D4 |
| 网络首次按钮等待数秒 | 查 network.prepareMs 与 totalMs，区分准备系统根和实际请求。保留工作线程，比较第二次 | V2 |
| HTTPS 全部失败、启动冻结数秒 | 统计默认根与系统根。工作线程读取系统根，注入后再建 QNAM | [运行时](../docs/runtime.md#简体中文)，B1、T2 |
| 前台恢复后收不到更新 | 记录 PID 与心跳差值，再重连和补同步 | T2、A2 |
| 改名后设置消失 | 查看 QSettings::fileName()、组织名及清单显示名，迁移原数据 | T2 |
| 音频停在十几秒、seek 后噪音 | 看 unread、206 和 Content-Range、旧请求回调、是否只等 readyRead | A2 |
| 有声无画或画面不走 | FWC 放入 Container，绑定匹配窗口，去掉大段文本做同片对照 | B1 |
| FM 报可用却创建设备返回 12 | 两种接口请求都失败，项目改用网络电台 | FAILED，A2 |
| Hub 自测通过但 review 显示 caller=other | 先看 last.received 是否增长。未增长时从系统 Hub 点击并返回，勿重跑 hub 覆盖证据。若已增长且 VIEW、匹配与返回正常，检查是否为漏认安装后缀的 1.1 探针。修正后的来源标签已通过 V4 真机复验，见[复验说明](../docs/acceptance.md#简体中文) | V3、V4 |
| Hub 长按可用而点击 NoTarget=1 | 保留 data filter，另加精确 pim URI filter | C1 |
| Hub 进入首页、旧草稿覆盖新内容 | 解析 attributes，核对账户与条目，回池清内存，下轮重载 | C1、C2 |
| Hub 重装后动作不见 | 动作优先 register、失败再 update。账户仍先 update | SUPERSEDED，C2 |
| 通知 InvalidRequest 2 或无振动 | 检查 post_notification、系统和应用通知策略，独立验证物理效果 | C2 |

### 模拟器（S1、S2、S3）

| 症状 | 优先检查与修复 | 验证与证据 |
|---|---|---|
| 容器引擎已安装但 doctor 显示 engineAccess=false | 检查 docker info 或 podman info，确认当前会话可以访问容器引擎 | S2 |
| KVM 快速启动返回 profile=unconfirmed | 选型已发送且客体服务已启动时，继续 wait 核对实际 Classic 720×720 配置。v1.3.1 已修复旧版 180 s 空等 | S2 |
| 找不到 q20sim.py | 使用 v1.3.2 或更新版本，核对 simulator/q20sim.py 存在 | S1 |
| 启动停在 `START SERVICE: screen` | 通用 QEMU `vmware-svga` 缺少 3D 后端。改用 `qemu-vmvga` `3d=on,vgpu=9` + DXVK + Mesa llvmpipe | [模拟器](../docs/simulator.md#简体中文)，S1，FAILED |
| Runlevel 2 `bbio` 后停住且部署报 `peer not authenticated` | 勿用 `-cpu max`（内核 Halt）；勿用 `-smp 2`（早期崩溃）。改用 `-accel tcg -cpu Nehalem -smp 1` | [模拟器](../docs/simulator.md#简体中文)，S1，FAILED |
| `modelname` 不是 Classic / 启动成 1280×768 | 错过启动 33 s 处的 5 s 菜单窗口。通过 `pmemsave` 读 VGA 文本缓冲并选择菜单 `5` | `wait` 校验 `Classic [720x720]`，S1 |
| 启动后不久 `NoHttpResponseException` 或 `peer not authenticated` | `Startup Completed` 后仍需等待数分钟待 `dtm-up.sh` 就绪。重复执行 `wait` 轮询 `-listDeviceInfo` | S1 |
| 网卡无地址或 Slirp `Failed to send packet` | 对 `qemu-system-x86_64` 应用 1 字节 PCnet `BCR18.DWIO` 兼容性修补；默认保留 `restrict=on`（S3 开放外网冷启动未复现该 Slirp 报错，早期根因未确认） | [模拟器](../docs/simulator.md#简体中文)，S1、S3 |
| `savevm` 报 vmdk 不支持 live migration | 将 VMDK 基础盘转换为 qcow2 后再在其叠加盘上保存快照 | `setup` 自动转换，S1 |
| 快照启动后截图不变 | `qemu-vmvga` 冷启动 `-loadvm` 不恢复宿主机 DXVK/SVGA3D 表面。改用 `state`/`ui` 检查；视觉截屏需冷启动并保持 VM 常驻 | S1 |
| 首次 `deploy` 报 `installApp 未确认成功`（`rc=0` 或 `rc=2`） | 查 `build/sim/deploy.log`。已捕获 `rc=0` 无 `result::` 行静默退出（未安装）与 `rc=2` 报 `Error: unable to find result reply`（重跑见 `All files already in sync`）。检查后重跑一次 `deploy`，并核对最终回执与运行探针 | S1、S3 |
| `install` success 但 `isAppRunning=false` 且无日志 | 首次启动可能弹出权限对话框。核对权限、授权及坐标后才可执行 `tap 408 690 --frame`，再 `launch` | S1 |
| x86 构建报 `unrecognized command line option '-mthumb'` | SDK 的 `cascades10.prf` release 配置仅限 ARM。改用 `make -j4 debug` 构建 `Qnx/Elf` 调试版 | S1 |
| `shell` 命令卡住不返回 | 客体 `devuser` 缺少 `printf`/`head`/`id`。使用内置 `echo` 输出分隔标记 | S1 |
| `curl`/`openssl` 连部署端口握手失败 | 客体部署端口仅支持 TLS 1.0。使用 SDK 随附的 Java 版 `blackberry-deploy` | S1 |
| 模拟器探针 403 | 其他应用可能占用 9099，检查工程、build/sim/probe.key 和端口，必要时恢复干净快照 | S1 |
| `hub.open` 或点击 Hub 后 `state --card` 报 `Connection reset by peer` | TCG 下卡片进程启动需数秒（S3 实测约 7–16 s），重试 `state --card` 即可 | S3 |
| 外部 HTTPS 失败 | 客体默认限制外网。模拟器联网检查需在独立 `Q20_SIM_HOME` 用 `Q20_SIM_NET=open` 冷启动（受限快照没有网关与 DNS）。端点验收仍需获准后在真机完成 | S1、S3 |

### 为什么不提供某些模板

- Headless 常驻服务缺少 v4 独立验证。带 run_when_backgrounded 的前台应用转后台有历史记录，不能用来承诺用户关闭后保持运行（T2、A2）。
- 模拟器运行的是 x86 调试版 ELF，与设备上的 ARM Qnx/Cascades 入口不同。x86 构建或模拟器运行成功不能验证 Q20 输入、越狱环境、性能或设备安装。q20 仍只构建设备包（D1）。可选的[模拟器预检](../docs/simulator.md#简体中文)只用于上机前排查逻辑与界面树（S1）。
- BB10 工具包之外的 APK、固件和第三方 BAR 没有足够的原生工程证据。保留应用开发边界。
