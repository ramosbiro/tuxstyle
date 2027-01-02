// The menus of every Qt 6 program with the border, the curve and the ground of the mode in use.
// A program asks for the style "TuxStyle" and receives the one it had: only the menus are drawn by us.
#include <QApplication>
#include <QDateTime>
#include <QEvent>
#include <QFileInfo>
#include <QMenu>
#include <QMouseEvent>
#include <QPainter>
#include <QPointer>
#include <QProxyStyle>
#include <QSettings>
#include <QStandardPaths>
#include <QStyleFactory>
#include <QStyleOptionMenuItem>
#include <QStylePlugin>

namespace
{
/** What the mode says, in ~/.config/tuxstyle/menus.conf. It is read again when it changes, without opening the program again. */
struct Look {
    QString base = QStringLiteral("breeze");
    int curve = 12, room = 4;
    double edgeWidth = 1, under = 1;
    QColor edge, paper;
    bool on = false;

    bool refresh()
    {
        static const QString path = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation) + QStringLiteral("/tuxstyle/menus.conf");
        const QFileInfo file(path);
        const qint64 now = file.exists() ? file.lastModified().toMSecsSinceEpoch() : 0;
        if (now == read)
            return false;
        read = now;
        QSettings s(path, QSettings::IniFormat);
        s.beginGroup(QStringLiteral("Menus"));
        on = now && s.value(QStringLiteral("on"), true).toBool();
        const QString style = s.value(QStringLiteral("base")).toString();
        base = style.isEmpty() || !style.compare(QLatin1String("tuxstyle"), Qt::CaseInsensitive) ? QStringLiteral("breeze") : style;
        curve = qBound(0, s.value(QStringLiteral("curve"), 12).toInt(), 40);
        room = qBound(0, s.value(QStringLiteral("room"), 4).toInt(), 24);
        edgeWidth = qBound(0.0, s.value(QStringLiteral("edge_w"), 1).toDouble(), 8.0);
        under = qBound(0.0, s.value(QStringLiteral("under"), 1).toDouble(), 1.0);
        edge = QColor(s.value(QStringLiteral("edge")).toString());
        paper = QColor(s.value(QStringLiteral("paper")).toString());
        return true;
    }
    qint64 read = -1;
};

Look &look()
{
    static Look one;
    return one;
}

bool finger = false; // the last thing that touched the program was a finger: more room in every line

bool dark(const QColor &c) { return c.red() * .299 + c.green() * .587 + c.blue() * .114 < 140; }

QColor ground(const QPalette &p) { return look().paper.isValid() ? look().paper : p.color(QPalette::Window); }

QColor ink(const QPalette &p)
{
    const QColor own = p.color(QPalette::WindowText), under = ground(p);
    return dark(own) != dark(under) ? own : dark(under) ? QColor(0xf2, 0xf4, 0xf6) : QColor(0x16, 0x18, 0x1b);
}

class Dressed : public QProxyStyle
{
public:
    using QProxyStyle::QProxyStyle;

    static bool ours(const QWidget *w) { return w && qobject_cast<const QMenu *>(w); }

    void polish(QWidget *w) override
    {
        QProxyStyle::polish(w);
        if (ours(w))
            w->setAttribute(Qt::WA_TranslucentBackground);
    }
    using QProxyStyle::polish;

