import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.kwindowsystem
import org.kde.pipewire as PipeWire
import org.kde.plasma.components as PC
import org.kde.plasma.private.mpris as Mpris
import org.kde.taskmanager as TaskManager

/** The windows of a program, as they are at this moment, and what it is playing. */
Item {
    id: windows
    required property var root
    property int row: -1
    property bool live: false
    signal done()
    property var all: []
    readonly property string name: row < 0 ? "" : String(root.read(root.at(row), root.role.AppName) || root.read(root.at(row), 0) || "")
    readonly property int across: Math.max(1, Math.min(all.length, Math.floor((Screen.width - 40) / (wide + 8))))
    readonly property int wide: 208
    readonly property int high: 152
    readonly property var player: live && row >= 0 && all.length ? root.playerOf(row) : null
    implicitWidth: all.length ? across * (wide + 8) + 8 : name_.implicitWidth + 24
    implicitHeight: all.length ? Math.ceil(all.length / across) * (high + 8) + 8 + (player ? 46 : 0) : 32
    function look() {
        const now = row < 0 ? [] : root.windowsOf(row);
        if (JSON.stringify(now.map(one => one.uuid)) !== JSON.stringify(all.map(one => one.uuid))) all = now;
        else now.forEach((one, i) => { const card = cards.itemAt(i); if (card) card.now = one; });
        if (live && !now.length && row >= 0 && windows.hadSome) done();
        hadSome = now.length > 0;
    }
    property bool hadSome: false
    onRowChanged: { hadSome = false; all = []; look(); }
    onLiveChanged: if (live) look()
    Connections { target: windows.live ? windows.root.tasksModel : null; function onDataChanged() { Qt.callLater(windows.look); } function onRowsRemoved() { Qt.callLater(windows.look); } function onRowsInserted() { Qt.callLater(windows.look); } function onCountChanged() { Qt.callLater(windows.look); } }

    PC.Label { id: name_; visible: !windows.all.length; anchors.centerIn: parent; text: windows.name; textFormat: Text.PlainText }
    Grid {
        x: 8; y: 8; spacing: 8; columns: windows.across
        Repeater {
            id: cards
            model: windows.all
            Item {
                id: card
                required property var modelData
                required property int index
                property var now: modelData
                width: windows.wide; height: windows.high
                Rectangle { anchors.fill: parent; radius: Math.max(6, windows.root.curve - 6); color: Kirigami.Theme.textColor; opacity: touch.pressed ? .2 : touch.containsMouse || shut.containsMouse ? .13 : .06 }
                Rectangle { anchors.fill: parent; radius: Math.max(6, windows.root.curve - 6); color: "transparent"; border.width: card.now.active ? 1 : 0; border.color: Kirigami.Theme.highlightColor }
                MouseArea { id: touch; anchors.fill: parent; hoverEnabled: true; acceptedButtons: Qt.LeftButton | Qt.MiddleButton
                    onClicked: event => { const one = windows.root.at(windows.row, card.modelData.child); if (event.button === Qt.MiddleButton) windows.root.tasksModel.requestClose(one); else { windows.root.tasksModel.requestActivate(one); windows.done(); } } }
                PC.Label { x: 10; y: 5; width: parent.width - 48; height: 24; verticalAlignment: Text.AlignVCenter; text: card.now.title; textFormat: Text.PlainText; elide: Text.ElideRight; font: Kirigami.Theme.smallFont }
                Mark { id: shut; quiet: true; x: parent.width - 34; y: 1; size: 16; icon: "window-close"; text: windows.root.t("close"); onClicked: windows.root.tasksModel.requestClose(windows.root.at(windows.row, card.modelData.child)) }
                Item {
                    id: view
                    x: 8; y: 33; width: parent.width - 16; height: parent.height - 41
                    Kirigami.Icon { anchors.centerIn: parent; width: 48; height: 48; visible: !picture.item?.ready; opacity: .8; source: windows.root.read(windows.root.at(windows.row), 1) }
                    Loader { id: picture; anchors.fill: parent; active: KWindowSystem.isPlatformWayland && windows.live && !card.now.minimized && card.modelData.uuid !== ""; sourceComponent: stream }
                    // drawn at twice the size and brought down, so that the words in it do not break
                    Component { id: stream; Item { readonly property bool ready: film.ready
                        PipeWire.PipeWireSourceItem { id: film; anchors.centerIn: parent; width: parent.width * 2; height: parent.height * 2; scale: .5; layer { enabled: true; smooth: true; mipmap: true } nodeId: cast.nodeId; TaskManager.ScreencastingRequest { id: cast; uuid: card.modelData.uuid } } } }
                }
            }
        }
    }
    // what it is playing
    Item {
        visible: !!windows.player; anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 8 } height: 38
        Column { x: 4; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 116
            PC.Label { width: parent.width; text: windows.player?.track || ""; textFormat: Text.PlainText; elide: Text.ElideRight; font: Kirigami.Theme.smallFont }
            PC.Label { width: parent.width; visible: text !== ""; text: windows.player?.artist || ""; textFormat: Text.PlainText; elide: Text.ElideRight; opacity: .65; font: Kirigami.Theme.smallFont } }
        Row { anchors { right: parent.right; verticalCenter: parent.verticalCenter }
            Mark { quiet: true; enabled: !!windows.player?.canGoPrevious; opacity: enabled ? 1 : .35; icon: "media-skip-backward"; text: windows.root.t("previous"); onClicked: windows.player.Previous() }
            Mark { quiet: true; readonly property bool playing: windows.player?.playbackStatus === Mpris.PlaybackStatus.Playing; icon: playing ? "media-playback-pause" : "media-playback-start"; text: windows.root.t(playing ? "pause" : "play"); onClicked: windows.player.PlayPause() }
            Mark { quiet: true; enabled: !!windows.player?.canGoNext; opacity: enabled ? 1 : .35; icon: "media-skip-forward"; text: windows.root.t("next"); onClicked: windows.player.Next() } }
    }
}
