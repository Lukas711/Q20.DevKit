# Components and external dependencies

The native examples target Qt 4.8.6, Cascades, QNX and BlackBerry 10 platform APIs. The Hub sample uses UDS and the invocation framework. The network sample uses Qt Network and the device trust store. The host tools call an independently supplied NDK, its JRE, GNU make and binutils. The SDK, headers, runtime libraries, certificates and firmware are not included.

The project icon was generated for Q20.DevKit using OpenAI image generation and selected by the project owner. It replaces the original placeholder in every template. The diagnostic library comes from earlier development tooling. The local Hub demonstration adapts an earlier messaging implementation. Historical application experiments are summarized in the [evidence index](evidence/source-map.md). The PocketTally offline stubs implement a small in-memory test interface.

Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms. Keep any additional dependencies you introduce documented separately.

## References and acknowledgments

A predecessor of the Hub template consulted [BBerryLife/Zalo10](https://github.com/BBerryLife/Zalo10) to debug the default Hub action. The relevant references are its [Hub integration](https://github.com/BBerryLife/Zalo10/blob/main/src/core/HubIntegration.cpp) and [invocation filters](https://github.com/BBerryLife/Zalo10/blob/main/bar-descriptor.xml). The key finding was that the item MIME type and the invocation target's pim URI filter must agree. The template uses its own local demonstration, account and message identifiers, validation and tests. Zalo10 has its own [GPL-3.0 license](https://github.com/BBerryLife/Zalo10/blob/main/LICENSE.txt).

BlackBerry's Cascades samples informed the platform notes on [notification permissions](https://github.com/blackberry/Cascades-Samples/blob/master/notifications/bar-descriptor.xml) and [app-provided message composition](https://github.com/blackberry/Cascades-Samples/blob/master/messages/src/MessageComposer.cpp). Those sample files carry Apache-2.0 notices.

These links credit technical references. No upstream source files, artwork or binaries from the projects linked above are included. Their own licenses apply to their materials. The [MIT license](LICENSE) covers the Q20.DevKit code, templates, examples and documentation supplied here. Preserve its copyright and permission notice when redistributing copies or substantial portions. Generated projects package the notice in native/Q20.DevKit-LICENSE.txt. Application authors can license their own additions separately.

## Simulator runtime (optional workflow)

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
