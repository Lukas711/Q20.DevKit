#ifndef CASCADES_DUMP_HPP
#define CASCADES_DUMP_HPP

#include <QHash>
#include <QMap>
#include <QRectF>
#include <QObject>
#include <QString>
#include <QStringList>

namespace bb { namespace cascades { class Control; class LayoutUpdateHandler; } }

#include "bb10probe.hpp"

/*
 * Cascades 场景树转储 —— **可选的附加件**。
 *
 * ── 它是给谁用的 ──────────────────────────────────────────────────
 *
 * 整屏截图在 BB10 上是**按次征求同意**的（`captureDisplay` 每次都弹框，
 * 设置里改成"允许"也无效，而且申请那个权限会让每次重装后首次启动卡住 ——
 * 实测过），所以"agent 想看界面"需要一条**不需要截图权限**的通道。这就是它。
 *
 * ── 它能给什么 ────────────────────────────────────────────────────
 *
 * ✅ **结构**：控件树（类型、层级）
 * ✅ **文本**：任何有 text 属性的控件的文字（排查编码/数据流最有用）
 * ✅ **可见性 / 可用性**：visible、enabled
 * ✅ **期望尺寸**：preferredWidth/Height、min/max
 * ✅ ⭐ **实际屏幕坐标**：绝对 x/y/w/h（`frame: [x, y, w, h]`）
 * ✅ `clipped`：超出父容器（**"有没有被裁"的可判据形式**，不需要像素）
 * ❌ `offscreen`（超出屏幕）：**不做** —— 拿不到真实屏幕尺寸，见文件末尾
 *
 * ❌ 字体、颜色、视频帧 —— 没有像素。需要单独检查真机显示。
 * ❌ 控件顺序按 `QObject::children()` 走，**不保证等于视觉顺序**。
 *
 * ── ⭐ 实际坐标是怎么拿到的 ───────────────────────────────────────
 *
 * `Control` 上**没有**可同步读的几何属性。能拿到实际坐标的路子只有一条：
 * `LayoutUpdateHandler`（`bb/cascades/layouts/layoutupdatehandler.h`）。
 *
 * 三个关键事实（都读自头文件）：
 *
 *  1. `LayoutUpdateHandler(Control*)` 是**公开构造函数**，直接 new 即可；
 *  2. `QRectF layoutFrame()` **相对父容器**（原文：*"in local coordinates
 *     (meaning it is relative to control's parent)"*），所以自顶向下遍历时
 *     **累加父偏移**就得到绝对坐标；
 *  3. **没布局过时它是 0,0 的空矩形**（`isNull()` 为真）⇒ 首轮转储可能拿不到，
 *     要等一次布局过程。
 *
 * 因此本类**第一次遇到控件时挂上 handler，之后一直复用**
 * （handler 以控件为父对象，控件销毁它跟着销毁 —— 不额外管理生命周期）。
 *
 * ⚠️ **首轮可能拿不到坐标**：输出里 `frame` 为 `null` 就是这种情况，
 *    顶层有 `frames: "N/M"` 告诉你比例。**再转储一次**通常就有了
 *    （此时布局已经算过）。要让首轮就准，可以在 setScene() 之后调一次
 *    `attachAll()` 预热。
 */

class CascadesDumpReceiver : public QObject, public ProbeReceiver
{
    Q_OBJECT

public:
    // maxNodes：总量上限。**必须有** —— 一个 ListView 能塞几千个条目，
    //           无界转储会把日志缓冲和设备内存一起吃掉（同 2 GB RAM 的老问题）。
    // maxDepth：层级上限，防病态嵌套。
    explicit CascadesDumpReceiver(int maxNodes = 400, int maxDepth = 12);

    // ui.dump                       → 整棵树的 JSON
    // ui.find  text=<子串>           → 只列出文本里含该子串的控件（轻量得多）
    QString probeCommand(const QString &name, const QMap<QString, QString> &args);
    QStringList probeCommands() const;

    // 预热：给当前场景里的每个控件都挂上布局监听，这样第一次 ui.dump
    // 就有坐标。**可选** —— 不调也行，多转储一次即可。
    // 建议在 app.setScene() 之后调用。
    void attachAll();

    int lastNodeCount() const { return m_lastCount; }
    int lastFrameCount() const { return m_lastFrames; }
    int framesSeen() const { return m_signalCount; }

