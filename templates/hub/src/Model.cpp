// Reduced from an earlier messaging app. Local demonstration only.
#include "Model.hpp"
#include <QDir>
#include <QDateTime>
#include <QSettings>
#include <bb/data/JsonDataAccess>
#include <sys/platform.h>
#include <bb/pim/unified/unified_data_source.h>

#ifdef Q20_PROBE
#include <bb/system/InvokeTarget>
#include "HubCaller.hpp"
#include <bb/system/InvokeTargetReply>
#include <bb/system/InvokeReplyError>
#include <bb/cascades/Application>
#endif

namespace {
const char *target = "@ID@.card";
const char *mime = "application/vnd.@ID@.notice";
const char *source = "demo-1";
const unsigned view = 16;
}

Model::Model(QObject *parent)
    : QObject(parent), isCard_(invoke_.startupMode() == bb::system::ApplicationStartupMode::InvokeCard),
      status_(isCard_ ? "等候 Hub" : "本地演示"), handle_(0)
{
#ifdef Q20_PROBE
    published_ = received_ = 0;
    Probe::instance()->addReceiver("hub", this);
    Probe::instance()->setValue("hub.card", card() ? 1 : 0);
    Probe::instance()->setValue("hub.published", 0);
    connect(&invoke_, SIGNAL(childCardDone(bb::system::CardDoneMessage)), this,
            SLOT(childClosed(bb::system::CardDoneMessage)));
#endif
    if (!connect(&invoke_, SIGNAL(invoked(bb::system::InvokeRequest)), this,
                 SLOT(invoked(bb::system::InvokeRequest))) ||
        !connect(&invoke_, SIGNAL(cardPooled(bb::system::CardDoneMessage)), this,
                 SLOT(pooled(bb::system::CardDoneMessage))))
        show("Invocation 接线失败");
}

Model::~Model() { if (handle_) uds_close(&handle_); }

bool Model::check(int rc, const char *step) {
#ifdef Q20_PROBE
    Probe::instance()->setValue("uds." + QString(step), rc);
#endif
    if (rc == UDS_SUCCESS) return true;
    show(QString("%1 rc=%2").arg(step).arg(rc));
    return false;
}

void Model::publish() {
    if (card()) return;
    if (handle_) uds_close(&handle_);
    if (!check(uds_init(&handle_, false), "init")) return;
    QByteArray assets = QDir::current().absoluteFilePath("app/public/assets").toUtf8();
    if (!check(uds_register_client(handle_, "@ID@", "", assets.constData()), "client")) return;
    int service = uds_get_service_id(handle_);
    if (service <= 0) { show("无服务 ID"); return; }
    qint64 id = 0x5132300000000000LL + service;
    uds_account_data_t *a = uds_account_data_create();
    if (!a) { show("账户分配失败"); return; }
    uds_account_data_set_id(a, id);
    uds_account_data_set_name(a, "@NAME@");
    uds_account_data_set_description(a, "Local demo");
    uds_account_data_set_icon(a, "hub.png");
    uds_account_data_set_locked_icon(a, "hub.png");
    uds_account_data_set_type(a, UDS_ACCOUNT_TYPE_OTHER);
    uds_account_data_set_target_name(a, target);
    uds_account_data_set_supports_compose(a, false);
    int rc = uds_account_updated(handle_, a);
    if (rc != UDS_SUCCESS) rc = uds_account_added(handle_, a);
    uds_account_data_destroy(a);
    if (!check(rc, "account")) return;

    uds_item_action_data_t *action = uds_item_action_data_create();
    if (!action) { show("动作分配失败"); return; }
    uds_item_action_data_set_action(action, "bb.action.VIEW");
    uds_item_action_data_set_title(action, "View");
    uds_item_action_data_set_target(action, target);
    uds_item_action_data_set_type(action, "card.previewer");
    uds_item_action_data_set_mime_type(action, mime);
    uds_item_action_data_set_image_source(action, "hub.png");
    uds_item_action_data_set_context_mask(action, view);
    uds_item_action_data_set_placement(action, UDS_PLACEMENT_DEFAULT);
    rc = uds_register_item_context_action(handle_, id, action);
    if (rc != UDS_SUCCESS) rc = uds_update_item_context_action(handle_, id, action);
    uds_item_action_data_destroy(action);
    if (!check(rc, "view")) return;

    uds_inbox_item_data_t *item = uds_inbox_item_data_create();
    if (!item) { show("条目分配失败"); return; }
    QByteArray key(source);
    uds_inbox_item_data_set_account_id(item, id);
    uds_inbox_item_data_set_source_id(item, key.data());
    uds_inbox_item_data_set_user_data(item, source);
    uds_inbox_item_data_set_name(item, "@NAME@");
    uds_inbox_item_data_set_description(item, "Local demo");
    uds_inbox_item_data_set_icon(item, "hub.png");
    uds_inbox_item_data_set_mime_type(item, mime);
    uds_inbox_item_data_set_timestamp(item, QDateTime::currentMSecsSinceEpoch());
    uds_inbox_item_data_set_total_count(item, 1);
    uds_inbox_item_data_set_unread_count(item, 1);
    uds_inbox_item_data_set_context_state(item, view);
    uds_inbox_item_data_set_notification_state(item, false);
    uds_inbox_item_data_set_perimeter(item, UDS_PERIMETER_PERSONAL);
    rc = uds_item_updated(handle_, item);
#ifdef Q20_PROBE
    Probe::instance()->setValue("uds.update", rc);
#endif
    if (rc != UDS_SUCCESS) rc = uds_item_added(handle_, item);
    uds_inbox_item_data_destroy(item);
    if (!check(rc, "item")) return;
    QSettings settings("@ID@", "demo");
    settings.setValue("account", QString::number(id));
    settings.sync();
    if (settings.status() != QSettings::NoError) { show("账户标识保存失败"); return; }
#ifdef Q20_PROBE
    Probe::instance()->setValue("hub.published", ++published_);
#endif
    show("请在 Hub 打开测试条目");
}

