# 1.0 · Validation · 验收记录 · 2026-12-20

[English](#english) · [简体中文](#简体中文)

## English

This is the 1.0 acceptance record. See [1.1 device results](device-v1.1.md#english) for subsequent network and Hub tests, and [V4 on v1.3.1](device-v1.3.1.md#english) for all four templates, the actual counter tap, process restart persistence and confirmed system Hub caller classification.

### V1 · Classic Q20 jailbreak v4

With temporary permission only Q20KitCheck (org.q20devkit.check) was operated. No uninstall, Hub writes or system changes. Versions come from the host manifest.

| Build | Result |
|---|---|
| 0.1.0.1 probe | FAILED. ID and stamp matched but qml-error with native/main.qml. The regression script reproduced a running process without a page |
| 0.1.0.2 probe | DEVICE-VERIFIED. Moving the same QML to native/assets/main.qml and adding errors() diagnostics produced matching identity, ready, 启动完成 and a passing scene check. No button press |
| 0.1.0.3 ordinary | DEVICE-VERIFIED. Same source fingerprint, in-place update, isAppRunning=true and old probe port refused. Left installed. No independent version or screen readback |

The second run showed Page → Container [0,0,720,720], labels Q20KitCheck and 次数 0, and 加一 at [0,104,336,56]. Five nodes, four layouts and an AbstractPane root. The CLI now requires app.state=ready after probe deployment and checks assets/main.qml in descriptor and ZIP.

| Build | Host SHA-256 |
|---|---|
| 0.1.0.1 probe | fa7c3b3b13a83ca7fa6b1b587f6b17a8f54e154671c84f027aa2dd4f9ae28a3d |
| 0.1.0.2 probe | a7a2179266e429e5a0f2683f1e4158188957a5206b84618c82fee4f73330fe81 |
| 0.1.0.3 ordinary | 0a0be298df9b3056b4371c2b689768d70a431f70eab77f730232442cf568a258 |

### Offline checks and distribution

- Linux SDK target 10.3.1.995, host 10.3.1.12, qmake 2.01a, Qt 4.8.6, Java 1.7.0_51. qmake returned −31 in a sandbox and compiled on a permitted host.
- BUILD-VERIFIED after the fix. [Eight builds](build-matrix.json) covered both modes of all four templates through build, package and test. Timestamps and random keys change hashes.
- Mock deployer cases covered PIDs, failure tokens, false zero exits, page load failure and update order. Later status boolean, artifact identity and help refinements had offline regression only.
- An independent agent with only the Skill and kit generated [PocketTally](../examples/PocketTally/README.md#english) 0.1.0.1 with Chinese increment, reset, QSettings sync, limit and error feedback. Ordinary SHA-256 `15404dd20ef74e1c610a00e5854bfaa33c668c54925f9387578c42a323fadd0c`. C++98 host stubs passed. Three missing pages were added with a link test.
- UNVERIFIED in 1.0 on device were network, hub, minimal, PocketTally, standard taps, restart persistence, prompts and data migration. V4 later covered network, hub, minimal, standard taps and standard process restart persistence. PocketTally-specific hardware behavior, permission prompts, data migration, other models and a fresh SDK installation remain unverified.

The extracted Skill passed quick_validate.py and nine offline tests. Its embedded kit generated Portable, which built and tested independently with the host SDK. The distribution included two ordinary BARs and SHA256SUMS separately. Archives excluded build output and credentials.

## 简体中文

以下为 1.0 验收记录。后续 network 和 hub 见 [1.1 真机验收](device-v1.1.md#简体中文)，四模板、计数实按、进程重启持久化及系统 Hub 调用来源正例见 [v1.3.1 的 V4 真机验收](device-v1.3.1.md#简体中文)。

### V1 · Classic Q20 越狱 v4

用户指定设备和临时开发授权。只操作独立应用 Q20KitCheck（org.q20devkit.check）。设备端未卸载、未写入 Hub、未改系统配置。以下是脱敏摘要。版本号由主机 Manifest 提供。

| 构建 | 实际观测 | 结论 |
|---|---|---|
| 0.1.0.1 探针 | 身份和标记匹配，state 为 qml-error。ZIP 有 native/main.qml。回归脚本再次捕获错误 | FAILED。能启动进程却无页面 |
| 0.1.0.2 探针 | 改为 native/assets/main.qml，并在失败路径增加 errors() 日志。相同 QML，身份和标记匹配，ready，日志“启动完成”，回归通过 | DEVICE-VERIFIED。实际读取了场景树，未操作按钮 |
| 0.1.0.3 普通 | 同源指纹，安装启动后 isAppRunning=true，原探针端口拒绝连接，普通包留在设备 | DEVICE-VERIFIED 覆盖安装和进程运行。无探针，未独立读回版本和画面 |

第二轮场景树关键结果为 Page → Container [0,0,720,720]，两个 Label“Q20KitCheck”“次数 0”和 Button“加一”[0,104,336,56]。节点 5，布局 4/5，根为 AbstractPane。CLI 现要求探针部署后 app.state=ready，并在清单和 ZIP 两处检查 assets/main.qml。

| 文件 | 主机 SHA-256 |
|---|---|
| 0.1.0.1 探针 | fa7c3b3b13a83ca7fa6b1b587f6b17a8f54e154671c84f027aa2dd4f9ae28a3d |
| 0.1.0.2 探针 | a7a2179266e429e5a0f2683f1e4158188957a5206b84618c82fee4f73330fe81 |
| 0.1.0.3 普通 | 0a0be298df9b3056b4371c2b689768d70a431f70eab77f730232442cf568a258 |

### 离线验收

- Linux 本地 SDK 10.3.1.995 / host 10.3.1.12、qmake 2.01a、Qt 4.8.6、Java 1.7.0_51。沙箱启动 qmake 得 -31，使用授权的宿主环境编译成功。
- BUILD-VERIFIED，修复后的 minimal、standard、network、hub 各两种模式，均通过 build、package 和 test。参见[八包记录](build-matrix.json)。重建包含时间和随机开发密钥，哈希不要求跨次一致。
- 主机测试用模拟部署器覆盖 PID、失败 token、零退出码误报、页面加载失败和更新顺序。真实部署后 CLI 又细化了 status 的布尔值、产物标识和帮助说明，这些调整只做离线回归。
- 独立 Agent 不继承会话，只从 Skill 和工具包启动，生成 PocketTally 0.1.0.1。中文加一、归零、QSettings 同步、上限和错误提示。普通包 SHA-256 为 15404dd20ef74e1c610a00e5854bfaa33c668c54925f9387578c42a323fadd0c。主机 C++98 替身测试通过。其报告的三个缺页已补齐，加入相对链接测试。[重建示例](../examples/PocketTally/README.md#简体中文)。
- UNVERIFIED，1.0 未在设备执行 network、hub、minimal、PocketTally，也未验证标准模板按钮实按、进程重启保存、权限弹窗和旧数据迁移。V4 后续已覆盖 network、hub、minimal、标准模板实按及进程重启保存。PocketTally 专属真机行为、权限弹窗、旧数据迁移、其他机型及全新主机安装 SDK 仍待验证。

### 分发自检

独立 Skill 解压后运行 quick_validate.py 与 9 项离线测试均通过。用当时内嵌的工具包生成 Portable，进入新工程后独立 build 和 test 通过。编译仍需要主机 SDK。分发目录另附两个普通 BAR 与 SHA256SUMS。压缩包不包含构建输出和凭据。
