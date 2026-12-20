# Q20.DevKit · Classic Q20 jailbreak v4 · 越狱 v4 原生工程

[English](#english) · [简体中文](#简体中文)

## English

Q20.DevKit is an independent community tool. The packaged app/Q20.DevKit-NOTICE.txt explains its relationship to BlackBerry Limited.

Set BB10_NDK and BB10_JRE. In this directory run `./q20 doctor`, `./q20 build` and `./q20 test` to check the latest BAR in build/. Only `--probe` builds include the plaintext diagnostic service and temporary key. Never distribute them. Obtain current permission before all device operations.

Use Qt 4.8.6, C++98 and Cascades 1.0. Edit app/main.qml and app/src. Register sources and Q_OBJECT headers in app/feature.pri and assets in app/bar-descriptor.xml. Keep the exported entry, UTF-8 initialization and setScene. Synchronize any identity changes across the manifest, q20.json, .pro and code. Builds copy app/ only. Protect build/counter and raise buildId when moving hosts. Compilation alone cannot confirm device behavior.

For an optional check with Q20.DevKit v1.3.1, prepare a VM per `$Q20_DEVKIT/docs/simulator.md`, then run `python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe` here. Docker is the default; set Q20_SIM_ENGINE=podman for rootless Podman. Run the matching tests/accept_sim.py case and record SIMULATOR-OBSERVED. Never deliver build/sim/ or install its x86 package on hardware. Deliver an ordinary ARM build with probe=false.

Retain app/Q20.DevKit-LICENSE.txt for reused tools and templates. The descriptor includes it in the BAR. Authors can license original additions separately.

## 简体中文

Q20.DevKit 是独立社区工具。app/Q20.DevKit-NOTICE.txt 说明工具包与 BlackBerry Limited 的关系，构建时随包附带。
在此目录执行 ./q20 doctor 和 ./q20 build，随后 ./q20 test 核对 build/ 中的最近一包。仅带 --probe 的构建会编入带临时访问密钥的明文局域网诊断服务，禁止分发。任何真机操作先获得用户确认。使用本机 BB10_NDK 与 BB10_JRE。
Qt 4.8.6、C++98、Cascades 1.0。编辑 app/main.qml 与 app/src，新增源文件、Q_OBJECT 头加入 app/feature.pri，资源加入 app/bar-descriptor.xml。保留导出入口、UTF-8 初始化及 setScene。更改身份需同步清单、q20.json、.pro 和源代码。构建只复制 app/。保护 build/counter，跨机器更新先提高 buildId。编译通过不代表已上机。

使用 Q20.DevKit v1.3.1 进行可选预检时，按 `$Q20_DEVKIT/docs/simulator.md` 准备虚拟机，再在本目录运行 `python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe`，默认使用 Docker，rootless Podman 设置 Q20_SIM_ENGINE=podman。运行 tests/accept_sim.py 对应模板用例并记录 SIMULATOR-OBSERVED。禁止交付 build/sim/ 或将 x86 包安装到手机。交付 probe=false 的普通 ARM 包。

app/Q20.DevKit-LICENSE.txt 适用于复用的工具和模板，清单将其打包进 BAR。分发包含这些组件的工程时保留声明。应用作者自行决定原创部分的许可。
