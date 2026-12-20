# Device deployment and diagnostics · 设备部署、探针和交付

[English](#english) · [简体中文](#简体中文)

## English

For a virtual machine use [q20sim.py](simulator.md#english) instead. The commands here contact a physical Classic Q20 on jailbreak v4. Confirm development mode, current IPv4 address, password and reachability. Obtain current permission covering each connection, query, transfer and installation. Same-ID installation stops that instance. The tool does not flash, uninstall or stop other apps.

### Two installation paths

With permission, copy the ordinary BAR to a user-accessible download folder and select it in an existing on-device BAR Installer. Compare ID, version and host SHA-256. This is historical D2. The v4 observations used the SDK CLI below. The app sandbox still applies. No SSH or root shell is required. Developer SSH and root privileges differ.

Run Bash in the generated project. Only use `--device-ok` for authorized actions. The legacy deployer receives the password as an argument. Use a trusted host without `set -x`. These prompts keep credentials out of project files.

```bash
read -rp 'Q20 IPv4 ' BB10_DEVICE
read -rsp 'Development password ' BB10_PASSWORD
echo
export BB10_DEVICE BB10_PASSWORD
./q20 run --probe --device-ok
./q20 env --device-ok
./q20 state --device-ok
./q20 ui --device-ok
./q20 logs --device-ok
```

When authorized to replace the diagnostic build, run the next block. Skip deploy for a build-only handoff.

```bash
./q20 build
./q20 test
./q20 deploy --device-ok
unset BB10_PASSWORD BB10_DEVICE
```

| Operation | Meaning |
|---|---|
| build, package | Rebuild offline, ordinary by default. `--probe` opts in. Success updates build/latest.json |
| test | Verify the latest BAR against source and hash. To read older logs after edits use the matching previous working copy |
| run | Build then deploy, ordinary unless `--probe` is given |
| deploy | terminateApp → installApp → launchApp → isAppRunning. Probe mode checks appId, buildStamp and app.state |
| launch, status | Start or query without installing. running=false means the query succeeded but the app is absent from the process list |
| env, routes, state, ui, logs | Probe paths /env, /help, /state, /cmd/ui.dump and /. Hub `--card` selects port +1 |
| Exit codes | 0 complete, 1 runtime or verification failure, 2 argument error. Success JSON goes to stdout and runtime failure JSON to stderr |

### Interpret diagnostics (V1, P1, C1)

- Compare identity and stamp before state and scene. Capture before rebuilding, which replaces the stamp. Ordinary builds lack a probe. `versionVerified=false` means no independent readback. Check the screen and actual behavior.
- Require installation success, termination Terminated or Invalid if absent, launch PID or running,PID and a subsequent process check. A zero exit or a `result::` substring alone is insufficient. Stop on unknown receipts. Avoid automatic reinstall or uninstall. Check buildId, PID and permission dialogs for stale updates.
- Probes listen on all interfaces over plaintext HTTP. The CLI reads the temporary X-Q20-Key from build/probe.key. The binary contains the key. Use isolated networks and synthetic data only. Scene dumps can reveal text. Never collect credentials or private messages. The old screenshot route and shared screenshot permission are absent.
- Extend app/probe and the model under Q20_PROBE with `Probe::instance()->setValue("items", count)` or log calls. Keep registered ProbeReceiver objects alive. Acknowledge requests, finish work asynchronously and poll with a deadline. Read in-memory logs before exit. Only ui is attached by default. Network and Hub add [limited test actions](acceptance.md#english).
- ui exposes nodes and geometry. Confirm colors, clipping, focus and video on the display. Inspect logs for missing scenes. Call attachAll again before layout for new nodes. With Q20_DEVKIT set and an authorized deployed standard probe, run `python3 "$Q20_DEVKIT/tests/check_scene.py" --device-ok` from the project.
- For refusal check status, dialogs, port conflicts and foreground state. For connected timeouts inspect synchronous I/O, expensive layouts and blocking slots. Resume after sleep. Older projects could not reliably read sandbox exit codes. Missing logs alone do not diagnose network failure.

## 简体中文

虚拟机请使用[模拟器工具](simulator.md#简体中文)。下列命令涉及真实设备。

仅用于已越狱 v4 的 Classic Q20。确认手机已启用开发模式，知道当前 IPv4 和开发密码，主机能访问设备。每轮对设备的连接、状态查询、文件传输和安装都要在用户确认的范围内进行。工具不刷机、不卸载、不停止其他应用。普通安装会停止同 ID 的实例，可能打断当前工作。

### 两条路径

已有设备端 BAR Installer 时，可在授权后把普通包放入用户可访问的下载目录，在手机上选择该文件安装。核对包 ID、版本与主机 SHA-256。D2 有历史记录，本次 v4 实测用的是下面的官方 CLI 路径。越狱环境仍有应用沙箱，日常构建、安装不需 root shell；开发 SSH 的 devuser 与 root 权限不同。没有必要为了部署配置 SSH。

在新工程根目录运行。以下为 Bash，输入不会写入项目。工具仅在获本次真机操作许可后使用 --device-ok。旧版部署程序要求以参数接收密码，在可信主机运行，不打开 set -x。

```bash
read -rp 'Q20 IPv4 ' BB10_DEVICE
read -rsp 'Development password ' BB10_PASSWORD
echo
export BB10_DEVICE BB10_PASSWORD
./q20 run --probe --device-ok
./q20 env --device-ok
./q20 state --device-ok
./q20 ui --device-ok
./q20 logs --device-ok
```

开发完成并获准更新普通版后执行以下命令。若只构建交付，不执行 deploy。

```bash
./q20 build
./q20 test
./q20 deploy --device-ok
unset BB10_PASSWORD BB10_DEVICE
```

| 操作 | 精确行为 |
|---|---|
| build、package | 离线重建，默认普通包。--probe 显式启用。每次成功更新 build/latest.json |
| test | 校验最近一包，源码或哈希变化则拒绝。变更代码后想看旧日志，先在上一次构建的工作副本中采集 |
| run | 构建再 deploy。没给 --probe 时生成普通包 |
| deploy | 对最近一包执行 terminateApp → installApp → launchApp → isAppRunning。探针模式再核对 appId、buildStamp、app.state |
| launch、status | 启动或查询对应应用，不安装。status 的 running=false 是查询成功但进程不在 |
| env、routes、state、ui、logs | /env、/help、/state、/cmd/ui.dump、/。仅探针包。Hub 模板可加 --card 访问端口 +1 |
| 退出码 | 0 为命令完成，1 为运行或校验失败，2 为命令参数错误。成功数据为 stdout JSON，运行失败为 stderr JSON |

### 诊断边界（V1、P1、C1）

- 先比身份与构建标记，再看状态，最后看场景。最新 build 覆盖旧标记；重建前先采集证据。普通包不含服务，versionVerified=false 表示没有通过探针独立确认版本。另查实屏和实际功能。
- 不把部署工具的退出码或输出中含 result:: 当作成功。安装要 success，终止可见 Terminated 或没在运行的 Invalid，启动应为数字 PID 或 running,PID。必须查后续进程。未知回执停止，不自动重试覆盖或卸载。更新不生效时检查 buildId、PID 和权限弹窗。
- 探针通过明文 HTTP 监听所有接口，仅在隔离的开发网络上用合成数据。每次探针构建生成临时请求头 X-Q20-Key，CLI 自动从 build/probe.key 读取。密钥也编进开发包，不能保护遭截获的流量。场景树可能包含输入文字，禁止用它采集凭据、用户消息等敏感数据。未申请共享截图权限，已移除旧版截图路由。
- 要扩展，编辑 app/probe 和自己的模型。仅在 Q20_PROBE 宏内使用 `Probe::instance()->setValue("items", count)` 或 `log(...)`，注册 ProbeReceiver 需保证其生命周期。返回命令只记录已接受，耗时逻辑异步完成后更新状态，由宿主限时轮询。日志在内存，应用退出前读。默认只挂 ui 接收器。network 和 hub 额外提供限定测试动作，见[模板验收](acceptance.md#简体中文)。
- ui 展示属性、节点和布局，不证明颜色、文字是否被遮挡、实际焦点行为或视频帧。布局依赖 attachAll 的时机。无场景时看 logs；动态新增节点可在布局前再次 attachAll。标准模板的额外回归在工程目录执行 `python3 "$Q20_DEVKIT/tests/check_scene.py" --device-ok`，前提是设置 Q20_DEVKIT 并已授权部署标准探针包。
- 超时和拒绝连接分开记录。拒绝时先查 status、启动权限对话框、冲突端口、应用是否在前台。已连上却超时优先检查事件循环是否被同步 IO、长布局或阻塞槽占用。设备睡眠后先恢复前台。旧项目无法稳定读沙箱退出码，不要把“无日志”直接判为网络故障。