void Model::invoked(const bb::system::InvokeRequest &r) {
    QSettings settings("@ID@", "demo");
    settings.sync();
    QString account = settings.value("account").toString();
    bb::data::JsonDataAccess json;
    QVariantMap a = json.loadFromBuffer(r.data()).toMap().value("attributes").toMap();
    bool ok = card() && !json.hasError() && !account.isEmpty() &&
        (r.action() == "bb.action.VIEW" || r.action() == "bb.action.OPEN") &&
        a.value("accountid").type() == QVariant::String &&
        a.value("accountid").toString() == account && a.value("sourceId").toString() == source &&
        (!a.contains("messageid") || a.value("messageid").toString() == source) &&
        (!a.contains("userData") || a.value("userData").toString() == source);
#ifdef Q20_PROBE
    record("caller", isHubCaller(r.source().installId().toStdString()) ? "hub" : "other");
    record("action", r.action());
    record("pim", r.uri().scheme() == "pim" ? "1" : "0");
    record("matched", ok ? "1" : "0");
    record("pooled", "0");
    record("done", "0");
    record("received", QString::number(++received_));
#endif
    show(ok ? "已打开本地测试条目" : "未匹配测试条目");
}

void Model::pooled(const bb::system::CardDoneMessage &) {
#ifdef Q20_PROBE
    record("pooled", "1");
#endif
    show("等候 Hub");
}

void Model::closeCard() {
    bb::system::CardDoneMessage done;
    done.setReason("closed");
    if (!card()) return;
    const bool sent = invoke_.sendCardDone(done);
#ifdef Q20_PROBE
    record("done", sent ? "1" : "0");
#endif
    if (!sent) show("返回失败");
}

#ifdef Q20_PROBE
// Readable after returning from Hub even if the card process was suspended.
// Persist only the current build's synthetic test outcome, never the payload.
void Model::record(const QString &key, const QString &value) {
    Probe::instance()->setValue("hub." + key, value);
    QSettings journal("@ID@", "probe");
    journal.setValue("stamp", BB10_BUILD_STAMP);
    journal.setValue(key, value);
    journal.sync();
}

QStringList Model::probeCommands() const {
    return card() ? QStringList() << "hub.close" :
        QStringList() << "hub.open" << "hub.reject" << "hub.review";
}

QString Model::probeCommand(const QString &name, const QMap<QString,QString> &) {
    Probe *p = Probe::instance();
    if (card()) {
        if (name != "hub.close") return QString();
        return QMetaObject::invokeMethod(this,"closeCard",Qt::QueuedConnection) ? "queued" : "failed";
    }
    if (name == "hub.review") {
        QSettings journal("@ID@", "probe");
        journal.sync();
        if (journal.value("stamp").toString() != BB10_BUILD_STAMP) return "no event";
        foreach (const QString &key, journal.allKeys())
            if (key != "stamp") p->setValue("last." + key, journal.value(key).toString());
        return "queued";
    }
    if (name != "hub.open" && name != "hub.reject") return QString();
    QSettings settings("@ID@", "demo");
    const QString account = settings.value("account").toString();
    if (account.isEmpty() || !bb::cascades::Application::instance()->isFullscreen()) return "not ready";
    bb::system::InvokeRequest request;
    request.setTargetTypes(bb::system::InvokeTarget::Card);
    request.setAction("bb.action.VIEW");
    request.setMimeType(mime);
    request.setUri("pim:" + QString(mime) + ":" + account + ":" + source);
    const QString userData = name == "hub.reject" ? "not-demo" : source;
    request.setData(QString("{\"attributes\":{\"accountid\":\"%1\",\"sourceId\":\"demo-1\","
                            "\"userData\":\"%2\"}}").arg(account).arg(userData).toUtf8());
    p->setValue("hub.broker", "pending");
    p->setValue("hub.closed", 0);
    bb::system::InvokeTargetReply *reply = invoke_.invoke(request);
    if (!reply || !connect(reply,SIGNAL(finished()),this,SLOT(testResult()))) return "failed";
    return "queued";
}
void Model::testResult() {
    bb::system::InvokeTargetReply *reply = qobject_cast<bb::system::InvokeTargetReply *>(sender());
    if (!reply) return;
    Probe::instance()->setValue("hub.broker", int(reply->error()));
    reply->deleteLater();
}
void Model::childClosed(const bb::system::CardDoneMessage &message) {
    Probe::instance()->setValue("hub.closed", message.reason() == "closed" ? 1 : -1);
}
#endif
