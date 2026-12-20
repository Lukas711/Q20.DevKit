# Q20.DevKit · Agent instructions · Agent 指引

[English](#english) · [简体中文](#简体中文)

## English

Q20.DevKit is an independent community project with no affiliation to BlackBerry Limited. Keep the kit name and both packaged notices intact.

Target only BlackBerry Classic Q20 with jailbreak v4. Output is an unsigned ARM BAR.
Reply in the user's language. Never connect to a device, query it, transfer files or deploy without current authorization for that action and target. Keep device credentials out of files and reports.

### Build an app

1. For a new app read [Quick start](QUICKSTART.md). Run the kit's `./q20 doctor`. If it fails, resolve the missing SDK or host dependency using [Build](docs/build.md#english). Host tests remain available without the SDK.
2. Choose minimal for QML only, standard for local state, network for HTTPS or hub for a local Hub entry. Use `./q20 new` with a unique ID and an empty target outside the kit. For an existing app inspect its own build instructions and preserve its identity and data.
3. Edit the generated app. Use Qt 4.8.6, C++98 and fully qualified SIGNAL/SLOT types. Add Q_OBJECT headers to HEADERS. Keep Q_DECL_EXPORT, UTF-8 setup, setScene, the assets/main.qml mapping and --no-undefined.
4. Run the generated project's `./q20 build` and `./q20 test`. Both JSON results must agree on ID, version, SHA-256 and probe=false for delivery. Report path, digest, checks performed and remaining device checks.

Use [topic index](docs/index.md#english) for input, media, storage and system integration, [symptoms](knowledge/symptoms.md#english) for failures and [evidence](evidence/source-map.md#english) for compatibility claims. Build checks cannot verify UI behavior.

### Device and maintenance

For authorized installation or diagnostics read [Device](docs/device.md#english). Use synthetic data on an isolated network. Never distribute a probe BAR or uninstall by default. For network and Hub see [Acceptance](docs/acceptance.md#english). A broker round trip alone cannot prove a real Hub tap.

For kit changes follow [Contributing](CONTRIBUTING.md#english). Record host, build, simulator and device results separately.

### Simulator (optional)

Without a phone, or before asking for device time, [Simulator](docs/simulator.md#english) runs an x86 debug build of a generated project in a loopback-only BB10 10.3.1 Classic simulator with `python3 simulator/q20sim.py`. Use it to check logic, logs and the UI tree. It needs Docker or rootless Podman, the SDK and a simulator disk image the user supplies. Report its results as simulator observations, never as device evidence. Use v1.3.1 or newer, run `run --probe` from the generated project and run the matching tests/accept_sim.py case and record SIMULATOR-OBSERVED. Never deliver an x86 BAR or install one on hardware. Simulator commands do not replace device authorization.

## 简体中文

Q20.DevKit 为独立社区项目，与 BlackBerry Limited 无关联。保留工具包名称和随包的两份声明。仅面向 BlackBerry Classic Q20 越狱 v4，交付未签名 ARM BAR。使用用户的语言回复。每次连接、查询、传输或部署前确认用户已授权目标和操作。凭据不得写入文件或报告。

### 开发应用

1. 新工程先读[快速开始](QUICKSTART.md)，运行工具包的 `./q20 doctor`。失败时按[构建指南](docs/build.md#简体中文)补齐 SDK 或主机依赖。无 SDK 仍可运行主机测试。
2. 纯 QML 选 minimal，本地状态选 standard，HTTPS 选 network，本地 Hub 条目选 hub。以独立 ID 和工具包外的空目录执行 `./q20 new`。现有应用按原构建说明维护身份和数据。
3. 使用 Qt 4.8.6、C++98、全限定 SIGNAL/SLOT 参数。Q_OBJECT 头加入 HEADERS。保留 Q_DECL_EXPORT、UTF-8 初始化、setScene、assets/main.qml 映射和 --no-undefined。
4. 在工程内运行 `./q20 build` 和 `./q20 test`。交付前两份 JSON 的 ID、版本、SHA-256 需一致且 probe=false。报告路径、摘要、检查和待测项。

输入、媒体、存储和系统集成见[专题](docs/index.md#简体中文)，故障见[排错](knowledge/symptoms.md#简体中文)，兼容性结论查[证据](evidence/source-map.md#简体中文)。构建检查无法验证界面行为。

### 可选模拟器与真机

使用 v1.3.1 或更新版本的[模拟器](docs/simulator.md#简体中文)前准备 Docker 或 rootless Podman、SDK 和自备磁盘。`python3 simulator/q20sim.py` 管理仅回环转发的 BB10 10.3.1 Classic 虚拟机。在生成工程中使用工具包脚本执行 `run --probe`，检查逻辑、日志和界面树。运行 tests/accept_sim.py 对应模板用例，记录 SIMULATOR-OBSERVED。禁止交付 x86 包或装到手机。模拟器不授予设备操作权限。

授权后按[真机指南](docs/device.md#简体中文)安装或诊断。隔离网络中仅用合成数据，禁止分发探针包或默认卸载。network 和 hub 按[验收](docs/acceptance.md#简体中文)执行，系统路由往返无法证明真实 Hub 点击。维护参考[贡献指南](CONTRIBUTING.md#简体中文)。分开报告主机、构建、模拟器和真机结果。
