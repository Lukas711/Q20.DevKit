#include "bb10probe.hpp"
#include "key.hpp"
#include <QTimer>

#include <QCoreApplication>
#include <QDateTime>
#include <QHostAddress>
#include <QTcpServer>
#include <QTcpSocket>
#include <QUrl>

// BB10_BUILD_STAMP 由 build-*.sh 通过环境变量注入到 qmake 的 DEFINES。
// 两层宏是为了可靠地把它变成字符串字面量（一层的话宏不会被展开）。
#define PROBE_STRINGIFY2(x) #x
#define PROBE_STRINGIFY(x) PROBE_STRINGIFY2(x)

namespace {

// 把 "/cmd/ui.tap?x=1" 拆成 path="/cmd/ui.tap" 与 query="x=1"
void splitTarget(const QByteArray &target, QByteArray *path, QByteArray *query)
{
    const int q = target.indexOf('?');
    if (q < 0) {
        *path = target;
        query->clear();
    } else {
        *path = target.left(q);
        *query = target.mid(q + 1);
    }
}

QMap<QString, QString> parseQuery(const QByteArray &query)
{
    QMap<QString, QString> out;
    const QList<QByteArray> parts = query.split('&');
    for (int i = 0; i < parts.size(); ++i) {
        if (parts.at(i).isEmpty()) {
            continue;
        }
        const int eq = parts.at(i).indexOf('=');
        const QByteArray rawKey = eq < 0 ? parts.at(i) : parts.at(i).left(eq);
        const QByteArray rawVal = eq < 0 ? QByteArray() : parts.at(i).mid(eq + 1);
        // 百分号解码：中文、空格、'&' 都要能传进来
        const QString key = QUrl::fromPercentEncoding(rawKey);
        const QString val = QUrl::fromPercentEncoding(rawVal);
        out.insert(key, val);
    }
    return out;
}

} // namespace

QByteArray probeJsonEscape(const QString &s)
{
    QByteArray out;
    const QByteArray utf8 = s.toUtf8();
    for (int i = 0; i < utf8.size(); ++i) {
        const unsigned char c = static_cast<unsigned char>(utf8.at(i));
        switch (c) {
        case '"':  out += "\\\"";  break;
        case '\\': out += "\\\\";  break;
        case '\n': out += "\\n";   break;
        case '\r': out += "\\r";   break;
        case '\t': out += "\\t";   break;
        default:
            if (c < 0x20) {
                // 控制字符必须转义，否则产出的不是合法 JSON
                out += QByteArray("\\u00") + QByteArray::number(c, 16).rightJustified(2, '0');
            } else {
                out += static_cast<char>(c);   // UTF-8 多字节原样透传
            }
        }
    }
    return out;
}

Probe *Probe::instance()
{
    static Probe *s = 0;
    if (!s) {
        s = new Probe();
    }
    return s;
}

Probe::Probe(QObject *parent)
    : QObject(parent), m_server(0), m_port(0)
{
    // 探针自己知道的、与业务无关的那几个环境值。
    // **设备相关的（分辨率、型号、路径）由应用 setEnv 填** —— 探针不认识设备。
    m_env.insert("qtVersion", QString::fromLatin1(qVersion()));
    if (QCoreApplication::instance()) {
        m_env.insert("appName", QCoreApplication::instance()->applicationName());
    }
#ifdef BB10_BUILD_STAMP
    {
        QString stamp = QString::fromLatin1(PROBE_STRINGIFY(BB10_BUILD_STAMP));
        // .pro 里那个 DEFINES 常常把值写成带引号的字符串字面量，
        // 经宏展开后会**带着引号**。两条路都容错，免得日志里出现
        // buildStamp="2026-10-11T06:46" 这种带引号的怪值。
        if (stamp.size() >= 2 && stamp.startsWith('"') && stamp.endsWith('"')) {
            stamp = stamp.mid(1, stamp.size() - 2);
        }
        m_env.insert("buildStamp", stamp);
    }
#else
    m_env.insert("buildStamp", QString("(未注入)"));
#endif
}

Probe::~Probe()
{
}

