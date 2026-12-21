# Q20.DevKit v1.3.1

[English](#english) · [简体中文](#简体中文)

## English

**Disclaimer** — Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

MIT License · Copyright (c) 2026 Lukas711.

A simulator validation and tooling update for native Cascades development on BlackBerry Classic Q20 running jailbreak v4.

### Highlights

- Docker 29.10.2 and rootless Podman 6.2.1 were validated on Fedora with the matching BB10 10.3.1.995 Classic 720 × 720 guest, KVM, snapshots and all four templates.
- Docker remains the default. Set Q20_SIM_ENGINE=podman for the rootless Podman backend. The launcher preserves the host UID and private SELinux volume labels. Doctor also verifies engine access before setup downloads.
- Fixed a KVM startup delay when the transient VGA Classic marker is missed after menu selection. A controlled reproduction returned in 8.4 s instead of 180.1 s. Wait still checks the actual guest model.
- Added the loopback-only tests/accept_sim.py script. It tests template identity, initial UI, counter input, restricted-network errors and synthetic Hub publication with valid and conflicting card invocations.
- Updated both language versions of the setup, troubleshooting, evidence, Agent instructions, generated project guide and portable Skill. See [simulator guide](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.1/docs/simulator.md#english).

### Downloads

- Q20.DevKit-v1.3.1.tar.gz — complete toolkit.
- Q20.DevKit-skill-v1.3.1.tar.gz — portable Skill. Install q20-development from a fresh extraction (invocation $q20-development), with the full toolkit under assets/Q20.DevKit.
- PocketTally.bar, Q20KitCheck.bar, Q20NetCheck.bar and Q20HubCheck.bar — newly built ordinary unsigned ARMv7 examples with increased build IDs. A same-ID install can update an existing app. Hub publication creates a persistent local account and message. Obtain permission before device operations.
- RELEASE_NOTES.md and SHA256SUMS — bilingual notes and file digests. Verify downloads before use.

### Verification and scope

The release passed 39 offline tests, eight ARM builds, eight x86 builds, four ordinary examples, both distribution checks and all four live template acceptance cases on each of Docker and Podman. See [v1.3.1 release evidence](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.1/evidence/release-v1.3.1.md#english) and [S2 live simulator observations](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.1/evidence/simulator-v1.3.0.md#english).

Supply an authorized SDK, JRE and simulator disk locally. The guest runs x86 debug builds with loopback diagnostics. Snapshot boot can leave a frozen screenshot while the probe UI works. Restricted guest networking blocks external HTTPS. Synthetic Hub invocation has been exercised in the VM. Actual physical Hub entry, physical input and network compatibility require hardware checks. At publication, historical Q20 device observations covered versions 1.0–1.1.1. Post-release hardware acceptance on 2026-12-21 verified all four templates and the corrected Hub caller label in [V4](evidence/device-v1.3.1.md#english). The supported physical target is Classic Q20 jailbreak v4. Stock firmware, other models and other jailbreak versions remain unverified.

## 简体中文

**免责声明**　Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。

MIT 许可 · Copyright (c) 2026 Lukas711。

本版面向 BlackBerry Classic Q20 越狱 v4 原生 Cascades 开发，重点纳入模拟器运行验收成果与工具修复。

### 主要变更

- 在 Fedora 上验证 Docker 29.10.2 和 rootless Podman 6.2.1，使用匹配的 BB10 10.3.1.995 Classic 720 × 720 客体，完成 KVM、快照及四种模板验收。
- Docker 仍为默认后端。通过 Q20_SIM_ENGINE=podman 使用 rootless Podman，保留宿主 UID 并设置私有 SELinux 挂载标签。doctor 会检查容器引擎访问权限，setup 下载前确认权限。
- 修复 KVM 发出 Classic 选型后漏读瞬时 VGA 机型标记造成的启动等待。受控复现中 start 从 180.1 秒缩短至 8.4 秒，wait 仍核验实际客体机型。
- 新增回环模拟器验收脚本 tests/accept_sim.py，验证模板身份、初始界面、计数输入、受限网络错误及合成 Hub 合法与冲突卡片调用。
- 同步中英文搭建、排错、证据、Agent、生成工程指引和独立 Skill。见[模拟器指南](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.1/docs/simulator.md#简体中文)。

### 下载

- Q20.DevKit-v1.3.1.tar.gz — 完整工具包。
- Q20.DevKit-skill-v1.3.1.tar.gz — 独立 Skill。新目录解压后安装 q20-development（调用名 $q20-development），assets/Q20.DevKit 包含完整工具包。
- PocketTally.bar、Q20KitCheck.bar、Q20NetCheck.bar、Q20HubCheck.bar — 新构建的普通未签名 ARMv7 示例，buildId 已递增。同 ID 安装可能更新已有应用。Hub 演示会留下本地测试账户和消息，真机操作前须获授权。
- RELEASE_NOTES.md、SHA256SUMS — 双语发布说明及哈希，下载后逐项核验。

### 验证与适用边界

本版通过 39 项离线测试、八个 ARM 构建、八个 x86 构建、四个普通示例、两份分发包检查，以及 Docker 和 Podman 各四种模板的运行验收。详见 [v1.3.1 发布验证](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.1/evidence/release-v1.3.1.md#简体中文)及 [S2 虚拟机实测](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.1/evidence/simulator-v1.3.0.md#简体中文)。

SDK、JRE 和模拟器磁盘镜像需由用户自行合法准备。虚拟机运行 x86 调试包并使用回环诊断。快照启动后截图可能冻结，探针界面树仍可用。客体限制外网 HTTPS，虚拟 Hub 已完成合成数据调用。实际手机 Hub 入口、物理输入及联网兼容性需经真机检查。发布时既有 Q20 真机证据来自 1.0–1.1.1。2026-12-21 发布后 [V4 真机验收](evidence/device-v1.3.1.md#简体中文)已确认四种模板和修正后的 Hub 来源正例。物理设备支持目标仅为 Classic Q20 越狱 v4，原厂系统、其他机型与越狱版本未验证。
