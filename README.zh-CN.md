# Q20.DevKit

<img align="right" src="assets/branding/Q20.DevKit.png" alt="Q20.DevKit" width="128" height="128">

[MIT 许可证](LICENSE) · Copyright (c) 2026 Lukas711

> **免责声明**　Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。

[English](README.md) · [快速开始](QUICKSTART.md) · [Agent 入口](AGENTS.md#简体中文) · [证据索引](evidence/source-map.md#简体中文)

用 Linux 终端或编程 Agent 为 **BlackBerry Classic Q20 越狱 v4** 开发原生 Cascades 应用。先生成独立工程，可选用 BB10 Classic 虚拟机检查交互和日志，最终构建并检查未签名的 ARMv7 BAR。

| 你想做什么 | 从哪里开始 | 能确认什么 |
|---|---|---|
| 生成工程，构建可交付的包 | [v1.3.2 下载](https://github.com/Lukas711/Q20.DevKit/releases/tag/v1.3.2) 或 `main`，按[快速开始](QUICKSTART.md)操作 | 清单、导出入口、QML 资源、SHA-256 和探针状态 |
| 在没有手机时调试 | 使用 v1.3.2，按[模拟器指南](docs/simulator.md#简体中文)准备 Docker 或 Podman、SDK 和磁盘镜像 | x86 调试版的启动、界面树、模拟输入和日志 |
| 确认真实设备行为 | 经授权后按[真机部署](docs/device.md#简体中文)和[模板验收](docs/acceptance.md#简体中文)操作 | 物理输入、实际 HTTPS、系统 Hub、覆盖安装等需逐项实测 |

**v1.3.2 新增**　本版正式收录 V4 四模板真机证据和真实系统 Hub caller=hub 正例，同时保留已验收的 Docker、Podman 模拟器开发流程。参见[发布验证](evidence/release-v1.3.2.md#简体中文)。仓库不含 SDK、模拟器磁盘、固件或越狱工具。原厂系统、其他越狱版本和其他机型未经验证。

## 第一个应用

准备支持 32 位程序的 x86 Linux 主机、Python 3.9+、GNU make、binutils 和单独安装的 BB10 NDK。已用组合为 host 10.3.1.12、target 10.3.1.995、Qt 4.8.6 和配套 JRE。按[快速开始](QUICKSTART.md)设置 BB10_NDK 与 BB10_JRE，在工具包根目录执行以下命令。

```bash
export Q20_DEVKIT="$PWD"
./q20 doctor
./q20 new TapBook --id org.example.tapbook --target ../TapBook
cd ../TapBook
./q20 build
./q20 test
```

应得到 `build/TapBook.bar`，两次输出的 SHA-256 一致且 `probe=false`。修改 `app/main.qml` 按钮文字后可再次构建。工程自带 CLI。[PocketTally 示例](examples/PocketTally/README.md#简体中文)演示归零、计数上限和保存反馈。

## 选择模板

创建时加 `--template 名称`。四种模板均有[普通和探针构建记录](evidence/build-matrix-v1.3.2.json)。

| 模板 | 功能 | 真机证据 |
|---|---|---|
| minimal | 纯 QML 文本页面 | [1.3.1 · V4](evidence/device-v1.3.1.md#简体中文) 启动及中文界面树 |
| standard（默认） | 按钮调用 C++ 计数并用 QSettings 保存 | [1.3.1 · V4](evidence/device-v1.3.1.md#简体中文) 实际点击、进程重启持久化 |
| network | 按需向 example.org 发 HTTPS HEAD | [1.3.1 · V4](evidence/device-v1.3.1.md#简体中文) 两次真实 HTTPS HEAD，HTTP 200 / Qt 0 |
| hub | 按需创建本地账户和消息 | [1.3.1 · V4](evidence/device-v1.3.1.md#简体中文) 重复发布、三轮自测、真实 Hub 打开返回、caller=hub 正例 |

2026-12-21 的 [V4](evidence/device-v1.3.1.md#简体中文) 真机正例确认了 1.1.1 来源分类修复。四个普通包覆盖更新后均运行，诊断端口关闭。其他物理输入、焦点及运行时行为应在具体应用中另行确认。

## 先在模拟器里预检（可选）

[首次搭建](docs/simulator.md#简体中文)后，从上面的 TapBook 工程目录执行以下命令。仅当虚拟机已停止且保存过 `classic_ready` 时执行前两行。若刚完成首次搭建且虚拟机已就绪，从 `run --probe` 开始。

```bash
cd "$Q20_DEVKIT/../TapBook"
python3 "$Q20_DEVKIT/simulator/q20sim.py" start --snapshot classic_ready
python3 "$Q20_DEVKIT/simulator/q20sim.py" wait
python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe
python3 "$Q20_DEVKIT/simulator/q20sim.py" state
python3 "$Q20_DEVKIT/simulator/q20sim.py" ui
python3 "$Q20_DEVKIT/tests/accept_sim.py" standard
python3 "$Q20_DEVKIT/simulator/q20sim.py" stop
```

[S2](evidence/simulator-v1.3.0.md#简体中文)记录 Fedora Docker 和 Podman 环境中的 KVM 实测，包括冷启动、快照和四种模板验收。KVM 冷启动至部署就绪约 2.5–3 分钟，快照启动后 wait 约 0.4 秒。[S1](evidence/simulator.md#简体中文)记录纯软件模拟冷启动至部署就绪约 26–37 分钟，从快照启动约 25 秒。恢复后截图可能冻结，优先查看 `app.state=ready` 与界面树。S2 已验证客体外网受限时的预期 HTTPS 错误、合成 Hub 条目的重复发布及 broker/卡片调用。[V4](evidence/device-v1.3.1.md#简体中文)另在 Q20 越狱 v4 真机验证了两次成功的 HTTPS HEAD、真实系统 Hub 打开返回及 `caller=hub`。开发新应用时需复验目标服务和 Hub 动作。`build/sim/` 下的 x86 包仅供模拟器使用，交付前重新运行 `./q20 build` 和 `./q20 test`。

## 使用 Agent

从 [AGENTS.md](AGENTS.md#简体中文) 开始。可用 Q20_DEVKIT 指向工具包根目录。支持 Skill 的客户端可将 `Q20.DevKit-skill-v1.3.2.tar.gz` 解到空目录，安装其中的 `q20-development` 文件夹。`assets/Q20.DevKit` 已包含工具包。两种方式均需独立 SDK。

[1.0 独立 Agent 试验](evidence/validation-report.md#简体中文)仅使用工具包与 Skill 开发出了 PocketTally。v1.3.2 两份发行归档均通过脚本化的新工程构建、修改与重建检查。基于 v1.3.2 的新一轮独立 Agent 开发试验以及全新主机的 SDK 安装仍待验证。

## 设备与维护

真机操作前须获用户明确授权。探针包会启用明文诊断服务，仅在隔离网络中使用合成数据，对外交付普通包。Hub 演示会保留本地账户和消息。先读[安全说明](SECURITY.md#简体中文)。

查阅[专题索引](docs/index.md#简体中文)、[排错指南](knowledge/symptoms.md#简体中文)、[设备部署](docs/device.md#简体中文)和[复验流程](docs/acceptance.md#简体中文)。维护者请读[贡献指南](CONTRIBUTING.md#简体中文)、[版本说明](RELEASE_NOTES.md#简体中文)、[依赖说明](THIRD_PARTY_NOTICES.md#简体中文)与[变更记录](CHANGELOG.md#简体中文)。
