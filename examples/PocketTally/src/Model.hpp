#ifndef MODEL_HPP
#define MODEL_HPP
#include <QObject>
#include <QSettings>

class Model : public QObject {
    Q_OBJECT
    Q_PROPERTY(int count READ count NOTIFY changed)
    Q_PROPERTY(bool canIncrement READ canIncrement NOTIFY changed)
    Q_PROPERTY(bool saved READ saved NOTIFY changed)
public:
    explicit Model(QObject *parent)
        : QObject(parent), settings_("org.example.pockettally", "PocketTally"),
          count_(settings_.value("count", 0).toInt()) {}
    int count() const { return count_; }
    bool canIncrement() const { return count_ < 999999; }
    bool saved() const { return settings_.status() == QSettings::NoError; }

    Q_INVOKABLE void increment() {
        if (canIncrement()) setCount(count_ + 1);
    }
    Q_INVOKABLE void reset() {
        if (count_) setCount(0);
    }
signals:
    void changed();
private:
    void setCount(int next) {
        count_ = next;
        settings_.setValue("count", count_);
        settings_.sync();
        emit changed();
    }
    QSettings settings_;
    int count_;
};
#endif