// ════════════════════════════════════════════════════════════════════════
// 日志缓冲
// ════════════════════════════════════════════════════════════════════════
//
// 两条上限都来自真机实测，别改：
//
//  1. **缓冲必须有上限**：Q20 只有 2 GB RAM，长时间运行的日志无界增长会拖垮设备。
//  2. **一次砍掉一批，不要逐行 removeFirst**：逐行是 O(n²)。
//     溢出时一次丢 TrimChunk 行，把均摊成本摊薄。
void Probe::log(const QString &line)
{
    m_lines.append(line);
    if (m_lines.size() > MaxBufferedLines) {
        for (int i = 0; i < TrimChunk && !m_lines.isEmpty(); ++i) {
            m_lines.removeFirst();
        }
    }
}

void Probe::pair(const QString &key, const QString &value)
{
    log(QString("[%1] %2").arg(key, value));
}

void Probe::section(const QString &title)
{
    log(QString("──────── %1 ────────").arg(title));
}

QString Probe::logText() const
{
    return m_lines.join("\n") + "\n";
}

QString Probe::logTail(int maxLines) const
{
    const int n = qMin(maxLines, m_lines.size());
    // ⚠️ Qt 4.8 坑：`QStringList::mid()` 是从 `QList<QString>` 继承来的，
    // 返回的是 **QList<QString>**（QStringList 没有重写 mid），而 QList
    // **没有 join()**。直接链式写 `.mid(...).join()` 编不过，报的还是一句
    // 看不懂的 "class QList<QString> has no member named 'join'"。
    // 显式构造回 QStringList 即可（QStringList 有从 QList<QString> 的隐式构造）。
    return QStringList(m_lines.mid(m_lines.size() - n)).join("\n");
}

void Probe::clearLog()
{
    m_lines.clear();
}

// ════════════════════════════════════════════════════════════════════════
// 状态 / 命令 / 环境 —— 注册制
// ════════════════════════════════════════════════════════════════════════
void Probe::setValue(const QString &key, const QString &value)
{
    m_values.insert(key, value);
}

void Probe::setValue(const QString &key, int value)
{
    m_values.insert(key, QString::number(value));
}

void Probe::removeValue(const QString &key)
{
    m_values.remove(key);
}

void Probe::addReceiver(const QString &prefix, ProbeReceiver *receiver)
{
    if (receiver) {
        m_receivers.insert(prefix, receiver);
    }
}

void Probe::setEnv(const QString &key, const QString &value)
{
    m_env.insert(key, value);
}

// ════════════════════════════════════════════════════════════════════════
// HTTP 服务
// ════════════════════════════════════════════════════════════════════════
bool Probe::start(quint16 port)
{
    if (port == 0 || m_server) {
        return false;   // 端口为 0 时停用。本包普通构建不编入此文件。
    }
    m_server = new QTcpServer(this);
    connect(m_server, SIGNAL(newConnection()), this, SLOT(onNewConnection()));
    if (!m_server->listen(QHostAddress::Any, port)) {
        pair("探针", QString("监听 %1 失败").arg(port));
        delete m_server;
        m_server = 0;
        return false;
    }
    m_port = m_server->serverPort();
    m_env.insert("probePort", QString::number(m_port));
    pair("探针", QString("http://<设备IP>:%1/  （/help 列出全部路由）").arg(m_port));
    return true;
}

quint16 Probe::port() const
{
    return m_port;
}

void Probe::stop()
{
    if (m_server) {
        m_server->close();
        m_server->deleteLater();
        m_server = 0;
        m_port = 0;
    }
}

void Probe::onNewConnection()
{
    while (m_server && m_server->hasPendingConnections()) {
        QTcpSocket *socket = m_server->nextPendingConnection();
        connect(socket, SIGNAL(readyRead()), this, SLOT(onReadyRead()));
        connect(socket, SIGNAL(disconnected()), socket, SLOT(deleteLater()));
        connect(socket, SIGNAL(disconnected()), this, SLOT(discardBuffer()));
        socket->setReadBufferSize(16384);
        QTimer *limit = new QTimer(socket);
        connect(limit, SIGNAL(timeout()), this, SLOT(expireSocket()));
        limit->setSingleShot(true);
        limit->start(8000);
        m_buffers.insert(socket, QByteArray());
    }
}

// 请求解析。
//
// ⚠️ 一次 readAll 未必收全一个请求（TCP 是流）。原实现直接
// `readAll()` 然后 contains('\n') 就往下走，curl 一次性发完所以碰巧能用 ——
// 但那是**碰巧**。这里按 socket 累积到请求头结束（\r\n\r\n）再处理。
void Probe::expireSocket()
{
    QTcpSocket *socket = qobject_cast<QTcpSocket *>(sender()->parent());
    if (socket) socket->abort();
}

