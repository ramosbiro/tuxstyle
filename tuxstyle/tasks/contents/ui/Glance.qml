import QtQuick
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

/** What shows while the mouse is over a program: it never takes the focus, and follows from one to the other. */
PlasmaCore.Dialog {
    id: glance
    required property var root
    property int want: -1
    function ask(row) {
        gone.stop();
        if (!root.conf.peek || sheet_.open) return;
        if (row === want) return;
        want = row; if (visible) place(); else soon.restart();
    }
    function leave() { soon.stop(); if (visible) gone.restart(); else want = -1; }
    function hide() { soon.stop(); gone.stop(); visible = false; want = -1; }
    function place() {
        const item = root.fullRepresentationItem?.task(want); if (!item) return hide();
        visualParent = item; what.row = want; what.look(); visible = true;
    }
    readonly property var sheet_: root.sheetNow
    type: PlasmaCore.Dialog.Tooltip; flags: Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus
    location: Plasmoid.location; floating: 4; hideOnWindowDeactivate: false; visible: false
    onVisibleChanged: if (!visible) what.row = -1
    mainItem: Windows {
        id: what
        root: glance.root; live: glance.visible
        width: implicitWidth; height: implicitHeight
        onDone: glance.hide()
        Ground { visible: glance.root.conf.ground !== "popup"; look: glance.root.look; paper: glance.root.paper; line: glance.root.edgeWidth; curve: glance.root.curve }
        HoverHandler { onHoveredChanged: hovered ? gone.stop() : gone.restart() }
        Timer { id: soon; interval: 380; onTriggered: glance.place() }
        Timer { id: gone; interval: 260; onTriggered: glance.hide() }
    }
}
