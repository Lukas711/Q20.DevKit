# Q20.DevKit 1.3.2 · Release verification · 发布验证

[English](#english) · [简体中文](#简体中文)

## English

Baseline is main commit 7706894 with the completed hardware acceptance recorded in [V4](device-v1.3.1.md#english). All device observations retain their original versions. The release contains the validated simulator workflow from [S2](simulator-v1.3.0.md#english).

| Scope | Result |
|---|---|
| DEVICE-VERIFIED (v1.3.1) | V4 covers all four templates on Classic Q20 jailbreak v4, including a physical counter tap and persistence, HTTPS HEAD, actual Hub caller=hub, ordinary in-place updates and all five diagnostic ports closed |
| HOST-TESTED | 39 offline tests including 16 simulator cases; both extracted archives each passed 14 core tests |
| BUILD-VERIFIED | [Eight ARM BARs](build-matrix-v1.3.2.json), both modes for four templates |
| BUILD-VERIFIED | [Eight x86 debug BARs](sim-build-matrix-v1.3.2.json), both modes, manifest, architecture, symbols and hashes checked; ARM records remained valid after x86 builds |
| BUILD-VERIFIED | [Four ordinary examples](examples-v1.3.2.json) with build IDs increased from v1.3.1 |
| SIMULATOR-OBSERVED | Repeated live four-template acceptance on Docker 29.10.2 and Podman 6.2.1 with the verified KVM snapshots. Identity, UI, template behavior, ARM coexistence, restore and stop passed. Deployment seconds (standard/minimal/network/hub): Docker 5.6/5.6/5.6/5.6, Podman 5.6/5.6/5.6/5.7 |
| UNVERIFIED | New 1.3.2 physical tests. The unchanged application templates retain the V4 evidence from 1.3.1 |

The SDK remains BB10 host 10.3.1.12, target 10.3.1.995, Qt 4.8.6 and JRE 1.7.0_51. Only ordinary ARM example packages are distributed; SDK and simulator disk supplied separately.

## 简体中文

基线为 main 的 7706894 提交，真机验收记录见 [V4](device-v1.3.1.md#简体中文)。真机观测保留原始测试版本。本版包含 [S2](simulator-v1.3.0.md#简体中文) 已验证的模拟器开发流程。

| 范围 | 结果 |
|---|---|
| DEVICE-VERIFIED（v1.3.1） | V4 覆盖 Classic Q20 越狱 v4 四模板，包括实际按钮点击与持久化、HTTPS HEAD、真实 Hub caller=hub、普通包覆盖更新以及五个诊断端口关闭 |
| HOST-TESTED | 39 项离线回归（含 16 项模拟器测试），两份解压归档各通过 14 项核心测试 |
| BUILD-VERIFIED | 四种模板两种模式共[八个 ARM BAR](build-matrix-v1.3.2.json) |
| BUILD-VERIFIED | 两种模式共[八个 x86 调试 BAR](sim-build-matrix-v1.3.2.json)，清单、架构、符号、哈希检查通过，x86 构建后 ARM 记录保持有效 |
| BUILD-VERIFIED | [四个普通示例](examples-v1.3.2.json)，buildId 在 v1.3.1 基础上递增 |
| SIMULATOR-OBSERVED | Docker 29.10.2、Podman 6.2.1 分别复用已验证的 KVM 快照，四模板运行、探针身份、界面、功能、ARM 共存、快照恢复和停机均通过。部署耗时（standard/minimal/network/hub，秒）：Docker 5.6/5.6/5.6/5.6，Podman 5.6/5.6/5.6/5.7 |
| UNVERIFIED | v1.3.2 新的真机操作；应用模板实现与 v1.3.1 相同，V4 保留原测试版本 |

SDK 仍为 BB10 host 10.3.1.12、target 10.3.1.995、Qt 4.8.6、JRE 1.7.0_51。本版仅分发普通 ARM 示例，SDK 和模拟器盘由用户自行提供。
