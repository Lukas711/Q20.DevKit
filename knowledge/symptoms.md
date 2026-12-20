# 按症状排查

各行先给最有区分力的检查。代码对应[证据地图](../evidence/source-map.md)。FAILED 指在列出的条件下失败；SUPERSEDED 指后续证据改变了做法。

| 症状 | 优先检查与修复 | 验证与证据 |
|---|---|---|
| qmake 直接 Bad system call | 宿主允许的环境重跑 doctor，检查 32 位加载器 | Qt 4.8.6 版本输出。D1、V1 |
| 打包器 UnsupportedOperationException | 检查 JRE 路径和 PATH 顺序 | doctor 再 build，D1 |
| Invalid asset path | 检查大小写、.so 搬运和 x86 混入 | [构建](../docs/build.md)，D1 |
| Build id is too big | 时间戳只用作宏，buildId 用小整数 | 解包 Manifest，看版本末段。C1 |
| 安装 success 却是旧 UI | 核对版本末段、是否先停旧进程、env 构建标记 | 保留数据更新，旧版先卸载策略 SUPERSEDED，D2、C1 |
| launch 返回 PID，随后无进程无日志 | readelf --dyn-syms -W 检查 main 是否 GLOBAL DEFAULT，保留 --no-undefined；Application 之前别碰 QDir | P1，FAILED |
| 进程在，端口拒绝 | 排除普通包、权限弹窗、端口冲突、后台冻结、主应用与卡片端口混淆 | [设备](../docs/device.md)，P1、T2 |
| 探针 403 | 对照当前工程 build/probe.key 和设备上最后一次安装。不要复制别的工程的 key | 同一包 env 成功，V1 |
| qml-error 或黑屏 | 先查 logs，确认 ZIP 是 native/assets/main.qml，再查 import、上下文注册时序、根类型和 setScene | 旧 native/main.qml 路径 FAILED，V1 |
| 中文乱码或 Label 只有一行 | main 首先设两个 QTextCodec，Label 开 multiLine | ui 输出中英文、换行与实屏对照，D3 |
| 信号不触发、列表转圈 | 检查 connect 返回、SIGNAL/SLOT 的全限定名及 slots 声明、moc 和 HEADERS | 验证事件次数，B2、D3 |
| 场景存在，frame 全空 | setScene 后立即 attachAll，根 AbstractPane 单独处理 | 重读 ui，P1 |
| 横向缩成半屏、按钮高度不听设置 | 逐层查 Fill、固定宽度与真实 frame。原生按钮按主题布局 | [界面](../docs/ui.md)，D3、V1 |
| 触控板方向有，按下无效或双击 | 挂 TrackpadHandler 到焦点节点，Press 一次，检查默认激活与冒泡 | A1 |
| 退格跳页、拼音触发快捷键 | 输入态屏蔽全局字母/退格，发送时读 text | T1、C3 |
| push 无反应，返回仍 pop | push 前检查 Page 无父对象；物理返回回执不保证截断 NavigationPane | D3、B1 |
| 切短页黑屏、焦点跑出列表 | 重置共享 ScrollView 偏移，实际视口减去覆盖行，延后揭示选中项 | A1、D3 |
| 切语言崩溃或局部旧文字 | 保留场景，按语义键原位重标，重测双语宽度 | D4 |
| 网络首次按钮等待数秒 | 查 network.prepareMs 与 totalMs，区分准备系统根和实际请求。保留工作线程，比较第二次 | V2 |
| HTTPS 全部失败、启动冻结数秒 | 统计默认根与系统根。工作线程读取系统根，注入后再建 QNAM | [运行时](../docs/runtime.md)，B1、T2 |
| 前台恢复后收不到更新 | 记录 PID 与心跳差值，再重连和补同步 | T2、A2 |
| 改名后设置消失 | 查看 QSettings::fileName()、组织名及清单显示名，迁移原数据 | T2 |
| 音频停在十几秒、seek 后噪音 | 看 unread、206 和 Content-Range、旧请求回调、是否只等 readyRead | A2 |
| 有声无画或画面不走 | FWC 放入 Container，绑定匹配窗口，去掉大段文本做同片对照 | B1 |
| FM 报可用却创建设备返回 12 | 两种接口请求都失败，项目改用网络电台 | FAILED，A2 |
| Hub 自测通过但 review 显示 caller=other | 先看 last.received 是否增长。未增长时从系统 Hub 点击并返回，勿重跑 hub 覆盖证据。若已增长且 VIEW、匹配与返回正常，检查是否为漏认安装后缀的 1.1 探针，见[复验说明](../docs/acceptance.md) | V3 |
| Hub 长按可用而点击 NoTarget=1 | 保留 data filter，另加精确 pim URI filter | C1 |
| Hub 进入首页、旧草稿覆盖新内容 | 解析 attributes，核对账户与条目，回池清内存，下轮重载 | C1、C2 |
| Hub 重装后动作不见 | 动作优先 register、失败再 update。账户仍先 update | SUPERSEDED，C2 |
| 通知 InvalidRequest 2 或无振动 | 检查 post_notification、系统和应用通知策略，独立验证物理效果 | C2 |

