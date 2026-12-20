#include "cascades-dump.hpp"

#include <QRectF>
#include <QVariant>

#include <bb/cascades/AbstractPane>
#include <bb/cascades/Application>
#include <bb/cascades/Container>
#include <bb/cascades/Control>
#include <bb/cascades/LayoutUpdateHandler>

using namespace bb::cascades;

namespace {

QString shortType(const QObject *o)
{
    QString n = QString::fromLatin1(o->metaObject()->className());
    const int c = n.lastIndexOf("::");
    return c >= 0 ? n.mid(c + 2) : n;
}

// 一律走 property() 反射：text / visible / enabled 在不同控件上继承自
// 不同的基类，逐个 qobject_cast 会写出一堆分支，漏一个就静默少一个字段。
QString propStr(const QObject *o, const char *name)
{
    const QVariant v = o->property(name);
    if (!v.isValid() || v.isNull()) {
        return QString();
    }
    return v.toString();
}

bool propBool(const QObject *o, const char *name)
{
    const QVariant v = o->property(name);
    return v.isValid() && v.toBool();
}

float propFloat(const QObject *o, const char *name)
{
    const QVariant v = o->property(name);
    return v.isValid() ? v.toFloat() : 0.0f;
}

QByteArray num(float f)
{
    if (f == static_cast<float>(static_cast<int>(f))) {
        return QByteArray::number(static_cast<int>(f));
    }
    return QByteArray::number(static_cast<double>(f), 'f', 1);
}

// ⚠️ Qt 4.8 坑：**没有 `Qt::FindDirectChildrenOnly`**（那是 Qt 5.0 才加的），
// 而且 Qt4 的 `findChild` 是**递归**的 —— 拿它找 handler 会误抓到
// **孙控件**的 handler，于是父控件报出子的坐标。必须自己扫直接子对象。
LayoutUpdateHandler *ownHandler(QObject *c)
{
    const QObjectList &kids = c->children();
    for (int i = 0; i < kids.size(); ++i) {
        LayoutUpdateHandler *h = qobject_cast<LayoutUpdateHandler *>(kids.at(i));
        if (h) {
            return h;
        }
    }
    return 0;
}

// 运行时开关（排查用，确认后删）：noframes / parentapp 见 ui.dump 的参数处理
static bool g_noFrames = false;
static bool g_parentToApp = false;

struct Ctx {
    CascadesDumpReceiver *self;
    int maxDepth;
    int maxNodes;
    int count;
    int frames;
    bool truncated;
    QRectF screen;         // 根节点的 frame == 屏幕矩形
    bool haveScreen;
    QByteArray *out;
};

// ⚠️⚠️ **场景根不是 `Control`。**
//
// `Application::scene()` 返回 `AbstractPane *`，而 `AbstractPane` **不继承 Control**
// （编译期就看得出来：`AbstractPane*` 转不成 `Control*`）。
//
// 这一点曾经把整棵树的坐标全废掉：`qobject_cast<Control*>(根)` 给 0
// ⇒ 根"没有坐标" ⇒ `haveParentAbs` 往下传全是 false ⇒ **子控件即使自己
// 查到了坐标，也被告知"父未知"而只能报 null**。一次根上的失败，
// 废掉了整棵树 —— 排查时表现为"表里明明有值、输出全是 null"。
//
// 修法：根没有父，**它的绝对矩形就是屏幕原点**，直接把 (0,0) 当作子控件的
// 父原点传下去。
/*
 * ⚠️⚠️ **取孩子要走容器自己的顺序，不是 `QObject::children()`。**
 *
 * 2026-10-11 我自己被这件事坑了一轮：侧边栏补了一行之后，`ui.dump` 里
 * 新行显示在**最后**，于是我判定"`Container::insert(下标)` 不认下标、
 * 控件根本没挪"。**那个结论是错的** —— 新行其实好端端地待在第 0 格，
 * 读 `frame` 的实测 y 坐标（31 → 167）一眼就看出来了。
 *
 * 原因：`QObject::children()` 是**谁先被 parenting** 的顺序（append），
 * 而 Cascades 的容器布局用的是**它自己的孩子列表**（`insert` 能插在中间）。
 * 两者只在"只往后加"的时候碰巧一致。
 *
 * ⇒ 这里是容器就按 `Container::at(i)` 走 —— **那个顺序才是屏幕上的顺序**，
 *   而"顺序"这件事正是排查列表类界面时最常要看的东西。
 *   （别的对象没有这个概念，还是走 `children()`。）
 */
void collectChildren(QObject *o, QList<QObject *> &kids)
{
    bb::cascades::Container *c = qobject_cast<bb::cascades::Container *>(o);
    if (c) {
        for (int i = 0; i < c->count(); ++i) {
            bb::cascades::Control *ch = c->at(i);
            if (ch) {
                kids.append(ch);
            }
        }
        return;
    }
    const QObjectList &all = o->children();
    for (int i = 0; i < all.size(); ++i) {
        // ⚠️ **`AbstractPane` 也要收**（Page / NavigationPane 都不是 Control）——
        //    只认 Control 的话，NavigationPane 底下第一步就断了（见下面那段）。
        if (qobject_cast<bb::cascades::Control *>(all.at(i))   // 非 const 版
            || qobject_cast<bb::cascades::AbstractPane *>(all.at(i))) {
            kids.append(all.at(i));
        }
    }
}

bool dumpNode(QObject *o, int depth, const QRectF &parentAbs,
              bool haveParentAbs, Ctx *ctx, int indent, bool isRoot)
{
    if (ctx->count >= ctx->maxNodes) {
        ctx->truncated = true;
        return false;
    }
    ++ctx->count;

    const QByteArray pad(indent, ' ');
    ctx->out->append(pad);
    ctx->out->append("{\"type\": \"" + probeJsonEscape(shortType(o)) + "\"");

    const QString name = propStr(o, "objectName");
    if (!name.isEmpty()) {
        ctx->out->append(", \"name\": \"" + probeJsonEscape(name) + "\"");
    }

    const QVariant tv = o->property("text");
    if (tv.isValid() && !tv.isNull()) {
        ctx->out->append(", \"text\": \"" + probeJsonEscape(tv.toString()) + "\"");
    }

    // 根不报 visible/enabled：实测场景根的 visible 读出来是 false，
    // 而界面明明是显示的（根的可视性由 setScene 管）—— 报 false 会误导。
    // ⚠️ `AbstractPane` 一族（Page / NavigationPane）也不报：它们**没有**
    //    `visible` 属性（`QObject::property` 拿回一个无效 QVariant，
    //    `toBool()` 给 false）⇒ 报出来就是"每个页面都不可见"这种假话。
    const bool asPane = qobject_cast<AbstractPane *>(o) != 0;
    if (!isRoot && !asPane) {
        if (!propBool(o, "visible")) {
            ctx->out->append(", \"visible\": false");
        }
        if (!propBool(o, "enabled")) {
            ctx->out->append(", \"enabled\": false");
        }
    }

    // ── 实际坐标 ──────────────────────────────────────────────────
    //
    // layoutFrame 是**相对父容器**的，所以自顶向下累加父的绝对偏移。
    // 父的绝对坐标未知时（父还没布局过），子也不能谎报 —— 报 null。
    Control *asControl = qobject_cast<Control *>(o);   // 根（AbstractPane）会是 0
    bool haveLocal = false;
    QRectF local;
    if (asControl) {
        local = ctx->self->frameFor(asControl, &haveLocal);
    }
    QRectF absRect;
    bool haveAbs = false;

    // ⚠️⚠️ **非 Control 的中间节点：`Page`。**
    //
    //    2026-10-11 在 历史终端应用 上撞到的：那个应用的场景根是
    //    `NavigationPane`，而**它的孩子是 `Page`，`Page` 也不是 `Control`**
    //    （与 `AbstractPane` 同一族）。⇒ 只认 `Control` 的走法在这棵树上
    //    **第一步就走不动**：输出里 `nodes: 1`，整棵树只剩一个根 ——
    //    而它长得像"这个应用没什么控件"，不像"工具走不进去"。
    //
    //    处置：把 `AbstractPane` 也当节点往下走，并且**把父的绝对矩形原样
    //    传下去**（页面铺满它的父，导航栈里就是整屏）。
    //    ⚠️ 这是一条**假设**，写在这里是因为它有边界：只在父的绝对矩形
    //       **已知**时才这么传，父未知照样往下传 null（诚实的失败保留着）。
    //       真出现"不铺满父的 pane"时，坐标会偏 —— 那时该去量 pane 自己的
    //       frame，而不是继续假设。
    const bool isPane = !isRoot && !asControl && asPane;

    if (isRoot) {
        // 根不是 Control、没有 layoutFrame。它是场景原点 —— 直接当 (0,0) 用，
        // 这样**子控件才能拿到正确的绝对坐标**。
        absRect = QRectF(0, 0, 0, 0);
        haveAbs = true;
    } else if (isPane) {
        absRect = parentAbs;
        haveAbs = haveParentAbs;
    } else if (haveLocal && haveParentAbs) {
        absRect = QRectF(parentAbs.topLeft() + local.topLeft(), local.size());
        haveAbs = true;
    }

    if (haveAbs && isRoot) {
        // 根不是 Control，没有 layoutFrame。**不报 frame** ——
        // 报个 [0,0,0,0] 会被读成"根是零尺寸"，那是误导。
        ctx->out->append(", \"sceneRoot\": true");
    } else if (isPane) {
        // ⚠️ 同上，**不报 frame**：那个矩形是从父那儿抄来的、不是量出来的。
        //    报出来会让 `frames: N/M` 那句计数变成假话
        //    （它现在只数**真的量到**的那些）。
        ctx->out->append(", \"pane\": true");
    } else if (haveAbs) {
        ++ctx->frames;
        ctx->out->append(", \"frame\": [" + num(absRect.x()) + ", " + num(absRect.y())
                         + ", " + num(absRect.width()) + ", " + num(absRect.height()) + "]");

        {
            // ⭐ "有没有被裁"的可判据形式 —— 不需要像素。
            //
            // ⚠️ 只做**相对父容器**这一条。屏幕越界（offscreen）**不做了**：
            // 根 `AbstractPane` 不是 Control、拿不到它的 frame，也就拿不到
            // 真实屏幕尺寸 —— 用别的东西猜会在边界上给出错误结论，
            // 而**错的判据比没有判据更坏**。要屏幕尺寸请应用自己 setEnv。
            if (haveParentAbs && parentAbs.width() > 0 && parentAbs.height() > 0
                    && !parentAbs.contains(absRect)) {
                ctx->out->append(", \"clipped\": true");
            }
        }
    } else {
        ctx->out->append(", \"frame\": null");
    }

    const float pw = propFloat(o, "preferredWidth");
    const float ph = propFloat(o, "preferredHeight");
    if (pw > 0 || ph > 0) {
        ctx->out->append(", \"preferred\": [" + num(pw) + ", " + num(ph) + "]");
    }

    QList<QObject *> kids;
    collectChildren(o, kids);

    if (!kids.isEmpty() && depth < ctx->maxDepth) {
        ctx->out->append(", \"children\": [\n");
        for (int i = 0; i < kids.size(); ++i) {
            if (!dumpNode(kids.at(i), depth + 1, absRect, haveAbs,
                          ctx, indent + 2, false)) {
                ctx->out->append(pad + "  {\"truncated\": true}\n");
                break;
            }
            if (i + 1 < kids.size()) {
                ctx->out->append(",\n");
            }
        }
        ctx->out->append("\n" + pad + "]");
    } else if (!kids.isEmpty()) {
        ctx->out->append(", \"children\": \"(超过层级上限，未展开)\"");
    }

    ctx->out->append("}");
    return true;
}

// 预热：给整棵树挂上 handler。findChild 保证幂等。
void attachRecursive(CascadesDumpReceiver *self, QObject *o)
{
    Control *c = qobject_cast<Control *>(o);
    if (c) {
        bool ok = false;
        self->frameFor(c, &ok);      // 幂等：挂上并建立信号连接
    }
    const QObjectList &all = o->children();
    for (int i = 0; i < all.size(); ++i) {
        // ⚠️ 页面也要下去（`Page` 不是 `Control`）—— 只收 Control 的话，
        //    NavigationPane 底下整棵子树**一个 handler 都挂不上** ⇒ 永远没有坐标。
        if (qobject_cast<Control *>(all.at(i))
            || qobject_cast<AbstractPane *>(all.at(i))) {
            attachRecursive(self, all.at(i));
        }
    }
}

void findText(CascadesDumpReceiver *self, QObject *o, const QString &needle,
              int maxHits, QByteArray *out, int *hits)
{
    if (*hits >= maxHits) {
        return;
    }
    const QVariant tv = o->property("text");
    if (tv.isValid() && !tv.isNull() && tv.toString().contains(needle)) {
        if (*hits > 0) {
            out->append(",\n");
        }
        out->append("  {\"type\": \"" + probeJsonEscape(shortType(o))
                    + "\", \"text\": \"" + probeJsonEscape(tv.toString()) + "\"");
        const QString n = propStr(o, "objectName");
        if (!n.isEmpty()) {
            out->append(", \"name\": \"" + probeJsonEscape(n) + "\"");
        }
        // ⚠️⚠️ **坐标要带上**（2026-10-11 加）。理由很实在：
        //    会话区一多，`ui.dump` 的节点预算（默认 400）会在会话区里
        //    就用光，**输入行那一条根本走不到** —— 而那一排 chip 的宽度
        //    正是最需要量的东西之一（`ui.find` 是唯一能"只看那几个控件"的路）。
        //    没有坐标的话这条命令只能回答"有没有"，量不了。
        Control *c = qobject_cast<Control *>(o);
        if (c) {
            bool ok = false;
            const QRectF f = self->frameFor(c, &ok);
            if (ok) {
                out->append(", \"frame\": [" + num(f.x()) + ", " + num(f.y())
                            + ", " + num(f.width()) + ", " + num(f.height()) + "]");
            } else {
                out->append(", \"frame\": null");
            }
        }
        if (!propBool(o, "visible")) {
            out->append(", \"visible\": false");
        }
        out->append("}");
        ++(*hits);
    }
    const QObjectList &all = o->children();
    for (int i = 0; i < all.size(); ++i) {
        // 页面也要下去（同上）。
        if (qobject_cast<Control *>(all.at(i))
            || qobject_cast<AbstractPane *>(all.at(i))) {
            findText(self, all.at(i), needle, maxHits, out, hits);
        }
    }
}

} // namespace

