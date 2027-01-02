// The start menu of TuxStyle: favorites with groups, all the programs, the places. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.private.kicker as Kicker
import "texts.js" as Texts
import "shelf.js" as Shelf

PlasmoidItem {
    id: start
    readonly property var conf: Plasmoid.configuration
    readonly property bool upright: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property var words: Texts.of(conf.language || Qt.locale().name)
    function t(key) { return words[key] || Texts.all.en[key] || key; }

    Plasmoid.icon: conf.icon
    hideOnWindowDeactivate: !conf.pin
    preferredRepresentation: compactRepresentation
    Component.onCompleted: Plasmoid.activationTogglesExpanded = true

    // What the person arranged: the order of the favorites, the groups and the names. Always changed here, and written at once.
    property var shelf: Shelf.read(conf.shelf)
    property bool mine: false
    function arrange(act) { const now = Shelf.copy(shelf); if (act(now) === false) return; Shelf.tidy(now); shelf = now; mine = true; conf.shelf = JSON.stringify(now); mine = false; }
    Connections { target: Plasmoid.configuration; function onShelfChanged() { if (!start.mine) start.shelf = Shelf.read(Plasmoid.configuration.shelf); } }

    // Every program once, by its name in the system.
    property var known: ({})
    property var order: []          // of all of them, by name
    readonly property Kicker.RootModel tree: Kicker.RootModel {
        autoPopulate: false; appletInterface: start; flat: true; sorted: true
        showSeparators: false; showRootSeparator: false; showTopLevelItems: true
        showAllApps: true; showAllAppsCategorized: false; showRecentApps: false; showRecentDocs: false; showPowerSession: false; showFavoritesPlaceholder: false; highlightNewlyInstalledApps: false
        onRefreshed: start.look()
        Component.onCompleted: { favoritesModel.initForClient("org.kde.plasma.kickoff.favorites.instance-" + (start.conf.legacy || Plasmoid.id)); refresh(); }
    }
    property var allModel: null
    property var kinds: []          // the categories of the system: {row, name, icon}
    function look() {
        allModel = tree.count ? tree.modelForRow(0) : null;
        gather.restart();
    }
    function plain(id) { return String(id || "").replace(/^applications:/, ""); }
    Instantiator { id: every; model: start.allModel; delegate: QtObject { required property var model; required property int index } onObjectAdded: gather.restart(); onObjectRemoved: gather.restart() }
    Instantiator { id: roots; model: start.tree; delegate: QtObject { required property var model; required property int index } }
    Instantiator { id: before; model: start.tree.favoritesModel; delegate: QtObject { required property var model } onObjectAdded: gather.restart() }
    Timer { id: gather; interval: 120; onTriggered: {
        const found = {}, list = [];
        for (let i = 0; i < every.count; i++) {
            const one = every.objectAt(i); if (!one || !one.model.favoriteId) continue;
            const id = start.plain(one.model.favoriteId);
            if (found[id]) continue;
            found[id] = { id, row: one.index, name: String(one.model.display || id), icon: one.model.decoration, about: String(one.model.description || "") }; list.push(id);
        }
        const sorted = [];
        for (let i = 1; i < roots.count; i++) { const one = roots.objectAt(i); if (one && one.model.display) sorted.push({ row: i, name: String(one.model.display), icon: Shelf.kindIcon(String(one.model.display), one.model.decoration) }); }
        start.known = found; start.kinds = sorted;
        start.order = list.sort((a, b) => start.nameOf(a).localeCompare(start.nameOf(b)));
        if (!(start.shelf.ready && start.shelf.tooled) && list.length) start.bring();
    } }
    /** The first time, the favorites of the menu of Plasma come along. */
    function bring() {
        const ids = [];
        for (let i = 0; i < before.count; i++) { const m = before.objectAt(i)?.model; if (!m) continue; let id = plain(m.favoriteId); if (!known[id]) id = String(m.url || "").split("/").pop(); if (known[id] && !ids.includes(id)) ids.push(id); }
        const first = ["io.github.ramosbiro.TuxKeys.desktop", known["systemsettings.desktop"] ? "systemsettings.desktop" : "kdesystemsettings.desktop", "org.kde.dolphin.desktop", "org.kde.konsole.desktop", "org.kde.plasma-systemmonitor.desktop"].filter(id => known[id]);
        arrange(s => { if (!s.ready && !s.items.length) s.items = ids; if (!s.tooled) s.tools = [...new Set([...first, ...s.tools])]; s.ready = s.tooled = true; });
    }
    function nameOf(id) { return shelf.names[id]?.name || known[id]?.name || ends[id]?.name || id.replace(/\.desktop$/, ""); }
    function iconOf(id) { return shelf.names[id]?.icon || known[id]?.icon || ends[id]?.icon || "application-x-executable"; }
    function away() { if (!conf.pin) expanded = false; }
    function has(id) { return !!known[id] || !!ends[id]; }
    function run(id) { if (ends[id]) return end(id.slice(8)); const one = known[id]; if (one && allModel) { allModel.trigger(one.row, "", null); away(); } }
    function actions(id) { const one = known[id]; return one ? Array.from(every.objectAt(one.row)?.model.actionList || []) : []; }
    function act(id, action, argument) { const one = known[id]; if (one && allModel && allModel.trigger(one.row, action, argument)) away(); }

    readonly property Kicker.RunnerModel finder: Kicker.RunnerModel { appletInterface: start; mergeResults: true; favoritesModel: start.tree.favoritesModel }
    // ---- the programs opened last, each one once
    readonly property Kicker.RecentUsageModel usage: Kicker.RecentUsageModel { shownItems: Kicker.RecentUsageModel.OnlyApps; ordering: 0; favoritesModel: start.tree.favoritesModel }
    property var lately: []
    Instantiator { id: used; model: start.usage; delegate: QtObject { required property var model } onObjectAdded: recall.restart(); onObjectRemoved: recall.restart() }
    onKnownChanged: recall.restart()
    Timer { id: recall; interval: 80; onTriggered: {
        const out = [];
        for (let i = 0; i < used.count; i++) { const m = used.objectAt(i)?.model; if (!m) continue; let id = start.plain(m.favoriteId); if (!start.known[id]) id = String(m.url || "").split("/").pop(); if (start.known[id] && !out.includes(id)) out.push(id); }
        if (out.join() !== start.lately.join()) start.lately = out;
    } }
    readonly property Kicker.ComputerModel spots: Kicker.ComputerModel { appletInterface: start; favoritesModel: start.tree.favoritesModel; systemApplications: [] }
    // ---- leaving: what the system offers, with the ids "session:reboot", and the settings of the firmware where there are some
    readonly property Kicker.SystemModel session: Kicker.SystemModel { favoritesModel: start.tree.systemFavoritesModel }
    readonly property var leaving: ["lock-screen", "switch-user", "logout", "suspend", "hibernate", "reboot", "uefi", "shutdown"]
    property bool firmware: false
    property var ends: ({})
    Instantiator { id: ways; model: start.session; delegate: QtObject { required property var model; required property int index } onObjectAdded: count_.restart(); onObjectRemoved: count_.restart() }
    onFirmwareChanged: count_.restart()
    Timer { id: count_; interval: 60; onTriggered: {
        const found = {};
        for (let i = 0; i < ways.count; i++) { const one = ways.objectAt(i), id = String(one?.model.favoriteId); if (start.leaving.includes(id) && !one.model.disabled) found["session:" + id] = { row: one.index, name: String(one.model.display), icon: one.model.decoration }; }
        if (start.firmware && found["session:reboot"]) found["session:uefi"] = { row: found["session:reboot"].row, name: start.t("uefi"), icon: "system-reboot-update" };
        start.ends = found;
    } }
    readonly property string login: "busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager "
    P5Support.DataSource {
        id: shell
        engine: "executable"
        onNewData: (source, data) => {
            disconnectSource(source);
            if (source.includes("CanRebootToFirmwareSetup")) start.firmware = /yes|challenge/.test(data.stdout || "");
            else if (source.includes("SetRebootToFirmwareSetup") && data["exit code"] === 0 && start.ends["session:reboot"]) start.session.trigger(start.ends["session:reboot"].row, "", null);
        }
        Component.onCompleted: connectSource(start.login + "CanRebootToFirmwareSetup")
    }
    function end(id) {
        expanded = false;
        if (id === "uefi") shell.connectSource(login + "SetRebootToFirmwareSetup b true"); else session.trigger(ends["session:" + id].row, "", null);
    }
    /** The window of TuxStyle, in the page of this menu. One kept in the home folder may not be where the bar looks. */
    function settings() { away(); shell.connectSource("PATH=\"$HOME/.local/bin:$PATH\" tuxstyle --page menus/start"); }

    compactRepresentation: MouseArea {
        property bool was
        hoverEnabled: true
        Accessible.name: start.t("menu"); Accessible.role: Accessible.Button
        Layout.preferredWidth: start.upright ? -1 : height; Layout.preferredHeight: start.upright ? width : -1
        onPressed: was = start.expanded
        onClicked: start.expanded = !was
        Kirigami.Icon { anchors.fill: parent; source: start.conf.icon; active: parent.containsMouse }
    }
    readonly property QtObject mine_: QtObject { id: own; readonly property var it: start }
    fullRepresentation: Menu { start: own.it }
}
