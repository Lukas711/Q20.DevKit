#ifndef MODEL_HPP
#define MODEL_HPP
#include <QObject>
#include <bb/system/InvokeManager>
#include <bb/system/InvokeRequest>
#include <bb/system/CardDoneMessage>

#ifdef Q20_PROBE
#include "bb10probe.hpp"
#endif

class Model : public QObject
#ifdef Q20_PROBE
    , public ProbeReceiver
#endif
{
    Q_OBJECT
    Q_PROPERTY(QString status READ status NOTIFY changed)
    Q_PROPERTY(bool card READ card CONSTANT)
public:
    explicit Model(QObject *parent);
    ~Model();
    bool card() const { return isCard_; }
    QString status() const { return status_; }
    Q_INVOKABLE void publish();
    Q_INVOKABLE void closeCard();
#ifdef Q20_PROBE
    QStringList probeCommands() const;
    QString probeCommand(const QString &, const QMap<QString,QString> &);
#endif
signals:
    void changed();
private slots:
#ifdef Q20_PROBE
    void testResult();
    void childClosed(const bb::system::CardDoneMessage &message);
#endif
    void invoked(const bb::system::InvokeRequest &request);
    void pooled(const bb::system::CardDoneMessage &message);
private:
    void show(const QString &text) { status_ = text; emit changed(); }
    bool check(int rc, const char *step);
    bb::system::InvokeManager invoke_;
    bool isCard_;
    QString status_;
    void *handle_;
#ifdef Q20_PROBE
    int published_, received_;
    void record(const QString &key, const QString &value);
#endif
};
#endif