CascadesDumpReceiver::CascadesDumpReceiver(int maxNodes, int maxDepth)
    // ⚠️ 顺序必须与头文件里的**声明**顺序一致 —— 否则 GCC 报 `-Wreorder`，
    //    而那个警告说的是真话：实际初始化顺序按声明走，不按这里写的顺序走。
    //    （头文件里 `m_signalCount` / `m_missCount` 排在 `m_maxNodes` 前面。）
    : m_signalCount(0), m_missCount(0),
      m_maxNodes(maxNodes), m_maxDepth(maxDepth),
      m_lastCount(0), m_lastFrames(0), m_lastTruncated(false)
{
}

QRectF CascadesDumpReceiver::frameFor(const bb::cascades::Control *control, bool *ok)
{
    *ok = false;
    if (!control) {
        return QRectF();          // ← 空指针防护：qobject_cast 可能给 0
    }
    QObject *c = const_cast<Control *>(control);

    // ⚠️ **按"控件"索引，不按 handler 索引。**
    //
    // 调试实测：handler 对象会被销毁重建（同一个地址上换了个新对象），
    // 所以任何"按 handler 指针缓存"的做法都会在重建后失效
    // —— 症状是信号明明来过、缓存里明明有值，遍历时却零命中。
    // **控件指针是稳定的**（日志里全程不变），所以索引建在它上面。
    LayoutUpdateHandler *h = m_handlers.value(c, 0);
    if (!h) {
        // ⭐ **用 `create()`，不要用裸构造。**
        //
        // 头文件里那句 "The passed control will assume ownership" 说的是
        // **`create()` 这条路** —— Builder 内部会做框架侧的登记。
        // 裸 `new LayoutUpdateHandler(c)` 只是构造了个对象，框架不知道它，
        // 于是**它活不到下一次事件循环**：实测启动时挂的那批 handler 在第一次
        // 转储前就全没了（日志显示同一地址上"先无属性、后有属性"，
        // 即旧对象被销毁、新对象分配在同一地址 —— 分配器复用）。
        h = LayoutUpdateHandler::create(qobject_cast<Control *>(c));
        connect(h, SIGNAL(layoutFrameChanged(QRectF)),
                this, SLOT(onLayoutFrameChanged(QRectF)));
        m_handlers.insert(c, h);
        m_ownerOfHandler.insert(h, c);
    }

    // ⭐ **按控件指针取**，不按 handler 的指针、也不靠 handler 上的属性。
    const QHash<const QObject *, QRectF>::const_iterator it = m_framesByCtrl.find(c);
    if (it != m_framesByCtrl.end() && !it.value().isNull()) {
        *ok = true;
        return it.value();
    }
    // 退路：直接问 handler（信号来过之后才有值）
    const QRectF f = h->layoutFrame();
    if (!f.isNull()) {
        *ok = true;
        return f;
    }
    return QRectF();
}

