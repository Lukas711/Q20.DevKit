# Changelog · 变更记录

[English](#english) · [简体中文](#简体中文)

## English

### Unreleased

- Clarify bilingual documentation on the completed V4 hardware and S2 simulator results, the independent-agent trial and remaining validation gaps.
- Add opt-in `Q20_SIM_NET=open` (default `restricted`), the `cmd NAME [--card]` probe command passthrough and mode-aware `tests/accept_sim.py network`. Report `net` in `start` and `status`.
- Record [S3](evidence/simulator-v1.3.2.md#english) TCG observations: open cold boot, two successful HTTPS HEAD requests (`HTTP 200 / Qt 0`), a system Hub tap inside the guest (`hub.caller: "hub"`), the `rc=2` install-fallback variant and v1.3.2 re-verification.

### 1.3.2 · 2026-12-21

- Promoted the completed [V4 hardware acceptance](evidence/device-v1.3.1.md#english) into the release: all four templates, actual counter tap and persistence, repeat HTTPS, actual Hub caller=hub and all ordinary updates. Updated both languages and the Skill, rebuilt the distributions and increased the ordinary example build IDs.

### 1.3.1 · 2026-12-20

- Post-release 2026-12-21: completed [V4 physical device acceptance](evidence/device-v1.3.1.md#english) of all four templates, including a positive actual Hub caller=hub, ordinary updates and closed diagnostic ports.

- Fix unnecessary KVM startup delay when the transient VGA Classic marker is missed after menu selection, and record Docker Engine live acceptance.
- Add loopback-only live acceptance for all four templates, and record Fedora KVM results in S2.
- Support an explicit rootless Podman backend on Fedora with correctly labeled bind mounts and matching host UID. Fully qualify the pinned Debian base image name. Doctor reports engineAccess before setup downloads.

### 1.3.0 · 2026-12-20

- Added the optional simulator/q20sim.py pre-check. QEMU in Docker boots BB10 10.3.1 Classic 720 × 720, selects the profile, waits for readiness and manages snapshots. Build generated apps for x86 debug and use loopback probes, input injection, slog2 and gdb.
- Added [setup](docs/simulator.md#english), troubleshooting, [S1](evidence/simulator.md#english) and 12 original offline cases. Fixed doctor on hosts without Docker and added a regression case. Keep x86 packages private. The device evidence remains unchanged.
- Updated both READMEs, guides, evidence, agent instructions, templates and contribution forms in English and Chinese. Clarified first boot, snapshot restore and delivery.

### 1.2.0 · 2026-12-20

- Updated the icon across both READMEs, GitHub preview, Skill and four templates. Checked the 90 × 90 launch and public Hub assets in ordinary and probe builds.
- Standardized Q20.DevKit naming and Skill archive prefix while preserving q20-development. Added independence notices to home pages, distributions and generated projects.
- Adopted MIT and documented external references. Included the notice in generated projects and unsigned BARs.
- Created a standalone repository, bilingual entry points, agent and portable Skill paths. Classified public evidence by version, removing private paths, commit references and process IDs.
- Added contribution forms, offline CI, archive checks and SHA256SUMS. Host checks only. Earlier device records follow.

### 1.1.1 · 2026-12-20

- Recorded real Local demo open and return, counts and card events. Corrected caller classification for exact names and dotted install suffixes. Kept near-match and self-call negative cases.
- Added C++98 caller regression. The label grants no authorization and does not establish message identity.

### 1.1 · 2026-12-20

- Added network and Hub device cases, card event records and identity checks. Restricted diagnostic commands to probes.
- Covered HTTPS HEAD, repeated UDS publication, system routing, conflicting payload rejection and card return. Distinguished system Hub calls from self-tests.
- Added four offline cases and ordinary-build diagnostic isolation checks.

### 1.0 · 2026-12-20

- Consolidated six local projects into Q20 jailbreak v4 scaffolding, ARM packaging and diagnostics.
- Fixed QML assets/ mapping on hardware and checked exports, resources, artifacts and scene readiness.
- Preserved data on updates and separated ordinary packages from probes with temporary keys.
- Added minimal, standard, network and hub, PocketTally, a standalone Skill, evidence index and regressions.

## 简体中文

### 尚未发布

- 修正双语文档中 V4 真机验收、S2 模拟器验收、独立 Agent 试验及剩余验证边界的表述。
- 新增可选 `Q20_SIM_NET=open`（默认 `restricted`）、`cmd NAME [--card]` 探针命令透传以及按网络模式分流的 `tests/accept_sim.py network`；`start` 与 `status` 报告 `net` 模式。
- 补充 [S3](evidence/simulator-v1.3.2.md#简体中文) TCG 观测记录：开放外网冷启动、两次 HTTPS HEAD（`HTTP 200 / Qt 0`）、客体内真实系统 Hub 点击返回（`hub.caller: "hub"`）、首装回退 `rc=2` 变体及基于 v1.3.2 的复测结果。

### 1.3.2 · 2026-12-21

- 正式收录 [V4 真机验收](evidence/device-v1.3.1.md#简体中文)：四种模板、实际计数点击和持久化、两次 HTTPS、真实 Hub caller=hub 及普通包覆盖更新。同步双语说明和 Skill，重新构建分发包并递增普通示例 buildId。

### 1.3.1 · 2026-12-20

- 发布后 2026-12-21：完成四种模板 [V4 真机验收](evidence/device-v1.3.1.md#简体中文)，包括真实 Hub 来源 caller=hub 正例、普通包更新和诊断端口关闭。

- 修复 KVM 发出 Classic 选型后漏读瞬时 VGA 标记造成的等待，补充 Docker Engine 实测。
- 新增四种模板的回环虚拟机验收脚本，S2 记录 Fedora KVM 实测。
- 支持 Fedora rootless Podman 后端，正确设置挂载目录标签并保留宿主 UID。Debian 基础镜像使用完整注册表名称。doctor 检查 engineAccess，setup 在下载前确认容器引擎可用。

### 1.3.0 · 2026-12-20

- 同步中英文首页、指南、证据、Agent、模板和贡献表单，补充首次启动、快照恢复和交付边界。

- 新增可选的模拟器预检流程 simulator/q20sim.py：在 Docker 内的 QEMU 启动 BB10 10.3.1 Classic 720 × 720 模拟器，自动选机型、等待就绪、保存和恢复快照，构建模板工程的 x86 调试版并经回环端口使用探针、输入注入、slog2 与 gdb。
- 补充模拟器文档、症状表、S1 观测记录和原有 12 项离线回归。修复无 Docker 时 doctor 异常退出，并增加一项回归。模拟器结果不是设备证据，x86 包不交付。真机证据范围不变。

### 1.2.0 · 2026-12-20

- 使用新项目图标，更新双语首页、GitHub 分享预览、Skill 与四种模板。检查普通版和探针版的 90 × 90 应用图标，以及 Hub 的公开图标资源。

- 统一名称 Q20.DevKit。独立 Skill 压缩包使用项目名前缀，保留 q20-development 调用名。中英文首页、分发包与新工程均附独立项目声明。

- 采用 MIT，补充外部项目参考说明。新工程和未签名 BAR 携带 Q20.DevKit 的许可声明。
- 独立仓库和双语入口，更新 Agent 与可移植 Skill 的使用路径。
- 公开证据按版本分级，去除原项目路径、提交标识与进程号。
- 增加贡献表单、离线 CI、分发包检查与 SHA-256 清单。
- 本轮仅在主机验证。真机证据仍对应下列历史版本。

### 1.1.1 · 2026-12-20

- 补充用户从系统 Hub 打开 Local demo 并返回的真机记录，核对账户、消息数量和卡片事件。
- 修正探针误判来源的问题。识别完整包名和带点分隔安装后缀的形式，保留相近名称和程序内调用的反例。
- 新增 C++98 来源判定回归。诊断标签不参与业务授权或消息身份校验。

### 1.1 · 2026-12-20

- 增加 network 和 hub 的真机用例、卡片事件记录与身份校验。诊断命令仅编入探针包。
- 覆盖真实 HTTPS HEAD、UDS 重复发布、系统路由、冲突载荷拒绝和卡片返回。将真实 Hub 调用来源与程序自测分开记录。
- 增补 4 项离线回归和普通包诊断代码隔离检查。

### 1.0 · 2026-12-20

- 以六个本地仓库为来源，确立 Q20 越狱 v4 专用范围。统一脚手架、ARM 打包与真机诊断。
- 实机纠正 QML 的 assets/ 映射，补入口符号、资源、产物和页面就绪检查。
- 使用保留应用数据的更新路径，分离普通包及带临时访问密钥的开发探针包。
- 提供 minimal、standard、network、hub 四种模板、PocketTally 示例、独立 Skill、证据索引和回归脚本。
