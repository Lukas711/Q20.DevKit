# Networking, storage, lifecycle and media · 网络、存储、生命周期和媒体

[English](#english) · [简体中文](#简体中文)

## English

### First request (V2, B1, T2)

The [VM](simulator.md#english) blocks external networking. Check initial UI and the expected restricted-network error as observed in [S2](../evidence/simulator-v1.3.0.md#english). For [hardware acceptance](acceptance.md#english), network loads system roots in QThread after a click, adds them to defaults on the model thread and creates QNetworkAccessManager (QNAM). It sends one HTTPS HEAD and shows HTTP status and Qt error. Use a bounded GET if your service lacks HEAD. [V2](../evidence/device-v1.1.md#english) recorded HTTP 200, Qt 0, 125 system roots and preparation of 4724 then 2 ms in one process. [V4](../evidence/device-v1.3.1.md#english) repeated the two successful requests with preparation of 4876 then 0 ms. Measure other services independently.

```cpp
// Log counts for each set only. Keep certificates and requests private.
QSslSocket::addDefaultCaCertificates(systemRoots);
QNetworkAccessManager *manager = new QNetworkAccessManager(this);
```

- Two projects observed zero default and 125 system roots. Counts vary. Reading took 3.7–4.3 s. QTimer::singleShot(0, ...) still runs on the current thread. T2 read private cached PEM in 99–105 ms but expired roots made rebuild-on-any-expiry unreliable. The template reads once per process. Keep verification enabled. Check clock, hostname, chain and service protocols.
- For Qt 4 timeouts use a one-shot timer and a slot calling the ordinary virtual reply->abort(). On finished stop the timer, check errors and status and call deleteLater. Ignore stale generations after account, page or seek changes. Bound concurrency and reserve interactive capacity per host.
- Define success per endpoint. Validate fields and types, distinguishing empty pages, end of paging, permission errors, error payloads and parse failures. Avoid repeating uncertain writes. Scope auth headers by host and reconsider redirects. Link -lbbdata for bb::data::JsonDataAccess, loadFromBuffer, hasError, QVariantMap/List and file load/save. Qt 4 lacks QJsonDocument.
- For push check server long polling first. Historical Engine.IO polling required continued GETs, heartbeats, deduplication and resync. Qt 4 lacks QWebSocket. Consider an adapter only where needed and deployable.

### Storage (T2, A2, D1)

| Need | Location and constraints |
|---|---|
| Icons, fonts, static data | Read-only app/native assets |
| Preferences and counters | QSettings with stable organization and app keys. Migrate before changing a manifest name that overrides the default |
| Private JSON and SQLite | Create a subdirectory under QDir::homePath(), check mkpath and writes. Avoid sandbox root and db/. Uninstall clears data |
| Exports and downloads | Request access_shared when needed. Resolve shared/music or removable/sdcard per account. Check permission, writes, free space and card removal. Warn on denial instead of silently using disposable private storage |
| Evictable cache | Manage completed files, index and budget separately. Exclude user downloads from LRU and isolate accounts and servers |

Use QSQLITE and `QT += sql` as needed. Verify affected rows after transactions. Prefer bindValue(index, list) for repeated execBatch. Keep credentials away from shared storage, logs and scene trees. Directory changes apply to new jobs only. Keep stable identity in portable sidecar manifests and handle collisions and missing files on rescan.

### Background, synchronization and exit (T2, A2, C3)

A terminal without background permission kept its PID for about half an hour but added only six heartbeats. On resume check connections, session, server version and pending work. Refresh the current page as needed while retaining the anchor. Debounce draft saves with a deadline. Leave only cleanup for exit.

Request `<permission>run_when_backgrounded</permission>` for sustained work such as playback. A 10 ms timer measured 10.6 ms foreground and 15.7 ms background. Stress each mode. Test close, reclamation, lock and resume separately. No standalone headless template is provided. Queue cross-thread work, bound waits, serialize shared transport and pair receipts by ID. Release timed-out slots and distinguish failed from unconfirmed.

### Audio and video (B1, A2)

1. Begin with known local media, then add networking. A progressive MP4 with muxed audio and video served as baseline. Size ForeignWindowControl inside a Container. Match MediaPlayer windowId and windowGroupId, set PrimaryDisplay, source and playback. Check binding, Started, position and actual frames. Compare with long text removed. A 30 KB label once slowed playback. Retest service formats.
2. Distinguish unknown length from zero bytes. For seekable Range restarts disconnect the old reply, reset offsets and check 206, Content-Range start and resource identity. Never splice a full 200 response at an old offset. Apply backpressure for live or nonseekable streams.
3. Measure unconsumed bytes ahead of the decoder. Limit QNetworkReply buffering and resume at the low mark without waiting for another readyRead. A2 switched from waiting for 64 KiB to reading up to 16 KiB with partial frames carried over. Starting high/low marks were 4/1.5 MiB playing and 2 MiB/512 KiB paused. Two tracks ran 607.9 s without underruns under that load.
4. Use a bounded writer queue. Drop cache work to protect playback. Append to .part, validate, rename and index. Abandon writes after seek holes. Reconcile index, orphans, validators, account and transcode settings on restart. Test disconnect, reopen, partial files and low space.
5. Writes can succeed after headphone disconnect. A2 subscribed to BPS audiodevice events in a worker using bps_initialize, timed bps_get_event, unsubscribe and shutdown. Join at exit. Pause on headphone-to-speaker changes. FM capability and symbols were present but both CreateRadioDevice calls returned 12 for unknown reasons.

## 简体中文

[模拟器](simulator.md#简体中文)限制外网，可检查初始界面和预期受限网络错误，见 [S2](../evidence/simulator-v1.3.0.md#简体中文)。联网结果按[真机验收](acceptance.md#简体中文)核对。

### 从一次请求开始（V2、B1、T2）

network 模板在按键后由 QThread 读系统证书，线程完成后在模型线程装入默认集合，再创建 QNetworkAccessManager（QNAM）。仅发一次 HTTPS HEAD，显示 HTTP 状态与 Qt 错误号。将示例地址换成自己的端点，服务不支持 HEAD 时可改用有界 GET。[V2](../evidence/device-v1.1.md#简体中文) 在同一进程内记录两次 HTTP 200、Qt 0，125 张系统根，准备耗时 4724 ms、2 ms。[V4](../evidence/device-v1.3.1.md#简体中文) 复验两次请求均成功，准备耗时 4876 ms、0 ms。其他服务的性能需独立测量。

```cpp
// 诊断时分别记录两个集合的数量，避免打印证书或请求内容。
QSslSocket::addDefaultCaCertificates(systemRoots);
QNetworkAccessManager *manager = new QNetworkAccessManager(this);
```

- 历史 Q20 两个项目都见过默认 0、系统 125。真实数量取决于设备。系统根读取约 3.7–4.3 秒，QTimer::singleShot(0, ...) 只延后执行，仍会占用当前线程。T2 的私有 PEM 缓存重读约 99–105 ms，已有过期根会令“任意过期就重建”失效。模板按进程读取一次，避免维护持久信任副本。保留证书验证，检查时钟、域名、证书链及服务支持的协议。旧 Qt 的 HTTPS 实测成功不能推及所有现代服务。
- Qt 4 没有现代请求超时接口。模板让单次 QTimer 调自有槽再调用 reply->abort()。SDK 里的 abort 是普通虚函数。finished 停计时、处理错误和状态、deleteLater。切换账号、页面或 seek 时，用请求代次丢弃晚到的响应。限制并发并给交互请求预留位置，勿让封面请求塞满同一主机的连接。
- 按端点定义成功条件。读取应检查期望字段及类型，区分合法空数组、分页结束、权限拒绝、错误载荷和解析失败。写入可能只有回执，不能在结果不明时无限重发。认证头限定目标主机，跨主机重定向重新判断。数据检查可用 `bb::data::JsonDataAccess`，链接 -lbbdata，用 loadFromBuffer、hasError 与 QVariantMap/List；文件用 load/save。Qt 4 没有 QJsonDocument。
- 需要推送时先验证服务端是否提供长轮询。历史终端应用的 Engine.IO polling 成功依赖服务支持，需持续续接 GET、维护心跳、去重和断线重同步。Qt 4 无 QWebSocket。仅当协议需要且能部署时再考虑适配服务。

### 存储选择（T2、A2、D1）

| 需求 | 位置和做法 | 易错点 |
|---|---|---|
| 图标、字体、静态数据 | app/native 下打包，只读 | 别修改 assets |
| 偏好、小计数 | QSettings，固定组织与应用键 | 默认应用名可能按清单 name 覆盖，改名先迁移 |
| 私有 JSON、SQLite | QDir::homePath() 下新建子目录，检查 mkpath 与写入结果 | 别写沙箱根或 db/。卸载清除 data |
| 用户导出和下载 | 按需申请 access_shared，推导当前账号下 shared/music 或 removable/sdcard | 检查授权、可写、可用空间、拔卡。拒绝时明确提示，避免静默存入会随卸载消失的目录 |
| 可淘汰缓存 | 完整文件、索引、容量预算单独管理 | 用户主动下载不参与 LRU。账号和服务器切换必须隔离 |

写入 SQLite 可用 QSQLITE，必要时在 .pri 声明 QT += sql。事务后检查实际行数，复用 execBatch 时优先 bindValue(index, list)，不要只看返回值。不要把私有凭据放在共享存储、日志或场景树中。切换下载目录只改变新任务，旧任务保留入队时路径。可携带目录用旁挂清单保存稳定身份，重扫时处理重名及文件丢失。

### 前后台、同步与进程退出（T2、A2、C3）

历史终端应用无后台权限时观察到同一 PID 休眠约半小时而心跳只增长 6 次。不要把进程存在当作定时器在走。前台恢复重新检查连接、会话、服务端版本和未完成操作，按需拉当前页面，保留原列表锚点。避免无条件清空再拉。编辑草稿在内容变动后有界延迟保存，退出回调只做收尾。

确有持续播放等需求再声明 `<permission>run_when_backgrounded</permission>`。历史音频应用的 10 ms 周期测得前台 10.6、后台 15.7 ms，应分别压测。用户关闭、系统回收、锁屏与切前台分开验收。没有独立 headless 服务模板。跨线程请求用队列和有界等待，读写同一传输通道要串行化；回执按请求 ID 归属，超时释放占位并区分失败和未确认。

### 音视频的最短验证路线（B1、A2）

1. 先验证已知可播放的本地音视频文件，再叠加网络。历史视频应用用复用音视频的渐进 MP4 做基准。ForeignWindowControl 放在 Container 内，分配明确尺寸。MediaPlayer 的 windowId 和 windowGroupId 对应表面，设置 PrimaryDisplay，再设源和播放。记录绑定、Started、位置增量并观察实屏。去掉长文本布局做同片对照，历史 30 KB Label 曾拖慢播放。不同服务的格式选择需重新测。
2. 长度未知有别于零字节。可定位流重开 Range 时先解绑旧 reply，重置缓冲偏移，再请求新范围。核对 206、Content-Range 起点与资源身份。遇到 200 全体响应不能拼进旧偏移。直播和不可定位转码流改用背压，避免断开重开丢位。
3. 缓冲水位按解码器前方未消费字节算，限制 QNetworkReply 本身的读取缓冲。降到低水位主动恢复读取，已有缓冲数据未必再发 readyRead。A2 的 WAV 样本把等待 64 KiB 改为最多读 16 KiB，跨次保留残帧。播放高/低 4/1.5 MiB，暂停 2 MiB/512 KiB 是那批样本的起点。两曲 607.9 秒欠载为零，不保证所有后台负载。
4. 缓存写线程用有界队列，忙时放弃缓存，播放优先。连续写 .part，完整校验后再改名和入索引，seek 出现空洞则停止写该条。重启核对索引、孤儿文件、服务端验证器、账号和转码参数。故障注入要覆盖断网、重开、半文件与空间不足。
5. 耳机拔出后音频写入仍可能成功。A2 监听 BPS audiodevice 事件，在线程内 bps_initialize、订阅、限时 bps_get_event、停订阅并 shutdown，退出等待线程结束。检测私听设备转扬声器后暂停。另见 FM 实验，查询可用、导出符号存在，实际 CreateRadioDevice 两种调用仍返回 12，原因未定。
