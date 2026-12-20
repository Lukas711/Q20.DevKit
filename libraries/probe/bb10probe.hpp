#ifndef BB10_PROBE_HPP
#define BB10_PROBE_HPP

#include <QByteArray>
#include <QHash>
#include <QMap>
#include <QObject>
#include <QString>
#include <QStringList>

class QTcpServer;
class QTcpSocket;


// ────────────────────────────────────────────────────────────────────────
// 命令接收方。应用实现它，把探针接到自己的控制器上。
//
// 为什么是"一个方法 + 名字分派"，而不是"每个命令一个类/一个函数指针"：
// C++98 没有 lambda。每命令一个类会带来大量样板；Qt4 的
// QMetaObject::invokeMethod 又要编译期类型。一个虚方法 + 应用里一条
// if/else 链，是这套约束下样板最少、且最好读的写法。
// ────────────────────────────────────────────────────────────────────────
class ProbeReceiver
{
public:
    virtual ~ProbeReceiver() {}

    // 返回给调用方的**结果文本**（会包进 JSON 的 result 字段）。
    // 不认识这个命令时返回空串 —— 探针据此回 404 并列出可用命令，
    // 而不是假装成功。**静默成功是这类工具最坏的失败模式。**
    //
    // ⚠️ 参数是 **QMap**，不是拼好的 "k=v&k=v" 字符串。
    //
    // 原先给的是字符串（探针把百分号解码后的键值再拼回去）。那有个
    // **会静默出错**的缺陷：值里只要含 `&` 或 `=`，接收方就再也切不开 ——
    // 而"值里含 &"在真实使用里一点都不罕见（一段文本、一个 URL、
    // 一段用户输入）。传结构化的 map，接收方直接 value("k") 取，
    // 不存在这个歧义。探针仍然**不理解**参数的含义，只是不再把它拍平。
    virtual QString probeCommand(const QString &name,
                                 const QMap<QString, QString> &args) = 0;

    // 可选：把自己的命令名报出来，供 /help 列出。
    // 默认空 —— 不实现也能用，只是 /help 里只显示前缀。
    virtual QStringList probeCommands() const { return QStringList(); }
};

class Probe : public QObject
{
    Q_OBJECT

public:
    static Probe *instance();

    // ── 日志（原 Logger 的能力，缓冲有硬上限，见 .cpp 的说明）──
    void log(const QString &line);
    void pair(const QString &key, const QString &value);
    void section(const QString &title);
    QString logText() const;
    QString logTail(int maxLines) const;
    void clearLog();

    // ── 结构化状态：GET /state 读它 ──
    void setValue(const QString &key, const QString &value);
    void setValue(const QString &key, int value);
    void removeValue(const QString &key);

    // ── 命令：GET /cmd 调它 ──
    void addReceiver(const QString &prefix, ProbeReceiver *receiver);

    // ── 环境：GET /env 读它（应用填设备相关的东西，探针只填自己的）──
    void setEnv(const QString &key, const QString &value);

    // ── 生命周期 ──
    //
    // port == 0 或未编译进探针 ⇒ 不监听，只留一个函数调用的开销。
    // **发布版必须传 0**（同 Logger::lanLogPort 的约定）。
    bool start(quint16 port);
    quint16 port() const;
    void stop();

    // 缓冲上限，沿用原 Logger 的实测值（Q20 只有 2 GB RAM）
    static const int MaxBufferedLines = 2000;
    static const int TrimChunk = 200;
    static const int ScreenTailLines = 40;

private slots:
    void onNewConnection();
    void expireSocket();
    void discardBuffer();
    void onReadyRead();

private:
    explicit Probe(QObject *parent = 0);
    ~Probe();

    // 路由
    void routeLog(QTcpSocket *socket, const QByteArray &requestLine);
    void routeEnv(QTcpSocket *socket);
    void routeState(QTcpSocket *socket);
    void routeCmd(QTcpSocket *socket, const QByteArray &query, const QByteArray &path);
    void routeHelp(QTcpSocket *socket);

    void send(QTcpSocket *socket, const QByteArray &status,
              const QByteArray &contentType, const QByteArray &body);
    void sendJson(QTcpSocket *socket, const QByteArray &json,
                  const QByteArray &status = "200 OK");

    QStringList m_lines;
    QMap<QString, QString> m_values;      // /state
    QMap<QString, QString> m_env;         // /env
    QMap<QString, ProbeReceiver *> m_receivers;  // 前缀 → 接收方

    QTcpServer *m_server;
    quint16 m_port;
    QHash<QTcpSocket *, QByteArray> m_buffers;

    Probe(const Probe &);
    Probe &operator=(const Probe &);
};

// ── JSON 转义 ─────────────────────────────────────────────────────────
//
// 手写而不是用 QJsonDocument：BB10/Qt4 上**没有** QJsonDocument
// （本项目里 JSON 一直走 bb::data::JsonDataAccess，那要额外链 -lbbdata）。
// 探针要保持零额外依赖 —— 值的形态是扁平 key→string，手写 20 行足够，
// 而且比"为了一个依赖去动链接选项"更容易在别处复用。
QByteArray probeJsonEscape(const QString &s);

#endif // BB10_PROBE_HPP
