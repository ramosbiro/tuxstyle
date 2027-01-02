// The task bar of TuxStyle: the programs of the bar, their windows and their options. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.notificationmanager as Notices
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.private.kicker as Kicker
import org.kde.plasma.private.mpris as Mpris
import org.kde.taskmanager as TaskManager
import "texts.js" as Texts

PlasmoidItem {
    id: root
    readonly property var conf: Plasmoid.configuration
    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool iconsOnly: true              // this, `tasksModel` and `vertical` are how the sizes of the bar find it
    readonly property TaskManager.TasksModel tasksModel: model
    property real step: 0                               // from one icon to the next, when the sizes of the bar say it
    readonly property var words: Texts.of(conf.language || Qt.locale().name)
    function t(key) { return words[key] || Texts.all.en[key] || key; }
    readonly property var look: { try { return JSON.parse(conf.look || "{}") || {}; } catch (bad) { return {}; } }
    readonly property real curve: look.curve ?? 12
    readonly property color paper: { const c = look.paper ? Qt.color(look.paper) : Kirigami.Theme.backgroundColor; return Qt.rgba(c.r, c.g, c.b, 1); }
    readonly property real edgeWidth: look.edge_w ?? 1

    preferredRepresentation: fullRepresentation
    Plasmoid.constraintHints: Plasmoid.CanFillArea
    Plasmoid.status: model.anyTaskDemandsAttention ? PlasmaCore.Types.NeedsAttentionStatus : PlasmaCore.Types.PassiveStatus

    // ---- what runs, and what is fixed on the bar
    readonly property var role: TaskManager.AbstractTasksModel
    readonly property alias desks: desks_
    readonly property alias sheetNow: sheet_
    TaskManager.VirtualDesktopInfo { id: desks_ }
    TaskManager.ActivityInfo { id: activities }
    TaskManager.TasksModel {
        id: model
        virtualDesktop: desks_.currentDesktop
        activity: activities.currentActivity
        screenGeometry: Plasmoid.containment.screenGeometry
        filterByVirtualDesktop: root.conf.here
        filterByScreen: root.conf.screen
        filterByActivity: true
        filterHidden: true
        sortMode: TaskManager.TasksModel.SortManual
        separateLaunchers: false; launchInPlace: true; hideActivatedLaunchers: true
        groupMode: root.conf.together ? TaskManager.TasksModel.GroupApplications : TaskManager.TasksModel.GroupDisabled
        groupInline: !root.conf.together
        groupingWindowTasksThreshold: -1
        onLauncherListChanged: if (ready) Plasmoid.configuration.launchers = launcherList
        property bool ready: false
        Component.onCompleted: { launcherList = Plasmoid.configuration.launchers; ready = true; }
    }
    Connections { target: Plasmoid.configuration; function onLaunchersChanged() { if (model.launcherList.join() !== Plasmoid.configuration.launchers.join()) model.launcherList = Plasmoid.configuration.launchers; } }
    function keepOrder() { model.syncLaunchers(); Plasmoid.configuration.launchers = model.launcherList; }
    function at(row, child = -1) { return child < 0 ? model.makeModelIndex(row) : model.makeModelIndex(row, child); }
    function read(index, what) { return model.data(index, what); }

    /** The windows of one of them, as they are now. */
    function windowsOf(row) {
        const out = [], group = read(at(row), role.IsGroupParent), many = group ? model.rowCount(at(row)) : 1;
        if (!read(at(row), role.IsWindow) && !group) return out;
        for (let i = 0; i < many; i++) {
            const one = at(row, group ? i : -1);
            out.push({ child: group ? i : -1, uuid: String(read(one, role.WinIdList)?.[0] ?? ""), title: String(read(one, 0) || ""), active: !!read(one, role.IsActive), minimized: !!read(one, role.IsMinimized) });
        }
        return out;
    }
    /** A touch: opens it, brings it, or sends it away; one with many windows shows them. */
    function press(row) {
        const one = at(row);
        if (read(one, role.IsStartup)) return;
        if (read(one, role.IsGroupParent)) { glance_.hide(); sheet_.windows(row); }
        else if (read(one, role.IsActive) && read(one, role.IsMinimizable) !== false) model.requestToggleMinimized(one);
        else { glance_.hide(); model.requestActivate(one); }
    }
    // Meta and a number, asked by Plasma
    function activateTaskAtIndex(index) { if (typeof index === "number" && index < model.count) press(index); }
    /** Another window of the same program, with the wheel. */
    function turn(row, by) {
        const all = windowsOf(row); if (!all.length) return;
        const now = all.findIndex(one => one.active), next = all[(Math.max(now, by > 0 ? -1 : 0) + by + all.length) % all.length];
        if (all.length > 1 || now < 0) model.requestActivate(at(row, next.child));
    }

    // ---- what each program has to say: how many notices since its window was last in use, and how far a copy or a download is
    property var told: ({})
    property var used: ({})         // when each one was last in use
    function plain(id) { return String(id || "").replace(/\.desktop$/, "").toLowerCase(); }
    function using(id) { used[plain(id)] = Date.now(); if (told[plain(id)]?.count) tally.restart(); }
    Notices.Notifications { id: notices; showExpired: true; showDismissed: true; showJobs: true; showNotifications: true }
    Instantiator {
        id: every; model: notices
        delegate: QtObject { required property var model; readonly property string stamp: [model.type, model.desktopEntry, model.percentage, model.jobState, model.read].join(); onStampChanged: tally.restart() }
        onObjectAdded: tally.restart(); onObjectRemoved: tally.restart()
    }
    Timer { id: tally; interval: 60; onTriggered: {
        const now = {};
        for (let i = 0; i < every.count; i++) {
            const one = every.objectAt(i)?.model, id = root.plain(one?.desktopEntry); if (!id) continue;
            const own = now[id] = now[id] || { count: 0, parts: [] };
            if (one.type === Notices.Notifications.JobType) { if (one.jobState !== Notices.Notifications.JobStateStopped) own.parts.push(one.percentage || 0); }
            else if (!one.read && new Date(one.created).getTime() > (root.used[id] || 0)) own.count++;
        }
        for (const own of Object.values(now)) if (own.parts.length) own.progress = own.parts.reduce((a, b) => a + b, 0) / own.parts.length / 100;
        if (JSON.stringify(now) !== JSON.stringify(root.told)) root.told = now;
    } }
    Mpris.Mpris2Model { id: players }
    function playerOf(row) { return players.playerForLauncherUrl(read(at(row), role.LauncherUrlWithoutIcon), read(at(row), role.AppPid) || 0); }

    // the options that each program brings, asked only when they are needed
    readonly property Kicker.SimpleFavoritesModel brought: Kicker.SimpleFavoritesModel {}
    Instantiator { id: bring; model: root.brought; delegate: QtObject { required property var model } }
    function ownOptions(row) {
        const id = String(read(at(row), role.AppId) || "").replace(/\.desktop$/, "");
        if (!id) return [];
        brought.favorites = [id + ".desktop"];
        return Array.from(bring.objectAt(0)?.model.actionList || []).filter(one => one && /jumpList|recentDocument|forgetRecent/i.test(one.actionId || ""));
    }
    function ownOption(one) { brought.trigger(0, one.actionId, one.actionArgument); }

    P5Support.DataSource { id: shell; engine: "executable"; onNewData: source => { disconnectSource(source); } }
    /** The program of that window is over, with all its windows, also when it does not answer. */
    function end(pids) { tuxstyle("--end " + pids.map(Math.round).join(" ")); }
    function tuxstyle(what) { shell.connectSource("PATH=\"$HOME/.local/bin:$PATH\" tuxstyle " + what + " #" + Date.now()); }
    function settings() { tuxstyle("--page bar/place"); }

    Glance { id: glance_; root: own.it }
    Sheet { id: sheet_; root: own.it }
    readonly property alias glance: glance_
    readonly property alias buttons: buttons_
    Buttons { id: buttons_; root: own.it; sheet: own.sheet }
    QtObject { id: own; readonly property var it: root; readonly property var glance: glance_; readonly property var sheet: sheet_ }

    fullRepresentation: Row_ { root: own.it; glance: own.glance; sheet: own.sheet }
}