void Probe::discardBuffer()
{
    m_buffers.remove(qobject_cast<QTcpSocket *>(sender()));
}

void Probe::onReadyRead()
{
    QTcpSocket *socket = qobject_cast<QTcpSocket *>(sender());
    if (!socket) {
        return;
    }
    // 已经处理过、正在断开连接的 socket 不该再攒 —— 否则会在表里
    // 留下一条空记录。用 find 而不是 operator[]，后者会**顺手插入**。
    QHash<QTcpSocket *, QByteArray>::iterator slot = m_buffers.find(socket);
    if (slot == m_buffers.end()) {
        socket->readAll();
        return;
    }
    *slot += socket->readAll();

    const int headEnd = slot->indexOf("\r\n\r\n");
    if (headEnd < 0) {
        if (slot->size() > 8192) {    // 防御：不是 HTTP 请求就别攒了
            m_buffers.erase(slot);
            socket->disconnectFromHost();
        }
        return;
    }

    const QByteArray head = slot->left(headEnd);
    m_buffers.erase(slot);

    // Per-build local key. HTTP remains plaintext: isolated test networks only.
    if (!head.split('\n').contains(QByteArray("X-Q20-Key: " Q20_KEY "\r")) &&
        !head.endsWith("\r\nX-Q20-Key: " Q20_KEY)) {
        send(socket, "403 Forbidden", "text/plain", "wrong probe key\n");
        return;
    }
    const int lineEnd = head.indexOf("\r\n");
    const QByteArray requestLine = lineEnd < 0 ? head : head.left(lineEnd);

    // 只认 GET。**不去实现 POST**：探针是开发工具，GET + 查询串让宿主侧
    // 一条 curl 就能用，少一层要 escape 的东西。（代价是"改状态用 GET"
    // 语义上不纯 —— 对局域网内的开发工具，这个代价换来的简单是划算的。）
    if (!requestLine.startsWith("GET ")) {
        send(socket, "405 Method Not Allowed", "text/plain", "only GET\n");
        return;
    }

    // ⚠️ 长度要显式判负。`mid(4, lastIndexOf(' ') - 4)` 在请求行没有空格时
    // 会算出负数，而 Qt **把负长度当成"取到末尾"** —— 于是能跑，但那是碰巧。
    // （原 Logger.cpp 里记着同一个坑，那边是在 /shot/N 的解析上踩到的。）
    const int lastSpace = requestLine.lastIndexOf(' ');
    const QByteArray target = (lastSpace > 4) ? requestLine.mid(4, lastSpace - 4)
                                              : QByteArray("/");

    QByteArray path, query;
    splitTarget(target, &path, &query);

    const QByteArray p = path;

    if (p == "/") {
        routeLog(socket, requestLine);
    } else if (p == "/env") {
        routeEnv(socket);
    } else if (p == "/state") {
        routeState(socket);
    } else if (p == "/help" || p == "/routes") {
        routeHelp(socket);
    } else if (p == "/cmd" || p.startsWith("/cmd/")) {
        routeCmd(socket, query, p);
    } else {
        sendJson(socket, QByteArray("{\"error\":\"no such route\"}\n"), "404 Not Found");
    }
}

void Probe::send(QTcpSocket *socket, const QByteArray &status,
                 const QByteArray &contentType, const QByteArray &body)
{
    QByteArray resp;
    resp += "HTTP/1.1 " + status + "\r\n";
    resp += "Content-Type: " + contentType + "\r\n";
    resp += "Content-Length: " + QByteArray::number(body.size()) + "\r\n";
    resp += "Cache-Control: no-store\r\n";
    resp += "Connection: close\r\n\r\n";
    resp += body;
    socket->write(resp);
    socket->flush();
    socket->disconnectFromHost();
}

void Probe::sendJson(QTcpSocket *socket, const QByteArray &json, const QByteArray &status)
{
    send(socket, status, "application/json; charset=utf-8", json);
}

void Probe::routeLog(QTcpSocket *socket, const QByteArray &requestLine)
{
    Q_UNUSED(requestLine)
    send(socket, "200 OK", "text/plain; charset=utf-8", logText().toUtf8());
}

