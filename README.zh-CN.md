# Q20.DevKit

<img align="right" src="assets/branding/Q20.DevKit.png" alt="Q20.DevKit" width="128" height="128">

[MIT 许可证](LICENSE) · Copyright (c) 2026 Lukas711

> **免责声明**　Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。

[English](README.md) · [快速开始](QUICKSTART.md) · [Agent 入口](AGENTS.md) · [证据索引](evidence/source-map.md)

面向 **BlackBerry Classic Q20 越狱 v4** 的原生 Cascades 应用开发工具包。可以从 Linux 终端或 AI 编程助手生成独立工程，构建未签名 ARMv7 BAR，并检查清单、导出入口、QML 资源和文件哈希。

[**下载 v1.2.0**](https://github.com/Lukas711/Q20.DevKit/releases/tag/v1.2.0) · 下表真机结果来自早期版本。原厂系统、其他越狱版本和机型均未验证。仓库不含固件、越狱工具或 BlackBerry SDK。

## 第一个应用

准备支持 32 位程序的 x86 Linux 主机、Python 3.9+、GNU make、binutils 和单独安装的 BB10 NDK。已用组合为 host 10.3.1.12、target 10.3.1.995、Qt 4.8.6 和配套 JRE。按[快速开始](QUICKSTART.md)设置 BB10_NDK 与 BB10_JRE，在工具包根目录执行以下命令。

```bash
./q20 doctor
./q20 new TapBook --id org.example.tapbook --target ../TapBook
cd ../TapBook
./q20 build
./q20 test
```

应得到 `build/TapBook.bar`，两次输出的 SHA-256 一致且 `probe=false`。修改 `app/main.qml` 按钮文字后可再次构建。工程自带 CLI。[PocketTally 示例](examples/PocketTally/README.md)演示归零、计数上限和保存反馈。

## 选择模板

创建时加 `--template 名称`。四种模板均有[普通和探针构建记录](evidence/build-matrix-v1.2.0.json)。

| 模板 | 功能 | 真机证据 |
|---|---|---|
| minimal | 纯 QML 文本页面 | 仅验证构建 |
| standard（默认） | 按钮调用 C++ 计数并用 QSettings 保存 | [1.0](evidence/validation-report.md) 中文场景和覆盖安装，重启后持久化待验 |
| network | 按需向 example.org 发 HTTPS HEAD | [1.1](evidence/device-v1.1.md) 开启证书校验，两次 HTTP 200 |
| hub | 按需创建本地账户和消息 | [1.1](evidence/device-v1.1.md) 重复发布仍为一条，从系统 Hub 打开并返回 |

1.1.1 修正探针识别 Hub 调用来源的逻辑，仍待真机正例复验。物理键盘、焦点及运行时行为应在具体应用中另行确认。

## 先在模拟器里预检（可选）

手边没有真机？`python3 simulator/q20sim.py` 可在 Docker 内的 QEMU 启动 BB10 10.3.1 Classic 720 × 720 模拟器，构建工程的 x86 调试版并通过回环端口使用同样的探针查询。内存快照可将纯软件模拟冷启动从约 20–40 分钟缩短到 1 分钟内。SDK 和模拟器磁盘镜像需由用户自行准备。模拟器结果不是设备证据，x86 构建也不对外交付。详见[模拟器预检指南](docs/simulator.md)。

## 使用 Agent

从 [AGENTS.md](AGENTS.md) 开始。可用 Q20_DEVKIT 指向工具包根目录。支持 Skill 的客户端可将 `Q20.DevKit-skill-v1.2.0.tar.gz` 解到空目录，安装其中的 `q20-development` 文件夹。`assets/Q20.DevKit` 已包含工具包。两种方式均需独立 SDK。

## 设备与维护

真机操作前须获用户明确授权。探针包会启用明文诊断服务，仅在隔离网络中使用合成数据，对外交付普通包。Hub 演示会保留本地账户和消息。先读[安全说明](SECURITY.md)。

查阅[专题索引](docs/index.md)、[排错指南](knowledge/symptoms.md)、[设备部署](docs/device.md)和[复验流程](docs/acceptance.md)。维护者请读[贡献指南](CONTRIBUTING.md)、[版本说明](RELEASE_NOTES.md)、[依赖说明](THIRD_PARTY_NOTICES.md)与[变更记录](CHANGELOG.md)。
