# Q20.DevKit · Classic Q20 越狱 v4 原生工程

Q20.DevKit 是独立社区工具。app/Q20.DevKit-NOTICE.txt 说明工具包与 BlackBerry Limited 的关系，构建时随包附带。
在此目录执行 ./q20 doctor 和 ./q20 build，随后 ./q20 test 核对 build/ 中的最近一包。仅 build --probe 编入带临时访问密钥的明文局域网诊断服务，禁止分发。任何真机操作先获得用户确认。使用本机 BB10_NDK 与 BB10_JRE。
Qt 4.8.6、C++98、Cascades 1.0。编辑 app/main.qml 与 app/src，新增源文件、Q_OBJECT 头加入 app/feature.pri，资源加入 app/bar-descriptor.xml。保留导出入口、UTF-8 初始化及 setScene。更改身份需同步清单、q20.json、.pro 和源代码。构建只复制 app/。保护 build/counter，跨机器更新先提高 buildId。编译通过不代表已上机。

app/Q20.DevKit-LICENSE.txt 适用于复用的工具和模板，清单将其打包进 BAR。分发包含这些组件的工程时保留声明。应用作者自行决定原创部分的许可。
