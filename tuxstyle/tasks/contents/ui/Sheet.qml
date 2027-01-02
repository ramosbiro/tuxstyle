import QtQuick
import QtQuick.Controls as QQC
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

/** What opens with a touch: the windows of a program, or its options. It closes with a touch anywhere else. */
PlasmaCore.Dialog {
    id: sheet
    required property var root
    property int row: -1
    property bool listing: false        // the options, and not the windows
    property var rows: []
    property var above: []
    property string title
    property real shutAt: 0             // the touch that closes it, on the same program, does not open it again
    readonly property bool open: visible
    function shut() { visible = false; }
    function show(i) { const item = root.fullRepresentationItem?.task(i); if (!item) return; if (visible) visible = false; visualParent = item; row = i; visible = true; requestActivate(); }
    function windows(i) { if (row === i && !listing && Date.now() - shutAt < 350) return; listing = false; what.row = i; what.look(); show(i); }
    function options(i) { if (row === i && listing && Date.now() - shutAt < 350) return; listing = true; above = []; rows = make(i); show(i); }
    /** The options of another button of the bar. */
    function button(item, all) { if (visible) visible = false; listing = true; above = []; row = -2; rows = all; visualParent = item; visible = true; requestActivate(); }
    type: PlasmaCore.Dialog.PopupMenu; flags: Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
    location: Plasmoid.location; floating: 4; hideOnWindowDeactivate: true; visible: false
    onVisibleChanged: if (!visible) { shutAt = Date.now(); what.row = -1; }

    function make(i) {
        const model = root.tasksModel, t = root.t, R = root.role, index = root.at(i), is = what => !!root.read(index, what), rows = [], sep = { sep: true };
        const running = is(R.IsWindow) || is(R.IsGroupParent), url = root.read(index, R.LauncherUrlWithoutIcon), fixed = model.launcherPosition(url) >= 0, many = is(R.IsGroupParent);
        const own = root.ownOptions(i), media = running ? root.playerOf(i) : null;
        own.filter(one => /jumpList/i.test(one.actionId)).forEach(one => rows.push({ text: one.text, icon: one.icon || "", act: () => root.ownOption(one) }));
        const files = own.filter(one => !/jumpList/i.test(one.actionId));
        if (files.length) rows.push({ text: t("files"), icon: "document-open-recent", more: files.map(one => ({ text: one.text, icon: one.icon || "", act: () => root.ownOption(one) })) });
        if (media) rows.push({ text: t("pause_play"), icon: "media-playback-start", value: media.track || "", act: () => media.PlayPause() });
        if (rows.length) rows.push(sep);
        if (is(R.CanLaunchNewInstance) || !running) rows.push({ text: t(running ? "new_window" : "open"), icon: "window-new", act: () => running ? model.requestNewInstance(root.at(i)) : model.requestActivate(root.at(i)) });
        if (String(url || "")) rows.push({ text: t(fixed ? "unpin" : "pin"), icon: fixed ? "window-unpin" : "window-pin", act: () => fixed ? model.requestRemoveLauncher(url) : model.requestAddLauncher(url) });
        if (running) {
            const ids = root.desks.desktopIds, names = root.desks.desktopNames;
            if (ids.length > 1 && is(R.IsVirtualDesktopsChangeable)) { const on = root.read(index, R.VirtualDesktops) || [], every = is(R.IsOnAllVirtualDesktops);
                rows.push({ text: t("desktop"), icon: "virtual-desktops", value: every ? t("every") : "", more: [{ text: t("every"), tick: every, act: () => model.requestVirtualDesktops(root.at(i), []) }, sep, ...ids.map((id, n) => ({ text: names[n], tick: !every && on.includes(id), act: () => model.requestVirtualDesktops(root.at(i), [id]) }))] }); }
        }
        rows.push(sep, { text: t("arrange"), icon: "configure", act: () => root.settings() });
        if (running) rows.push(sep, { text: t(many ? "close_all" : "close"), icon: "window-close", act: () => model.requestClose(root.at(i)) });
        const pids = running ? [...new Set(Array.from({ length: many ? model.rowCount(index) : 1 }, (_one, n) => Number(root.read(many ? root.at(i, n) : index, R.AppPid)) || 0))].filter(one => one > 1) : [];
        if (pids.length) rows.push({ text: t("end"), icon: "process-stop", more: [{ note: t("end_note") }, { text: t("end_now"), icon: "process-stop", act: () => root.end(pids) }] });
        return rows;
    }
    mainItem: Item {
        id: whole
        readonly property real tall: Math.min(lines.height + 16, Screen.height * .75)
        width: sheet.listing ? 292 : what.implicitWidth; height: sheet.listing ? tall : what.implicitHeight
        focus: true; Keys.onEscapePressed: sheet.shut()
        Ground { visible: sheet.root.conf.ground !== "popup"; look: sheet.root.look; paper: sheet.root.paper; line: sheet.root.edgeWidth; curve: sheet.root.curve }
        Windows { id: what; visible: !sheet.listing; root: sheet.root; live: sheet.visible && !sheet.listing; anchors.fill: parent; onDone: sheet.shut() }
        Flickable {
            id: roll
            visible: sheet.listing; anchors { fill: parent; margins: 8 } contentHeight: lines.height; clip: true; boundsBehavior: Flickable.StopAtBounds
            QQC.ScrollBar.vertical: Slim {}
            Column {
                id: lines
                width: parent.width - (roll.contentHeight > roll.height ? 10 : 0)
                Mark { visible: sheet.above.length > 0; width: parent.width; height: 38; word: true; icon: "go-previous"; text: sheet.title; onClicked: { const all = sheet.above.slice(); sheet.rows = all.pop(); sheet.above = all; } }
                Repeater {
                    model: sheet.rows
                    Item {
                        required property var modelData
                        width: lines.width; height: modelData.sep ? 9 : modelData.note ? note.implicitHeight + 16 : 38
                        PC.Label { id: note; visible: !!modelData.note; anchors { left: parent.left; right: parent.right; margins: 12; verticalCenter: parent.verticalCenter } text: modelData.note || ""; textFormat: Text.PlainText; wrapMode: Text.Wrap; opacity: .75 }
                        Rectangle { visible: !!modelData.sep; anchors.centerIn: parent; width: parent.width - 16; height: 1; color: Kirigami.Theme.textColor; opacity: .16 }
                        Mark {
                            anchors.fill: parent; visible: !modelData.sep && !modelData.note; word: true; icon: modelData.icon || ""; text: modelData.text || ""
                            onClicked: { const one = modelData, out = sheet; if (one.more) { roll.contentY = 0; out.title = one.text; const was = out.rows; out.above = [...out.above, was]; out.rows = one.more; } else { if (!one.stay) out.shut(); one.act(); } }
                            PC.Label { anchors { right: parent.right; rightMargin: modelData.more ? 30 : 10; verticalCenter: parent.verticalCenter } width: Math.min(implicitWidth, 110); elide: Text.ElideRight; text: modelData.value || ""; textFormat: Text.PlainText; opacity: .6 }
                            Kirigami.Icon { anchors { right: parent.right; rightMargin: 8; verticalCenter: parent.verticalCenter } width: 16; height: 16; visible: !!modelData.more || modelData.tick === true; source: modelData.more ? "go-next" : "checkmark" }
                        }
                    }
                }
            }
        }
    }
}
