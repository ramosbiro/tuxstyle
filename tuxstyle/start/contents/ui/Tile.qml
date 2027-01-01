import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

/** A program or a group. A touch opens it, holding shows its options, and who keeps holding and moves takes it along. */
Item {
    id: tile
    required property var menu
    required property string key
    property string from: "liked"       // or the group where it is, or "apps"
    property bool row: false            // a line of the list, and not a cell of the grid
    property bool current: false
    readonly property bool isGroup: key.startsWith("group:")
    readonly property var group: isGroup ? menu.start.shelf.groups[key.slice(6)] || null : null
    readonly property string name: isGroup ? group?.name || menu.t("group") : menu.nameOf(key)
    readonly property bool aimed: menu.aim?.join === key && from === "liked"
    readonly property real size: row ? Math.min(height - 10, 32) : menu.icon
    opacity: menu.carried === key && menu.carriedFrom === from ? .3 : 1
    Accessible.role: Accessible.Button; Accessible.name: name
    function open() { if (isGroup) menu.openGroup(key.slice(6)); else menu.start.run(key); }

    Rectangle {
        anchors { fill: parent; margins: 2 }
        radius: Math.max(4, tile.menu.curve - 8)
        color: Kirigami.Theme.highlightColor; opacity: tile.aimed ? .45 : touch.pressed ? .3 : touch.containsMouse || tile.current ? .18 : 0
        border.width: tile.aimed ? 2 : 0; border.color: Kirigami.Theme.highlightColor
        Behavior on opacity { NumberAnimation { duration: 90 } }
    }
    Item {
        id: art
        width: tile.size; height: tile.size
        x: tile.row ? 8 : (tile.width - width) / 2; y: tile.row ? (tile.height - height) / 2 : Math.max(4, (tile.height - height - lines.height * 2 - 4) / 2)
        scale: tile.aimed ? 1.12 : touch.held ? 1.1 : 1
        Behavior on scale { NumberAnimation { duration: 130; easing.type: Easing.OutCubic } }
        Kirigami.Icon { anchors.fill: parent; visible: !tile.isGroup || !!tile.group?.icon; source: tile.isGroup ? tile.group?.icon || "" : tile.menu.start.iconOf(tile.key); roundToIconSize: false; isMask: tile.isGroup && !!tile.group?.tint; color: tile.group?.tint || Kirigami.Theme.textColor }
        // A group without an icon shows what it has inside: no two are the same.
        Rectangle {
            anchors.fill: parent; visible: tile.isGroup && !tile.group?.icon; radius: width * .24
            color: tile.group?.tint ? Qt.alpha(tile.group.tint, .35) : Qt.alpha(Kirigami.Theme.textColor, .12); border.width: 1; border.color: tile.group?.tint || Qt.alpha(Kirigami.Theme.textColor, .3)
            Grid { anchors.centerIn: parent; columns: 2; spacing: parent.width * .07
                Repeater { model: tile.isGroup ? (tile.group?.items || []).filter(one => tile.menu.start.known[one]).slice(0, 4) : []; Kirigami.Icon { required property string modelData; width: art.width * .36; height: width; roundToIconSize: false; source: tile.menu.start.iconOf(modelData) } } }
        }
    }
    FontMetrics { id: lines; font: label.font }
    PC.Label {
        id: label
        text: tile.name; textFormat: Text.PlainText; elide: Text.ElideRight; font.pointSize: tile.row ? Kirigami.Theme.defaultFont.pointSize : Kirigami.Theme.smallFont.pointSize
        x: tile.row ? art.width + 20 : 4; width: tile.width - x - 4; y: tile.row ? (tile.height - height) / 2 : art.y + art.height + 4
        horizontalAlignment: tile.row ? Text.AlignLeft : Text.AlignHCenter; maximumLineCount: tile.row ? 1 : 2; wrapMode: tile.row ? Text.NoWrap : Text.Wrap
    }
    MouseArea {
        id: touch
        property bool mouse: false
        property bool held: false
        property bool taken: false
        property point at
        anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.RightButton; pressAndHoldInterval: 420
        function here(x, y) { return mapToItem(tile.menu, x, y); }
        onPressed: event => {
            mouse = event.source === Qt.MouseEventNotSynthesized; held = taken = false; at = Qt.point(event.x, event.y);
            preventStealing = mouse;
            if (event.button === Qt.RightButton) tile.menu.options(tile.key, tile.from, here(event.x, event.y));
        }
        onPressAndHold: event => { if (taken || event.button === Qt.RightButton) return; held = preventStealing = true; tile.menu.options(tile.key, tile.from, here(event.x, event.y)); }
        onPositionChanged: event => {
            if (!pressed || !(pressedButtons & Qt.LeftButton)) return;
            if (!taken && (mouse || held) && Math.hypot(event.x - at.x, event.y - at.y) > 12) { taken = true; tile.menu.take(tile.key, tile.from); }
            if (taken) tile.menu.carry(here(event.x, event.y));
        }
        onReleased: { if (taken) tile.menu.drop(); held = false; }
        onCanceled: { if (taken) tile.menu.letGo(); held = taken = false; }
        onClicked: event => { if (event.button === Qt.LeftButton && !taken) tile.open(); }
    }
}
