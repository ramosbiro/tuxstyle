import QtQuick
import QtQuick.Window

/** The same surface as the bar: over the one of the popups, only what is missing to get to its opacity. */
Rectangle {
    id: ground
    property var look: ({})
    property color paper
    property real line: 1               // the border of the popup, that stays in sight
    property real curve: 12
    readonly property real want: look.bar ?? .94
    readonly property real under: look.under ?? .8
    property point off
    function place() { off = parent.mapToItem(null, 0, 0); }
    z: -1; x: line - off.x; y: line - off.y
    width: (Window.window?.width ?? parent.width) - 2 * line; height: (Window.window?.height ?? parent.height) - 2 * line
    radius: Math.max(0, curve - line)
    color: Qt.alpha(paper, want <= under ? 0 : 1 - (1 - want) / Math.max(.001, 1 - under))
    onWidthChanged: place(); onHeightChanged: place(); onVisibleChanged: place()
    Connections { target: ground.Window.window; function onVisibleChanged() { Qt.callLater(ground.place); } }
}
