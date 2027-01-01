import QtQuick
import org.kde.kirigami as Kirigami

/** What opens over the menu: a group, the options of a program, the icons. The same line and the same curve as the menu itself. */
Item {
    id: pane
    property var menu
    property bool open: false
    property bool away: false          // still there for the finger that carries something out of it
    property real wide: 300
    property real high: 200
    property point spot: Qt.point(-1, -1)   // where it was asked for; else in the middle
    property alias body: box.data
    property alias box: box
    signal closed()
    anchors.fill: parent
    visible: box.opacity > 0
    function close() { if (open) { open = false; closed(); } }
    Rectangle { anchors.fill: parent; color: "#000"; radius: pane.menu.curve; opacity: pane.open && !pane.away ? .38 : 0; Behavior on opacity { NumberAnimation { duration: 140 } } }
    MouseArea { anchors.fill: parent; enabled: pane.open; acceptedButtons: Qt.AllButtons; hoverEnabled: true; onClicked: pane.close(); onWheel: wheel => wheel.accepted = true }
    Rectangle {
        id: box
        width: Math.min(pane.wide, pane.width - 16); height: Math.min(pane.high, pane.height - 16)
        x: pane.spot.x < 0 ? (pane.width - width) / 2 : Math.max(8, Math.min(pane.width - width - 8, pane.spot.x))
        y: pane.spot.x < 0 ? (pane.height - height) / 2 : Math.max(8, Math.min(pane.height - height - 8, pane.spot.y))
        radius: pane.menu.curve; color: pane.menu.paper; border.color: pane.menu.edge; border.width: pane.menu.edgeWidth
        opacity: pane.open && !pane.away ? 1 : pane.away ? .01 : 0; scale: pane.open ? 1 : .94
        transformOrigin: pane.spot.x < 0 ? Item.Center : Item.TopLeft
        Behavior on opacity { NumberAnimation { duration: 130; easing.type: Easing.OutCubic } }
        Behavior on scale { NumberAnimation { duration: 170; easing.type: Easing.OutCubic } }
        MouseArea { anchors.fill: parent; acceptedButtons: Qt.AllButtons; z: -1 }
    }
}
