# Q20.DevKit v1.3.0

[English](#english) · [简体中文](#简体中文)

## English

**Disclaimer** — Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

MIT License · Copyright (c) 2026 Lukas711.

Native Cascades development for BlackBerry Classic Q20 running jailbreak v4. This release adds the optional BB10 10.3.1 Classic 720 × 720 simulator workflow to both archives and provides bilingual guides, troubleshooting, evidence, agent instructions and project templates.

- Boot QEMU inside Docker, automatically select Classic, wait for deployment readiness and save or restore snapshots.
- Build x86 debug BARs separately from unsigned ARMv7 delivery packages. Inspect probes, UI tree, simulated input, logs, screenshots and gdb.
- Fix simulator doctor when Docker is missing. Keep forwarded services on loopback.
- Supply the SDK, JRE and simulator disk image yourself. See [simulator guide](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.0/docs/simulator.md#english).

### Downloads

- Q20.DevKit-v1.3.0.tar.gz — source and full toolset.
- Q20.DevKit-skill-v1.3.0.tar.gz — portable Skill. Extract into a fresh directory and install q20-development (invocation $q20-development). Includes assets/Q20.DevKit with the simulator tool.
- PocketTally.bar, Q20KitCheck.bar, Q20NetCheck.bar, Q20HubCheck.bar — newly built ordinary unsigned ARM examples. Same-ID installs can update existing apps. Publishing the Hub demo creates a persistent local account and message. Obtain permission before device operations.
- Verify every downloaded file against SHA256SUMS.

### Verification and limits

36 offline tests, eight ARM builds, eight x86 debug builds, four ordinary example builds and distribution checks passed. Earlier live simulator observations cover four template launches and standard-template interaction. The release host lacks Docker and a matching local VM disk, so a fresh live VM run remains pending. See [release evidence](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.0/evidence/release-v1.3.0.md#english).

Snapshot boot may freeze screenshots while the UI tree and probes continue working. Restricted guest networking blocks external HTTPS. Real Hub publication, physical input and Q20 behavior require hardware checks. Historical phone evidence covers versions 1.0–1.1.1. The corrected Hub caller label still needs a positive device retest. Only Classic Q20 jailbreak v4 is the supported device target. Stock firmware, other models and other jailbreak versions remain unverified.

## 简体中文

**免责声明**　Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。

MIT 许可 · Copyright (c) 2026 Lukas711。

面向 BlackBerry Classic Q20 越狱 v4 的原生 Cascades 开发工具。本版在源码及 Skill 两份归档中加入可选的 BB10 10.3.1 Classic 720 × 720 模拟器流程，提供双语指南、排错、证据、Agent 指引和工程模板。

- 在 Docker 内启动 QEMU，自动选择 Classic，等待部署就绪，保存和恢复快照。
- 独立构建 x86 调试 BAR 与交付用未签名 ARMv7 BAR。查询探针、界面树、模拟输入、日志、截图和 gdb。
- 修复缺少 Docker 时模拟器 doctor 异常退出。转发端口仅绑定回环地址。
- SDK、JRE 和模拟器磁盘镜像需自行提供。详见[模拟器预检指南](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.0/docs/simulator.md#简体中文)。

### 下载

- Q20.DevKit-v1.3.0.tar.gz — 完整源码与工具。
- Q20.DevKit-skill-v1.3.0.tar.gz — 独立 Skill。解压至新目录，安装 q20-development（调用名 $q20-development）。内嵌 assets/Q20.DevKit，包含模拟器工具。
- PocketTally.bar、Q20KitCheck.bar、Q20NetCheck.bar、Q20HubCheck.bar — 新构建的普通未签名 ARM 示例。同 ID 安装可能更新已有应用，发布 Hub 演示会保留本地测试账户和消息。真机操作前须获授权。
- 下载后使用 SHA256SUMS 逐项校验。

### 验证与边界

36 项离线回归、八个 ARM 构建、八个 x86 调试构建、四个普通示例和分发检查均通过。此前虚拟机实测覆盖四种模板启动及标准模板交互。本轮发布主机缺少 Docker 与匹配的本地虚拟机磁盘，重新启动虚拟机的验收仍待完成。见[发布证据](https://github.com/Lukas711/Q20.DevKit/blob/v1.3.0/evidence/release-v1.3.0.md#简体中文)。

快照启动可能冻结截图，界面树与探针仍可工作。客体限制外网，HTTPS 无法在虚拟机内联调。真实 Hub 发布、物理输入及 Q20 行为需在真机检查。历史真机证据来自 1.0–1.1.1，修正后的 Hub 来源正例仍待复验。支持目标仅为 Classic Q20 越狱 v4，原厂系统、其他机型与越狱版本未验证。
