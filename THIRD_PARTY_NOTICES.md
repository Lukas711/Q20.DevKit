# Components and external dependencies · 组件和外部依赖

[English](#english) · [简体中文](#简体中文)

## English

The native examples target Qt 4.8.6, Cascades, QNX and BlackBerry 10 platform APIs. The Hub sample uses UDS and the invocation framework. The network sample uses Qt Network and the device trust store. The host tools call an independently supplied NDK, its JRE, GNU make and binutils. The SDK, headers, runtime libraries, certificates and firmware are not included.

The project icon was generated for Q20.DevKit using OpenAI image generation and selected by the project owner. It replaces the original placeholder in every template. The diagnostic library comes from earlier development tooling. The local Hub demonstration adapts an earlier messaging implementation. Historical application experiments are summarized in the [evidence index](evidence/source-map.md#english). The PocketTally offline stubs implement a small in-memory test interface.

Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms. Keep any additional dependencies you introduce documented separately.

### References and acknowledgments

A predecessor of the Hub template consulted [BBerryLife/Zalo10](https://github.com/BBerryLife/Zalo10) to debug the default Hub action. The relevant references are its [Hub integration](https://github.com/BBerryLife/Zalo10/blob/main/src/core/HubIntegration.cpp) and [invocation filters](https://github.com/BBerryLife/Zalo10/blob/main/bar-descriptor.xml). The key finding was that the item MIME type and the invocation target's pim URI filter must agree. The template uses its own local demonstration, account and message identifiers, validation and tests. Zalo10 has its own [GPL-3.0 license](https://github.com/BBerryLife/Zalo10/blob/main/LICENSE.txt).

BlackBerry's Cascades samples informed the platform notes on [notification permissions](https://github.com/blackberry/Cascades-Samples/blob/master/notifications/bar-descriptor.xml) and [app-provided message composition](https://github.com/blackberry/Cascades-Samples/blob/master/messages/src/MessageComposer.cpp). Those sample files carry Apache-2.0 notices.

These links credit technical references. No upstream source files, artwork or binaries from the projects linked above are included. Their own licenses apply to their materials. The [MIT license](LICENSE) covers the Q20.DevKit code, templates, examples and documentation supplied here. Preserve its copyright and permission notice when redistributing copies or substantial portions. Generated projects package the notice in native/Q20.DevKit-LICENSE.txt. Application authors can license their own additions separately.

### Simulator runtime (optional workflow)

The QEMU launch arguments, the one-byte PCnet compatibility patch parameters and `simulator/Dockerfile` are adapted from [onionmixer/mobiledev-env-BB10](https://github.com/onionmixer/mobiledev-env-BB10) (commit 99382e6733d12b93cfe9c36d12b5a61adeab155b, 2026-11-06) under the MIT License, Copyright (c) 2026 Peter Yoo:

```text
MIT License

Copyright (c) 2026 Peter Yoo

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

On request, `simulator/q20sim.py setup` downloads a prebuilt QEMU binary from [qemus/qemu-vmvga](https://github.com/qemus/qemu-vmvga/releases/tag/v1.03) (v1.03) and [DXVK native](https://github.com/doitsujin/dxvk/releases/tag/v2.7.1) (v2.7.1), verifies both by SHA-256, and builds a Debian-based container image with Mesa and `libvirglrenderer1`. None of these binaries or packages are redistributed in this repository; each remains under its own license. The BB10 simulator disk image and NDK are supplied separately by the user and are not included.

## 简体中文

原生示例依赖 Qt 4.8.6、Cascades、QNX 和 BlackBerry 10 平台 API。Hub 使用 UDS 和 Invocation，网络示例使用 Qt Network 与设备信任库。主机工具调用用户另备的 NDK、JRE、GNU make 和 binutils。仓库不附 SDK、头文件、运行库、证书或固件。

图标专为 Q20.DevKit 使用 OpenAI 图像生成工具制作，由项目所有者选定，已替换所有模板的占位图。诊断库源自早期开发工具，本地 Hub 演示改编自早期消息应用。[证据索引](evidence/source-map.md#简体中文)汇总历史实验。PocketTally 离线替身只实现内存测试接口。

Q20.DevKit 是独立的社区项目，与 BlackBerry Limited 无关联，未获得其认可、赞助或授权。 BlackBerry 及相关商标归各自权利人所有。产品名称仅用于说明兼容的设备和平台。 新增依赖请另行记录。

### 参考和致谢

Hub 模板的前身排查默认动作时参考了 [BBerryLife/Zalo10](https://github.com/BBerryLife/Zalo10) 的 [Hub 集成](https://github.com/BBerryLife/Zalo10/blob/main/src/core/HubIntegration.cpp)与[调用过滤器](https://github.com/BBerryLife/Zalo10/blob/main/bar-descriptor.xml)。条目的 MIME 必须与目标的 pim URI 过滤器匹配。本模板独立实现本地演示、账户与消息标识、校验和测试。Zalo10 使用 [GPL-3.0](https://github.com/BBerryLife/Zalo10/blob/main/LICENSE.txt)。

BlackBerry Cascades 示例为[通知权限](https://github.com/blackberry/Cascades-Samples/blob/master/notifications/bar-descriptor.xml)及[应用自有消息编辑器](https://github.com/blackberry/Cascades-Samples/blob/master/messages/src/MessageComposer.cpp)提供参考。所列示例文件附 Apache-2.0 声明。

以上两组仅为技术参考，仓库不包含其源码文件、美术或二进制，原材料适用各自许可。本项目提供的代码、模板、示例与文档使用 [MIT](LICENSE)。再分发副本或实质部分时保留版权与许可声明。生成项目将其打包至 native/Q20.DevKit-LICENSE.txt。作者可为原创部分另选许可。

### 可选模拟器运行环境

QEMU 启动参数、PCnet 单字节兼容修补参数和 `simulator/Dockerfile` 改编自 [onionmixer/mobiledev-env-BB10](https://github.com/onionmixer/mobiledev-env-BB10) 的 99382e6733d12b93cfe9c36d12b5a61adeab155b（2026-11-06）。适用 MIT，Copyright (c) 2026 Peter Yoo。完整许可原文保留在[英文部分](#english)。

执行 `python3 simulator/q20sim.py setup` 时，工具按需下载 [qemus/qemu-vmvga v1.03](https://github.com/qemus/qemu-vmvga/releases/tag/v1.03) 和 [DXVK native 2.7.1](https://github.com/doitsujin/dxvk/releases/tag/v2.7.1)，核验 SHA-256，构建包含 Mesa 与 libvirglrenderer1 的 Debian 容器镜像。仓库不分发上述二进制或软件包，各自适用原许可。用户另备 BB10 模拟器磁盘和 NDK。
