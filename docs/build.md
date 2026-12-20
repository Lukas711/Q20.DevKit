# 从空目录到可检查的 ARM 包

## 先固定三组版本（D1、V1）

- 运行目标仅限 BlackBerry Classic Q20、已完成越狱 v4，可装未签名 BAR。历史开发记录常写 BB10 OS 10.3.3.3216、软件版本 10.3.3.2137。OS 号不能用来推断越狱版本。
- 构建目标为 NDK 10.3.1.995 的 qnx6 sysroot，配 host 10.3.1.12。Linux 宿主使用 32 位交叉工具，目标是 ARMv7 小端。不要给设备打包 x86 模拟器文件。
- 编译用 Qt 4.8.6 / Cascades。以 GCC 4.6.3 默认 gnu++98 为基线。要启用部分 C++11 可在 .pro 试 `QMAKE_CXXFLAGS += -std=gnu++0x`。不要假定 override、final、类内初值、std::regex 可用。Qt 4 的 connect 用 SIGNAL/SLOT 字符串。UI 框架是 bb.cascades，不能直接移植 Qt Quick 2。

## 在另一台主机准备 SDK

Q20.DevKit 不含专有 SDK、系统镜像或密码。优先复用有权使用的 Linux SDK 离线副本。历史安装器名 `momentics-2.1.2-201503050937.linux.x86_64.run`，配套 API level 10.3.1.995。只拿到 IDE 未必包含完整目标包。没有验证今天的下载渠道。迁移时保留 symlink、文件模式、JRE 与工具相对布局。

```text
~/bb10-sdk/
  ndk/host_10_3_1_12/linux/x86/usr/bin/{qcc,qmake,moc,blackberry-nativepackager,blackberry-deploy}
  ndk/target_10_3_1_995/qnx6/usr/{include,share/qt4/mkspecs/blackberry-armv7le-qcc}
  jre/jre/bin/java
```

```bash
export BB10_NDK="$HOME/bb10-sdk/ndk"
export BB10_JRE="$HOME/bb10-sdk/jre/jre"
./q20 doctor
```

需要 Linux + Python 3.9+、GNU make、binutils 的 readelf、支持 32 位 x86 可执行文件的主机。若文件存在却无法启动，用 `file` 与 `ldd` 检查可信 SDK 中的 qmake。Fedora 旧记录用 glibc.i686、libstdc++.i686，具体以缺失库为准。退出 -31 或 159 时先在获准的宿主环境运行同一命令，勿盲目重装。Java 版本不符时指向随附 1.7，避免旧打包器调用 SecurityManager 失败。doctor 的 deploy=false 仅影响设备命令。doctor 能检查文件和版本，只有 build 能证实编译器和打包器整条链。 Ubuntu 24.04 的一次观测中，装 libc6-i386、lib32stdc++6、lib32z1 后 doctor 与四种模板构建通过，见[模拟器观测记录](../evidence/simulator.md)。

## 文件放在哪里

模板组合为 common + 一个功能目录 + libraries/probe。生成时将 @NAME@、@ID@ 替换并复制 CLI。工程名用英文与数字，首字符字母。ID 按点分隔，各段字母开头。修改新工程的 app/ 即可，q20 不读取兄弟项目。

| 文件 | 修改理由 |
|---|---|
| app/icon.png | 默认是 Q20.DevKit 的 90 × 90 透明 PNG。独立应用可替换为自己的图标，保留文件名。Hub 模板也映射到 public/assets/hub.png |
| app/main.qml | 页面、事件绑定。导入 bb.cascades 1.0 |
| app/src/main.cpp | 在创建根对象前 setContextProperty，setScene 后进入事件循环 |
| app/src/Model.hpp | 用 Q_PROPERTY + NOTIFY 暴露状态，Q_INVOKABLE 暴露操作。对象由 Application 管理 |
| app/feature.pri | 追加 SOURCES、HEADERS、INCLUDEPATH、LIBS。每个 Q_OBJECT 头都要过 moc |
| app/bar-descriptor.xml | id、name、author、版本、图标、资源、权限与系统入口 |
| q20.json | 模板类型、编译名、包 ID、诊断端口。模板创建后勿只改一处身份 |
| build/ | 自动生成的日志、递增计数、最近构建记录和两种 BAR。忽略整个目录，另存发布版本号 |

外部源库置入 app/vendor，按 ARM ABI 选择目标库，不能混入 Linux .so。预编译库需在 .pri 加 `LIBS += -L$$PWD/vendor -lexample`，清单加入 `<asset path="vendor/libexample.so">lib/libexample.so</asset>`，核对 SONAME、依赖和目标库文件名。已有 `LD_LIBRARY_PATH=app/native/lib:/usr/lib/qt4/lib`。优先把可移植业务规则拆成不依赖 BB10 的 C++98 核心，用主机测试覆盖分页、状态机、缓存和错误恢复（B2、A2、C2）。

## 构建到底做了什么

1. 在临时目录复制 app/。CLI 设 QNX_HOST、QNX_TARGET、`MAKEFLAGS=-I$QNX_TARGET/usr/include` 与 JRE 优先 PATH。项目源文件及原始清单不会被构建脚本改写。
2. 清单版本末位取源 buildId 与上次成功值加一两者较大者。计数范围 1–65535。更换电脑或丢失 build/counter 时，先在源清单设高于上次的起点。耗尽时提升 versionNumber，再以新版本从 1 开始。探针包和普通包共享计数。
3. `qmake -spec blackberry-armv7le-qcc CONFIG+=device app.pro` → `make -j4`。由 cascades10 规则出 o.le-v7/应用名.so。把它复制到清单要求的 arm/o.le-v7/。不要硬改 DESTDIR。构建标记由环境传给 .pro，避免 shell 吞掉带引号的宏。
4. `blackberry-nativepackager -package 名称.bar bar-descriptor.xml`。不签名、不申请 debug token。manifest 中 Development-Mode 可为 false。入口是 Qnx/Cascades，run_native 需 system="true"。
5. 检查 ZIP CRC、重复条目、常见签名文件、Manifest、ARM 动态符号 main、图标和 QML、探针模式。最后才更新产物及 latest.json。`./q20 package` 是完整重建的别名。`./q20 test` 复核最近一次成功产物、源指纹与 SHA-256，不执行 QML。构建失败时不要交付残留旧包。

### QML 文件路径是两层映射（V1）

```xml
<asset path="main.qml">assets/main.qml</asset>
<asset path="images/item.png">assets/images/item.png</asset>
```

path 取自 app/ 中的本地文件。元素文本决定 native/ 下的位置。运行时用 `asset:///main.qml` 与 `asset:///images/item.png`。打包后检查 `unzip -l build/TapBook.bar`。只看到 native/main.qml 会使这个入口失败。图标由清单直接引用，可保留 native/icon.png。

工具面向随附模板。现有纯 C++ UI 工程应复用环境、入口和打包原则，保留它自己的工程结构，不能直接套要求 main.qml 的检查。