## 模拟器（S1，非设备证据）

| 症状 | 优先检查与修复 | 验证与证据 |
|---|---|---|
| 启动停在 `START SERVICE: screen` | 通用 QEMU `vmware-svga` 缺少 3D 后端。改用 `qemu-vmvga` `3d=on,vgpu=9` + DXVK + Mesa llvmpipe | [模拟器](../docs/simulator.md)，S1，FAILED |
| Runlevel 2 `bbio` 后停住且部署报 `peer not authenticated` | 勿用 `-cpu max`（内核 Halt）；勿用 `-smp 2`（早期崩溃）。改用 `-accel tcg -cpu Nehalem -smp 1` | [模拟器](../docs/simulator.md)，S1，FAILED |
| `modelname` 不是 Classic / 启动成 1280×768 | 错过启动 33 s 处的 5 s 菜单窗口。通过 `pmemsave` 读 VGA 文本缓冲并选择菜单 `5` | `wait` 校验 `Classic [720x720]`，S1 |
| 启动后不久 `NoHttpResponseException` 或 `peer not authenticated` | `Startup Completed` 后仍需等待数分钟待 `dtm-up.sh` 就绪。重复执行 `wait` 轮询 `-listDeviceInfo` | S1 |
| 网卡无地址或 Slirp `Failed to send packet` | 对 `qemu-system-x86_64` 应用 1 字节 PCnet `BCR18.DWIO` 兼容性修补，并在 `-netdev user` 加 `restrict=on` | [模拟器](../docs/simulator.md)，S1 |
| `savevm` 报 vmdk 不支持 live migration | 将 VMDK 基础盘转换为 qcow2 后再在其叠加盘上保存快照 | `setup` 自动转换，S1 |
| 快照启动后截图不变 | `qemu-vmvga` 冷启动 `-loadvm` 不恢复宿主机 DXVK/SVGA3D 表面。改用 `state`/`ui` 检查；视觉截屏需冷启动并保持 VM 常驻 | S1 |
| 首次 `deploy` 报 `installApp 未确认成功 (rc=0)` | 查 `build/sim/deploy.log`。已捕获一例回退完整包后 `Processing` 完毕无 `result::` 行并以 `rc=0` 静默退出（应用未安装）；重跑一次 `deploy` 可完成安装。新版工具已允许回退产生多条 `result::` 行并取最后一条校验 | S1 |
| `install` success 但 `isAppRunning=false` 且无日志 | 首次启动可能弹出权限对话框。执行 `tap --frame 408 690` 后再 `launch` | S1 |
| x86 构建报 `unrecognized command line option '-mthumb'` | SDK 的 `cascades10.prf` release 配置仅限 ARM。改用 `make -j4 debug` 构建 `Qnx/Elf` 调试版 | S1 |
| `shell` 命令卡住不返回 | 客体 `devuser` 缺少 `printf`/`head`/`id`。使用内置 `echo` 输出分隔标记 | S1 |
| `curl`/`openssl` 连部署端口握手失败 | 客体部署端口仅支持 TLS 1.0。使用 SDK 随附的 Java 版 `blackberry-deploy` | S1 |

## 为什么不提供某些模板

- Headless 常驻服务缺少 v4 独立验证。带 run_when_backgrounded 的前台应用转后台有历史记录，不能用来承诺用户关闭后保持运行（T2、A2）。
- 模拟器运行的是 x86 调试版 ELF，与设备上的 ARM Qnx/Cascades 入口不同。x86 构建或模拟器运行成功不能验证 Q20 输入、越狱环境、性能或设备安装。q20 仍只构建设备包（D1）。可选的[模拟器预检](../docs/simulator.md)只用于上机前排查逻辑与界面树（S1）。
- BB10 工具包之外的 APK、固件和第三方 BAR 没有足够的原生工程证据。保留应用开发边界。
