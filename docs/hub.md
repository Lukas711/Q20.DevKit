# Hub integration · 账户、Invocation、Card 与通知

[English](#english) · [简体中文](#简体中文)

## English

Use [acceptance](acceptance.md#english) for reproduction. [S1](../evidence/simulator.md#english) observed startup and initial UI of this template. [S2](../evidence/simulator-v1.3.0.md#english) additionally verified repeat synthetic publication and three broker/card cases in the guest. [V4](../evidence/device-v1.3.1.md#english) verified a real system Hub open and return with `caller=hub` on Q20 jailbreak v4. Repeat the physical check for new Hub integrations.

### Define success

Use bb::platform::Notification for sound or vibration. Use UDS for Hub accounts, items, read state and actions. Separate real Hub taps, in-app invocations and reuse of the system editor. C1 verified an app-owned native card opened from the Hub. System editor reuse remains unverified.

templates/hub supplies a local account, one stable item and a VIEW card. Publishing leaves a persistent account and entry without automatic deletion. Obtain consent for that write. The template sends no messages, operates no real accounts and implements no reply, read, delete or background service.

On Q20 v4, [V3](../evidence/device-v1.1.md#english) confirmed one account, one Local demo, open and return after publishing twice. [V4](../evidence/device-v1.3.1.md#english) later confirmed the real system Hub caller=hub on v1.3.1 after three programmatic calls with caller=other. The caller label is diagnostic only. See [caller retest](acceptance.md#english).

### Implementation and checks (C1, C2, V3)

1. Use a unique lowercase app ID. Declare system `_sys_manage_pimdomain_external_accounts` and ordinary `_sys_access_pim_unified`. Link -lunifieddatasourcec, -lbbsystem, -lbbdata and -lbb. Map a public icon to assets/hub.png and register app/public/assets separately from private images.
2. Match target, MIME, action and URI filters. Use card.previewer, keep a data filter without URI and add a filter like `<property var="uris" value="pim:application/vnd.example.notice"/>` with your MIME. MIME alone once enabled long press while default tap gave NoTarget=1.
3. Call uds_init, uds_register_client and get the service ID. Keep account and sourceId stable. Try uds_account_updated then added on failure. For context actions **register first and update on failure**. Earlier ticket01 guidance was superseded when 89b8683 found successful updates could leave actions invisible after reinstall. Record both codes, errno and recovery status per item.
4. Set account_id, source_id, user_data, MIME, timestamp, counts, context_state and action mask. Update the same ID and count accounts and items after restart. For production serialize blocking UDS calls on a worker and return sequence-tagged results. The demo uses a button slot.
5. Distinguish main app and card by InvokeManager startupMode. Listen for invoked(bb::system::InvokeRequest) and cardPooled(bb::system::CardDoneMessage). VIEW may carry `pim:<mime>:<accountId>:<sourceId>` plus JSON. REPLY can also nest data in attributes.

```json
{"attributes":{"accountid":"123456789012345678","sourceId":"demo-1","userData":"demo-1"}}
```

Keep 64-bit account IDs as strings. Match the current account and an existing item. When present verify messageid and userData. Reject conflicting, approximate or malformed values. For writes also validate caller, current permissions and URI consistency. The synthetic demo only displays match status.

6. Check sendCardDone. A pooled object may be reused. Persist valid drafts, stop timers and clear transient state. Reload the current revision and discard late callbacks. Open A, return, update B externally and reopen to check that A cannot overwrite B.
7. Test from the actual Hub sidebar. A background self-test once produced BadRequest=2. Bring the caller forward. For reply extensions test long press, Chinese IME, newline, cancellation, return location, duplicate submission and receipt. Local acceptance alone cannot establish external delivery.

### Notifications (C2)

Declare post_notification and link -lbbplatform. A prior app used NotificationType::HubOff to avoid duplicate UDS entries. Missing permission caused InvalidRequest=2. After notify succeeds, verify sound and vibration settings and ask the user what happened. Deduplicate by stable event ID during offline catch-up.

### References

Zalo10 informed the MIME and pim URI fix. BlackBerry examples informed notification permissions and editor boundaries. See [references and licenses](../THIRD_PARTY_NOTICES.md#english) and [device observations](../evidence/device-v1.1.md#english).

## 简体中文

[S1](../evidence/simulator.md#简体中文) 确认此模板的启动与初始界面树。[S2](../evidence/simulator-v1.3.0.md#简体中文) 在客体中进一步验证合成数据重复发布、三轮 broker 与卡片调用。[V4](../evidence/device-v1.3.1.md#简体中文) 已在 Q20 越狱 v4 真机验证真实系统 Hub 打开返回及 `caller=hub`。新的 Hub 集成仍需复验真机行为。

复现命令见[模板验收](acceptance.md#简体中文)。

### 先确定验收对象

普通提示音或振动可用 bb::platform::Notification。需要独立 Hub 账户、条目、已读和动作时使用 UDS。Hub 真实点击、应用内模拟调用、系统编辑器复用是三件事。C1 验收的是从系统 Hub 打开应用自己的原生卡片，未证明系统通用编辑器可复用。

模板 hub 提供本地测试账户、一个固定条目和 VIEW 卡片。源码在 templates/hub/。点击发布按钮会建立持久测试账户与条目，未提供自动删除。仅在用户接受该影响并允许写入时使用。模板不发送消息、不代操作真实账户，也没有实现回复、已读、删除或后台服务。

Q20 v4 模板实测见 [V3](../evidence/device-v1.1.md#简体中文)。连续发布两次后，用户在 Hub 确认一个账户、一条 Local demo，打开和返回均成功。[V4](../evidence/device-v1.3.1.md#简体中文)随后在 v1.3.1 真机确认三轮程序内调用 caller=other，实际 Hub 入口 caller=hub。探针的 caller 仅用于区分测试入口，不赋予访问权限。来源格式兼容见 [复验说明](acceptance.md#简体中文)。

### 最短闭环（C1、C2、V3）

1. 设独立小写应用 ID。声明 system 的 _sys_manage_pimdomain_external_accounts 和普通 _sys_access_pim_unified。链接 -lunifieddatasourcec、-lbbsystem、-lbbdata、-lbb。图标 public 资源映射到 assets/hub.png，注册目录为 app/public/assets。普通图片和对外公开资源要分开。
2. target、MIME、动作和 URI 过滤器必须一致。invoke-target 类型 card.previewer。保留不指定 URI 的 data filter，再单列含 `<property var="uris" value="pim:application/vnd.example.notice"/>` 的过滤器，例中的 MIME 应换成本应用的值。只设 MIME 曾让长按路径可用、默认点击 NoTarget=1。
3. uds_init → uds_register_client → 获取服务 ID。使用稳定的本应用账户和 sourceId。账户优先 uds_account_updated，失败才 added。**上下文动作优先 register，失败才 update**。早期 ticket01 建议两者都先更新，后续提交 89b8683 发现重装后 update 成功仍可能看不到动作。生产实现保留两次错误码、errno 和每项恢复状态，不能只靠本地布尔。
4. 条目应写 account_id、source_id、user_data、MIME、时间戳、计数、context_state 与相应的动作掩码。创建与更新同 ID，重启后核对恰有一个账户、一个条目。模板在按钮槽直接执行最小 UDS 演示，生产版宜将可能阻塞的调用串行移至服务线程，按序列号回发结果。
5. InvokeManager 的 startupMode 区分主应用和 Card。监听 invoked(bb::system::InvokeRequest) 与 cardPooled(bb::system::CardDoneMessage)。真实 VIEW 可同时带 `pim:<mime>:<accountId>:<sourceId>` 与 JSON data。真实 REPLY 的 data 也会包在 attributes 内，不能只按纯文本 ID 解析。

```json
{"attributes":{"accountid":"123456789012345678","sourceId":"demo-1","userData":"demo-1"}}
```

示例为合成数据。保持 64 位账户 ID 为字符串，核对当前账户及真实存在的条目。messageid 和 userData 存在时也要逐一匹配。冲突、近似 ID、损坏 JSON 一律拒绝。扩展到写操作还要验证来源、当前权限与 URI 一致性。模板仅展示匹配状态，不把载荷当成授权。

6. 退出用 sendCardDone，检查返回。池化后同一个对象可能再次接收调用。先保存合法草稿，再停定时器、清理内存状态。下一次从持久层加载当前版本，丢弃前一代异步结果。测试 A → 返回 → 外部更新 B → 再次打开，不能被旧 A 覆盖。
7. 真正的验收必须从 Hub 侧栏进入。程序内自测发起方在后台时出现过 BadRequest=2，先让调用方回到前台。若扩展回复，再测长按、中文 IME、换行、取消、返回原列表、重复提交与回执。只接受本地测试回执不能证明外部接收。

### 提醒单独验收（C2）

需要平台提醒时声明 post_notification，链接 -lbbplatform。历史消息应用使用 NotificationType::HubOff 避免和 UDS 条目重复。缺权限曾导致 InvalidRequest=2。notify 返回成功只证明请求被接受，检查系统及应用声音、振动设置并请用户实际感知。离线补同步不重复提醒，按稳定事件 ID 去重。

### 参考与验证

早期排查默认点击问题时，曾参考 Zalo10 的 MIME 与 pim URI 匹配方式。通知权限和应用编辑器的界限也查过 BlackBerry 官方示例。具体文件与许可见[参考说明](../THIRD_PARTY_NOTICES.md#简体中文)。本模板的行为以[本地演示真机记录](../evidence/device-v1.1.md#简体中文)为准。