    // 给控件挂上布局监听（幂等），返回它**最近一次**的布局框。
    // *ok 为 false ⇒ 还没有坐标（该控件还没被布局过）。
    QRectF frameFor(const bb::cascades::Control *control, bool *ok);

private slots:
    // ⭐ 按**官方文档的用法**接信号：
    //   `layoutFrameChanged` 是框架推送实际布局框的唯一途径。
    //   直接读 layoutFrame() 只在信号至少来过一次之后才有值 ——
    //   实测：只挂 handler 不接信号，读出来永远是 null 空矩形。
    void onLayoutFrameChanged(const QRectF &frame);

private:
    // ⚠️ 按**控件指针**索引 handler，不是按 handler 指针 ——
    // 实测 handler 会被销毁重建（同一地址换对象），按它索引会在重建后失效。
    // 控件指针全程稳定。
    // 控件 → handler
    QHash<const QObject *, bb::cascades::LayoutUpdateHandler *> m_handlers;
    // handler → 控件（信号里反查用）
    QHash<const QObject *, const QObject *> m_ownerOfHandler;
    // ⭐ 坐标**按控件存** —— 控件指针全程稳定，是唯一可靠的身份。
    QHash<const QObject *, QRectF> m_framesByCtrl;
    int m_signalCount;
    int m_missCount;     // 信号反查不到控件时计数（诊断用）
    int m_maxNodes;
    int m_maxDepth;
    int m_lastCount;
    int m_lastFrames;
    bool m_lastTruncated;
};

/*
 * ── ⭐ 实际屏幕坐标是怎么拿到的（2026-10-11 真机跑通）──────────────────
 *
 * 值正确、单位正确，实测输出：
 *
 *     {"type": "Container", "frame": [0, 0, 720, 720], "children": [
 *       {"type": "Label", "text": "SceneDemo", "frame": [40, 40, 143, 35]},
 *       {"type": "Label", "text": "counter: 0",  "frame": [40, 158, 122, 35]}
 *     ]}
 *
 * **路子**：`Control` 上没有可同步读的几何属性，唯一的途径是
 * `LayoutUpdateHandler` 的 `layoutFrameChanged` 信号。四个要点：
 *
 *  1. `LayoutUpdateHandler::create(Control*)` —— 用 `create()`，别用裸构造；
 *  2. `layoutFrame` **相对父容器**（头文件原文：*"in local coordinates
 *     (meaning it is relative to control's parent)"*）⇒ 自顶向下遍历时
 *     **累加父偏移**即绝对坐标；
 *  3. **挂 handler 本身不触发布局** —— 信号只在布局真正变化时来。
 *     所以要在 `setScene()` 之后、首次布局之前**预热**（`attachAll()`），
 *     否则要等下一次布局变化才有坐标；
 *  4. **信号里反查它属于哪个控件，按控件指针存** —— 不要按 handler 的
 *     指针缓存（见下）。
 *
 * ── ⚠️⚠️ 最大的一个坑：**场景根不是 `Control`** ────────────────────────
 *
 * `Application::scene()` 返回 `AbstractPane *`，而 `AbstractPane`
 * **不继承 `Control`**（编译期就看得出来：`AbstractPane*` 转不成 `Control*`）。
 *
 * 这一点曾经把**整棵树的坐标全废掉**：`qobject_cast<Control*>(根)` 给 0
 * ⇒ 根"没有坐标" ⇒ 传给子控件的 `haveParentAbs` 全是 false ⇒
 * **子控件即使自己查到了坐标，也被告知"父未知"而只能报 null**。
 *
 * 排查时它极其误导：数据明明存在（表里 5 条、全部非空），输出却全是 null，
 * 让人以为问题在存储/查找上，于是一路换存法（按 handler 指针 / 动态属性 /
 * 按控件指针）——**全都治不了病**，因为病在别处。
 *
 * **修法**：根特判 —— 它没有父，**它的绝对矩形就是屏幕原点**，
 * 直接把 (0,0) 当作子控件的父原点传下去。
 *
 * ── 另外两条（也都踩过）─────────────────────────────────────────────
 *
 * - **别用 `qobject_cast<const Control *>`**。const 版在这些类型上给 0，
 *   非 const 版正常。同一个文件里两种写法并存时，症状是"一边好一边坏"。
 * - **`offscreen` 判据不做**：根不是 Control ⇒ 拿不到它的 frame ⇒
 *   拿不到真实屏幕尺寸。用别的东西猜会在边界上给出错误结论，
 *   而**错的判据比没有判据更坏**。要屏幕尺寸请应用自己 `setEnv`。
 */
#endif // CASCADES_DUMP_HPP
