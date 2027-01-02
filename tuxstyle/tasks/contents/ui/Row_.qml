import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid

/** The icons side by side, and the one hand over all of them: what is under it is known by the place, so nothing is lost when they change places. */
Item {
    id: row
    required property var root
    required property var glance
    required property var sheet
    readonly property bool up: root.vertical
    readonly property int count: root.tasksModel.count
    readonly property real thick: up ? width : height
    readonly property real cell: Math.max(1, Math.min(wanted, (up ? height : width) / Math.max(1, count)))
    readonly property real wanted: root.step > 0 ? root.step : Math.max(24, thick)
    Layout.fillWidth: !up && root.conf.fill; Layout.fillHeight: up && root.conf.fill
    Layout.minimumWidth: up ? 0 : Math.min(count, 2) * 24; Layout.minimumHeight: up ? Math.min(count, 2) * 24 : 0
    Layout.preferredWidth: up ? -1 : count * wanted; Layout.preferredHeight: up ? count * wanted : -1
    Layout.maximumWidth: up || root.conf.fill ? Infinity : count * wanted; Layout.maximumHeight: !up || root.conf.fill ? Infinity : count * wanted
    property int over: -1           // under the mouse
    property int down: -1           // under the finger that is pressing
    property int moving: -1
    property real along             // where the one that is being moved is
    property bool still: true       // the first time they do not run to their places
    Timer { interval: 400; running: true; onTriggered: row.still = false }

    function spot(event) { const i = Math.floor((up ? event.y : event.x) / cell); return i >= 0 && i < count ? i : -1; }
    function task(i) { return i < 0 ? null : all.itemAt(i); }

    Repeater { id: all; model: row.root.tasksModel; Task { bar: row } }

    DropArea {
        // what is carried over a program brings its window; a program that is left here stays on the bar
        property int at: -1
        anchors.fill: parent
        onPositionChanged: drag => { const now = row.spot(drag); if (now !== at) { at = now; wait.restart(); } }
        onExited: { at = -1; wait.stop(); }
        onDropped: drop => {
            const urls = Array.from(drop.urls || []).map(String), programs = urls.filter(one => /\.desktop$|^applications:/.test(one)), i = at; at = -1; wait.stop();
            if (programs.length) programs.forEach(one => row.root.tasksModel.requestAddLauncher(one));
            else if (i >= 0 && urls.length) row.root.tasksModel.requestOpenUrls(row.root.at(i), drop.urls);
            drop.accept();
        }
        Timer { id: wait; interval: 450; onTriggered: if (parent.at >= 0 && row.task(parent.at)?.running) row.root.tasksModel.requestActivate(row.root.at(parent.at)) }
    }

    MouseArea {
        id: hand
        property bool mouse: false
        property bool held: false
        property point from
        Item { id: bare; width: 1; height: row.up ? 1 : parent.height }     // the empty place that was touched
        anchors.fill: parent; hoverEnabled: true; preventStealing: true; pressAndHoldInterval: 420
        acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton
        onPressed: event => {
            mouse = event.source === Qt.MouseEventNotSynthesized; held = false; from = Qt.point(event.x, event.y); row.down = row.spot(event); bare.x = event.x; bare.y = row.up ? event.y : 0;
            if (event.button === Qt.RightButton && row.down < 0) row.root.buttons.empty(bare);
            if (event.button === Qt.RightButton && row.down >= 0) { const i = row.down; row.down = -1; row.glance.hide(); row.sheet.options(i); }
        }
        onPressAndHold: event => { if (row.down < 0 && event.button === Qt.LeftButton) { held = true; row.root.buttons.empty(bare); return; } if (row.moving >= 0 || row.down < 0 || event.button !== Qt.LeftButton) return; held = true; row.glance.hide(); row.sheet.options(row.down); }
        onPositionChanged: event => {
            const now = row.spot(event);
            if (!pressed) { row.over = now; if (now < 0) row.glance.leave(); else row.glance.ask(now); return; }
            if (!(pressedButtons & Qt.LeftButton) || row.down < 0) return;
            const far = Math.hypot(event.x - from.x, event.y - from.y);
            if (row.moving < 0 && far > 10 && (mouse || held)) { row.sheet.shut(); row.glance.hide(); row.moving = row.down; }
            if (row.moving < 0) return;
            const line = row.up ? event.y : event.x;
            row.along = Math.max(0, Math.min((row.count - 1) * row.cell, line - row.cell / 2));
            const to = Math.max(0, Math.min(row.count - 1, Math.floor(line / row.cell)));
            if (to !== row.moving && row.root.tasksModel.move(row.moving, to)) row.moving = row.down = to;
        }
        onReleased: event => {
            const i = row.down, moved = row.moving >= 0; row.down = -1;
            if (moved) { row.moving = -1; row.root.keepOrder(); return; }
            if (held || i < 0 || i !== row.spot(event)) return;
            if (event.button === Qt.MiddleButton) row.root.tasksModel.requestNewInstance(row.root.at(i));
            else if (event.button === Qt.LeftButton) row.root.press(i);
        }
        onCanceled: { row.down = row.moving = -1; held = false; }
        onExited: { row.over = -1; row.glance.leave(); }
        property real rolled: 0
        onWheel: wheel => { if (!row.root.conf.wheel) return; rolled += wheel.angleDelta.y || wheel.angleDelta.x; const i = row.spot(wheel); while (Math.abs(rolled) >= 120) { const by = rolled > 0 ? -1 : 1; rolled += by * 120; if (i >= 0) row.root.turn(i, by); } }
    }
}
