# Development checklist · 开发到交付

[English](#english) · [简体中文](#简体中文)

## English

### Start

- [ ] Confirm Classic Q20 jailbreak v4, feature scope, app ID, version and migration policy.
- [ ] Pass doctor, select the simplest fitting template and build a clean baseline. Define failure cases and measurable success.
- [ ] For unknown APIs record headers, linking, execution and user action separately in a minimal experiment.

### Iterate

- [ ] Test core logic on the host across batch and paging boundaries, timeouts, stale results, restart and permission denial.
- [ ] Register new app/ files in .pri or XML. Match BAR and SHA-256 between build and test.
- [ ] Optionally [run an x86 probe](../docs/simulator.md#english) with v1.3.2 or newer. Compare state, UI and logs; run the template acceptance case. Mark SIMULATOR-OBSERVED, then stop the VM.
- [ ] With current authorization check phone stamp, app.state, UI, IME, trackpad, Back, lifecycle, cold start, long lists and target features. Mark skipped manual steps unverified.
- [ ] Review interruption and data retention for updates. Pause to assess backups and permission if uninstall is suggested.

### Release

- [ ] Build and test ordinary probe=false. Check ID, author, icon, increasing version, minimal permissions and unsigned ARM entry. Exclude .probe.bar, .x86.bar, build/, device config, private assets and logs.
- [ ] Record version, hash, model, results, remaining checks and rollback package. Read old data after upgrading and test interruptions.
- [ ] Update evidence and troubleshooting. Repeat offline tests after template changes. Obtain separate device approval.

### Prompt for a new agent

> Use only Q20.DevKit. Read AGENTS.md. Build an app with a Chinese button and local persistence in the designated new project. Verify the ordinary BAR. Report template, path, version, hash, compatibility fixes and unverified items. Do not connect to a device.

### Notices

- [ ] Compare app/Q20.DevKit-LICENSE.txt with LICENSE and retain native/Q20.DevKit-LICENSE.txt and Q20.DevKit-NOTICE.txt in the BAR. Review third-party code, icons and media separately.

## 简体中文

### 新工程

- [ ] 确认 Classic Q20 越狱 v4、目标范围、应用 ID、版本与数据迁移约定。
- [ ] doctor 通过，选最小适用模板，先构建空白基线。准备失败分支和可量化的成功信号。
- [ ] 对未知能力先做一次最小端到端实验。查头文件、链接、运行、真实用户动作分别记录。

### 每次迭代

- [ ] 核心逻辑有主机测试，跨过首批和分页边界，模拟超时、旧响应、重启与权限拒绝。
- [ ] app/ 下新增文件进入 .pri 或 XML。build 与 test 指向同一包、同一 SHA-256。
- [ ] 可选：上机前用[模拟器预检](../docs/simulator.md#简体中文)跑 x86 调试版，核对 state、ui 与日志，执行模板验收用例。使用 v1.3.2 或更新版本，将结果记为 SIMULATOR-OBSERVED，再停止虚拟机。真机项单独确认。
- [ ] 有本次授权才上机。比较 stamp、app.state 和 ui，检查输入法、触控板、返回、前后台、冷启动、长列表及目标功能。手动项未做标待验。
- [ ] 变更已有应用前确认停用影响与保留数据策略。若提示卸载，先停下评估备份与授权。

### 发布

- [ ] 普通 build 后 test，probe=false，核对 id、author、图标、版本递增、权限最小化、未签名 ARM 入口。交付普通 BAR，排除 .probe.bar、.x86.bar、构建目录、设备配置、私有资源和日志。
- [ ] 记录版本、哈希、目标机型、验证到哪一步、仍待验证内容与回滚所需旧包。升级后读取旧数据，测异常中断。
- [ ] 新经验加入证据地图并关联排错表。更新模板后重新执行离线回归，涉及设备时单独获许可。

### 可直接交给新 Agent 的任务

> 仅使用提供的 Q20.DevKit，先读 AGENTS.md。创建一个有中文按钮和本地持久化的应用。只在指定的新工程目录开发，构建并验证普通 BAR。报告使用的模板、路径、版本、哈希、解决过的兼容问题与未验证项。不要连接设备。

### 许可核对

- [ ] 确认工程内 app/Q20.DevKit-LICENSE.txt 与工具包 LICENSE 一致，BAR 内保留 native/Q20.DevKit-LICENSE.txt。核对独立项目声明 Q20.DevKit-NOTICE.txt 随包保留。自行引入的依赖、图标和媒体另查来源。
