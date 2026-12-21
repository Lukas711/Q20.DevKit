---
name: q20-development
description: Use Q20.DevKit to build or debug native Cascades apps and unsigned ARM BARs for BlackBerry Classic Q20 jailbreak v4. Use for Qt 4, physical keyboard and trackpad, HTTPS, Hub cards, optional BB10 simulator checks and authorized Q20 device diagnostics. 黑莓 Q20 越狱 v4 原生应用开发、编译、模拟器预检、排错和真机验收。
---

# Q20.DevKit

[English](#english) · [简体中文](#简体中文)

## English

Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

1. Locate the kit from the user-specified path or Q20_DEVKIT. Otherwise check assets/Q20.DevKit beside this file in a standalone installation, or the repository two levels above this file. Confirm q20, templates/, simulator/q20sim.py and AGENTS.md are present together. Set Q20_DEVKIT to that root.
2. Read AGENTS.md and QUICKSTART.md there. Keep generated apps outside the skill directory. Use the kit CLI for creation, then the project's own CLI for build and test. Preserve existing project files.
3. Follow docs/index.md for feature work and knowledge/symptoms.md for failures. Cite the version and limits in evidence/source-map.md and evidence/device-v1.3.1.md when reporting hardware behavior. V4 verified all four templates and the actual Hub caller on Q20 jailbreak v4.
4. Default to offline checks. Obtain current permission before specific device operations. Report the ordinary BAR path, ID, version, SHA-256, probe flag and untested behavior.
5. For an optional VM check use the bundled v1.3.2 kit and follow docs/simulator.md. Run `python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe` in the project after setup. Docker is the default, and Fedora rootless Podman is available via Q20_SIM_ENGINE=podman. Use tests/accept_sim.py with the generated template name for acceptance. Keep VM data and probe packages private. Both release archives include the VM helper. Report its results as simulator observations, never as device evidence, and never deliver an x86 build.

## 简体中文

Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。

1. 先用用户指定位置或 Q20_DEVKIT。否则检查独立安装中本文件旁的 assets/Q20.DevKit，或仓库中本文件上两级目录。确认 q20、templates/、simulator/q20sim.py 与 AGENTS.md 同时存在，并将 Q20_DEVKIT 指向该根目录。
2. 阅读那里提供的 AGENTS.md、QUICKSTART.md。在 Skill 外生成工程，创建时用工具包 CLI，构建和检查时用工程自带 CLI。保留原工程文件。
3. 功能开发查 docs/index.md，排错查 knowledge/symptoms.md。报告设备行为时查 evidence/source-map.md 和 evidence/device-v1.3.1.md，标明版本与限制。V4 已验证 Q20 越狱 v4 的四种模板及实际 Hub 调用来源。
4. 默认仅做离线检查。真机操作须获当次明确授权。报告普通 BAR 路径、ID、版本、SHA-256、探针标记与未验证项。
5. 需要模拟器时使用随 Skill 附带的 v1.3.2 工具包，按 docs/simulator.md 准备回环访问的虚拟机，在生成工程内执行 `python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe`。默认使用 Docker，Fedora rootless Podman 可设 Q20_SIM_ENGINE=podman。使用 tests/accept_sim.py 与生成的模板名执行验收，虚拟机数据及探针包仅保留本机。两份发布归档都包含模拟器工具。结果单列为模拟器观测，禁止当作真机证据或交付 x86 包。
