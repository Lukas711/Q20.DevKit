#ifndef MODEL_HPP
#define MODEL_HPP
#include <QObject>
#include <QSettings>

class Model : public QObject {
    Q_OBJECT
    Q_PROPERTY(int count READ count NOTIFY changed)
public:
    explicit Model(QObject *parent)
        : QObject(parent), settings_("@ID@", "@NAME@"),
          count_(settings_.value("count", 0).toInt()) {}
    int count() const { return count_; }
    Q_INVOKABLE void increment() {
        if (count_ < 999999) {
            ++count_;
            settings_.setValue("count", count_);
            emit changed();
        }
    }
signals:
    void changed();
private:
    QSettings settings_;
    int count_;
};
#endif
