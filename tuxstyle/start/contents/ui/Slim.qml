import QtQuick
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

/** Where a list is: a thin line, only while it moves or the mouse is over it. */
T.ScrollBar {
    id: bar
    implicitWidth: 8; padding: 2; minimumSize: .12
    contentItem: Rectangle {
        implicitWidth: bar.hovered || bar.pressed ? 4 : 3; radius: 2
        color: bar.pressed ? Kirigami.Theme.highlightColor : Kirigami.Theme.textColor
        opacity: bar.size >= 1 ? 0 : bar.pressed ? .9 : bar.active || bar.hovered ? .5 : .16
        Behavior on opacity { NumberAnimation { duration: 180 } }
    }
}
