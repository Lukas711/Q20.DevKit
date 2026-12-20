# Contributing to Q20.DevKit · 贡献指南

[English](#english) · [简体中文](#简体中文)

## English

Reproduce the issue in a fresh generated project. State the kit version, template, host and SDK versions. Keep device reports separate from build results. Use synthetic data and read [Security](SECURITY.md#english) before sharing evidence.

### Local checks

From a clean kit root run `bash tests/offline.sh` with Python 3.9+, Bash, GNU coreutils, tar and g++. It tests the CLI, model and release tools, then checks both extracted archives. It requires no SDK or device. Use a fresh checkout for packaging. Generate application projects outside the kit.

With an installed SDK run `./q20 doctor` and `bash tests/build.sh`. The latter creates eight local builds under .work and retains private diagnostic keys. Keep those files local. Update the [evidence index](evidence/source-map.md#english) and record the scope of any device tests. See [device procedures](docs/acceptance.md#english). The optional simulator tool has offline unit tests in tests/test_sim.py. Its live workflow needs Docker and user-supplied images; record simulator observations separately from device results, see [simulator guide](docs/simulator.md#english).

### Prepare a candidate

Review added or removed files and update the sorted, root-relative list in `tools/source-files.txt`. Do not add generated artifacts or private material. Keep VERSION, release notes, README files and CHANGELOG in sync. Run `python3 tools/bundle.py` for source and skill archives. To add ordinary examples, first run `bash tools/examples.sh` with the SDK, then `python3 tools/bundle.py --examples`. The output directory dist must be dedicated to the current version. Run `python3 tools/check_release.py` before considering publication. Review every file separately, including dependency rights and any new assets. The scanner covers common patterns only.

Keep English and Chinese instructions in sync and distinguish main from published versions. Share an explanation, regression case and limitations with each change. Reports on other models are welcome. Preserve the Q20-only verification boundary until reproducible evidence is reviewed.

### Artwork

Both READMEs display [the 512 px project icon](assets/branding/Q20.DevKit.png). The [1280 × 640 social preview](assets/branding/social-preview.png) is ready for the [repository social preview setting](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview). It is a separate manual setting.

The Skill uses 32 and 256 px PNGs in its assets folder. The four app templates share one 90 × 90 transparent PNG for the Classic's 720 × 720 screen, following the [BlackBerry 10 UI guidelines](https://developer.blackberry.com/devzone/files/design/bb10/UI_Guidelines_BlackBerry_10.pdf#page=152). Keep the image dimensions and paths in tools/check_release.py in sync. Check both native/icon.png and public/assets/hub.png when rebuilding the Hub example.

### Reuse and sources

Contribute only material you may share under the [MIT License](LICENSE). Identify reference projects and their licenses in [the component notes](THIRD_PARTY_NOTICES.md#english). Record any copied or adapted code separately from API research. Keep LICENSE and Q20.DevKit-NOTICE.txt in both archives and verify the two files in every example. Keep the Skill identifier q20-development, CLI q20 and Q20_DEVKIT environment variable stable across releases.

## 简体中文

用新生成的工程复现，注明工具包版本、模板、宿主和 SDK。单列真机、模拟器和构建结果。使用合成数据，分享前先读[安全说明](SECURITY.md#简体中文)。

### 本地检查

在干净的工具包根目录用 Python 3.9+、Bash、GNU coreutils、tar 和 g++ 执行 `bash tests/offline.sh`。覆盖 CLI、模型、分发工具和两个解压包。无需 SDK 或设备。打包使用干净副本，应用在工具包目录外生成。

已安装 SDK 时执行 `./q20 doctor` 与 `bash tests/build.sh`。后者在 .work 内保留八个构建和私有诊断密钥，仅限本机。更新[证据地图](evidence/source-map.md#简体中文)，按[验收](docs/acceptance.md#简体中文)标明真机测试范围。tests/test_sim.py 提供离线模拟器单测。[运行虚拟机](docs/simulator.md#简体中文)另需 Docker 和用户自备镜像，观测结果与真机分开。

### 准备候选版本

逐项审查增删文件，更新按根目录相对路径排序的 tools/source-files.txt。排除生成物和私密资料。同步 VERSION、版本说明、双语首页与变更记录。执行 `python3 tools/bundle.py` 生成源码和 Skill 归档。如需普通示例，先用 SDK 执行 `bash tools/examples.sh`，再运行 `python3 tools/bundle.py --examples`。dist 仅存当前版本。发布前运行 `python3 tools/check_release.py`，另行审查依赖权利和新素材。扫描仅覆盖常见模式。

每次变更说明原因、回归案例和限制。欢迎其他机型的报告。在审阅可复现证据前保持 Q20 专用范围。说明文档同步更新中英文，区分 main 与已发布版本。

### 图标

两份首页使用[512 px 项目图标](assets/branding/Q20.DevKit.png)。[1280 × 640 分享图](assets/branding/social-preview.png)在 GitHub [仓库分享设置](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview)中单独配置。

Skill 用 assets 中的 32 和 256 px PNG。四种模板共用 90 × 90 透明 PNG，面向 Classic 720 × 720 屏幕，参考 [BB10 界面指南](https://developer.blackberry.com/devzone/files/design/bb10/UI_Guidelines_BlackBerry_10.pdf#page=152)。同步 tools/check_release.py 中的尺寸和路径。Hub 示例需检查 native/icon.png 与 public/assets/hub.png。

### 复用与来源

仅提交有权按 [MIT](LICENSE) 分享的内容。在[组件说明](THIRD_PARTY_NOTICES.md#简体中文)中标明项目和许可，区分代码复制、改编与 API 调研。两份归档均保留 LICENSE、Q20.DevKit-NOTICE.txt，并检查所有示例中的两个文件。保留 q20-development、q20 和 Q20_DEVKIT 这三个标识。
