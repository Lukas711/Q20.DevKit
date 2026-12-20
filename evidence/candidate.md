# Q20.DevKit 1.2.0 · Local release checks · 本地发布检查

[English](#english) · [简体中文](#简体中文)

## English

No phone was contacted. [Earlier device observations](source-map.md#english) retain their original versions. These release checks ran on a Linux development host with a preinstalled SDK. This local run excluded hosted Actions and fresh OS installation. For later VM results see [S1](simulator.md#english).

| Scope | Observed result |
|---|---|
| HOST-TESTED | 23 Python regression cases including C++98 caller classification and distribution checks. PocketTally's separate in-memory model test passed |
| BUILD-VERIFIED | BB10 target 10.3.1.995, host 10.3.1.12, Qt 4.8.6 and Java 1.7.0_51. [Eight ARM BARs](build-matrix-v1.2.0.json) across minimal, standard, network and hub |
| HOST-TESTED | Both archives checked against the source inventory. Each extracted kit passed 14 core tests. Standalone Skill metadata passed local validation |
| BUILD-VERIFIED | In separate directories, the full kit generated TapBook and the portable Skill generated PortableCount. Changed the button label in one and added a reset method and QML button in the other. Both ordinary rebuilds advanced from 0.1.0.1 to 0.1.0.2 with changed hashes, matching build and test results, and updated QML in the BAR |
| UNVERIFIED | No 1.2.0 app was installed or run on a phone. Neither the UI changes nor the corrected positive Hub caller label have a new device observation |

The two entry points were exercised by a scripted cold start. No separate agent or first-time user participated in this round. Build stamps and diagnostic keys vary. Compare a BAR to its own build record.

### Ordinary examples

| Example | Package ID | Version |
|---|---|---|
| PocketTally | org.example.pockettally | 0.1.0.4 |
| Q20KitCheck | org.q20devkit.check | 0.1.0.6 |
| Q20NetCheck | org.q20devkit.netcheck | 0.1.0.5 |
| Q20HubCheck | org.q20devkit.hubcheck | 0.1.0.7 |

All eight matrix builds and all four examples contained byte-identical copies of LICENSE and the bilingual disclaimer under native/Q20.DevKit-LICENSE.txt and native/Q20.DevKit-NOTICE.txt. All 12 launch icons and all three Hub public icons matched the 90 × 90 PNG in templates/common. The icon has not been visually checked on a device. These are fresh unsigned builds. They share IDs with earlier examples and can update existing installations. Use SHA256SUMS from the same distribution. The local checks inspect manifest fields, expected members and diagnostic markers. See [Contributing](../CONTRIBUTING.md#english) to reproduce the checks.

## 简体中文

本轮使用预装 SDK 的 Linux 主机，未接触手机。保留[历史真机观测](source-map.md#简体中文)原版本。本地检查不含托管 Actions 和全新系统安装。后续虚拟机流程见 [S1](simulator.md#简体中文)。

| 范围 | 实测结果 |
|---|---|
| HOST-TESTED | 23 项 Python 回归通过，含 C++98 调用方分类和分发检查。PocketTally 内存模型另测通过 |
| BUILD-VERIFIED | BB10 target 10.3.1.995、host 10.3.1.12、Qt 4.8.6、Java 1.7.0_51。minimal、standard、network、hub 共[八个 ARM 包](build-matrix-v1.2.0.json) |
| HOST-TESTED | 两个归档与源码清单一致，解压后各通过 14 项核心测试。独立 Skill 元数据本地验证通过 |
| BUILD-VERIFIED | 在不同目录分别用完整包生成 TapBook、用独立 Skill 生成 PortableCount。一个改按钮文字，另一个添加归零方法和 QML 按钮。普通包从 0.1.0.1 递增至 0.1.0.2，哈希变化，build 和 test 一致，BAR 内 QML 已更新 |
| UNVERIFIED | 未安装或运行 1.2.0 真机应用。界面变化和修正后的 Hub 来源正例均无本轮真机记录 |

两个入口均由脚本从零运行，未安排独立 Agent 或首次使用者参与。构建标记和探针密钥会变化，应对照每个 BAR 自己的构建记录。

### 普通示例

| 示例 | 包 ID | 版本 |
|---|---|---|
| PocketTally | org.example.pockettally | 0.1.0.4 |
| Q20KitCheck | org.q20devkit.check | 0.1.0.6 |
| Q20NetCheck | org.q20devkit.netcheck | 0.1.0.5 |
| Q20HubCheck | org.q20devkit.hubcheck | 0.1.0.7 |

八个矩阵包与四个示例的 native/Q20.DevKit-LICENSE.txt 和 native/Q20.DevKit-NOTICE.txt 与原许可、双语声明逐字节一致。12 个启动图标与 3 个 Hub 公开图标均匹配 templates/common 下的 90 × 90 PNG，真机视觉效果未验。新未签名包与旧示例 ID 相同，可覆盖安装。用同次分发的 SHA256SUMS 校验。本地检查覆盖清单字段、文件和诊断标记，复现见[贡献指南](../CONTRIBUTING.md#简体中文)。
