# Q20.DevKit 1.3.1 · Release verification · 发布验证

[English](#english) · [简体中文](#简体中文)

## English

The baseline is the final Docker and Podman acceptance on main, recorded in [S2](simulator-v1.3.0.md#english). This release incorporates the fixes and the live acceptance script. The physical device evidence retains its original versions.

| Scope | Result |
|---|---|
| HOST-TESTED | 39 offline tests, including 16 simulator cases; two extracted archives each passed 14 core tests |
| BUILD-VERIFIED | [Eight ARM BARs](build-matrix-v1.3.1.json) in both modes for all four templates |
| BUILD-VERIFIED | [Eight x86 debug BARs](sim-build-matrix-v1.3.1.json), both modes, separate symbols, manifests and matching digests. ARM test records remained valid after x86 builds |
| BUILD-VERIFIED | [Four ordinary examples](examples-v1.3.1.json) with build IDs increased from v1.3.0 |
| SIMULATOR-OBSERVED | Fresh 1.3.1 release-source tests restored the verified clean snapshots on Docker 29.10.2 and Podman 6.2.1. All four template cases passed on each engine, with probe identity, UI, template behavior, ARM coexistence, snapshot restore and stop checked. Deployment seconds (standard/minimal/network/hub): Docker 5.5/5.6/5.6/5.6, Podman 5.6/5.6/5.6/6.0 |
| SIMULATOR-OBSERVED | S2 covers the complete cold-boot, snapshot, marker recovery, probe, GDB and four-template observations on Docker and Podman |
| UNVERIFIED at release | Physical tests were performed later; see [V4](device-v1.3.1.md#english) for the 2026-12-21 four-template device acceptance, positive actual Hub caller and ordinary updates |

SDK host 10.3.1.12, target 10.3.1.995, Qt 4.8.6 and JRE 1.7.0_51. The release includes both container backends and only ordinary ARM BAR examples. SDKs and VM disks remain external.

## 简体中文

本版基线为 main 上已完成的 Docker、Podman 验收，记录见 [S2](simulator-v1.3.0.md#简体中文)。本版收录修复和运行验收脚本。真机证据保留原有版本。

| 范围 | 结果 |
|---|---|
| HOST-TESTED | 39 项离线回归，其中 16 项模拟器单测；两份解压归档各通过 14 项核心测试 |
| BUILD-VERIFIED | 四种模板两种模式共[八个 ARM BAR](build-matrix-v1.3.1.json) |
| BUILD-VERIFIED | 两种模式共[八个 x86 调试 BAR](sim-build-matrix-v1.3.1.json)，独立符号文件、清单和哈希匹配；x86 构建后 ARM 产物仍通过原校验 |
| BUILD-VERIFIED | [四个普通示例](examples-v1.3.1.json)，buildId 在 v1.3.0 基础上递增 |
| SIMULATOR-OBSERVED | 使用 1.3.1 发布源码在 Docker 29.10.2、Podman 6.2.1 各恢复已验的干净快照。两种后端四类模板均通过，覆盖探针身份、界面、功能、ARM 共存、快照恢复和关闭。部署耗时（standard/minimal/network/hub，秒）：Docker 5.5/5.6/5.6/5.6，Podman 5.6/5.6/5.6/6.0 |
| SIMULATOR-OBSERVED | S2 记录 Docker、Podman 完整冷启动、快照、标记恢复、探针、GDB 及模板观测 |
| 发布时 UNVERIFIED | 2026-12-21 已完成后续 [V4](device-v1.3.1.md#简体中文) 四模板真机验收、真实 Hub 来源正例及普通包更新 |

SDK host 10.3.1.12、target 10.3.1.995、Qt 4.8.6 和 JRE 1.7.0_51。本版包含两种容器后端，仅发布普通 ARM BAR 示例。SDK 与虚拟机盘由用户自行准备。
