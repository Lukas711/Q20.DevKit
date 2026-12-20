#include <QTextCodec>
#include <bb/cascades/Application>
#include <bb/cascades/AbstractPane>
#include <bb/cascades/QmlDocument>
#ifdef HAS_MODEL
#include "Model.hpp"
#endif
#ifdef Q20_PROBE
#include "bb10probe.hpp"
#include "cascades-dump.hpp"
#ifdef Q20_DEMO
#include "DemoProbe.hpp"
#endif
#endif

using namespace bb::cascades;

Q_DECL_EXPORT int main(int argc, char **argv)
{
    QTextCodec *utf8 = QTextCodec::codecForName("UTF-8");
    QTextCodec::setCodecForCStrings(utf8);
    QTextCodec::setCodecForTr(utf8);
    Application app(argc, argv);
#ifdef Q20_PROBE
    Probe *probe = Probe::instance();
    CascadesDumpReceiver dump;
    probe->setEnv("appId", "@ID@");
    probe->setValue("app.state", "init");
    probe->addReceiver("ui", &dump);
#ifndef Q20_CARD
    probe->start(Q20_PROBE);
#endif
#endif
    QmlDocument *doc = QmlDocument::create("asset:///main.qml").parent(&app);
#ifdef HAS_MODEL
    Model *model = new Model(&app);
    doc->setContextProperty("backend", model);
#if defined(Q20_PROBE) && defined(Q20_CARD)
    probe->start(Q20_PROBE + (model->card() ? 1 : 0));
#endif
#endif
    AbstractPane *root = doc->createRootObject<AbstractPane>();
    if (!root) {
#ifdef Q20_PROBE
        probe->setValue("app.state", "qml-error");
        probe->log("Cannot create main.qml");
        foreach (const QDeclarativeError &error, doc->errors()) probe->log(error.toString());
        return app.exec(); // keep diagnostics available
#else
        return 2;
#endif
    }
    app.setScene(root);
#ifdef Q20_PROBE
    dump.attachAll();
#ifdef Q20_DEMO
    DemoProbe demo(root);
    probe->addReceiver("demo", &demo);
#endif
    probe->setValue("app.state", "ready");
    probe->section("启动完成");
#endif
    return app.exec();
}
