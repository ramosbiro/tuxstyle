"""A small widget of Plasma, that nobody sees, for what Plasma has no setting for: the size of the icons of the start menu, of the
open programs and of the ones beside the clock, pixel by pixel."""
import json
import os
import shutil

NAME = "io.github.ramosbiro.tuxstyle.sizes"
QML = r"""// Made by TuxStyle: the size of the icons of the start menu, of the bar and of the ones beside the clock. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import QtQuick.Window
import org.kde.kirigami as Kirigami
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    readonly property int launch: Plasmoid.configuration.launch  // 0: as Plasma has them
    // Everything on the bar has one size, and one distance to the next one: programs, start menu, small widgets, what is beside the clock, and the clock.
    readonly property int apps: Plasmoid.configuration.apps
    readonly property int gap: Plasmoid.configuration.gap  // -1: nobody chose it
    readonly property bool even: apps > 0 || gap >= 0
    property real size: 0  // the ones that fit in the bar as it is now
    property real space: 0
    readonly property int tray: even ? Math.round(size) : 0
    readonly property int cols: Plasmoid.configuration.cols  // of the grid of the start menu
    readonly property int rows: Plasmoid.configuration.rows
    readonly property int wide: Plasmoid.configuration.wide  // of the whole menu, when the person chose it
    readonly property int high: Plasmoid.configuration.high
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
        if (!was.has(item)) { was.set(item, {}); item.Component?.destruction.connect(() => { try { was.delete(item); } catch (gone) {} }); }
        const old = was.get(item);
        if (!(name in old)) old[name] = owner[key];
        if (owner[key] !== value) owner[key] = value;
    }
    function back(item, key, part = null, free = false) {
        const old = was.get(item), name = (part ? part + "." : "") + key;
        if (old && name in old) { (part ? item[part] : item)[key] = free ? undefined : old[name]; delete old[name]; }
    }
    // So many columns, or rows, fill what the menu shows.
    function across(grid) { const box = grid.parent; return box && box.width > 0 ? Math.max(32, Math.floor((box.width - grid.leftMargin - grid.rightMargin - (menu.mayHaveGridWithScrollBar ? 24 : 0)) / cols)) : 0; }
    function page(grid) { for (let one = grid.parent; one; one = one.parent) if (one.replace !== undefined && one.currentItem !== undefined && one.depth !== undefined) return one; return grid.parent; }
    // "All applications" has one small grid for each letter: each one is as high as its own programs, and never as the whole page.
    function part(grid) { for (let one = grid.parent, i = 0; one && i < 6; one = one.parent, i++) if (one.gridIndex !== undefined && one.parentView !== undefined) return true; return false; }
    function along(grid) { const box = page(grid); return box && box.height > 0 ? Math.max(40, Math.floor((box.height - grid.topMargin - grid.bottomMargin) / rows)) : 0; }
    function sizeMenu() {
        const whole = menu?.fullRepresentationItem;
        if (!whole) return;
        // The size that was chosen is held on the menu itself, so it does not grow for a moment when another page comes; only a wider column of names asks for more.
        keep(whole, "Layout.minimumHeight", rows && high ? high : null);
        let beside = -1;  // what is not the grid, from side to side
        let room = 0;  // the icon that still fits in a cell
        each(whole, one => {
            if (one.cellWidth !== undefined && one.columns !== undefined && one.movedWithKeyboard !== undefined) {
                const plain = was.get(one)?.cellWidth ?? one.cellWidth, cell = launch ? Math.max(plain - 48 + launch, launch + 24) : 0, letters = plain < 60;  // the letters, to jump to one of them, are a grid too
                const piece = !letters && part(one), over = letters ? 0 : cols ? across(one) : cell;
                const need = Math.min(launch || 48, Math.max(16, (over || plain) - 16)) + 50;  // the icon that was asked for, and two lines of name
                const down = letters ? 0 : piece ? (launch || cols ? need : 0) : rows ? Math.max(along(one), launch ? need : 0) : cell;
                if (over) put(one, "cellWidth", over); else back(one, "cellWidth");
                if (down) put(one, "cellHeight", down); else back(one, "cellHeight");
                // The menu is never smaller than what the grid asks for: a fixed number, or each one would follow the other.
                const step = Math.max(100, (launch || 48) + 52);
                if (!letters && cols) put(one, "implicitWidth", wide ? Math.max(120, wide - whole.width + one.parent.width) : cols * step + one.leftMargin + one.rightMargin + 26); else back(one, "implicitWidth");
                if (!letters && !piece && rows) put(one, "implicitHeight", high ? Math.max(120, high - whole.height + page(one).height) : rows * step + one.topMargin + one.bottomMargin); else back(one, "implicitHeight");
                if (!letters && !piece && one.parent.width > 0) beside = whole.width - one.parent.width;
                if (!letters && (cols || rows)) room = Math.max(16, Math.min(one.cellWidth - 16, one.cellHeight - 50));
            }
            // The list of the letters, and the one of what was searched, ask for the same room as the grids: the menu keeps its size from one page to the other.
            if (one.cellWidth === undefined && one.movedWithKeyboard !== undefined && one.parent?.mainContentView) {
                if (one.parent.width > 0) beside = whole.width - one.parent.width;
                if (cols && wide) put(one, "implicitWidth", Math.max(120, wide - whole.width + one.parent.width)); else back(one, "implicitWidth");
                if (rows && high) put(one, "implicitHeight", Math.max(120, high - whole.height + one.height)); else back(one, "implicitHeight");
            }
            if (one.iconAndLabelsShouldlookSelected !== undefined && one.icon !== undefined && !one.isCategoryListItem) {
                const grid = one.compact === undefined, size = !grid ? Math.min(launch, 64) : room ? Math.min(launch || 48, room) : launch;
                for (const key of ["width", "height"]) if (size) put(one, key, size, "icon"); else back(one, key, "icon");
                each(one.contentItem, inside => { if (inside.roundToIconSize !== undefined) { if (size) put(inside, "roundToIconSize", false); else back(inside, "roundToIconSize"); } });
                return false;
            }
        });
        if (!(cols && wide)) keep(whole, "Layout.minimumWidth", null);
        else if (beside >= 0) keep(whole, "Layout.minimumWidth", Math.max(wide, Math.round(beside + cols * Math.max(74, Math.min(launch || 48, 48) + 36))));
    }
    // What opens from a bar loses the corners on the sides that touch the bar or the edge of the screen, as when a window fills it: here it keeps the four, and they end right at the edge.
    readonly property bool round: Plasmoid.configuration.round
    property bool rounded: false
    function loose(whole) {
        const own = whole?.Window?.window;
        if (!own || own.removeBorderStrategy === undefined || own.margin === undefined) return;
        keep(own, "removeBorderStrategy", round ? PlasmaCore.AppletPopup.Never : null);
        // The line between it and the bar would go out through the round corners.
        each(own.mainItem, one => { if (one.z === 999 && /^(horizontal|vertical)-line$/.test(one.elementId || "")) { keep(one, "opacity", round ? 0 : null); return false; } }, 57);
    }
    function roundAll() {
        if (!round && !rounded) return;
        rounded = round;
        loose(menu?.fullRepresentationItem);
        loose(corner?.hiddenLayout);  // all that is beside the clock opens in one window
        for (const box of boxOf(menu || tasks || root)?.parent?.children || []) loose(box.applet?.fullRepresentationItem);
    }
    // What the person took from the bar: it stays as it was, with its settings, only not shown.
    readonly property var away: Plasmoid.configuration.away
    function hideAway() { for (const box of boxOf(tasks || corner || root)?.parent?.children || []) if (box.applet && box !== boxOf(root)) keep(box, "visible", away.includes(box.applet.plasmoid?.pluginName) ? false : null); }
    onAwayChanged: all()
    // What there is on the bar and beside the clock, with the names and the icons Plasma has for them, for the list in the window of TuxStyle.
    readonly property int asks: Plasmoid.configuration.asks
    property bool listing: false
    onAsksChanged: if (asks > 0) { find(); listing = true; tell.restart(); }
    Instantiator { id: rows_; active: root.listing; model: root.corner?.plasmoid?.systemTrayModel ?? null; delegate: QtObject { required property var model } }
    Timer { id: tell; interval: 250; onTriggered: {
        const word = value => typeof value === "string" ? value : "", beside = [], bar = [];
        for (let i = 0; i < rows_.count; i++) { const one = rows_.objectAt(i)?.model; if (one?.itemId) beside.push([one.itemId, word(one.displayText) || word(one.display), word(one.IconName) || word(one.applet?.plasmoid?.icon) || word(one.decoration), word(one.itemType)]); }
        for (const box of root.boxOf(root.tasks || root.corner || root)?.parent?.children || []) { const own = box.applet?.plasmoid; if (own) bar.push([own.pluginName, word(own.metaData?.name) || word(own.title), word(own.icon)]); }
        Plasmoid.configuration.seen = JSON.stringify({ asks: root.asks, beside, bar }); root.listing = false;
    } }
    function sizeTray() {
        const grid = corner?.visibleLayout;
        if (!grid) return;
        const up = corner.vertical, room = up ? corner.width : corner.height, on = tray > 0;
        keep(grid, up ? "cellHeight" : "cellWidth", on ? size + space : null);
        each(grid, one => {
            if (one.container !== undefined && one.inVisibleLayout) {
                keep(one, up ? "implicitWidth" : "implicitHeight", on ? Math.max(size, room) : null); keep(one, up ? "implicitHeight" : "implicitWidth", on ? size : null);
                // The row that holds the icon grows to both sides, or a large icon would hang from the top.
                for (const key of up ? ["leftMargin", "rightMargin"] : ["topMargin", "bottomMargin"]) keep(one.parent, "anchors." + key, on ? Math.min(0, (room - size) / 2) : null);
            }
            if (one.roundToIconSize !== undefined) if (on) put(one, "roundToIconSize", false); else back(one, "roundToIconSize");
        });
        each(corner, one => { if (one.arrowAnimationDuration !== undefined && one.iconSize !== undefined) { keep(one, "iconSize", on ? size * 1.4 : null); return false; } });
    }
    function sizeApps() {
        if (!tasks) return;
        each(tasks, one => {
            if (one.inPopup === undefined || one.smartLauncherItem === undefined) return;
            if (one.inPopup) return false;
            const box = [...one.children].find(inside => inside.adjustMargin !== undefined);
            if (!box) return false;
            const apps = root.even ? root.size : 0, size = Math.min(apps, one.height, tasks.vertical ? tasks.width : tasks.height);
            for (const key of ["width", "height"]) keep(box, key, apps ? size : null);
            keep(box, "anchors.topMargin", apps ? Math.round((one.height - size) / 2) : null);
            if (tasks.vertical) keep(box, "anchors.leftMargin", apps ? Math.round((one.width - size) / 2) : null);
            each(box, inside => { if (inside.roundToIconSize !== undefined) {
                if (apps) put(inside, "roundToIconSize", false); else back(inside, "roundToIconSize");
                if (inside.anchors.fill === box) for (const key of ["leftMargin", "rightMargin", "topMargin", "bottomMargin"]) keep(inside, "anchors." + key, apps ? size * (1 - much(inside)) / 2 : null);
            } });
            return false;
        });
    }
    // A value that Plasma works out by itself is held, and let go as it was.
    Component { id: hold; Binding { restoreMode: Binding.RestoreBindingOrValue } }
    property var held: new Map()
    function keep(item, key, value) {
        const all = held.get(item) || {};
        if (!held.has(item)) { held.set(item, all); item.Component?.destruction.connect(() => { try { held.delete(item); } catch (gone) {} }); }
        if (value === null) { if (all[key]) { all[key].when = false; all[key].destroy(); delete all[key]; } }
        else if (all[key]) {
            if (Math.abs(all[key].value - value) > .03) all[key].value = value;
            else if (/^(width|height|x|y)$/.test(key) && Math.abs(item[key] - value) > .1) all[key].value = all[key].value === value ? value + .02 : value;  // a Loader put its own size back: once more
        }
        else all[key] = hold.createObject(root, { target: item, property: key, value, when: true });
    }
    function letGo(whole = false) { for (const [item, all] of held) if (whole || item.removeBorderStrategy === undefined) for (const key of Object.keys(all)) if (whole || key !== "visible") keep(item, key, null); }
    // Some drawings have room around them inside their own picture: what is made equal is what is seen, not the picture. It is read from
    // the file of the icon. (A picture of the icon on the bar, with grabToImage, brought Plasma down when the bar was changing.)
    property var shares: new Map()  // of each name: how much of its picture the drawing takes
    property var queue: []
    property var asking: null
    property int turn: 0  // another size each time the colours change, or the picture of before would come back
    readonly property var names: { try { return JSON.parse(Plasmoid.configuration.names || "{}"); } catch (bad) { return {}; } }  // where the icons are, and which one each program has
    function called(icon) {
        if (typeof icon.source === "string" || /^(file|image|qrc):/.test(String(icon.source))) return String(icon.source);
        for (let one = icon.parent, i = 0; one && i < 12; one = one.parent, i++) if (one.smartLauncherItem !== undefined) { const id = String(one.model?.AppId || "").replace(/\.desktop$/, ""); return names.apps?.[id.toLowerCase()] || id; }
        return "";
    }
    function seen(icon) {
        const name = called(icon);
        if (!name) return 0;
        if (!shares.has(name)) shares.set(name, { part: 0, fresh: false });
        const known = shares.get(name);
        if (!known.fresh) { known.fresh = true; queue.push(name); }
        return known.part;
    }
    function much(icon) { const part = seen(icon); return part ? Math.max(.85, Math.min(1.5, .86 / part)) : 1; }
    function measure() {
        if (asking || !queue.length) return;
        const name = queue.shift(), file = names.files?.[name];
        asking = { name, url: "", more: /^(file|qrc):/.test(name) ? [name] : name[0] === "/" ? ["file://" + name] : [...(names.theme ? ["apps", "lines", "symbols", "files"].map(part => "file://" + names.theme + "/" + part + "/" + name + ".svg") : []), ...(file ? ["file://" + file] : [])] };
        next();
    }
    function skip(one) { if (one === asking) next(); }
    function next() {
        late.restart();
        asking.url = asking.more.shift() || "";
        if (asking.url) { sheet.loadImage(asking.url, Qt.size(64 + turn, 64 + turn)); sheet.ready(); }
        else { asking = null; Qt.callLater(measure); }
    }
    Timer { id: late; interval: 1500; onTriggered: { root.asking = null; if (root.queue.length) root.measure(); } }  // one that never answers does not hold the others
    Canvas {
        id: sheet
        width: 64; height: 64; opacity: 0; z: -1
        renderTarget: Canvas.Image; renderStrategy: Canvas.Immediate
        onImageLoaded: ready()
        function ready() {
            const now = root.asking;
            if (!now || !available) return;
            if (isImageError(now.url)) { Qt.callLater(root.skip, now); return; }
            if (!isImageLoaded(now.url)) return;
            const pen = getContext("2d");
            pen.clearRect(0, 0, 64, 64); pen.drawImage(now.url, 0, 0, 64, 64);
            const data = pen.getImageData(0, 0, 64, 64).data;
            const under = root.ground ? Qt.color(root.ground) : Kirigami.Theme.backgroundColor, ground = [under.r * 255, under.g * 255, under.b * 255];
            let left, top, right, bottom;
            for (const plain of [false, true]) {  // a dark plate on a dark bar is not seen; when nothing else is there, all of it counts
                left = 64; top = 64; right = -1; bottom = -1;
                for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) {
                    const at = (y * 64 + x) * 4;
                    if (data[at + 3] <= 60 || !plain && Math.max(...ground.map((one, i) => Math.abs(one - data[at + i]))) < 48) continue;
                    left = Math.min(left, x); right = Math.max(right, x); top = Math.min(top, y); bottom = Math.max(bottom, y);
                }
                if (right - left > 12 || bottom - top > 12) break;
            }
            unloadImage(now.url);
            const known = root.shares.get(now.name);
            if (known && right >= left) known.part = Math.max(right - left + 1, bottom - top + 1) / 64;
            root.asking = null;
            if (root.queue.length) Qt.callLater(root.measure); else root.all();
        }
    }
    readonly property string ground: Plasmoid.configuration.ground  // the colour the mode gave to the bar
    readonly property string inks: ground + Kirigami.Theme.textColor + Kirigami.Theme.highlightColor + Kirigami.Theme.backgroundColor  // they change with the mode, and the icons with them
    onInksChanged: { again.interval = 1200; again.restart(); }
    Timer { id: again; onTriggered: { if (interval < 6000) { interval = 6000; Qt.callLater(restart); }  // the second time, when all of them have their new colours
        root.queue = []; root.asking = null; root.turn = (root.turn + 1) % 32; for (const known of root.shares.values()) known.fresh = false; root.all(); } }
    function inLayout(item) { const up = item.parent; return up?.layoutDirection !== undefined && up.padding === undefined; }
    function laid(item, size = root.size) { for (const key of ["minimum", "preferred", "maximum"]) { keep(item, "Layout." + key + "Width", size); keep(item, "Layout." + key + "Height", size); } keep(item, "Layout.alignment", Qt.AlignCenter); }
    function boxOf(item) { let box = item; while (box && box.applet === undefined) box = box.parent; return box; }
    function iconsIn(item) { const found = []; each(item, one => { if (!one.visible || one.opacity === 0) return false; if (one.roundToIconSize !== undefined && one.source !== undefined) { found.push(one); return false; } }); return found; }
    // All that is on the bar: what has one icon alone, what has more than that (the weather, with its words) and what only takes room.
    // What shows the desktop, beside the clock: a line, a dot or nothing in place of its icon. It still works where it is touched.
    readonly property string peek: Plasmoid.configuration.peek
    property var sign: null
    Component { id: mark; Rectangle { property bool dot: false; property bool up: false; anchors.centerIn: parent; width: dot ? 6 : up ? parent.width * .5 : 2; height: dot ? 6 : up ? 2 : parent.height * .5; radius: 3; color: Kirigami.Theme.textColor; opacity: over.hovered ? 1 : .55; HoverHandler { id: over; parent: sign?.parent ?? null } } }
    function peeker(row) { for (const box of row.children) if (/showdesktop|minimizeall|win7showdesktop/.test(box.applet?.plasmoid?.pluginName || "")) return box; return null; }
    function sizePeek() {
        const row = boxOf(tasks)?.parent, box = row && peeker(row);
        if (!box) return;
        const up = tasks.vertical, long = up ? "Height" : "Width";
        if (!peek) { if (sign) { sign.destroy(); sign = null; keep(box.applet, "opacity", null); for (const key of ["minimum", "preferred", "maximum"]) keep(box, "Layout." + key + long, null); } return; }
        keep(box.applet, "opacity", 0);
        for (const key of ["minimum", "preferred", "maximum"]) keep(box, "Layout." + key + long, peek === "none" ? 0 : 12);
        if (!sign || sign.parent !== box) { sign?.destroy(); sign = mark.createObject(box); }
        sign.dot = peek === "dot"; sign.up = up; sign.visible = peek !== "none";
    }
    property bool stood: false
    function worded(item) { let found = false; each(item, one => { if (found || !one.visible || one.opacity === 0) return false; if (one.contentHeight !== undefined && one.text && one.width > 1) found = true; }); return found; }
    function sizeBar() {
        const row = boxOf(tasks)?.parent;
        if (!row) return;
        if (!even || stood !== tasks.vertical) { if (held.size) letGo(); if (tasks.step) tasks.step = 0; stood = tasks.vertical; sizePeek(); if (!even) return; }  // on another side, what was held belongs to the other direction
        const up = tasks.vertical, long = up ? "height" : "width", thick = up ? row.width : row.height, single = [], others = [];
        let count = 0, fixed = 0;
        for (const box of row.children) {
            if (!box.applet || !box.visible) continue;
            if (peek && box === peeker(row)) { fixed += box[long]; continue; }
            const name = box.applet.plasmoid?.pluginName || "", icons = /panelspacer|systemtray|marginsseparator|pager|digitalclock|taskmanager|icontasks/.test(name) || box === boxOf(root) ? [] : iconsIn(box.applet);
            if (box === boxOf(tasks) && tasks.step !== undefined) count += tasks.tasksModel.count;
            else if (box === boxOf(tasks) && tasks.iconsOnly) each(tasks, one => { if (one.inPopup === false && one.smartLauncherItem !== undefined) { if (one.visible) count++; return false; } });
            else if (/systemtray/.test(name) && corner) { each(corner, one => { if (one.arrowAnimationDuration !== undefined) { if (one.visible) count++; return false; } if (one.container !== undefined && one.inVisibleLayout) { count++; return false; } }); }
            else if (icons.length === 1 && !worded(box.applet) && (single.some(([one]) => one === box) || held.get(box)?.["Layout.maximumWidth"] || held.get(box)?.["Layout.maximumHeight"] || box[long] <= thick * 1.35)) { single.push([box, icons[0]]); count++; }
            else { if (icons.length) others.push([box, icons]); if (!/panelspacer/.test(name) && box !== boxOf(root)) fixed += box[long]; }
        }
        keep(row, up ? "rowSpacing" : "columnSpacing", 0);
        const wanted = Math.min(apps || Math.round(thick * .64), thick - 4), between = gap >= 0 ? gap : Math.max(4, Math.round(wanted * .3)), room = (row[long] - fixed) / Math.max(1, count), part = Math.min(1, room / (wanted + between));
        size = Math.max(6, Math.floor(wanted * part * 2) / 2); space = Math.max(0, between * part);
        const cell = size + space;
        for (const [box, icon] of single) {
            for (const key of ["minimum", "preferred", "maximum"]) keep(box, "Layout." + key + (up ? "Height" : "Width"), cell);
            put(icon, "roundToIconSize", false);
            const size = Math.min(thick, root.size * much(icon));
            if (icon.anchors.fill) { keep(icon, "anchors.leftMargin", (icon.anchors.fill.width - size) / 2); keep(icon, "anchors.rightMargin", (icon.anchors.fill.width - size) / 2); keep(icon, "anchors.topMargin", (icon.anchors.fill.height - size) / 2); keep(icon, "anchors.bottomMargin", (icon.anchors.fill.height - size) / 2); }
            else if (inLayout(icon)) laid(icon, size);
            else {
                keep(icon, "width", size); keep(icon, "height", size);
                const up = icon.parent, mid = icon.anchors;  // one that filled its place without being tied to it would stay in the corner
                if (up && !mid.centerIn && (held.get(icon)?.x || Math.abs(icon.x) < 1 && Math.abs(icon.y) < 1)) { keep(icon, "x", (up.width - size) / 2); keep(icon, "y", (up.height - size) / 2); }
            }
        }
        for (const [box, icons] of others) {
            for (const key of ["minimum", "preferred", "maximum"]) keep(box, "Layout." + key + (up ? "Height" : "Width"), null);  // until its words came it had one icon alone
            for (const icon of icons) { put(icon, "roundToIconSize", false); if (inLayout(icon)) laid(icon, Math.min(thick, size * much(icon))); }
            // The words beside an icon (the temperature) are as large as the ones of the clock, and not as the bar.
            each(box.applet, one => { if (one.fontSizeMode !== undefined && one.contentHeight !== undefined && one.fontSizeMode !== Text.FixedSize) keep(one, "font.pixelSize", Math.max(7, Math.round(size * .56))); });
        }
        if (tasks.iconsOnly) { let n = 0; if (tasks.step !== undefined) n = tasks.tasksModel.count; else each(tasks, one => { if (one.inPopup === false && one.smartLauncherItem !== undefined) { if (one.visible) n++; return false; } }); if (tasks.step !== undefined) tasks.step = cell;
            // ours knows how far apart its icons are, so it can have the rest of the bar when nothing else asks for it: what comes after it stays at the other end
            const rest = tasks.step !== undefined && tasks.plasmoid.configuration.fill && ![...row.children].some(one => one.visible && one.applet?.plasmoid?.pluginName === "org.kde.plasma.panelspacer" && one.applet.plasmoid.configuration.expanding);
            for (const key of ["minimum", "preferred", "maximum"]) keep(boxOf(tasks), "Layout." + key + (up ? "Height" : "Width"), !n || rest && key === "maximum" ? null : Math.ceil(n * cell)); }
        for (const box of row.children) if (/digitalclock/.test(box.applet?.plasmoid?.pluginName || "")) { const own = box.applet.plasmoid.configuration, points = Math.max(4, Math.round(size * .56 * 72 / (Screen.pixelDensity * 25.4 || 96))); if (own.fontSize !== points) own.fontSize = points; if (own.autoFontAndSize) { own.fontFamily = Kirigami.Theme.defaultFont.family; own.fontWeight = Kirigami.Theme.defaultFont.weight; own.autoFontAndSize = false; } }
    }
    // Plasma works out how wide the icons of the bar are only when it starts, sometimes before the bar has its size: then they stay
    // tiny. Asking for another way of filling the bar, and for the one of before, makes it work that out again.
    property int looked: 0
    function mend() {
        const own = tasks?.plasmoid?.configuration, first = own && !tasks.vertical && tasks.tasksModel.count > 0 ? smallest(tasks) : 0;
        if (!first || !tasks.iconsOnly || first > tasks.height * .6) return;
        const fill = own.fill; own.fill = !fill; Qt.callLater(() => { own.fill = fill; });
    }
    // To keep the programs in the middle, Plasma makes them small while the spacers beside them still have room. That room is theirs first.
    property int asked: 0
    function widen() {
        if (!tasks || !tasks.iconsOnly || tasks.vertical || even) { if (even) asked = 0; return; }
        let box = tasks; while (box.parent && box.applet === undefined) box = box.parent;
        let free = 0, count = 0, end = 0;
        for (const one of box.parent?.children || []) if (one.applet && one.visible) end = Math.max(end, one.x + one.width);
        if (end > box.parent?.width + 1) free = box.parent.width - end;  // the bar got fuller: give the room back
        else for (const one of box.parent?.children || []) if (one !== box && one.visible && one.applet?.plasmoid?.pluginName === "org.kde.plasma.panelspacer" && one.applet.plasmoid.configuration.expanding) free += Math.max(0, one.width - 4);
        each(tasks, one => { if (one.inPopup === false && one.smartLauncherItem !== undefined) { if (one.visible) count++; return false; } });
        const whole = count * tasks.height, want = whole > 0 && (asked || tasks.width < whole - count) ? Math.floor(Math.min(whole, tasks.width + free)) : 0;
        if (Math.abs(want - asked) < 3 && (want > 0) === (asked > 0)) return;
        asked = want;
    }
    Binding { target: root.tasks; property: "Layout.minimumWidth"; value: root.asked; when: root.tasks !== null && root.asked > 0; restoreMode: Binding.RestoreBindingOrValue }
    Component.onDestruction: { asked = 0; if (tasks?.step) tasks.step = 0; sign?.destroy(); letGo(true); }
    Timer { interval: 1500; running: true; repeat: true; onTriggered: root.widen() }
    function smallest(list) { let least = 0; each(list, one => { if (one.inPopup === false && one.smartLauncherItem !== undefined) { if (one.visible && one.width > 0) least = least ? Math.min(least, one.width) : one.width; return false; } }); return least; }
    Timer { interval: 5000; running: root.looked < 4; repeat: true; onTriggered: { root.looked++; if (!root.tasks) root.find(); root.mend(); } }
    function all() { if (!menu || !corner || !tasks) find(); if (launch || cols || rows || was.size) sizeMenu(); hideAway(); roundAll(); sizeBar(); sizePeek(); if (tray || was.size) sizeTray(); if (even || was.size) sizeApps(); if (queue.length && !asking) measure(); }
    onRoundChanged: all()
    onNamesChanged: { for (const known of shares.values()) known.fresh = false; all(); }
    onAppsChanged: all()
    onGapChanged: all()
    onPeekChanged: all()
    onLaunchChanged: all()
    onColsChanged: all()
    onWideChanged: all()
    onHighChanged: all()
    onRowsChanged: all()
    Connections { target: root.menu; ignoreUnknownSignals: true; function onExpandedChanged() { root.all(); } }
    // The menu makes its icons as they come into sight; the rest of the time it is only looked at now and then.
    Timer { interval: root.menu?.expanded ? 60 : 1500; running: root.launch > 0 || root.cols > 0 || root.rows > 0 || root.even || root.round || root.away.length > 0 || root.peek !== ""; repeat: true; triggeredOnStart: true; onTriggered: root.all() }
}
"""
CONFIG = """<?xml version="1.0" encoding="UTF-8"?>
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0"><kcfgfile name=""/><group name="General"><entry name="launch" type="Int"><default>0</default></entry><entry name="apps" type="Int"><default>0</default></entry><entry name="wide" type="Int"><default>0</default></entry><entry name="high" type="Int"><default>0</default></entry><entry name="cols" type="Int"><default>0</default></entry><entry name="rows" type="Int"><default>0</default></entry><entry name="ground" type="String"><default></default></entry><entry name="peek" type="String"><default></default></entry><entry name="round" type="Bool"><default>false</default></entry><entry name="names" type="String"><default></default></entry><entry name="away" type="StringList"><default></default></entry><entry name="asks" type="Int"><default>0</default></entry><entry name="seen" type="String"><default></default></entry><entry name="gap" type="Int"><default>-1</default></entry></group></kcfg>
"""


def write(folder):
    """True when it was not there, or was another one."""
    files = {"contents/ui/main.qml": QML, "contents/config/main.xml": CONFIG,
             "metadata.json": json.dumps({"KPackageStructure": "Plasma/Applet", "KPlugin": {"Id": NAME, "Name": "TuxStyle: sizes", "Icon": "preferences-desktop-theme", "License": "GPL-3.0-or-later", "EnabledByDefault": True}, "X-Plasma-API-Minimum-Version": "6.0", "NoDisplay": True})}
    return put(folder, files)


def put(folder, files):
    """The files of a widget; True when one of them changed."""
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
