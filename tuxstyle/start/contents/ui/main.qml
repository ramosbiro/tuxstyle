// The start menu of TuxStyle: favorites with groups, all the programs, the places. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid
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
        if (!start.shelf.ready && list.length) start.bring();
    } }
    /** The first time, the favorites of the menu of Plasma come along. */
    function bring() {
        const ids = [];
        for (let i = 0; i < before.count; i++) { const m = before.objectAt(i)?.model; if (!m) continue; let id = plain(m.favoriteId); if (!known[id]) id = String(m.url || "").split("/").pop(); if (known[id] && !ids.includes(id)) ids.push(id); }
        arrange(s => { s.ready = true; if (!s.items.length) s.items = ids; });
    }
    function nameOf(id) { return shelf.names[id]?.name || known[id]?.name || id.replace(/\.desktop$/, ""); }
    function iconOf(id) { return shelf.names[id]?.icon || known[id]?.icon || "application-x-executable"; }
    function away() { if (!conf.pin) expanded = false; }
    function run(id) { const one = known[id]; if (one && allModel) { allModel.trigger(one.row, "", null); away(); } }
    function actions(id) { const one = known[id]; return one ? Array.from(every.objectAt(one.row)?.model.actionList || []) : []; }
    function act(id, action, argument) { const one = known[id]; if (one && allModel && allModel.trigger(one.row, action, argument)) away(); }

    readonly property Kicker.RunnerModel finder: Kicker.RunnerModel { appletInterface: start; mergeResults: true; favoritesModel: start.tree.favoritesModel }
    readonly property Kicker.ComputerModel spots: Kicker.ComputerModel { appletInterface: start; favoritesModel: start.tree.favoritesModel; systemApplications: [] }
    readonly property Kicker.SystemModel session: Kicker.SystemModel { favoritesModel: start.tree.systemFavoritesModel }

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
