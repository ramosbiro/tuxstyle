"""A small widget of Plasma, that nobody sees, for what Plasma has no setting for: the size of the icons of the start menu, of the
open programs and of the ones beside the clock, pixel by pixel."""
import json
import os
import shutil

NAME = "io.github.ramosbiro.tuxstyle.sizes"
QML = r"""// Made by TuxStyle: the size of the icons of the start menu, of the bar and of the ones beside the clock. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Window
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    readonly property int launch: Plasmoid.configuration.launch  // 0: as Plasma has them
    readonly property int tray: Plasmoid.configuration.tray
    readonly property int apps: Plasmoid.configuration.apps
    property var menu: null
    property var corner: null
    property var tasks: null
    preferredRepresentation: compactRepresentation
    compactRepresentation: Item {}
    fullRepresentation: Item {}
    Plasmoid.status: PlasmaCore.Types.HiddenStatus

    function each(item, act, deep = 0) { if (!item || deep > 60) return; if (act(item) === false) return; const all = item.children || []; for (let i = 0; i < all.length; i++) each(all[i], act, deep + 1); }
    function trunk() { let one = root; while (one.parent) one = one.parent; return one; }
    function find() {
        each(trunk(), one => {
            if (one.visibleLayout !== undefined && one.systemTrayState !== undefined) { root.corner = one; return false; }
            if (one.iconsOnly !== undefined && one.tasksModel !== undefined) { root.tasks = one; return false; }
            if (one.minimumGridRowCount !== undefined && one.fullRepresentationItem !== undefined) root.menu = one;
        });
    }
    // One that was changed remembers how it was, to go back.
    property var was: new Map()
    function put(item, key, value, part = null) {
        const owner = part ? item[part] : item, name = (part ? part + "." : "") + key;
        if (!was.has(item)) { was.set(item, {}); item.Component?.destruction.connect(() => was.delete(item)); }
        const old = was.get(item);
        if (!(name in old)) old[name] = owner[key];
        if (owner[key] !== value) owner[key] = value;
    }
    function back(item, key, part = null, free = false) {
        const old = was.get(item), name = (part ? part + "." : "") + key;
        if (old && name in old) { (part ? item[part] : item)[key] = free ? undefined : old[name]; delete old[name]; }
    }
    function sizeMenu() {
        const whole = menu?.fullRepresentationItem;
        if (!whole) return;
        each(whole, one => {
            if (one.cellWidth !== undefined && one.columns !== undefined && one.movedWithKeyboard !== undefined) {
                if (launch) { const plain = was.get(one)?.cellWidth ?? one.cellWidth, cell = Math.max(plain - 48 + launch, launch + 24); put(one, "cellWidth", cell); put(one, "cellHeight", Math.max(plain - 48 + launch, launch + 24)); }
                else { back(one, "cellWidth"); back(one, "cellHeight"); }
            }
            if (one.iconAndLabelsShouldlookSelected !== undefined && one.icon !== undefined && !one.isCategoryListItem) {
                const size = one.compact === undefined ? launch : Math.min(launch, 64);
                for (const key of ["width", "height"]) if (launch) put(one, key, size, "icon"); else back(one, key, "icon");
                each(one.contentItem, inside => { if (inside.roundToIconSize !== undefined) { if (launch) put(inside, "roundToIconSize", false); else back(inside, "roundToIconSize"); } });
                return false;
            }
        });
    }
    function sizeTray() {
        const grid = corner?.visibleLayout;
        if (!grid) return;
        const side = corner.vertical ? "cellHeight" : "cellWidth", whole = trunk(), size = Math.min(tray, Math.max(16, (corner.vertical ? whole.width : whole.height) - 6));  // the corner itself is only as thick as an icon of 22
        const other = corner.vertical ? "cellWidth" : "cellHeight";
        if (tray) { put(grid, side, size + grid.cellSpacing); if (other in (was.get(grid) || {})) put(grid, other, corner.vertical ? corner.width : corner.height); } else { back(grid, side); back(grid, other); }
        each(grid, one => {
            if (one.container !== undefined && one.inVisibleLayout) {
                const across = corner.vertical ? "implicitWidth" : "implicitHeight", room = corner.vertical ? corner.width : corner.height;
                for (const key of ["implicitWidth", "implicitHeight"]) if (tray) put(one, key, key === across ? Math.max(size, room) : size); else back(one, key);
                // The row that holds the icon grows to both sides, or a large icon would hang from the top.
                const row = one.parent, out = Math.min(0, (room - size) / 2);
                for (const key of corner.vertical ? ["leftMargin", "rightMargin"] : ["topMargin", "bottomMargin"]) if (tray) put(row, key, out, "anchors"); else back(row, key, "anchors", true);
            }
            if (one.roundToIconSize !== undefined) if (tray) put(one, "roundToIconSize", false); else back(one, "roundToIconSize");
        });
        each(corner, one => { if (one.arrowAnimationDuration !== undefined && one.iconSize !== undefined) { if (tray) put(one, "iconSize", size); else back(one, "iconSize"); return false; } });
    }
    function sizeApps() {
        if (!tasks) return;
        each(tasks, one => {
            if (one.inPopup === undefined || one.smartLauncherItem === undefined) return;
            if (one.inPopup) return false;
            const box = [...one.children].find(inside => inside.adjustMargin !== undefined);
            if (!box) return false;
            const size = Math.max(16, Math.min(apps, one.height, tasks.vertical ? tasks.width : tasks.height, tasks.iconsOnly && one.width > 0 ? one.width : apps));  // never over the next one
            for (const key of ["width", "height"]) if (apps) put(box, key, size); else back(box, key);
            if (apps) put(box, "topMargin", Math.round((one.height - size) / 2), "anchors"); else back(box, "topMargin", "anchors");
            each(box, inside => { if (inside.roundToIconSize !== undefined) { if (apps) put(inside, "roundToIconSize", false); else back(inside, "roundToIconSize"); } });
            return false;
        });
    }
    // Plasma works out how wide the icons of the bar are only when it starts, sometimes before the bar has its size: then they stay
    // tiny. Asking for another way of filling the bar, and for the one of before, makes it work that out again.
    property int looked: 0
    function mend() {
        const own = tasks?.plasmoid?.configuration, first = own && !tasks.vertical && tasks.tasksModel.count > 0 ? smallest(tasks) : 0;
        if (!first || !tasks.iconsOnly || first > tasks.height * .6) return;
        const fill = own.fill; own.fill = !fill; Qt.callLater(() => { own.fill = fill; });
    }
    function smallest(list) { let least = 0; each(list, one => { if (one.inPopup === false && one.smartLauncherItem !== undefined) { if (one.visible && one.width > 0) least = least ? Math.min(least, one.width) : one.width; return false; } }); return least; }
    Timer { interval: 5000; running: root.looked < 4; repeat: true; onTriggered: { root.looked++; if (!root.tasks) root.find(); root.mend(); } }
    function all() { if (!menu || !corner || !tasks) find(); if (launch || was.size) sizeMenu(); if (tray || was.size) sizeTray(); if (apps || was.size) sizeApps(); }
    onAppsChanged: all()
    onLaunchChanged: all()
    onTrayChanged: all()
    Connections { target: root.menu; ignoreUnknownSignals: true; function onExpandedChanged() { root.all(); } }
    // The menu makes its icons as they come into sight; the rest of the time it is only looked at now and then.
    Timer { interval: root.menu?.expanded ? 60 : 1500; running: root.launch > 0 || root.tray > 0 || root.apps > 0; repeat: true; triggeredOnStart: true; onTriggered: root.all() }
}
"""
CONFIG = """<?xml version="1.0" encoding="UTF-8"?>
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0"><kcfgfile name=""/><group name="General"><entry name="launch" type="Int"><default>0</default></entry><entry name="apps" type="Int"><default>0</default></entry><entry name="tray" type="Int"><default>0</default></entry></group></kcfg>
"""


def write(folder):
    """True when it was not there, or was another one."""
    files = {"contents/ui/main.qml": QML, "contents/config/main.xml": CONFIG,
             "metadata.json": json.dumps({"KPackageStructure": "Plasma/Applet", "KPlugin": {"Id": NAME, "Name": "TuxStyle: sizes", "Icon": "preferences-desktop-theme", "License": "GPL-3.0-or-later", "EnabledByDefault": True}, "X-Plasma-API-Minimum-Version": "6.0", "NoDisplay": True})}
    changed = False
    for name, text in files.items():
        path = os.path.join(folder, name)
        try:
            with open(path, encoding="utf-8") as file:
                if file.read() == text:
                    continue
        except OSError:
            pass
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(text)
        changed = True
    return changed


def drop(folder): shutil.rmtree(folder, ignore_errors=True)
