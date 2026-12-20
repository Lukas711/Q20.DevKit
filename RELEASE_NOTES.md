# Q20.DevKit v1.2.0

[English](#english) · [简体中文](#简体中文)

## English

**Scope** · The [simulator workflow](https://github.com/Lukas711/Q20.DevKit/blob/main/docs/simulator.md#english) arrived on main after this release. These notes describe the original downloads.

**Disclaimer** — Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

MIT License · Copyright (c) 2026 Lukas711. Both distributions include LICENSE. Each sample BAR includes the license and disclaimer in native/Q20.DevKit-LICENSE.txt and native/Q20.DevKit-NOTICE.txt.

Native Cascades tooling for the BlackBerry Classic Q20 with jailbreak v4. This release adds a bilingual starting point, portable agent instructions, sanitized evidence and local distribution checks. All four templates now use the Q20.DevKit icon. The Hub sample uses the same artwork for its public resource. The project and Skill archives include GitHub artwork and icons for both Skill display sizes.

Choose Q20.DevKit-v1.2.0.tar.gz for the source tree or Q20.DevKit-skill-v1.2.0.tar.gz for the portable Skill. Its installation directory and invocation remain q20-development and $q20-development. Both require a separate Linux BB10 SDK. Verify downloaded files against SHA256SUMS before extracting into a fresh directory.

Optional unsigned examples include PocketTally (counter and reset), Q20KitCheck (standard), Q20NetCheck (HTTPS HEAD) and Q20HubCheck (local Hub entry). Installing can replace an existing app with the same ID. Publishing the Hub demo leaves a local account and a message. Obtain device approval first.

The packages were built and tested offline. Device evidence belongs to 1.0–1.1.1. Real Hub open and return worked. A positive device retest of the corrected caller label remains outstanding. Other devices, stock firmware and other jailbreak versions are unverified.

## 简体中文

**版本范围**　[模拟器流程](https://github.com/Lukas711/Q20.DevKit/blob/main/docs/simulator.md#简体中文)在本版发布后合入 main。以下内容适用于原版下载包。

**免责声明**　Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。

MIT 许可，Copyright (c) 2026 Lukas711。两份分发包均含 LICENSE。示例 BAR 均在 native/Q20.DevKit-LICENSE.txt 和 native/Q20.DevKit-NOTICE.txt 中保留许可和声明。

面向 BlackBerry Classic Q20 越狱 v4 的原生 Cascades 开发工具。本版增加双语入口、可移植的 Agent 指南、脱敏证据和本地分发检查。四个模板及 Hub 公开资源使用项目图标。项目和 Skill 归档包含 GitHub 展示图与两种尺寸的 Skill 图标。

源码选 Q20.DevKit-v1.2.0.tar.gz，独立 Skill 选 Q20.DevKit-skill-v1.2.0.tar.gz。安装目录为 q20-development，调用名为 $q20-development。均需另备 Linux BB10 SDK。先按 SHA256SUMS 校验，再解压到新目录。

可选未签名示例为 PocketTally（计数和归零）、Q20KitCheck（标准模板）、Q20NetCheck（HTTPS HEAD）、Q20HubCheck（本地 Hub 条目）。安装可能替换同 ID 应用。发布 Hub 演示会留下本地账户及消息。操作前须获真机授权。

本版仅做离线构建和测试。真机证据来自 1.0–1.1.1。实际 Hub 打开和返回已成功，来源分类修正后仍待真机正例复验。其他机型、原厂系统及其他越狱版本未验证。