void Probe::routeEnv(QTcpSocket *socket)
{
    QByteArray j = "{\n";
    bool first = true;
    for (QMap<QString, QString>::const_iterator it = m_env.constBegin();
         it != m_env.constEnd(); ++it) {
        if (!first) {
            j += ",\n";
        }
        first = false;
        j += "  \"" + probeJsonEscape(it.key()) + "\": \""
             + probeJsonEscape(it.value()) + "\"";
    }
    j += "\n}\n";
    sendJson(socket, j);
}

void Probe::routeState(QTcpSocket *socket)
{
    QByteArray j = "{\n";
    bool first = true;
    for (QMap<QString, QString>::const_iterator it = m_values.constBegin();
         it != m_values.constEnd(); ++it) {
        if (!first) {
            j += ",\n";
        }
        first = false;
        j += "  \"" + probeJsonEscape(it.key()) + "\": \""
             + probeJsonEscape(it.value()) + "\"";
    }
    j += "\n}\n";
    sendJson(socket, j);
}

void Probe::routeHelp(QTcpSocket *socket)
{
    QByteArray j = "{\n  \"routes\": [\"/\", \"/env\", \"/state\","
                   " \"/cmd/<name>?k=v\", \"/help\"],\n";
    j += "  \"envKeys\": [";
    bool first = true;
    for (QMap<QString, QString>::const_iterator it = m_env.constBegin();
         it != m_env.constEnd(); ++it) {
        if (!first) {
            j += ", ";
        }
        first = false;
        j += "\"" + probeJsonEscape(it.key()) + "\"";
    }
    j += "],\n  \"stateKeys\": [";
    first = true;
    for (QMap<QString, QString>::const_iterator it = m_values.constBegin();
         it != m_values.constEnd(); ++it) {
        if (!first) {
            j += ", ";
        }
        first = false;
        j += "\"" + probeJsonEscape(it.key()) + "\"";
    }
    j += "],\n  \"commands\": [";
    first = true;
    for (QMap<QString, ProbeReceiver *>::const_iterator it = m_receivers.constBegin();
         it != m_receivers.constEnd(); ++it) {
        const QStringList names = it.value()->probeCommands();
        for (int i = 0; i < names.size(); ++i) {
            if (!first) {
                j += ", ";
            }
            first = false;
            j += "\"" + probeJsonEscape(names.at(i)) + "\"";
        }
    }
    j += "]\n}\n";
    sendJson(socket, j);
}

void Probe::routeCmd(QTcpSocket *socket, const QByteArray &query, const QByteArray &path)
{
    QString name = QUrl::fromPercentEncoding(path.mid(5));   // 去掉 "/cmd/"

    const QMap<QString, QString> args = parseQuery(query);

    // 找一个前缀匹配的接收方。取**最长**匹配，这样既能注册宽泛的
    // "ui"，也能给某个子域注册更具体的 "ui.list"（后者优先）。
    ProbeReceiver *best = 0;
    int bestLen = -1;
    for (QMap<QString, ProbeReceiver *>::const_iterator it = m_receivers.constBegin();
         it != m_receivers.constEnd(); ++it) {
        const QString &prefix = it.key();
        bool matches = false;
        if (prefix.isEmpty()) {
            matches = true;
        } else if (name == prefix) {
            matches = true;
        } else if (name.startsWith(prefix + ".")) {
            matches = true;
        }
        if (matches && prefix.length() > bestLen) {
            best = it.value();
            bestLen = prefix.length();
        }
    }

    if (!best) {
        sendJson(socket, "{\"ok\":false,\"error\":\"no receiver for this command\"}\n",
                 "404 Not Found");
        return;
    }

    // 参数以**已解码的键值对**交给接收方：探针不理解参数的含义，
    // 但也不再把它拍平成字符串（见头文件里那段说明：拍平会让含 '&' 的值出错）。
    const QString result = best->probeCommand(name, args);
    if (result.isNull()) {
        // 接收方回 null = 不认识这个命令。**报错，不装作成功。**
        sendJson(socket, "{\"ok\":false,\"error\":\"unknown command\"}\n", "404 Not Found");
        return;
    }

    QByteArray j = "{\"ok\":true,\"cmd\":\"" + probeJsonEscape(name)
                   + "\",\"result\":\"" + probeJsonEscape(result) + "\"}\n";
    pair("命令", name);
    sendJson(socket, j);
}
