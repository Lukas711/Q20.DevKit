# Q20.DevKit 1.3.0 · Release verification · 发布验证

[English](#english) · [简体中文](#简体中文)

## English

2026-12-20. The release incorporates the simulator workflow and bilingual documentation merged into main. The Linux host used BB10 host 10.3.1.12, target 10.3.1.995, Qt 4.8.6 and JRE 1.7.0_51.

| Scope | Result |
|---|---|
| HOST-TESTED | 36 offline regression cases including 13 simulator cases. PocketTally model test and 14 core tests per extracted archive |
| BUILD-VERIFIED | [Eight ARM BARs](build-matrix-v1.3.0.json), both modes across all four templates |
| BUILD-VERIFIED | [Eight x86 debug BARs](sim-build-matrix-v1.3.0.json), both modes across all four templates. Checked manifest, architecture, ELF, SHA-256, diagnostic marker, license, notice and symbol files. Ordinary ARM test records remained valid after x86 builds |
| BUILD-VERIFIED | Source and portable Skill extracted independently, generated two new projects, rebuilt after edits, and built x86 probes. Each extracted kit passed all 13 simulator cases |
| BUILD-VERIFIED | [Four ordinary examples](examples-v1.3.0.json) with increased build IDs, matching icons and notices |
| SIMULATOR-OBSERVED | [S1](simulator.md#english) records the earlier live BB10 Classic 10.3.1.995 VM tests of the integrated workflow |
| UNVERIFIED | A fresh live VM run on the release host. Docker is absent and the available local disk identifies a different BB10 version. The SDK and x86 builds passed |
| UNVERIFIED | New physical Q20 tests for v1.3.0. Prior hardware observations retain their original versions and the corrected Hub caller label was still unverified at release; later confirmed in [V4](device-v1.3.1.md#english) |

**Follow-up:** [S2](simulator-v1.3.0.md#english) records completed live acceptance on Fedora with Docker and Podman, including a smoke test of the original v1.3.0 archive and a subsequent launcher fix on main.

The source and Skill archives contain simulator/q20sim.py, Dockerfile, pins and tests. Supply an authorized SDK, simulator disk and Docker host. The four distributed examples are unsigned ARM packages. Keep all x86 and probe builds local.

## 简体中文

2026-12-20。本版收录已合并至 main 的模拟器流程与完整双语文档。Linux 主机使用 BB10 host 10.3.1.12、target 10.3.1.995、Qt 4.8.6 和 JRE 1.7.0_51。

| 范围 | 结果 |
|---|---|
| HOST-TESTED | 36 项离线回归，其中 13 项模拟器测试。PocketTally 模型测试和两个解压归档各 14 项核心测试 |
| BUILD-VERIFIED | 四种模板各两种模式共[八个 ARM BAR](build-matrix-v1.3.0.json) |
| BUILD-VERIFIED | 四种模板各两种模式共[八个 x86 调试 BAR](sim-build-matrix-v1.3.0.json)。检查清单、架构、ELF、SHA-256、诊断标记、许可、声明及符号文件。构建 x86 后普通 ARM 包仍通过原产物校验 |
| BUILD-VERIFIED | 分别独立解压源码包与 Skill，生成两个新工程、修改重建并构建 x86 探针。每份解压工具包均通过全部 13 项模拟器用例 |
| BUILD-VERIFIED | [四个普通示例](examples-v1.3.0.json)的 buildId 已递增，图标与声明一致 |
| SIMULATOR-OBSERVED | [S1](simulator.md#简体中文)保存该流程此前在 BB10 Classic 10.3.1.995 虚拟机中的实际观测 |
| UNVERIFIED | 本轮发布主机的虚拟机重新启动验收。本机缺少 Docker，已有本地磁盘标示为其他 BB10 版本。SDK 与 x86 构建已通过 |
| UNVERIFIED | v1.3.0 新的 Q20 真机测试。既有真机记录保留原版本，修正后的 Hub 来源正例在本版发布时尚待复验，后续 [V4](device-v1.3.1.md#简体中文)已确认 |

**后续实测**　[S2](simulator-v1.3.0.md#简体中文)记录已完成的 Fedora Docker、Podman 虚拟机运行验收，包括原始 v1.3.0 归档复验及 main 上的后续启动器修复。

源码与 Skill 归档均包含 simulator/q20sim.py、Dockerfile、pins 和测试。请自行准备有权使用的 SDK、模拟器磁盘与 Docker 主机。发布的四个示例均为未签名 ARM 包。x86 与探针构建仅保留本机。
