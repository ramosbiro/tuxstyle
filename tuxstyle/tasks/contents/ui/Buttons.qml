import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid

/** The other buttons of the bar, loose on it or beside the clock: held, or with the right button, they show their options, and the ones
    that are dragged to the arrow go behind it. A plain touch goes on to the button, as if nobody was here. */
Item {
    id: all
    required property var root
    required property var sheet
    visible: false
    property var grips: new Map()       // the button: what watches it
    property var corner: null           // what is beside the clock
    property var moved: null            // the one that is being dragged
    readonly property var still: /panelspacer|systemtray|marginsseparator|startmenu|kickoff|kicker|kickerdash|taskmanager|icontasks|appmenu|showdesktop|minimizeall|tuxstyle/

    function each(item, act, deep = 0) { if (!item || deep > 40 || act(item) === false) return; const inside = item.children || []; for (let i = 0; i < inside.length; i++) each(inside[i], act, deep + 1); }
    function trunk() { let one = root; while (one.parent) one = one.parent; return one; }
    function boxOf(item) { let box = item; while (box && box.applet === undefined) box = box.parent; return box; }
    /** The bar of the system opens its own editing when it is held. With this one on the bar that is off; it is back as soon as this one leaves. */
    property var system: []
    function quiet() {
        let bar = boxOf(root); while (bar && bar.configOverlay === undefined) bar = bar.parent;
        for (const one of Array.from(bar?.resources || [])) if (one.longPressThreshold !== undefined && one.enabled) { one.enabled = false; system.push(one); }
    }
    function look() {
        quiet();
        const now = new Set(), row = boxOf(root)?.parent;
        for (const box of row?.children || []) {
            const own = box.applet?.plasmoid; if (!own) continue;
            if (/systemtray/.test(own.pluginName)) corner = box;
            else if (/panelspacer/.test(own.pluginName)) { now.add(box); watch(box, box, box.applet, "", own); }
            else if (!still.test(own.pluginName) && box.visible) { now.add(box); watch(box, box, box.applet, own.pluginName, own); }
        }
        let tray = null;
        each(corner, one => { if (one.visibleLayout !== undefined && one.systemTrayState !== undefined) { tray = one; return false; } });
        for (const part of [tray?.visibleLayout, tray?.hiddenLayout]) each(part, one => {
            if (one.itemId === undefined || one.iconContainer === undefined) return;
            if (one.itemId && one.visible && one.parent) { now.add(one); watch(one, one.parent, one, one.itemId, one.applet?.plasmoid || null, part === tray.hiddenLayout); }
            return false;
        });
        for (const [item, grip] of grips) if (!now.has(item)) { grips.delete(item); try { grip.destroy(); } catch (gone) {} }
    }
    function watch(item, place, under, name, own, behind = false) {
        const old = grips.get(item);
        if (old && old.name === name && old.parent === place && old.behind === behind) return;
        old?.destroy();
        grips.set(item, grip.createObject(place, { over: item === place ? null : item, under, name, own, behind }));
    }
    function arrow() { let found = null; each(corner, one => { if (one.arrowAnimationDuration !== undefined) { if (one.visible && one.width > 0) found = one; return false; } }); return found; }
    /** Where the dragged one is let go: the arrow, or the end of what is beside the clock while there is no arrow. */
    function aim() {
        const one = arrow(), size = Math.min(root.width, root.height), from = one || corner;
        if (!from) return null;
        const at = from.mapToItem(null, one ? one.width / 2 : root.vertical ? from.width / 2 : from.width - size / 2, one ? one.height / 2 : root.vertical ? from.height - size / 2 : from.height / 2);
        return { x: at.x, y: at.y, size };
    }
    function show(one) { root.tuxstyle("--button '" + one.name.replace(/[^\w.@:+ -]/g, "") + "' on"); }
    function hide(one) { one.under.opacity = .2; one.back.restart(); root.tuxstyle("--button '" + one.name.replace(/[^\w.@:+ -]/g, "") + "' off"); }
    function empty(spot) { root.glance.hide(); sheet.button(spot, [{ text: root.t("arrange"), icon: "configure", act: () => root.settings() }, { text: root.t("buttons"), icon: "configure", act: () => root.tuxstyle("--page bar/corner") }]); }
    function options(one) {
        if (!one.name) return empty(one.spot);
        const rows = [], t = root.t, tidy = text => String(text || "").replace(/&(?=\S)/, "");
        for (const action of Array.from(one.own?.contextualActions || [])) if (action?.text && action.visible !== false && !action.isSeparator && action.enabled !== false && !(/digitalclock/.test(one.name) && /copy/.test(action.icon?.name || ""))) rows.push({ text: tidy(action.text), icon: action.icon?.name || "", tick: action.checkable && action.checked, act: () => action.trigger() });
        const own = one.own?.internalAction?.("configure");
        if (own?.enabled && own.visible !== false && !one.over) rows.push({ text: tidy(own.text), icon: "configure", act: () => own.trigger() });
        if (rows.length) rows.push({ sep: true });
        const behind = one.behind;
        rows.push(behind ? { text: t("show"), icon: "view-visible", act: () => all.show(one) } : { text: t("hide"), icon: "view-hidden", act: () => all.hide(one) }, { text: t("buttons"), icon: "configure", act: () => root.tuxstyle("--page bar/corner") });
        let tip = null; for (let up = one.parent, i = 0; up && !tip && i < 4; up = up.parent, i++) if (up.hideImmediately) tip = up;
        if (!tip) each(one.under, inside => { if (inside.hideImmediately) { tip = inside; return false; } });
        if (tip) { calm.target = tip; tip.hideImmediately(); }
        root.glance.hide(); sheet.button(behind ? arrow() || root : one, rows);
    }
    Binding { id: calm; property: "active"; value: false; when: target !== null && all.sheet.visible; restoreMode: Binding.RestoreBindingOrValue }  // no hint over the options
    Timer { interval: 1500; running: true; repeat: true; triggeredOnStart: true; onTriggered: { if (!all.moved && !all.sheet.visible) all.look(); } }
    Component.onDestruction: { for (const one of system) { try { one.enabled = true; } catch (gone) {} } for (const one of grips.values()) { try { one.destroy(); } catch (gone) {} } }

    Component {
        id: grip
        Item {
            id: one
            property var over: null     // the button beside this one, when it cannot be inside
            property var under: null    // what is touched
            property string name
            property bool behind: false // it is where the arrow opens
            property var own: null      // the widget; the icon of a program has its own menu, that stays
            property Timer back: Timer { interval: 6000; onTriggered: if (one.under) one.under.opacity = 1 }
            function free() { if (!under) return; under.enabled = false; Qt.callLater(() => { if (one.under) one.under.enabled = true; }); }  // the touch no longer belongs to the button
            property Item spot: Item { parent: one; width: 1; height: one.height }   // where an empty place was touched
            anchors.fill: over || parent
            z: 999
            MouseArea { anchors.fill: parent; enabled: one.own !== null; acceptedButtons: Qt.RightButton; onClicked: event => { one.spot.x = event.x; one.free(); all.options(one); } }
            TapHandler { enabled: one.own !== null; acceptedButtons: Qt.LeftButton; longPressThreshold: .45; onLongPressed: { one.spot.x = point.position.x; one.free(); all.options(one); } }
            DragHandler {
                enabled: !one.behind && one.name !== ""; target: null; acceptedButtons: Qt.LeftButton; grabPermissions: PointerHandler.CanTakeOverFromAnything
                onActiveChanged: {
                    if (active) { all.sheet.shut(); all.root.glance.hide(); all.moved = one; ghost.follow(centroid.scenePosition); }
                    else { const there = ghost.near; all.moved = null; if (there) all.hide(one); }
                }
                onCentroidChanged: if (active) ghost.follow(centroid.scenePosition)
            }
        }
    }
    // what follows the finger, and where it can be left
    Item {
        id: ghost
        property var at: null
        property bool near: false
        property real px: 0
        property real py: 0
        function follow(point) { if (!parent || !point) return; px = point.x; py = point.y; at = all.aim(); near = !!at && Math.hypot(px - at.x, py - at.y) < at.size * .8; }
        parent: all.trunk(); z: 9999; visible: all.moved !== null; width: 0; height: 0
        Rectangle {
            property real side: (ghost.at?.size || 40) * (ghost.near ? .92 : .78)
            x: (ghost.at?.x || 0) - side / 2; y: (ghost.at?.y || 0) - side / 2; width: side; height: side; radius: Math.min(side / 2, all.root.curve); visible: !!ghost.at
            color: Qt.alpha(Kirigami.Theme.highlightColor, ghost.near ? .45 : .14); border.width: 1.5; border.color: Kirigami.Theme.highlightColor
            Behavior on side { NumberAnimation { duration: 120; easing.type: Easing.OutCubic } }
        }
        Kirigami.Icon {
            readonly property real side: Math.min(all.root.width, all.root.height) * .6
            width: side; height: side; x: ghost.px - side / 2; y: ghost.py - side / 2; opacity: .9; scale: ghost.near ? .7 : 1
            source: all.moved?.own?.icon || all.moved?.over?.model?.IconName || all.moved?.over?.model?.decoration || "application-x-executable"
            Behavior on scale { NumberAnimation { duration: 120 } }
        }
    }
}
