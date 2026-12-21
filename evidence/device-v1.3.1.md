# V4 · Q20.DevKit v1.3.1 hardware acceptance · 真机验收

[English](#english) · [简体中文](#简体中文)

## English

2026-12-21. Owner-confirmed BlackBerry Classic Q20, jailbreak v4. Baseline was the exact v1.3.1 tag (7360261). Four independent projects were generated from the original templates. The tests used synthetic data and did not uninstall existing applications or accounts. Host SDK target 10.3.1.995, host 10.3.1.12, Qt 4.8.6, JRE 1.7.0_51.

### Four templates · DEVICE-VERIFIED

| Template | Independent test app | Observed result |
|---|---|---|
| minimal | Q20V131Minimal | Probe 0.1.0.1 installed and ran, identity and stamp matched, page ready and UI tree showed the Chinese greeting and 720 × 720 Container |
| standard | Q20V131Standard | Probe started at count 0. Owner physically tapped the native increment button once; probe UI read count 1. Terminated and relaunched the test process; same stamp and count 1 persisted |
| network | Q20V131Net | Probe executed two actual HTTPS HEAD requests to example.org through the demo button path, 125 system roots, HTTP 200 and Qt 0 twice with matching UI labels |
| hub | Q20V131Hub | Probe published its own test account and item twice, UDS results 0. Three programmatic broker/card invocations accepted, rejected and accepted the synthetic payload, with expected UI, caller=other, broker=0 and closed=1 |

Network timings in the same process:

| Request | Roots | Preparation | Total | Result |
|---|---:|---:|---:|---|
| 1 | 125 | 4876 ms | 5129 ms | HTTP 200 / Qt 0 |
| 2 | 125 | 0 ms | 43 ms | HTTP 200 / Qt 0 |

### Actual system Hub caller · DEVICE-VERIFIED

Before the actual interaction, the main application's review journal was read and retained for the same probe build. The owner then opened the system Hub sidebar, confirmed one Q20V131Hub account with exactly one Local demo message, opened the test entry normally, confirmed the card worked and returned to Hub, then switched back to the main app. No rebuild, redeploy or repeat programmatic invocation occurred between reads.

| Stage | received | caller | action | pim | matched | done | pooled |
|---|---:|---|---|---:|---:|---:|---:|
| After three programmatic invocations | 3 | other | bb.action.VIEW | 1 | 1 | 1 | 1 |
| After actual system Hub open and return | 4 | hub | bb.action.VIEW | 1 | 1 | 1 | 1 |

The original tests/accept_demo.py review also passed. This is a positive device retest of the [1.1.1 caller classification fix](device-v1.1.md#english), with the diagnostic caller label confirmed on the fourth event. No raw invocation payload or install ID was collected. The label is diagnostic only; item matching and authorization remain separate. No code fix was required.

### Ordinary package handoff · DEVICE-VERIFIED

Built 0.1.0.2 ordinary packages from the same app source fingerprints and installed them over the four 0.1.0.1 probes with matching IDs. All four launched and subsequent status queries returned running=true. TCP connection to each diagnostic port (9371, 9372, 9373, 9374 and Hub card port 9375) returned ECONNREFUSED. On standard, persistence was verified on the probe process restart; ordinary builds have no probe readback, so their post-update UI and package version were not independently read from the phone. No apps were uninstalled, and no Hub accounts or entries were deleted.

### Artifacts

| Template | Mode | Version | Host SHA-256 |
|---|---|---|---|
| minimal | probe | 0.1.0.1 | e6ea332a15a56d39628b843063679e15bbcaebc5d9eb5a1e881fba0b32b030bd |
| minimal | ordinary | 0.1.0.2 | 29b79ca523ebe664b7c30205d2d2a9f66d4af76be30e9bf3e70ca969698f59ee |
| standard | probe | 0.1.0.1 | 907b3dfe93b299ea495a9f049d758eb53966e5a1be192e6d5704bf76e41fc6a7 |
| standard | ordinary | 0.1.0.2 | a4a2687782da5f0e706ca31c828b8d27b1faad85ae5f32a5141a60189385668b |
| network | probe | 0.1.0.1 | 4b27ea9cab36fcc4093c19d87d28572653a073f1fe334dbdca931fb89f9705b2 |
| network | ordinary | 0.1.0.2 | 439e2af606ca8b2ac2ade0b3c089f745e9c9a5ac052620bed3465dacb9dcee5e |
| hub | probe | 0.1.0.1 | bf1bc02a29b173f7f4879a4a9ae9c1a570e9dc100233aa8426206b756a25d12b |
| hub | ordinary | 0.1.0.2 | 0f590561d17ac0ff0ec64afb7a0ce7e936de789578273980df5d96f0641a9a29 |


Physical input beyond the one confirmed button tap, persistence across full OS reboot, other HTTPS servers, physical trackpad, actual Hub actions outside this local demo, other models, stock OS and other jailbreak versions remain outside these observations. The evidence is distinct from S1/S2 simulator results.

## 简体中文

2026-12-21。所有者确认设备为 BlackBerry Classic Q20 越狱 v4，基线为确切的 v1.3.1 标签（7360261）。从原始模板生成四个独立工程，使用合成数据，未卸载已有应用或账户。主机 SDK target 10.3.1.995、host 10.3.1.12、Qt 4.8.6、JRE 1.7.0_51。

### 四种模板 · DEVICE-VERIFIED

| 模板 | 独立测试应用 | 实际观测 |
|---|---|---|
| minimal | Q20V131Minimal | 探针 0.1.0.1 安装启动，应用 ID 和构建标记匹配，页面 ready，界面树显示中文问候语及 720 × 720 Container |
| standard | Q20V131Standard | 探针启动时计数 0，用户实际点击一次原生加一按钮，探针读到次数 1。终止该测试进程并重新启动，构建标记匹配，次数仍为 1 |
| network | Q20V131Net | 探针通过演示按钮路径向 example.org 执行两次真实 HTTPS HEAD，125 张系统根证书，两次 HTTP 200、Qt 0，界面标签匹配 |
| hub | Q20V131Hub | 探针两次发布独立账户和消息，UDS 返回值均为 0。三轮程序内 broker/卡片调用分别接受、拒绝、接受合成载荷，界面符合预期，每次 caller=other、broker=0、closed=1 |

同一进程内网络请求耗时：

| 请求 | 根证书数 | 准备耗时 | 总耗时 | 结果 |
|---|---:|---:|---:|---|
| 1 | 125 | 4876 ms | 5129 ms | HTTP 200 / Qt 0 |
| 2 | 125 | 0 ms | 43 ms | HTTP 200 / Qt 0 |

### 真实系统 Hub 调用来源 · DEVICE-VERIFIED

实际操作前，先在同一个探针构建中读取并保留主应用的 review 事件基线。随后用户从系统 Hub 侧栏进入，确认只有一个 Q20V131Hub 账户及一条 Local demo，实际点击正常打开卡片并返回 Hub，再切回主应用。两次读取之间未重建、重新部署或再次执行程序内调用。

| 阶段 | received | caller | action | pim | matched | done | pooled |
|---|---:|---|---|---:|---:|---:|---:|
| 三轮程序内调用后 | 3 | other | bb.action.VIEW | 1 | 1 | 1 | 1 |
| 实际系统 Hub 打开并返回后 | 4 | hub | bb.action.VIEW | 1 | 1 | 1 | 1 |

原有 tests/accept_demo.py review 也通过。第 4 条实际事件为 [1.1.1 来源分类修复](device-v1.1.md#简体中文)的真机正例证据。未采集原始调用载荷或 install ID。来源标签仅用于诊断，条目匹配和授权独立判断。本轮无需修改分类实现。

### 普通包收尾 · DEVICE-VERIFIED

以相同应用源码指纹构建四个 0.1.0.2 普通包，同 ID 覆盖 0.1.0.1 探针包。四个应用均成功启动，随后 status 查询 running=true。五个诊断端口（9371、9372、9373、9374、Hub 卡片端口 9375）均返回 ECONNREFUSED。standard 的进程重启持久化已在探针版验证；普通版无探针，未在设备独立读回覆盖后的界面或实际版本。未卸载应用，未删除 Hub 账户或条目。

### 产物

| 模板 | 模式 | 版本 | 主机 SHA-256 |
|---|---|---|---|
| minimal | 探针 | 0.1.0.1 | e6ea332a15a56d39628b843063679e15bbcaebc5d9eb5a1e881fba0b32b030bd |
| minimal | 普通 | 0.1.0.2 | 29b79ca523ebe664b7c30205d2d2a9f66d4af76be30e9bf3e70ca969698f59ee |
| standard | 探针 | 0.1.0.1 | 907b3dfe93b299ea495a9f049d758eb53966e5a1be192e6d5704bf76e41fc6a7 |
| standard | 普通 | 0.1.0.2 | a4a2687782da5f0e706ca31c828b8d27b1faad85ae5f32a5141a60189385668b |
| network | 探针 | 0.1.0.1 | 4b27ea9cab36fcc4093c19d87d28572653a073f1fe334dbdca931fb89f9705b2 |
| network | 普通 | 0.1.0.2 | 439e2af606ca8b2ac2ade0b3c089f745e9c9a5ac052620bed3465dacb9dcee5e |
| hub | 探针 | 0.1.0.1 | bf1bc02a29b173f7f4879a4a9ae9c1a570e9dc100233aa8426206b756a25d12b |
| hub | 普通 | 0.1.0.2 | 0f590561d17ac0ff0ec64afb7a0ce7e936de789578273980df5d96f0641a9a29 |


本次仅覆盖一次实际按钮点击的物理输入、应用进程重启（不含整机重启）、示例 HTTPS 目标、合成 Hub 条目及本地卡片。其他物理按键和触控板、其他服务器、实际 Hub 的其他动作、其他机型、原厂系统及其他越狱版本不在本记录范围内。S1、S2 模拟器观测独立记录。
