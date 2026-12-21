# Q20.DevKit · Security and privacy · 安全与隐私

[English](#english) · [简体中文](#简体中文)

## English

Use synthetic data for testing. Keep the SDK, private keys, device addresses, local environment files and build folders out of Git. The legacy deployment tool receives the password in process arguments. Use a trusted host, disable shell tracing and unset the variables after use.

Any connection, status query, transfer, installation or Hub operation requires current permission from the device owner. A same-ID install can stop a running app. Never uninstall as a routine update step.

Probe builds listen on all interfaces over plaintext HTTP. The temporary key is embedded in the diagnostic binary. Scene dumps can expose input and messages. Use an isolated development network. Never publish a probe BAR, key, raw logs or screenshots with personal content. Build and test an ordinary BAR before handoff.

For a sensitive report, use a private maintainer channel if available. If none is available, request a private contact without describing the issue publicly. Send a minimal sanitized reproduction with the kit version and affected template. Do not send credentials.

The optional simulator workflow binds every forwarded service to `127.0.0.1` only. The simulator image's telnet uses a fixed developer account, its qconn debug agent and deploy endpoint are unauthenticated, and the QMP socket and VNC endpoint grant full control of the VM. Keep them on loopback, avoid shared multi-user hosts and stop the VM when finished. `setup` verifies downloaded runtime archives by SHA-256 and applies a one-byte compatibility patch to the downloaded QEMU binary. Simulator runs use synthetic data like device tests. Keep `build/sim/`, `Q20_SIM_HOME`, VMDKs and snapshots private. Docker uses host networking. Guest outbound traffic is restricted by default; setting `Q20_SIM_NET=open` lets the guest reach external networks through the host while forwards stay on loopback, so enable it only when needed. Initial setup can download runtime dependencies. Review [setup](docs/simulator.md#english).

## 简体中文

只用合成数据测试。SDK、私钥、设备地址、本地环境文件和构建目录不得进入 Git。旧部署器通过进程参数接收密码。仅在可信主机运行，关闭 shell 跟踪并在用后清除变量。

连接、状态查询、传输、安装或操作 Hub 均须获得设备所有者本次授权。同 ID 安装可能停止正在运行的应用。更新时不要默认卸载。

探针通过明文 HTTP 监听所有网卡，临时密钥内嵌于诊断程序。场景树可能包含输入和消息。仅在隔离网络上使用。禁止公开探针包、密钥、原始日志或含个人信息的截图。交付前重新构建并检查普通 BAR。

敏感问题请通过私密渠道联系维护者。没有渠道时只公开询问联系方法。提供最短脱敏复现、工具包版本及受影响模板，不附凭据。

[模拟器](docs/simulator.md#简体中文)使用 Docker 主机网络，转发服务仅绑定 `127.0.0.1`。客体 telnet 使用固定开发账户，qconn 和部署端点缺少认证，QMP 套接字与 VNC 能完全控制虚拟机。保持回环绑定，避免多人共享主机，用完及时 stop。客体默认限制外网；仅在需要时设置 `Q20_SIM_NET=open` 放开客体通过宿主机出站（转发端口仍仅限回环）。首次 setup 可能联网下载运行依赖，对 QEMU 和 DXVK 校验 SHA-256 并为 QEMU 应用单字节兼容修补。使用合成数据。`build/sim/`、`Q20_SIM_HOME`、VMDK 和快照均须保密。
