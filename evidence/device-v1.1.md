# 1.1 / 1.1.1 · Device tests · 真机验收 · 2026-12-20

[English](#english) · [简体中文](#简体中文)

## English

On the authorized Classic Q20 jailbreak v4, each app used increasing builds with one ID and no uninstall. Checks used only these projects and their own state. [Procedure](../docs/acceptance.md#english) · [Eight builds](build-matrix-v1.1.json)

### V2 · network

Q20NetCheck (org.q20devkit.netcheck) probe 0.1.0.1 matched ID and stamp. The scene showed 等待请求 and 检查 example.org. Emitting clicked ran QML check() and two real HTTPS HEAD requests to https://example.org/ with verification enabled. Distinct completion sequences and visible labels confirmed the following.

| Request in process | System roots | Preparation | Total | Status and label |
|---|---:|---:|---:|---|
| 1 | 125 | 4724 ms | 4985 ms | HTTP 200 / Qt 0 |
| 2 | 125 | 2 ms | 58 ms | HTTP 200 / Qt 0 |

DEVICE-VERIFIED. Request two reused the manager and roots. Ordinary 0.1.0.2 ran after update and port 9177 refused connections. Offline, timeout, bad certificates, physical taps and body downloads were untested.

### V3 · hub

Q20HubCheck (org.q20devkit.hubcheck) probe 0.1.0.1 owned an isolated account and fixed sourceId. It showed 本地演示 and 创建 Hub 测试账户和条目. Two clicked events advanced hub.published from 0 to 1 and 2 with the same ID. UDS init, client, account, view, update and item all returned 0, even the first update. Counts required a visual check.

The real Invocation broker selected the card three times by pim URI and MIME without an explicit target. The test app initiated all three. Each had broker=0 and closed=1. received advanced from 1 to 3, ending with pooled=1.

| Payload | matched | Visible result |
|---|---:|---|
| Matching account and item | 1 | 已打开本地测试条目 (opened) |
| userData conflicts with sourceId | 0 | 未匹配测试条目 (rejected) |
| Correct again | 1 | 已打开本地测试条目 (opened) |

#### Real Hub interaction · DEVICE-VERIFIED

The user saw one account and one Local demo, opened it normally, returned to Hub and switched back to the main app. No external message or other account was accessed. These two reviews used the same build.

| Stage | received | action | pim | matched | done | pooled | caller |
|---|---:|---|---:|---:|---:|---:|---|
| After three self-tests | 3 | bb.action.VIEW | 1 | 1 | 1 | 1 | other |
| After user opened from Hub | 4 | bb.action.VIEW | 1 | 1 | 1 | 1 | other |

Manual confirmation and event four verified entry, match, return and pooling. The old caller assertion failed. Only the category survived, so the full installId cannot be recovered.

#### Caller classification fix

A dotted installation suffix reproduced the old exact-match failure. In 1.1.1 HubCaller.hpp accepts a bare package or nonempty dotted suffix and rejects empty suffixes, near matches and self-tests. Updated probe 0.1.0.3 repeated two publications and accepted, rejected and accepted three routed cases with closed=1 and caller=other.

C++98 regression passed. The corrected phone review ended at received=3 with only self-tests. **A positive caller=hub had not been repeated at that time.** The later [V4 device acceptance](device-v1.3.1.md#english) confirmed it on v1.3.1. The original fourth event remains a diagnostic failure despite successful user interaction.

#### Ordinary update

Ordinary 0.1.0.4 with matching source fingerprint ran on launch and status. Ports 9178 and 9179 returned ECONNREFUSED. The account, message and app remained. No independent ordinary version readback or repeat tap. Intermediate 0.1.0.2 was never installed.

### Artifacts

| Template | Mode | Version | Host SHA-256 |
|---|---|---|---|
| network | probe | 0.1.0.1 | cefb09be51713ca0409fe031bb12742b30c1fb7d4117b08c03ff6f5a83898441 |
| network | ordinary | 0.1.0.2 | b5a327ad814ca0d07404848961b3c2f1c9adf53fd10b0af954ca80c7fd493c93 |
| hub | probe | 0.1.0.1 | f5ed27062882cb11f8534f46de77dd3f6c0ca5fe75b73a727fa78b32e2429509 |
| hub | ordinary | 0.1.0.2 | b01a8d5dae0c82bd652007034b79ff9cd60cdec7eb671161152783fe9ed6fa19 |
| hub | fixed probe | 0.1.0.3 | 144657462c6727700c4a13dec75c23a7f17b191206b92c980635bcc4f36c4ed5 |
| hub | fixed ordinary | 0.1.0.4 | 57c512f3c9463ebbde82871b2c109b6c8a6990cc6b820b646003578a77b24005 |

All 14 offline cases passed in 1.1.1. The [fixed matrix](build-matrix-v1.1.1.json) covered both modes for all four templates. Only network and hub probes had demo.click. Their ordinary builds excluded probe routes. Ordinary version numbers come from the host manifest.

## 简体中文

用户指定的 Classic Q20 越狱 v4。开发包与普通包使用同一 ID 递增构建，不卸载。对两个应用的检测只使用本次独立工程和应用自身的状态。[复验流程](../docs/acceptance.md#简体中文) · [四模板八包构建矩阵](build-matrix-v1.1.json)

### V2 · network

Q20NetCheck，org.q20devkit.netcheck。探针 0.1.0.1 的 ID 和构建标记匹配，场景显示“等待请求”和“检查 example.org”。通过诊断命令发出按钮 clicked，QML 调用真实 check()。连续两次向 https://example.org/ 发 HEAD，未关闭证书校验。结果来自两个不同的完成序号和可见标签。

| 当前进程内请求 | 系统根数量 | 准备耗时 | 总耗时 | 状态与标签 |
|---|---:|---:|---:|---|
| 1 | 125 | 4724 ms | 4985 ms | HTTP 200 / Qt 0 |
| 2 | 125 | 2 ms | 58 ms | HTTP 200 / Qt 0 |

DEVICE-VERIFIED。第二轮沿用进程内网络管理器和根集合。普通包 0.1.0.2 覆盖后运行检查通过，9177 拒绝连接。未模拟断网、超时、错误证书、实际手指点击或响应体下载。

### V3 · hub

Q20HubCheck，org.q20devkit.hubcheck，探针 0.1.0.1。独立账户和固定 sourceId 为本应用所有。真机主应用界面显示“本地演示”和“创建 Hub 测试账户和条目”。

- 两次发出发布按钮的 clicked 信号，hub.published 从 0 变为 1、2。uds.init、client、account、view、update、item 均返回 0。第二次仍使用同一 ID。首次调用更新接口也返回 0，这个结果本身无法证明用户看到的条目数量。
- 真实系统 Invocation broker 在未显式指定 target 的情况下，按 pim URI 和 MIME 三次选择本应用卡片。调用方为测试应用。各轮均有 broker=0、closed=1。三次事件的 received 依次为 1、2、3，末轮完成后 pooled=1。

| 测试数据 | matched | 卡片文字 |
|---|---:|---|
| 账户和条目匹配 | 1 | 已打开本地测试条目 |
| userData 与 sourceId 冲突 | 0 | 未匹配测试条目 |
| 再次传入正确值 | 1 | 已打开本地测试条目 |

#### 系统 Hub 真实操作 · DEVICE-VERIFIED

用户在设备上确认侧栏只有一个 Q20HubCheck 账户，列表有一条 Local demo，默认点击能打开，返回 Hub 后切回主应用。没有发送外部消息或读取其他账户。下表是 0.1.0.1 同一构建上两次 review 的脱敏结果。

| 阶段 | received | action | pim | matched | done | pooled | caller |
|---|---:|---|---:|---:|---:|---:|---|
| 程序内三轮完成后 | 3 | bb.action.VIEW | 1 | 1 | 1 | 1 | other |
| 用户从系统 Hub 打开后 | 4 | bb.action.VIEW | 1 | 1 | 1 | 1 | other |

**功能与诊断分开判定。** 人工操作与第 4 次事件证明系统入口、条目匹配、返回和回池成功。旧版 review 的来源检查失败。旧探针只保留了类别，不能从第 4 条记录还原完整 installId。

#### 来源判断修复

历史 Q20 日志中的来源有安装后缀。提取旧的精确比较逻辑后，用带后缀样例复现了误判。1.1.1 的 HubCaller.hpp 接受裸包名及点分隔的非空后缀，拒绝空后缀、相近名称和自测应用。0.1.0.3 探针覆盖后重新发布两次，三轮系统路由结果依然为接受、拒绝、接受，均返回 closed=1，自测来源仍为 other。

**验证边界**。来源逻辑通过 C++98 回归，程序内调用在设备上仍被正确归为 other。修复版最后一次 review 记录 received=3，仅包含三次程序内请求。当时修复后的 caller=hub 真机正例未复验，不能将旧版第 4 条记录改写为自动通过。后续 [V4 真机验收](device-v1.3.1.md#简体中文)已在 v1.3.1 上确认正例。此前的用户操作已完成模板功能验收。

#### 普通版收尾

同一源码指纹的 Q20HubCheck 0.1.0.4 普通包已覆盖安装。启动和再次 status 均为运行中，9178 主应用与 9179 卡片端口均返回 ECONNREFUSED。未卸载应用或清除测试账户及条目。普通版无探针，未独立读回版本或重复点击。0.1.0.2 为中间构建，未在手机上安装。

### 产物

| 模板 | 模式 | 版本 | 主机 SHA-256 |
|---|---|---|---|
| network | 探针 | 0.1.0.1 | cefb09be51713ca0409fe031bb12742b30c1fb7d4117b08c03ff6f5a83898441 |
| network | 普通 | 0.1.0.2 | b5a327ad814ca0d07404848961b3c2f1c9adf53fd10b0af954ca80c7fd493c93 |
| hub | 探针 | 0.1.0.1 | f5ed27062882cb11f8534f46de77dd3f6c0ca5fe75b73a727fa78b32e2429509 |
| hub | 普通 | 0.1.0.2 | b01a8d5dae0c82bd652007034b79ff9cd60cdec7eb671161152783fe9ed6fa19 |
| hub | 修复后探针 | 0.1.0.3 | 144657462c6727700c4a13dec75c23a7f17b191206b92c980635bcc4f36c4ed5 |
| hub | 修复后普通 | 0.1.0.4 | 57c512f3c9463ebbde82871b2c109b6c8a6990cc6b820b646003578a77b24005 |

1.1.1 的 14 项离线用例通过。[修复后构建矩阵](build-matrix-v1.1.1.json)。四种模板各两种模式完成编译和产物检查，确认仅 network、hub 的探针构建含 demo.click，两个普通包没有探针路由。覆盖安装后普通包的版本以主机 Manifest 为准。
