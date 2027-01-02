import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC

/** One program of the bar: its icon, the sign of its windows, and what it says of itself. */
Item {
    id: task
    required property var model
    required property int index
    required property var bar
    readonly property bool inPopup: false               // these two are how the sizes of the bar know that it is one of them
    readonly property var smartLauncherItem: null
    readonly property var root: bar.root
    readonly property bool running: !!model.IsWindow || !!model.IsGroupParent
    readonly property bool active: !!model.IsActive
    readonly property bool starting: !!model.IsStartup
    readonly property bool calling: !!model.IsDemandingAttention
    readonly property int windows: model.IsGroupParent ? model.ChildCount : running ? 1 : 0
    readonly property bool taken: bar.moving === index
    readonly property var told: root.told[root.plain(model.AppId)] || ({})
    readonly property color ink: calling ? Kirigami.Theme.neutralTextColor : Kirigami.Theme.highlightColor
    readonly property string sign: root.conf.sign
    readonly property bool up: bar.up

    width: up ? bar.width : bar.cell; height: up ? bar.cell : bar.height
    x: up ? 0 : taken ? bar.along : index * bar.cell; y: !up ? 0 : taken ? bar.along : index * bar.cell
    z: taken ? 2 : 0
    Behavior on x { enabled: !task.taken && !task.bar.still; NumberAnimation { duration: 190; easing.type: Easing.OutCubic } }
    Behavior on y { enabled: !task.taken && !task.bar.still; NumberAnimation { duration: 190; easing.type: Easing.OutCubic } }

    Accessible.role: Accessible.Button; Accessible.name: model.AppName || model.display || ""; Accessible.description: running ? model.display || "" : ""
    Accessible.onPressAction: root.press(index)

    // where its window goes when it is minimized
    function publish() { if (running && width > 0) { const p = mapToGlobal(0, 0); root.tasksModel.requestPublishDelegateGeometry(root.at(index), Qt.rect(p.x, p.y, width, height), task); } }
    Timer { id: late; interval: 250; onTriggered: task.publish() }
    onRunningChanged: late.restart()
    onActiveChanged: root.using(model.AppId)
    onXChanged: late.restart(); onYChanged: late.restart(); onWidthChanged: late.restart(); onWindowsChanged: late.restart()
    Component.onCompleted: { late.restart(); if (!bar.still) born.start(); }
    NumberAnimation { id: born; target: box; property: "opacity"; from: 0; to: 1; duration: 200; easing.type: Easing.OutCubic }

    // the one in use, the one under the mouse
    Rectangle {
        anchors { fill: parent; margins: 3 } radius: Math.max(4, Math.min(height / 2, task.root.curve - 6))
        gradient: Gradient { GradientStop { position: 0; color: Qt.alpha(Kirigami.Theme.textColor, .10) } GradientStop { position: 1; color: Qt.alpha(task.ink, .22) } }
        opacity: task.calling ? pulse.now : task.active || task.taken ? 1 : task.bar.over === task.index ? .6 : 0
        Behavior on opacity { enabled: !task.calling; NumberAnimation { duration: 140 } }
    }
    QtObject { id: pulse; property real now: .4 }
    SequentialAnimation { running: task.calling && task.visible; loops: 12; alwaysRunToEnd: true
        NumberAnimation { target: pulse; property: "now"; from: .4; to: 1; duration: 620; easing.type: Easing.InOutSine }
        NumberAnimation { target: pulse; property: "now"; from: 1; to: .4; duration: 620; easing.type: Easing.InOutSine } }

    Item {
        id: box
        property bool adjustMargin: true                // its size comes from the page of the bar, when one was chosen there
        readonly property real plain: Math.round(Math.min(task.width, task.height) * .66)
        width: plain; height: plain
        anchors { left: parent.left; top: parent.top; leftMargin: (task.width - width) / 2; topMargin: (task.height - height) / 2 }
        scale: task.taken ? 1.12 : task.bar.down === task.index ? .88 : 1
        Behavior on scale { NumberAnimation { duration: 130; easing.type: Easing.OutCubic } }
        Kirigami.Icon { id: art; anchors.fill: parent; source: task.model.decoration; roundToIconSize: false; active: task.bar.over === task.index; opacity: task.model.IsMinimized === true ? .72 : 1 }
        // a number, where the program has one to show
        Rectangle {
            visible: task.told.count > 0
            x: parent.width - width * .62; y: -height * .28; height: Math.max(15, Math.round(parent.height * .5)); width: Math.max(height, number.implicitWidth + 8); radius: height / 2
            color: Kirigami.Theme.highlightColor; border.width: 1; border.color: task.root.paper
            Text { id: number; anchors.centerIn: parent; text: task.told.count > 99 ? "99+" : String(task.told.count ?? ""); color: parent.color.hslLightness > .62 ? "#101418" : "white"; font { pixelSize: Math.round(parent.height * .72); weight: Font.Bold } }
        }
    }

    // ---- the sign, on the side of the screen: a line for each window, longer for the one in use
    Item {
        id: signs
        readonly property real full: Math.min(task.bar.cell * .5, 30)
        readonly property real thin: 3
        readonly property int many: Math.min(3, task.windows)
        visible: task.running && !task.starting && task.sign !== "none" && !loading.visible
        width: task.up ? thin : run.width; height: task.up ? run.height : thin
        x: task.up ? 1 : (parent.width - width) / 2; y: task.up ? (parent.height - height) / 2 : parent.height - thin - 1
        Grid {
            id: run
            columns: task.up ? 1 : 9; spacing: 3
            Repeater {
                model: signs.many
                Rectangle {
                    required property int index
                    readonly property real wide: task.sign === "dot" ? 4 : task.active ? (index ? 5 : signs.full - (signs.many - 1) * 8) : signs.many > 1 ? 5 : 8
                    width: task.up ? signs.thin : wide; height: task.up ? wide : signs.thin; radius: 1.5
                    color: task.active || task.calling ? task.ink : Qt.alpha(Kirigami.Theme.textColor, .55)
                    Behavior on width { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
                    Behavior on height { NumberAnimation { duration: 200; easing.type: Easing.OutCubic } }
                    Behavior on color { ColorAnimation { duration: 160 } }
                }
            }
        }
    }
    // it is opening, or something in it is being done
    Rectangle {
        id: loading
        readonly property bool done: task.told.progress !== undefined
        visible: task.starting || done
        width: task.up ? 3 : parent.width * .62; height: task.up ? parent.height * .62 : 3; radius: 1.5; clip: true
        x: task.up ? 1 : (parent.width - width) / 2; y: task.up ? (parent.height - height) / 2 : parent.height - 4
        color: Qt.alpha(Kirigami.Theme.textColor, .22)
        Rectangle {
            id: light
            property real run: 0
            readonly property real long: task.up ? parent.height : parent.width
            readonly property real size: loading.done ? long * Math.max(0, Math.min(1, task.told.progress ?? 0)) : long * .4
            readonly property real place: loading.done ? 0 : -size + (long + size) * run
            radius: 1.5; color: Kirigami.Theme.highlightColor
            width: task.up ? parent.width : size; height: task.up ? size : parent.height; x: task.up ? 0 : place; y: task.up ? place : 0
            NumberAnimation on run { running: task.starting; from: 0; to: 1; duration: 950; loops: Animation.Infinite; easing.type: Easing.InOutSine }
        }
    }
}