void CascadesDumpReceiver::onLayoutFrameChanged(const QRectF &frame)
{
    QObject *h = sender();
    if (!h) {
        return;
    }
    ++m_signalCount;

    // ⭐ **信号里反查它属于哪个控件，再按控件存。**
    //
    // 为什么绕这一下：handler 对象**会被销毁重建**（实测同一个地址上
    // 换了新对象），所以任何"按 handler 身份缓存"的做法都会在重建后失效
    // —— 症状是信号明明来过、缓存里明明有值，遍历时却零命中。
    // **控件指针是稳定的**，是这里唯一可靠的身份。
    const QObject *ctrl = m_ownerOfHandler.value(h, 0);
    if (ctrl) {
        m_framesByCtrl.insert(ctrl, frame);
    } else {
        ++m_missCount;
    }
}

void CascadesDumpReceiver::attachAll()
{
    Application *app = Application::instance();
    if (app && app->scene()) {
        attachRecursive(this, app->scene());
    }
}

QStringList CascadesDumpReceiver::probeCommands() const
{
    QStringList l;
    l << "ui.dump"    // 整棵场景树（含实际坐标）
      << "ui.find";   // 按文本找控件
    return l;
}

QString CascadesDumpReceiver::probeCommand(const QString &name,
                                           const QMap<QString, QString> &args)
{
    Application *app = Application::instance();
    if (!app) {
        return "没有 Application 实例";
    }
    AbstractPane *root = app->scene();
    if (!root) {
        return "场景尚未建立（scene() 为 null）";
    }

    m_lastCount = 0;
    m_lastFrames = 0;
    m_lastTruncated = false;

    if (name == "ui.dump") {
        // ⭐ **每次转储先自己预热一遍**（幂等）。
        //
        // 为什么放在这儿而不是要求应用在 `setScene()` 之后调一次 `attachAll()`：
        // **页面是会变的** —— 应用 push 一个设置页、一个详情页，都是**新的控件**，
        // 它们不会有 handler（应用不可能每次 push 完都记得调一次探针）。
        // 放在这里，第一次转储负责挂、第二次就有坐标，而调用方什么都不用记。
        attachRecursive(this, root);

        // 排查开关（临时）
        g_noFrames = args.contains("noframes");
        g_parentToApp = args.contains("parentapp");
        bool ok = false;
        const int want = args.value("max").toInt(&ok);
        const int budget = (ok && want > 0 && want <= 2000) ? want : m_maxNodes;

        Ctx ctx;
        ctx.self = this;
        ctx.maxDepth = m_maxDepth;
        ctx.maxNodes = budget;
        ctx.count = 0;
        ctx.frames = 0;
        ctx.truncated = false;
        ctx.haveScreen = false;
        ctx.out = 0;

        QByteArray out = "{\"root\":\n";
        ctx.out = &out;
        dumpNode(root, 0, QRectF(), false, &ctx, 2, true);
        out += "\n, \"nodes\": " + QByteArray::number(ctx.count);
        out += ", \"frames\": \"" + QByteArray::number(ctx.frames) + "/"
               + QByteArray::number(ctx.count) + "\"";
        out += ", \"signalsSeen\": " + QByteArray::number(m_signalCount);
        if (ctx.truncated) {
            out += ", \"truncated\": true";
        }
        if (ctx.frames < ctx.count) {
            // 如实说明，别让 null 看起来像"这个控件不存在"
            out += ", \"note\": \"frame 为 null 表示该控件还没布局过；"
                   "再调一次 ui.dump 通常就有了\"";
        }
        out += "}\n";

        m_lastCount = ctx.count;
        m_lastFrames = ctx.frames;
        m_lastTruncated = ctx.truncated;
        return QString::fromUtf8(out);
    }

    if (name == "ui.find") {
        const QString needle = args.value("text", QString());
        if (needle.isEmpty()) {
            return QString();
        }
        QByteArray out = "{\"matches\": [\n";
        int hits = 0;
        findText(this, root, needle, 50, &out, &hits);
        out += "\n], \"count\": " + QByteArray::number(hits) + "}\n";
        return QString::fromUtf8(out);
    }

    return QString();
}
