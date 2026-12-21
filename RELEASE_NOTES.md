# Q20.DevKit v1.3.2

[English](#english) · [简体中文](#简体中文)

## English

**Disclaimer** — Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

MIT License · Copyright (c) 2026 Lukas711.

This release incorporates the completed BlackBerry Classic Q20 jailbreak v4 hardware acceptance of the v1.3.1 source, bilingual evidence and updated guidance. The Docker and Podman simulator workflows and KVM startup fix are retained.

### Hardware evidence · DEVICE-VERIFIED

- Minimal installed, started and showed its Chinese greeting in the probe UI tree.
- Standard passed an actual button tap (0 → 1) and retained the count after a process restart.
- Network performed two real HTTPS HEAD requests to example.org. Both returned HTTP 200 / Qt 0.
- Hub passed repeat publication, three synthetic broker/card cases, and the actual system Hub open and return. The owner confirmed one account and one Local demo message. The real event advanced received from 3 to 4 and correctly reported caller=hub, action=bb.action.VIEW, pim=1, matched=1, done=1 and pooled=1. This confirms the earlier 1.1.1 caller classification fix.
- All four test applications were updated in place to ordinary unsigned ARM BARs and ran. The five diagnostic ports refused connections.

See [V4 hardware evidence](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.2/evidence/device-v1.3.1.md#english) for the actual test versions, digests, conditions and limits. The above observations are from v1.3.1, recorded on 2026-12-21. The v1.3.2 release repeats host builds and simulator checks.

### Downloads

- Q20.DevKit-v1.3.2.tar.gz — complete toolkit.
- Q20.DevKit-skill-v1.3.2.tar.gz — portable Skill. Install q20-development from a fresh extraction (invocation $q20-development), with the complete toolkit under assets/Q20.DevKit.
- PocketTally.bar, Q20KitCheck.bar, Q20NetCheck.bar and Q20HubCheck.bar — freshly built ordinary unsigned ARMv7 examples with increased build IDs. Same-ID installation can update an existing app. The Hub demo leaves its local account and message. Obtain consent before device operations.
- RELEASE_NOTES.md and SHA256SUMS — bilingual notes and digests. Verify the downloads before use.

### Release verification and scope

The release passed 39 offline tests, eight ARM builds, eight x86 builds, four ordinary example builds, both distribution checks and all four live template cases on each of Docker and Podman. See [release verification](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.2/evidence/release-v1.3.2.md#english).

Supply the authorized SDK, JRE and simulator disk locally. The VM runs x86 debug BARs and loopback probes. External HTTPS is restricted, and a snapshot boot can leave the screenshot stale. Consult the [simulator guide](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.2/docs/simulator.md#english). Hardware support remains limited to Classic Q20 jailbreak v4. Other models, stock firmware, other jailbreak versions and untested application behaviors remain unverified.

## 简体中文

**免责声明**　Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。

MIT 许可 · Copyright (c) 2026 Lukas711。

本版正式收录基于 v1.3.1 源码完成的 BlackBerry Classic Q20 越狱 v4 真机验收，并同步双语证据和说明。保留已验证的 Docker、Podman 模拟器开发流程及 KVM 启动修复。

### 真机验收成果 · DEVICE-VERIFIED

- minimal 成功安装启动，探针界面树显示中文问候语。
- standard 实际点击计数从 0 变为 1，进程重启后仍为 1。
- network 对 example.org 执行两次真实 HTTPS HEAD，均为 HTTP 200 / Qt 0。
- hub 完成重复发布、三轮合成 broker/卡片调用以及真实系统 Hub 打开和返回。用户确认一个账户和一条 Local demo。实际事件 received 由 3 增为 4，正确返回 caller=hub、action=bb.action.VIEW、pim=1、matched=1、done=1、pooled=1，确认此前 1.1.1 调用来源分类修复。
- 四个测试应用均覆盖更新为普通未签名 ARM BAR 并运行，五个诊断端口均拒绝连接。

详细实际测试版本、哈希、条件及边界见 [V4 真机验收](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.2/evidence/device-v1.3.1.md#简体中文)。以上为 2026-12-21 基于 v1.3.1 的真机观测。v1.3.2 重新执行主机构建与模拟器检查。

### 下载

- Q20.DevKit-v1.3.2.tar.gz — 完整工具包。
- Q20.DevKit-skill-v1.3.2.tar.gz — 独立 Skill。新目录解压后安装 q20-development（调用名 $q20-development），assets/Q20.DevKit 含完整工具包。
- PocketTally.bar、Q20KitCheck.bar、Q20NetCheck.bar、Q20HubCheck.bar — 新构建的普通未签名 ARMv7 示例，buildId 已递增。同 ID 安装可能更新已有应用，Hub 演示会留下本地账户和消息，真机操作前须获授权。
- RELEASE_NOTES.md、SHA256SUMS — 双语发布说明和哈希，下载后逐项校验。

### 发布验证与适用范围

本版通过 39 项离线测试、八个 ARM 构建、八个 x86 构建、四个普通示例、两份分发包检查及 Docker 和 Podman 各四种模板运行验收。详见[发布验证](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.2/evidence/release-v1.3.2.md#简体中文)。

SDK、JRE 与模拟器磁盘由用户自行合法准备。虚拟机使用 x86 调试 BAR 和回环探针，外网 HTTPS 受限，快照启动后截图可能冻结。参见[模拟器指南](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.2/docs/simulator.md#简体中文)。物理设备支持范围仅为 Classic Q20 越狱 v4，其他机型、原厂系统、其他越狱版本及未覆盖的应用行为未经验证。
