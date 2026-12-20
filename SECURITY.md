# Q20.DevKit · Security and privacy

Use synthetic data for testing. Keep the SDK, private keys, device addresses, local environment files and build folders out of Git. The legacy deployment tool receives the password in process arguments. Use a trusted host, disable shell tracing and unset the variables after use.

Any connection, status query, transfer, installation or Hub operation requires current permission from the device owner. A same-ID install can stop a running app. Never uninstall as a routine update step.

Probe builds listen on all interfaces over plaintext HTTP. The temporary key is embedded in the diagnostic binary. Scene dumps can expose input and messages. Use an isolated development network. Never publish a probe BAR, key, raw logs or screenshots with personal content. Build and test an ordinary BAR before handoff.

For a sensitive report, use a private maintainer channel if available. If none is available, request a private contact without describing the issue publicly. Send a minimal sanitized reproduction with the kit version and affected template. Do not send credentials.

The optional simulator workflow binds every forwarded service to `127.0.0.1` only. The simulator image's telnet uses a fixed developer account, its qconn debug agent and deploy endpoint are unauthenticated, and the QMP socket and VNC endpoint grant full control of the VM. Keep them on loopback, avoid shared multi-user hosts and stop the VM when finished. `setup` verifies downloaded runtime archives by SHA-256 and applies a one-byte compatibility patch to the downloaded QEMU binary. Simulator runs use synthetic data like device tests.

## 中文摘要

真机操作前先获授权。同 ID 更新可能停止应用。旧部署器通过进程参数接收密码，限可信主机使用。探针通过明文 HTTP 监听所有接口，只使用隔离网络和合成数据。禁止公开探针包、凭据、真实消息和原始日志。安全问题请私下联系维护者，未有私密渠道时只公开请求联系方式。可选模拟器将所有转发端口限制在 `127.0.0.1`，但客体 telnet、qconn、部署端口与 QMP/VNC 缺乏强认证，勿在共享主机长期暴露并及时停止容器；模拟器下载均做 SHA-256 校验，测试同样只使用合成数据。
