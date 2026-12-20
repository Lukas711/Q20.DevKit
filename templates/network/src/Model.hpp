#ifndef MODEL_HPP
#define MODEL_HPP
#include <QObject>
#ifdef Q20_PROBE
#include "bb10probe.hpp"
#include <QElapsedTimer>
#endif
#include <QTimer>
#include <QThread>
#include <QSslCertificate>
#include <QSslSocket>
#include <QNetworkAccessManager>
#include <QNetworkRequest>
#include <QNetworkReply>

// Read the slow system store off the UI thread. Publish only after finished().
class RootReader : public QThread {
public:
    QList<QSslCertificate> roots;
    void run() { roots = QSslSocket::systemCaCertificates(); }
    ~RootReader() { wait(); }
};

class Model : public QObject {
    Q_OBJECT
    Q_PROPERTY(QString status READ status NOTIFY changed)
public:
    explicit Model(QObject *parent)
        : QObject(parent), manager_(0), reply_(0), status_("等待请求") {
#ifdef Q20_PROBE
        requests_ = 0;
        Probe::instance()->setValue("network.started", 0);
#endif
        timer_.setSingleShot(true);
        connect(&reader_, SIGNAL(finished()), this, SLOT(start()));
        connect(&timer_, SIGNAL(timeout()), this, SLOT(expire()));
    }
    QString status() const { return status_; }
    Q_INVOKABLE void check() {
        if (reply_ || status_ == "准备请求") return;
#ifdef Q20_PROBE
        clock_.start();
        Probe::instance()->setValue("network.started", ++requests_);
#endif
        show("准备请求");
        if (manager_) start();
        else reader_.start();
    }
signals:
    void changed();
private slots:
    void start() {
#ifdef Q20_PROBE
        Probe::instance()->setValue("network.roots", reader_.roots.size());
        Probe::instance()->setValue("network.prepareMs", int(clock_.elapsed()));
#endif
        if (!manager_) {
            QSslSocket::addDefaultCaCertificates(reader_.roots);
            if (QSslSocket::defaultCaCertificates().isEmpty()) {
                show("设备未提供信任根");
                return;
            }
            manager_ = new QNetworkAccessManager(this);
        }
        // Replace with your own HTTPS endpoint. HEAD does not fetch a response body.
        reply_ = manager_->head(QNetworkRequest(QUrl("https://example.org/")));
        if (!connect(reply_, SIGNAL(finished()), this, SLOT(finished()))) {
            reply_->abort();
            reply_->deleteLater();
            reply_ = 0;
            show("连接信号失败");
            return;
        }
        timer_.start(15000);
        show("请求中");
    }
    void expire() { if (reply_) reply_->abort(); }
    void finished() {
        timer_.stop();
        int http = reply_->attribute(QNetworkRequest::HttpStatusCodeAttribute).toInt();
        QString result = QString("HTTP %1 / Qt %2").arg(http).arg(int(reply_->error()));
#ifdef Q20_PROBE
        Probe *probe = Probe::instance();
        probe->setValue("network.http", http);
        probe->setValue("network.qt", int(reply_->error()));
        probe->setValue("network.totalMs", int(clock_.elapsed()));
        probe->setValue("network.finished", requests_);
        if (reply_->error()) probe->log(reply_->errorString());
#endif
        reply_->deleteLater();
        reply_ = 0;
        show(result);
    }
private:
    void show(const QString &s) { status_ = s; emit changed(); }
#ifdef Q20_PROBE
    QElapsedTimer clock_;
    int requests_;
#endif
    QNetworkAccessManager *manager_;
    QNetworkReply *reply_;
    RootReader reader_;
    QTimer timer_;
    QString status_;
};
#endif
