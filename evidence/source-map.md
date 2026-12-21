# Evidence and scope · 验证范围与证据索引

[English](#english) · [简体中文](#简体中文)

## English

The owner confirmed Classic Q20 jailbreak v4. No system partition was read. Preserve each result's original version and conditions.

| Level | Meaning |
|---|---|
| DEVICE-VERIFIED | Observed on the specified model and jailbreak |
| BUILD-VERIFIED | Compiled, packaged and inspected with the real SDK |
| HOST-TESTED | Host logic or tooling, including mocked replies |
| SIMULATOR-OBSERVED | BB10 10.3.1.995 x86 guest only. Separate from DEVICE-VERIFIED |
| HISTORICAL | Earlier project observations under potentially different conditions |
| UNVERIFIED | No matching test |

FAILED marks a negative control. SUPERSEDED marks advice replaced by later evidence.

### Direct observations

| ID | Version and scope |
|---|---|
| V1 | [1.0 standard](validation-report.md#english) exported entry, QML path correction, Chinese UI tree and in-place update |
| V2 | [1.1 network](device-v1.1.md#english) two successful HTTPS HEAD requests |
| V3 | [1.1 hub](device-v1.1.md#english) repeat publication left one account and one message. User opened and returned from Hub. Positive 1.1.1 caller classification was unverified at that time; see V4 |
| V4 | [1.3.1 hardware acceptance](device-v1.3.1.md#english) all four templates, actual Hub caller positive, ordinary updates and closed diagnostic ports |
| H1 | [1.2.0 release checks](candidate.md#english) local builds, regression and distribution |
| H2 | [1.3.0 release checks](release-v1.3.0.md#english) repeat host tests, ARM and x86 builds, archives and examples |
| H3 | [1.3.1 release checks](release-v1.3.1.md#english) repeat builds, distributions and Docker/Podman VM acceptance |
| H4 | [1.3.2 release checks](release-v1.3.2.md#english) refreshed builds, distributions, VM regression and incorporated V4 hardware evidence |
| S1 | [Simulator workflow (included in 1.3.0)](simulator.md#english) Classic 720 × 720 x86 probes, injected input, snapshots and failure cases |
| S2 | [1.3.0 live simulator acceptance](simulator-v1.3.0.md#english) Fedora Docker and Podman KVM, template and snapshot tests |
| S3 | [Open guest networking and Hub tap (unreleased)](simulator-v1.3.2.md#english) open guest networking, HTTPS HEAD and system Hub tap in the TCG simulator |

### Historical observations

The original projects are not required. D covers tooling, P probes, B video, T terminal, A audio and C messaging.

| ID | Scope and limits |
|---|---|
| D1 | SDK paths, dialect, simulator and sandbox. V1 superseded the QML path |
| D2 | Legacy deployment receipts and BAR Installer. Uninstall-first is superseded |
| D3 | Layout, focus and signals. A font crash cannot be generalized |
| D4 | Live language change worked. Reverse translation risks altering user content |
| P1 | Exported main, Application order, screenshot permission and layout warm-up. Fourteen earlier passes cover only that probe |
| B1 | TLS, endpoint checks, video surface and Back. The 480p ceiling was revised. Site formats are service specific |
| B2 | Missing slots, cleanup, incremental rendering and host-tested lists |
| T1 | IME commit versus polling. Other TextArea implementations may emit signals |
| T2 | Settings paths, certificate caching, long polling and background suspension. See A2 permissions |
| T3 | Retired custom rendering, retained logic tests and build-specific timing |
| A1 | Keys, focus paths, scrolling and deduplication |
| A2 | FM failure, audio buffering, cache, downloads and refresh. LRU overflow and offline failures lack full hardware coverage |
| C1 | UDS, actual launch, pooling and in-place updates. Action order corrected later |
| C2 | Registration recovery, permissions, physical alerts and app-owned reply card |
| C3 | Input coexistence, serialized sending, switching and deduplication. Android is unnecessary |

### Add a record

Record model, OS, jailbreak, date, app version, actions, expected and actual results, failures, fixes and reruns. Omit identifiers, messages, credentials, host paths and private repo information. Update the topic, troubleshooting and regression tests.

## 简体中文

BlackBerry Classic Q20 越狱 v4 由设备所有者确认。没有读取系统分区。下列结论只适用于记录中的测试条件。

| 等级 | 使用条件 |
|---|---|
| DEVICE-VERIFIED | 指定机型和越狱版本上实际观测的行为 |
| BUILD-VERIFIED | 真实 SDK 完成编译、BAR 打包和产物检查 |
| HOST-TESTED | 开发主机运行的逻辑或工具测试，包括模拟响应 |
| SIMULATOR-OBSERVED | BB10 10.3.1.995 x86 模拟器中的观测。不是设备证据，不能替代 DEVICE-VERIFIED |
| HISTORICAL | 旧项目的实现或实验记录，系统版本或测试条件可能不同 |
| UNVERIFIED | 尚无对应条件下的验证 |

FAILED 标出失败对照。SUPERSEDED 标出已被后续证据取代的做法。每个结论保留原来的版本和验证范围。

### 直接证据

| 编号 | 版本与结果 |
|---|---|
| V1 | [1.0 · standard](validation-report.md#简体中文) 入口导出、QML 路径纠错、中文场景树和覆盖安装 |
| V2 | [1.1 · network](device-v1.1.md#简体中文) 两次 HTTPS HEAD 成功 |
| V3 | [1.1 · hub](device-v1.1.md#简体中文) 重复发布后一个账户一条消息，用户从 Hub 打开并返回。1.1.1 修正调用来源分类，当时尚无正例，后续见 V4 |
| V4 | [1.3.1 真机验收](device-v1.3.1.md#简体中文) 四种模板、实际 Hub 来源正例及普通包更新和端口关闭 |
| H1 | [1.2.0 · 发布验证](candidate.md#简体中文) 本地构建、回归与分发验证 |
| H2 | [1.3.0 发布验证](release-v1.3.0.md#简体中文) 主机回归、ARM 与 x86 构建、归档和示例 |
| H3 | [1.3.1 发布验证](release-v1.3.1.md#简体中文) 构建、分发与 Docker/Podman 运行验收 |
| H4 | [1.3.2 发布验证](release-v1.3.2.md#简体中文) 构建、分发和虚拟机回归及纳入 V4 真机证据 |
| S1 | [1.3.0 收录 · 模拟器](simulator.md#简体中文) 模板的 x86 调试版在 Classic 720×720 模拟器运行，含探针、输入注入、快照与失败对照 |
| S2 | [1.3.0 虚拟机运行验收](simulator-v1.3.0.md#简体中文) Fedora Docker 与 Podman KVM、模板和快照实测 |
| S3 | [开放客体外网与 Hub 点击（未发布）](simulator-v1.3.2.md#简体中文) TCG 模拟器内的开放客体外网、HTTPS HEAD 与真实系统 Hub 点击返回 |

### HISTORICAL · 历史经验

D 为工具链，P 为探针，B 为视频应用，T 为终端，A 为音频应用，C 为消息集成。编号用于查阅专题，开发无需访问原工程。

| 编号 | 适用条件或限制 |
|---|---|
| D1 | SDK 路径、方言、模拟器边界与沙箱。旧脚手架的 QML 目标路径被 V1 取代 |
| D2 | 旧部署回执和 BAR Installer。默认先卸载 SUPERSEDED |
| D3 | 布局、焦点与信号陷阱。没有把历史字体崩溃推广到所有 API |
| D4 | 原位切换通过，反向匹配用户内容仍有风险 |
| P1 | 导出 main、Application 时序、截图授权、布局预热。历史记录 14 项通过，不能替代本次模板测试 |
| B1 | TLS、接口判定、视频窗口、返回键。早期 480p 上限已修订，网站格式不构成系统限制 |
| B2 | 槽漏声明、重建清理、分批渲染和可在主机测试的列表逻辑 |
| T1 | 输入法提交与轮询对照，不能推出所有 TextArea 都不发信号 |
| T2 | 默认设置路径、证书缓存、长轮询和后台冻结。后台结论需结合 A2 的权限条件 |
| T3 | 自绘方案退役，保留逻辑测试。性能数字仅指特定构建 |
| A1 | 物理键、焦点路径、滚动与去重 |
| A2 | FM FAILED、音频缓冲、磁盘缓存、下载和按需刷新。LRU 超预算、离线断网未全部上机复验 |
| C1 | UDS、真实入口、池化与不卸载更新。早期上下文动作顺序已修正 |
| C2 | 注册恢复、权限和物理提醒、应用自身回复卡片 |
| C3 | 输入共存、串行发送、连接切换与去重。Android 端不是 Q20 开发依赖 |

### 新增记录

记录机型、系统和越狱版本、日期、应用版本、测试动作、预期、实际、失败对照、修复和重测。去掉设备标识、消息内容、凭据、本机路径及私有仓库信息。同步更新对应专题、症状表与回归测试。
