# 720 × 720 UI and physical input · 界面与物理输入

[English](#english) · [简体中文](#简体中文)

## English

Use the [VM](simulator.md#english) to inspect nodes and simulated taps. Verify actual focus, physical keys, trackpad and IME on the phone.

### One interaction (V1, P1, B2)

Start from templates/standard. QML binds the view to read-only Model properties and named operations. Reuse the counter and signal by adding this public method.

```cpp
Q_INVOKABLE void resetCount() {
    if (count_ == 0) return;
    count_ = 0;
    settings_.setValue("count", count_);
    emit changed();
}
```

Append `Button { text: "归零"; onClicked: backend.resetCount() }` in the same Container. Check increment, reset and reopen. Compare button text, model and reloaded value. Repackage after QML-only edits. For failure feedback call sync and check QSettings::status.

- Initialize both UTF-8 QTextCodec settings, Application, probe and model, setContextProperty, createRootObject, setScene, attachAll, then exec. An early QDir::homePath before Application once crashed a probe.
- Use an AbstractPane-compatible root such as Page. Inspect QmlDocument::errors(). For an empty ready scene check property names, notify signals, geometry and visibility.
- Qt 4 resolves string connections at runtime. Fully qualify argument types, declare callbacks as slots, check connect and add headers to HEADERS. A buildNextBatch declared as an ordinary private method worked for a synchronous single row but left placeholders after 12 items. Cross a batch boundary in tests.

### Layout and navigation (D3, A1, B1)

- Subtract headings, input, actions, overlays and IME candidates from measured height. Divide by row height and round down. One standard button measured 336 × 56 on v4. Use actual layout callbacks.
- Check HorizontalAlignment.Fill at each StackLayout level. ScrollView content can shrink to preferred width. Enable multiLine for labels. Size AbsoluteLayout containers. For a square control replacing a themed Button with Container and Label, restore touch, focus and pressed feedback.
- Push a Page with no other parent. Restore a stable ID and viewport anchor or nearest neighbor, then requestFocus after display. A physical Back event still popped a page despite NAVIGATOR_SYSKEY_PRESS and will_handle=true. Save state earlier.
- Restore model position by ID and reveal the cursor next event loop. Call scrollToItem only outside the viewport. Reset shared ScrollView offsets for shorter pages. Suspend auto-scroll during drags and assign gesture ownership. Track across controls in window coordinates.

### Keyboard, trackpad and Chinese IME (A1, T1, C3)

Prefer native Button activation. For custom input map hardware to move, confirm, cancel or edit, then dispatch by page. Give active editors and the IME priority.

```cpp
// host is a Container in the focus path. control accepts focus.
// Headers omitted. Declare handlers as slots on a QObject subclass.
NavigationHandler *nav = new NavigationHandler(host);
nav->setConsumeNavigationEvents(ConsumeNavigationEvent::Any);
bool ok = connect(nav, SIGNAL(navigation(bb::cascades::NavigationEvent*)),
                  this, SLOT(move(bb::cascades::NavigationEvent*)));
host->addEventHandler(nav);
TrackpadHandler *pad = new TrackpadHandler(control);
pad->setConsumeTrackpadEvents(ConsumeTrackpadEvent::Press | ConsumeTrackpadEvent::Release);
bool padOk = connect(pad, SIGNAL(trackpad(bb::cascades::TrackpadEvent*)),
                     this, SLOT(press(bb::cascades::TrackpadEvent*)));
control->addEventHandler(pad);
if (!ok || !padOk) qWarning("Input wiring failed");
```

1. Attach handlers to visible focusable paths. Root and branch paths differ. Avoid duplicate registration and clear stale records on rebuild.
2. Use NavigationEvent for direction and TrackpadEventType::Press once for activation. Avoid repeating on Release. Check duplicate delivery at root and focus before considering the historical 40 ms debounce.
3. Use KeyListener keycap() for physical keys and key() for text. Give Return one owner. Separate newline from send. Disable global shortcuts and Backspace navigation when editing. Move focus away on exit. IME commits cannot rely solely on isFocused() or submitted.
4. Use native TextArea and TextInputFlag::VirtualKeyboard for candidates. One historical probe saw zero textChanged signals for 12 changes. Read text() at send time and poll only for live suggestions. Test bubbling Latin composition, pinyin, candidate choice, pasting non-BMP text, deletion and reentry. Preserve UTF-16 surrogate pairs.

### Performance and language switching (T3, D4, B2)

Start with native controls and bounded row reuse. The retired custom terminal grid gave way to native rows with scroll-to-screen p95 of 20/30/41 ms over three runs. Large JSON parses still stalled. Measure event-loop delay, presentation latency and FPS separately. Render the viewport plus a few rows, append in batches, ignore late callbacks after exit and clear old images, state and listeners on reuse.

Keep scene and focus during language changes. Refresh dynamic and static strings by semantic keys with original fallback and whole-sentence parameters. Preserve protocol fields and user text. Reverse lookup once translated a song title matching a button. Test both languages, long titles and font sizes. Prefer native Label after a historical QtGui font-stack crash. Avoid space padding for mixed scripts.

## 简体中文

[模拟器](simulator.md#简体中文)可查询节点并模拟点击。实际焦点、物理按键、触控板和输入法仍需在手机上验收。

### 先跑通一个交互（V1、P1、B2）

从 templates/standard 开始。QML 负责显示和绑定，Model 暴露只读属性和有明确语义的操作。给 Model 增加归零功能时，在 public 区加入以下方法，原计数属性和信号可以复用。

```cpp
Q_INVOKABLE void resetCount() {
    if (count_ == 0) return;
    count_ = 0;
    settings_.setValue("count", count_);
    emit changed();
}
```

在同一 Container 末尾插入 `Button { text: "归零"; onClicked: backend.resetCount() }`。检查加一、归零、退出后再打开，分别记录按钮文字、模型值、重新读取的值。只改 QML 也要重新打包。持久化失败需要反馈时显式 sync 后检查 QSettings::status。

- 启动顺序为两个 QTextCodec UTF-8 设置 → Application → 探针 / 模型 → setContextProperty → createRootObject → setScene → attachAll → exec。Application 创建前调用 QDir::homePath 在旧探针中曾早崩。
- QML 根需兼容 AbstractPane，例如 Page。QmlDocument::errors() 可给出加载失败原因。若已 ready 但内容为空，再查属性名、通知信号、尺寸和子控件可见性。
- Qt 4 字符串连接在运行时解析。参数类型写完整命名空间。把回调放入 slots 段，检查 connect 布尔值。头文件加入 HEADERS。历史视频应用曾把 buildNextBatch 写成普通 private 方法，一条记录同步显示正常，超过首批 12 条后灰图和加载提示不消失。测试要越过一次批次边界。

### 几何与导航（D3、A1、B1）

- 先明确页面垂直预算。按真实可用高度减掉标题、输入行、操作栏、覆盖行和候选栏，再除以行高向下取整。高度以布局回调为准。标准包在本次 v4 的按钮实际为 336 × 56，不能把这个值推成全局规范。
- StackLayout 需要铺满时逐层检查 HorizontalAlignment.Fill。ScrollView 内容可能按偏好宽度收拢。多行 Label 设 multiLine。AbsoluteLayout 的容器也要有尺寸。平台 Button 高度受主题影响，精确方形按钮可用定尺寸 Container + Label，但必须补触摸、可聚焦状态及按压反馈。
- NavigationPane 推入未归属其他父对象的 Page。回退要恢复稳定条目 ID 与可见锚点，找不到时退到相邻项。先显示再 requestFocus。物理返回在历史视频应用对照里产生 NAVIGATOR_SYSKEY_PRESS，回复 will_handle=true 仍发生 pop，避免把数据保存寄托在拦截成功上。
- 列表返回时先按 ID 恢复模型位置，等下一轮事件循环再揭示光标。仅越出视口才 scrollToItem。共享 ScrollView 切到短页时重置偏移。拖动中不要同时发自动滚动。自定义可拖动面板要明确父子手势归属，跨控件跟踪用窗口坐标。

### 键盘、触控板与中文（A1、T1、C3）

默认让原生 Button 处理普通激活。仅在确需自定义方向、焦点和动作时接管事件。先将物理输入映射到“移动、确认、取消、编辑”，再由当前页面决定动作。输入框活跃时给 IME 优先权。

```cpp
// host 是焦点路径上的 Container，control 是可获得焦点的控件。
// 示例省略头文件，处理函数需在 QObject 子类的 slots 中声明。
NavigationHandler *nav = new NavigationHandler(host);
nav->setConsumeNavigationEvents(ConsumeNavigationEvent::Any);
bool ok = connect(nav, SIGNAL(navigation(bb::cascades::NavigationEvent*)),
                  this, SLOT(move(bb::cascades::NavigationEvent*)));
host->addEventHandler(nav);
TrackpadHandler *pad = new TrackpadHandler(control);
pad->setConsumeTrackpadEvents(ConsumeTrackpadEvent::Press | ConsumeTrackpadEvent::Release);
bool padOk = connect(pad, SIGNAL(trackpad(bb::cascades::TrackpadEvent*)),
                     this, SLOT(press(bb::cascades::TrackpadEvent*)));
control->addEventHandler(pad);
if (!ok || !padOk) qWarning("Input wiring failed");
```

1. 至少有一个可见且可聚焦的控件。仅创建 handler 不会生效。根和内容分支的焦点路径不同。优先只在必要节点挂一次，动态重建时清除已失效的记录。
2. NavigationEvent 负责方向。按下动作只响应 TrackpadEventType::Press，别又在 Release 触发。同一操作若在焦点节点与根各到一次，先解决双重注册。A1 使用过 40ms 去重，需按应用复测。
3. KeyListener 取 keycap() 判断物理键，key() 取字符。不要让根和编辑框同时处理同一回车。区分“回车换行”和“发送”，输入中禁用字母快捷键及全局退格返回。离页主动移走焦点。处理输入法提交时不能仅依赖 isFocused() 或 submitted。
4. 中文用原生 TextArea 和 TextInputFlag::VirtualKeyboard 保留候选栏。历史探针的 12 次变更中 textChanged 触发 0 次，发送时读 text()；仅需实时建议时在编辑期轮询。组字拉丁字符仍会冒泡，测拼音、选词、粘贴非 BMP 字符、退格与重入。不要把 UTF-16 代理对拆成两个字符。

### 性能与语言切换（T3、D4、B2）

优先验证原生控件 + 有界复用行。历史终端应用自绘网格后来退役，原生版本三轮滚动到屏幕 p95 为 20/30/41 ms。它仍有整块 JSON 解析停顿。事件循环间隔、渲染到屏幕的耗时和 FPS 分开记录。首屏只建可见行加少量余量，分批追加，离页后忽略旧回调。复用行时先清旧图、状态和监听。

原进程切语言时保留场景和焦点，按语义键刷新静态及动态文字。译文缺失回退原文，整句参数化，诊断协议与用户数据不翻译。历史音频应用的反向查表能快速迁移，但歌曲标题恰与按钮同名会被误译。新应用保留语义键和原始值。测试两种语言、长标题、不同字号。Cascades 进程中历史上调用 QtGui 字体栈曾崩溃，优先原生 Label，勿用补空格对齐混排中文。
