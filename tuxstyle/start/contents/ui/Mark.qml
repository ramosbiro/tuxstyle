import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

/** A button of the menu: its drawing, its word, or both. */
MouseArea {
    id: mark
    property var icon
    property string text
    property bool word: false
    property bool on: false
    property real size: 20
    property bool quiet: false
    implicitWidth: word ? size + Math.ceil(words.advanceWidth) + 28 : 34; implicitHeight: 34
    hoverEnabled: true; pressAndHoldInterval: 420
    Accessible.role: Accessible.Button; Accessible.name: text
    Rectangle { anchors.fill: parent; radius: 9; color: mark.on ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor; opacity: mark.on ? .32 : mark.pressed ? .22 : mark.containsMouse ? .12 : 0 }
    TextMetrics { id: words; text: mark.text; font: label.font }
    Kirigami.Icon { id: art; width: mark.size; height: mark.size; x: mark.word ? 9 : (parent.width - width) / 2; anchors.verticalCenter: parent.verticalCenter; source: mark.icon; roundToIconSize: false }
    PC.Label { id: label; visible: mark.word; anchors { left: art.right; leftMargin: 8; right: parent.right; rightMargin: 4; verticalCenter: parent.verticalCenter } text: mark.text; elide: Text.ElideRight }
    PC.ToolTip.text: text; PC.ToolTip.visible: !word && !mark.quiet && containsMouse && !pressed; PC.ToolTip.delay: 700
}
