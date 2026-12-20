#ifndef DEMO_PROBE_HPP
#define DEMO_PROBE_HPP
#include <bb/cascades/Button>
#include "bb10probe.hpp"

// Compiled only in diagnostic builds of the two demos. No arbitrary method calls.
class DemoProbe : public ProbeReceiver {
public:
    explicit DemoProbe(QObject *scene) : scene_(scene) {}
    QStringList probeCommands() const {
        return QStringList() << "demo.click";
    }
    QString probeCommand(const QString &name, const QMap<QString,QString> &) {
        if (name != "demo.click") return QString();
        bb::cascades::Button *button =
            scene_->findChild<bb::cascades::Button *>("demoAction");
        if (button && button->isVisible() && button->isEnabled() &&
            QMetaObject::invokeMethod(button, "clicked", Qt::QueuedConnection))
            return "queued";
        return "unavailable";
    }
private:
    QObject *scene_;
};
#endif
