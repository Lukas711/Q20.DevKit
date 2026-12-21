# Q20 v4 hardware acceptance · network 与 hub 真机复验

[English](#english) · [简体中文](#简体中文)

## English

[S1](../evidence/simulator.md#english) covers initial UI for these two templates. The VM has no external network. [S2](../evidence/simulator-v1.3.0.md#english) verified the expected blocked request and synthetic guest Hub cases. Run the following on hardware only with current consent for two HEAD requests to example.org and a persistent local Hub account and message. No existing mail or chat data is needed. Start from the unmodified templates in the kit root. Reuse generated projects and counters on repeat runs. Copying build/ or rebuilding before reading an older instance breaks identity checks.

```bash
export Q20_DEVKIT="$PWD"
export Q20_DEMOS="$Q20_DEVKIT/../Q20Demos"
./q20 new Q20NetCheck --id org.q20devkit.netcheck --template network --port 9177 --target "$Q20_DEMOS/Q20NetCheck"
./q20 new Q20HubCheck --id org.q20devkit.hubcheck --template hub --port 9178 --target "$Q20_DEMOS/Q20HubCheck"
```

Follow [device setup](device.md#english) to set BB10_DEVICE and BB10_PASSWORD in this shell. Keep the app in front. Tests require `--device-ok` and a matching `--probe` build. For existing installs continue the project sequence or raise the descriptor buildId. Preserve app data.

### Network

```bash
cd "$Q20_DEMOS/Q20NetCheck"
./q20 run --probe --device-ok
python3 "$Q20_DEVKIT/tests/accept_demo.py" network --device-ok
```

The script emits clicked, exercising QML onClicked and the real QNetworkAccessManager. It matches each finished sequence, system root count, HTTP 2xx, Qt 0 and visible label. prepareMs measures time before request assembly and totalMs runs from click to completion. Later requests reuse roots. The 15 s deadline starts when HEAD is issued. Physical taps, other hosts, response bodies and offline timeouts remain untested. Inspect `./q20 logs --device-ok` and `./q20 state --device-ok` on failure.

### Hub

```bash
cd "$Q20_DEMOS/Q20HubCheck"
./q20 run --probe --device-ok
python3 "$Q20_DEVKIT/tests/accept_demo.py" hub --device-ok
```

Two publications must reuse one ID. The broker chooses a card by MIME and pim URI without an explicit target. Expect valid, conflicting userData, valid. Verify the card state, UI and return each time. The main port is 9178 and card port 9179. If necessary inspect `./q20 state --card --device-ok` while open or tap “返回 Hub” to return. Self-tests should report `caller=other`.

From the system Hub sidebar verify exactly one Q20HubCheck account and one Local demo. Tap it normally, check “已打开本地测试条目” and tap “返回 Hub” to restore the list. Return to the main app **without rebuilding or rerunning hub**.

```bash
python3 "$Q20_DEVKIT/tests/accept_demo.py" review --device-ok
```

Probe builds retain stamp, action, caller category, match, completion and pooling. Review requires the system Hub, VIEW, pim, matching item and successful sendCardDone. Record OS-dependent pooling separately. Count accounts and items and check the page and return location manually. Before a repeat run, use the full hub case to reset the previous caller to other. Keep raw invocation payloads out of logs. [V4](../evidence/device-v1.3.1.md#english) confirmed the positive real Hub case on v1.3.1: baseline received=3 and caller=other, then received=4 and caller=hub after the actual tap and return.

Version 1.1 compared installId directly to sys.pim.messages. A dotted installation suffix could misclassify a real tap. Check that last.received advanced, last.action was VIEW and last.pim, matched and done were 1. The 1.1.1 diagnostic accepts the package alone or a dot and nonempty suffix. The old probe lacked the full ID, so a new host script cannot recompute it. To retest, regenerate from the current template with the same ID and higher buildId, redeploy and open from the actual Hub.

### Finish

With approval run `./q20 run --device-ok` in each project, then `./q20 test`. Check probe=false, process status and closed diagnostic ports. Ordinary versionVerified=false means no probe readback. Run `unset BB10_PASSWORD BB10_DEVICE`. The scripts leave apps and the account installed.

## 简体中文

[S1](../evidence/simulator.md#简体中文) 对这两个模板验证启动与初始界面树，客体无外网。[S2](../evidence/simulator-v1.3.0.md#简体中文)进一步验证了预期的受限网络错误和客体 Hub 合成数据用例。下面是真机流程。

这两个案例需要本次用户许可。网络测试向 example.org 发送两次 HTTPS HEAD。Hub 测试写入独立账户和一条固定本地消息，测试数据会保留。只在允许该影响时执行。不需要已有邮件或聊天数据。以下命令使用本仓库的原始模板。首次在工具包目录开始，复测时沿用生成的工程和版本计数。复制其他工程的 build/ 或重建探针后直接读取旧实例都会导致身份不符。

```bash
export Q20_DEVKIT="$PWD"
export Q20_DEMOS="$Q20_DEVKIT/../Q20Demos"
./q20 new Q20NetCheck --id org.q20devkit.netcheck --template network --port 9177 --target "$Q20_DEMOS/Q20NetCheck"
./q20 new Q20HubCheck --id org.q20devkit.hubcheck --template hub --port 9178 --target "$Q20_DEMOS/Q20HubCheck"
```

按[设备流程](device.md#简体中文)在当前终端设置 BB10_DEVICE 和 BB10_PASSWORD。主应用保持在前台。所有测试入口需要 --device-ok 和对应的 --probe 构建。若设备已安装这两个演示包，使用原工程递增版本或先提高源清单 buildId。不要卸载来规避版本问题。

### 网络

```bash
cd "$Q20_DEMOS/Q20NetCheck"
./q20 run --probe --device-ok
python3 "$Q20_DEVKIT/tests/accept_demo.py" network --device-ok
```

脚本发出按钮的 clicked 信号，走 QML 的 onClicked 和实际 QNetworkAccessManager 路径。按请求编号等待本次 finished，核对系统根数量、HTTP 2xx、Qt 0 和页面 Label。网络探针记录 prepareMs（点击至开始组装请求）及 totalMs（点击至完成）。重复执行时根存储已在进程内准备好。测试没有模拟屏幕触摸，也不验证其他服务器、响应体或断网超时。失败先看 `./q20 logs --device-ok` 与 `./q20 state --device-ok`。默认的 15 秒超时从发出 HEAD 开始，不包含读取根证书的时间。

### Hub

```bash
cd "$Q20_DEMOS/Q20HubCheck"
./q20 run --probe --device-ok
python3 "$Q20_DEVKIT/tests/accept_demo.py" hub --device-ok
```

脚本让主应用发布两次，第二次必须更新同一 ID。再由系统按 MIME 和 pim URI 选择卡片，不指定 target。三轮请求分别是正确数据、冲突的 userData、正确数据。对照卡片状态与界面，要求每次都能完成返回。主应用端口 9178，卡片 9179。必要时在卡片打开时运行 `./q20 state --card --device-ok`。若卡片停留在屏幕上，点“返回 Hub”后再测。程序内调用的 caller=other 是预期值，不能当作系统 Hub 验收。

接着从系统 Hub 侧栏检查恰好一个 Q20HubCheck 账户和一条 Local demo 消息，默认点击打开，核对“已打开本地测试条目”，点“返回 Hub”回到列表。切回 Q20HubCheck 主应用，不要重新构建或再次运行 hub 用例，然后执行以下检查。

```bash
python3 "$Q20_DEVKIT/tests/accept_demo.py" review --device-ok
```

卡片仅在探针构建中保存本次构建标记、动作、来源类别、匹配结果、完成与回池状态。review 核对来源为系统 Hub、VIEW、pim、条目匹配和 sendCardDone 成功。回池时机由系统决定，另行记录。人工确认账户及条目数量、页面和返回位置。上次事件可能仍在同一构建中，复验请先跑完整的 hub 用例使上次来源变为 other。日志不应记录原始调用载荷。[V4](../evidence/device-v1.3.1.md#简体中文)已在 v1.3.1 真机确认从 received=3、caller=other 到实际 Hub 打开返回后的 received=4、caller=hub。

**旧版探针的误判**。1.1 直接把 installId 与 sys.pim.messages 比较。设备可能在后面追加点和安装标识，导致真实点击也显示 other。先看 last.received 是否增长、last.action 是否为 VIEW、last.pim / matched / done 是否为 1。1.1.1 仅在诊断时接受完整包名或包名后跟点及非空后缀。旧探针未保存完整标识，换主机脚本无法重算旧结果。需要复验时，用本版模板生成新工程，沿用相同包 ID 和递增的 buildId，重新部署并从系统 Hub 打开。

### 收尾

每个工程在本次授权范围内分别执行 `./q20 run --device-ok` 更新为普通版，再 `./q20 test` 检查 probe=false。确认进程状态、原诊断端口关闭。普通包的 versionVerified=false 表示未通过探针读回版本。结束后 `unset BB10_PASSWORD BB10_DEVICE`。测试脚本不会卸载应用或删除账户。