    void drawPrimitive(PrimitiveElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const override
    {
        if (!ours(w) || (e != PE_PanelMenu && e != PE_FrameMenu))
            return QProxyStyle::drawPrimitive(e, o, p, w);
        if (e == PE_FrameMenu)
            return; // it goes with the ground
        const Look &l = look();
        QColor under = ground(o->palette), edge = l.edge;
        if (!edge.isValid()) {
            edge = ink(o->palette);
            edge.setAlphaF(.2);
        }
        under.setAlphaF(l.under);
        const double half = l.edgeWidth / 2, round = qMin<double>(l.curve, qMin(o->rect.width(), o->rect.height()) / 2.0);
        p->save();
        p->setCompositionMode(QPainter::CompositionMode_Source);
        p->fillRect(o->rect, Qt::transparent);
        p->setRenderHint(QPainter::Antialiasing);
        p->setPen(Qt::NoPen);
        p->setBrush(under);
        p->drawRoundedRect(QRectF(o->rect).adjusted(half, half, -half, -half), qMax(0.0, round - half), qMax(0.0, round - half));
        if (l.edgeWidth > 0) {
            p->setCompositionMode(QPainter::CompositionMode_SourceOver);
            p->setBrush(Qt::NoBrush);
            p->setPen(QPen(edge, l.edgeWidth));
            p->drawRoundedRect(QRectF(o->rect).adjusted(half, half, -half, -half), qMax(0.0, round - half), qMax(0.0, round - half));
        }
        p->restore();
    }

    void drawControl(ControlElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const override
    {
        const auto *item = qstyleoption_cast<const QStyleOptionMenuItem *>(o);
        if (!ours(w) || !item || (e != CE_MenuItem && e != CE_MenuEmptyArea))
            return QProxyStyle::drawControl(e, o, p, w);
        if (e == CE_MenuEmptyArea)
            return;
        QStyleOptionMenuItem one(*item);
        const QColor letters = ink(item->palette);
        for (const auto group : {QPalette::Active, QPalette::Inactive})
            for (const auto role : {QPalette::WindowText, QPalette::Text, QPalette::ButtonText})
                one.palette.setColor(group, role, letters);
        if (item->menuItemType == QStyleOptionMenuItem::Separator && item->text.isEmpty()) {
            QColor line = letters;
            line.setAlphaF(.16);
            p->fillRect(QRect(item->rect.left() + 10, item->rect.center().y(), item->rect.width() - 20, 1), line);
            return;
        }
        if (item->menuItemType != QStyleOptionMenuItem::Separator && (item->state & State_Selected) && (item->state & State_Enabled)) {
            QColor hot = item->palette.color(QPalette::Highlight);
            const double round = qMin(qMax(look().curve - 6.0, look().curve * .5), item->rect.height() / 2.0);
            hot.setAlphaF(item->state & State_Sunken ? .42 : .28);
            p->save();
            p->setRenderHint(QPainter::Antialiasing);
            p->setPen(Qt::NoPen);
            p->setBrush(hot);
            p->drawRoundedRect(QRectF(item->rect).adjusted(1, .5, -1, -.5), round, round);
            p->restore();
            one.state &= ~(State_Selected | State_Sunken); // the rest is drawn like in the others
        }
        QProxyStyle::drawControl(e, &one, p, w);
    }

    int pixelMetric(PixelMetric m, const QStyleOption *o, const QWidget *w) const override
    {
        const int plain = QProxyStyle::pixelMetric(m, o, w);
        // the first and the last line do not touch the curve
        return ours(w) && (m == PM_MenuVMargin || m == PM_MenuHMargin) ? qMax(plain, 3 + int(look().edgeWidth + look().curve * .2)) : plain;
    }

    QSize sizeFromContents(ContentsType t, const QStyleOption *o, const QSize &s, const QWidget *w) const override
    {
        QSize size = QProxyStyle::sizeFromContents(t, o, s, w);
        if (const auto *item = qstyleoption_cast<const QStyleOptionMenuItem *>(o); t == CT_MenuItem && item && ours(w) && item->menuItemType != QStyleOptionMenuItem::Separator)
            size.rheight() += look().room + (finger ? 10 : 0);
        return size;
    }
};

class Watch : public QObject
{
public:
    using QObject::QObject;
    bool eventFilter(QObject *o, QEvent *e) override
    {
        switch (e->type()) {
        case QEvent::TouchBegin:
            finger = true;
            break;
        case QEvent::MouseButtonPress:
            if (o->isWindowType() && static_cast<QMouseEvent *>(e)->source() == Qt::MouseEventNotSynthesized)
                finger = false;
            break;
        case QEvent::Polish:
            if (auto *menu = qobject_cast<QMenu *>(o))
                dress(menu);
            break;
        default:
            break;
        }
        return false;
    }

private:
    QPointer<Dressed> style;
    bool busy = false; // a style that is set polishes again

    void dress(QMenu *menu)
    {
        look().refresh();
        // one that already has a style of its own, by the program or by its sheet, stays as it is
        const bool known = menu->property("arrumado").toBool() || menu->property("vestido").toBool(); // put in order by our menu of the file manager, with its icons: the drawing is this one
        if (busy || !look().on || menu->style() == style || (menu->testAttribute(Qt::WA_SetStyle) && !known) || menu->testAttribute(Qt::WA_StyleSheet) || !qApp->styleSheet().isEmpty())
            return;
        if (!style) {
            style = new Dressed(look().base);
            style->setParent(this);
        }
        busy = true;
        if (look().curve > 6)
            menu->setProperty("_KDE_NET_WM_SKIP_SHADOW", true); // the shadow of Breeze has its own corners, and they would show under ours
        menu->setStyle(style);
        busy = false;
    }
};
}

class Plugin : public QStylePlugin
{
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QStyleFactoryInterface_iid FILE "tuxstyle.json")
public:
    QStyle *create(const QString &) override
    {
        look().refresh();
        if (static bool watching = false; qApp && !watching) {
            watching = true;
            qApp->installEventFilter(new Watch(qApp));
        }
        QStyle *base = QStyleFactory::create(look().base);
        return base ? base : QStyleFactory::create(QStringLiteral("Fusion"));
    }
};
#include "menus.moc"
