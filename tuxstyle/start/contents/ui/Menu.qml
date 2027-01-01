import QtQuick
import QtQuick.Layouts
import org.kde.coreaddons as KCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.plasmoid
import "shelf.js" as Shelf
import "icons.js" as Drawings

FocusScope {
    id: menu
    required property var start
    readonly property var conf: start.conf
    function t(key) { return start.t(key); }
    function nameOf(id) { start.shelf; start.known; return start.nameOf(id); }
    readonly property var look: { try { return JSON.parse(conf.look || "{}") || {}; } catch (bad) { return {}; } }
    readonly property real curve: look.curve ?? 12
    readonly property color paper: { const c = look.paper ? Qt.color(look.paper) : Kirigami.Theme.backgroundColor; return Qt.rgba(c.r, c.g, c.b, .97); }
    readonly property color edge: look.edge || Qt.alpha(Kirigami.Theme.textColor, .3)
    readonly property real edgeWidth: look.edge_w ?? 1
    readonly property int icon: conf.launch || 40
    readonly property int cellWide: Math.max(72, icon + 40)
    readonly property int cellHigh: Math.max(76, icon + 42)
    readonly property int sideWide: conf.side ? 176 : 0
    Layout.minimumWidth: 340; Layout.minimumHeight: 300
    Layout.preferredWidth: conf.wide || Math.max(420, (conf.cols || 5) * cellWide + sideWide + 24)
    Layout.preferredHeight: conf.high || Math.max(360, (conf.rows || 4) * cellHigh + 112)
    focus: true

    // ---- the pages
    readonly property var tabs: [["liked", "bookmarks"], ["programs", "view-app-grid-symbolic"], ["places", "compass"]].filter(one => conf[one[0]])
    property string page: conf.first
    property int kind: -1           // the category, or the group, chosen in the column
    readonly property bool finding: search.text !== ""
    readonly property string shown: finding ? "find" : tabs.some(one => one[0] === page) ? page : tabs.length ? tabs[0][0] : "programs"
    onShownChanged: { kind = -1; likes.currentIndex = -1; }
    readonly property var view: group.open ? inside : shown === "find" ? results : shown === "places" ? places : shown === "liked" ? likes : grid.visible ? grid : letters
    Connections { target: menu.start; function onExpandedChanged() { if (menu.start.expanded) { search.text = ""; menu.page = menu.conf.first; menu.kind = -1; for (const one of [likes, letters, grid, places]) { one.currentIndex = -1; one.positionViewAtBeginning(); } search.forceActiveFocus(); } else { menu.letGo(); for (const one of [group, sheet, naming, picker, jump]) one.open = false; } } }

    // ---- what is carried by the finger, or by the mouse
    property string carried: ""
    property string carriedFrom: ""
    property var aim: null
    property point hand
    function take(key, from) { sheet.open = false; carried = key; carriedFrom = from; }
    function letGo() { carried = ""; carriedFrom = ""; aim = null; if (group.away) { group.away = false; group.open = false; } }
    function carry(at) {
        hand = at; aim = null;
        if (group.open && !group.away) {
            const p = inside.mapFromItem(menu, at.x, at.y), b = group.box.mapFromItem(menu, at.x, at.y);
            if (b.x < -10 || b.y < -10 || b.x > group.box.width + 10 || b.y > group.box.height + 10) group.away = true;
            else { const i = spotIn(inside, p); aim = { folder: i.index + (i.side > 0 ? 1 : 0) }; return; }
        }
        const f = foot.mapFromItem(menu, at.x, at.y);
        if (f.y > 0) {
            const tab = tabRow.childAt(tabRow.mapFromItem(menu, at.x, at.y).x, 10);
            if (tab?.page === "liked") { if (shown !== "liked") page = "liked"; }
            else if (f.x > tools.x - 20 && !carried.startsWith("group:")) aim = { tool: true };
            return;
        }
        if (shown !== "liked") return;
        const p = likes.mapFromItem(menu, at.x, at.y);
        if (p.x < 0 || p.x > likes.width) return;
        const i = spotIn(likes, p), key = start.shelf.items.length && i.index < liked.count ? liked.get(i.index).key : "";
        if (key && key !== carried && !i.side && !carried.startsWith("group:")) aim = { join: key };
        else aim = { before: i.index + (i.side > 0 ? 1 : 0) };
    }
    /** Which one is under that point, and whether it is its middle (0) or one of its sides. */
    function spotIn(view, p) {
        const cols = Math.max(1, Math.floor(view.width / view.cellWidth)), x = p.x / view.cellWidth, y = Math.max(0, (p.y + view.contentY) / view.cellHeight), col = Math.max(0, Math.min(cols - 1, Math.floor(x))), index = Math.floor(y) * cols + col;
        if (index >= view.count) return { index: view.count, side: -1 };
        const part = x - col; return { index, side: part < .24 ? -1 : part > .76 ? 1 : 0 };
    }
    Timer { interval: 16; repeat: true; running: menu.carried !== "" && menu.shown === "liked" && !(group.open && !group.away); onTriggered: {
        const y = likes.mapFromItem(menu, menu.hand.x, menu.hand.y).y, by = y < 34 ? -5 : y > likes.height - 34 ? 5 : 0;
        if (by) likes.contentY = Math.max(0, Math.min(Math.max(0, likes.contentHeight - likes.height), likes.contentY + by));
    } }
    function drop() {
        const key = carried, from = carriedFrom, to = aim; let made = "";
        if (to) start.arrange(s => {
            const source = s.groups[from], leave = () => { if (source) { source.items = source.items.filter(one => one !== key); if (!source.items.length) { delete s.groups[from]; s.items = s.items.filter(one => one !== "group:" + from); } } };
            if (to.tool) { if (!s.tools.includes(key)) s.tools.push(key); return; }
            if (to.folder !== undefined) { Shelf.move(source.items, key, to.folder); return; }
            if (to.join) {
                if (to.join.startsWith("group:")) { const id = to.join.slice(6); if (id === from) return; Shelf.join(s, id, key); if (from === "liked") s.items = s.items.filter(one => one !== key); }
                else made = Shelf.group(s, "", [to.join, key], to.join);
                leave(); return;
            }
            Shelf.move(s.items, key, to.before); leave();
        });
        letGo();
        if (made) openGroup(made, true);
    }

    // ---- a group
    property string inGroup: ""
    function openGroup(id, name = false) { inGroup = id; group.away = false; group.open = true; inside.currentIndex = -1; if (name) rename("group:" + id); }
    function rename(key) { naming.key = key; naming.open = true; name_.text = key.startsWith("group:") ? start.shelf.groups[key.slice(6)]?.name || "" : start.nameOf(key); name_.forceActiveFocus(); name_.selectAll(); }

    // ---- the options of each one
    function options(key, from, at) {
        const id = key.slice(6), isGroup = key.startsWith("group:"), rows = [], sep = { sep: true };
        if (isGroup) {
            rows.push({ text: t("open"), icon: "folder-open", act: () => openGroup(id) }, { text: t("rename"), icon: "edit-rename", act: () => rename(key) }, { text: t("icon"), icon: "preferences-desktop-icons", act: () => pickIcon(key) },
                { text: t("colour"), icon: "color-picker", more: ["", "#3daee9", "#5b8cff", "#8b5cf6", "#ec4899", "#ef4444", "#f97316", "#eab308", "#22c55e", "#14b8a6"].map(c => ({ text: c ? "" : t("none"), tint: c || "none", on: start.shelf.groups[id].tint === c, act: () => start.arrange(s => { s.groups[id].tint = c; }) })) }, sep,
                { text: t("ungroup"), icon: "object-ungroup", act: () => start.arrange(s => { const at = s.items.indexOf(key), all = s.groups[id].items.filter(one => !s.items.includes(one)); delete s.groups[id]; s.items.splice(at, 1, ...all); }) },
                { text: t("drop_group"), icon: "edit-delete", act: () => start.arrange(s => { delete s.groups[id]; }) });
        } else {
            const s = start.shelf, liked = s.items.includes(key), into = Object.keys(s.groups).filter(one => !s.groups[one].items.includes(key));
            const add = gid => () => start.arrange(s => { Shelf.join(s, gid, key); if (from === "liked") s.items = s.items.filter(one => one !== key); });
            rows.push({ text: t(liked ? "unlike" : "like"), icon: liked ? "bookmark-remove" : "bookmark-new", act: () => start.arrange(s => { if (liked) s.items = s.items.filter(one => one !== key); else s.items.push(key); }) },
                { text: t("new_group"), icon: "folder-new", act: () => { let made; start.arrange(s => { made = Shelf.group(s, "", [key], from === "liked" ? key : undefined); }); page = "liked"; openGroup(made, true); } });
            if (into.length) rows.push({ text: t("add_group"), icon: "folder-add", more: into.map(gid => ({ text: s.groups[gid].name || t("group"), icon: s.groups[gid].icon || "folder", act: add(gid) })) });
            if (s.groups[from]) rows.push({ text: t("out_group"), icon: "list-remove", act: () => start.arrange(s => { s.groups[from].items = s.groups[from].items.filter(one => one !== key); }) });
            rows.push({ text: t(s.tools.includes(key) ? "untool" : "tool"), icon: "window-pin", act: () => start.arrange(s => { if (s.tools.includes(key)) s.tools = s.tools.filter(one => one !== key); else s.tools.push(key); }) }, sep,
                { text: t("rename"), icon: "edit-rename", act: () => rename(key) }, { text: t("icon"), icon: "preferences-desktop-icons", act: () => pickIcon(key) });
            if (s.names[key]) rows.push({ text: t("as_was"), icon: "edit-undo", act: () => start.arrange(s => { delete s.names[key]; }) });
            const own = start.actions(key).filter(one => one && one.type !== "title");
            if (own.length) rows.push(sep, ...system(key, own));
        }
        sheet.show(rows, at);
    }
    function system(key, all) { return all.map(one => one.type === "separator" ? { sep: true } : { text: one.actionId === "editApplication" ? t("more") : one.text || "", icon: one.icon || "", more: one.subActions?.length ? system(key, one.subActions) : undefined, act: () => start.act(key, one.actionId, one.actionArgument) }).filter(one => one.sep || one.text); }
    function powerOptions(at) {
        const rows = [], want = ["lock-screen", "switch-user", "logout", "suspend", "hibernate", "reboot", "shutdown"];
        for (const id of Object.keys(start.known)) if (/gamescope|gaming-?mode|return.*gaming|modo.*(gamer|jogo)/i.test(id + " " + start.known[id].name)) rows.push({ text: start.nameOf(id), icon: start.iconOf(id), act: () => start.run(id) });
        for (let i = 0; i < ends.count; i++) { const one = ends.objectAt(i), id = String(one.model.favoriteId); if (want.includes(id) && !one.model.disabled) rows.push({ rank: want.indexOf(id), text: String(one.model.display), icon: one.model.decoration, act: () => { start.expanded = false; start.session.trigger(one.index, "", null); } }); }
        sheet.show(rows.sort((a, b) => (a.rank ?? -1) - (b.rank ?? -1)), at);
    }
    Instantiator { id: ends; model: menu.start.session; delegate: QtObject { required property var model; required property int index } }
    /** What the menu shows, changed where it is seen. */
    function arrangeMenu(at) {
        const on = (key, icon) => ({ text: t("show_" + key), icon, tick: conf[key], stay: true, act: () => { if (["liked", "programs", "places"].includes(key) && conf[key] && tabs.length === 1) return; conf[key] = !conf[key]; arrangeMenu(at); } });
        sheet.show([on("side", "sidebar-collapse-left"), on("liked", "bookmarks"), on("programs", "view-app-grid-symbolic"), on("places", "compass"), on("person", "user-identity"), on("power", "system-shutdown-symbolic"), { sep: true },
            { text: t("first"), icon: "go-home", more: tabs.map(one => ({ text: t(one[0]), tick: conf.first === one[0], act: () => { conf.first = one[0]; } })) }], at);
    }
    function kindIds() { if (kind <= 0) return start.order; const out = []; for (let i = 0; i < ofKind.count; i++) { const id = start.plain(ofKind.objectAt(i)?.model.favoriteId); if (start.known[id] && !out.includes(id)) out.push(id); } return out; }
    function pickIcon(key) { picker.key = key; picker.open = true; filter.text = ""; filter.forceActiveFocus(); }
    function setIcon(name) {
        const key = picker.key;
        start.arrange(s => { if (key.startsWith("group:")) s.groups[key.slice(6)].icon = name; else if (name || s.names[key]) s.names[key] = { name: s.names[key]?.name || "", icon: name }; });
        picker.close();
    }

    // ---- the top
    RowLayout {
        id: head
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 4 } height: 38; spacing: 6
        KCore.KUser { id: me_ }
        Item {
            visible: menu.conf.person; Layout.preferredWidth: 32; Layout.preferredHeight: 32
            Rectangle { anchors.fill: parent; radius: 16; color: Qt.alpha(Kirigami.Theme.highlightColor, .25); border.width: 1; border.color: Kirigami.Theme.highlightColor }
            PC.Label { anchors.centerIn: parent; visible: face.status !== Image.Ready; text: (me_.fullName || me_.loginName || "?").split(" ").filter(Boolean).map(w => w[0]).filter((_, i, a) => i === 0 || i === a.length - 1).join("").toUpperCase(); font.weight: Font.DemiBold }
            Kirigami.ShadowedImage { id: face; radius: 15; color: "transparent"; anchors { fill: parent; margins: 1 } source: me_.faceIconUrl || ""; sourceSize: Qt.size(64, 64); fillMode: Image.PreserveAspectCrop; visible: status === Image.Ready }
        }
        PC.TextField {
            id: search
            Layout.fillWidth: true; focus: true; placeholderText: menu.t("search"); leftPadding: 34; inputMethodHints: Qt.ImhNoPredictiveText
            onTextChanged: { menu.start.finder.query = text; results.currentIndex = 0; }
            Kirigami.Icon { x: 9; anchors.verticalCenter: parent.verticalCenter; width: 17; height: 17; source: "search" }
            Keys.onPressed: event => menu.keyed(event)
        }
        Mark { icon: "configure"; text: menu.t("arrange"); onClicked: menu.arrangeMenu(mapToItem(menu, width, height)) }
        Mark { icon: "window-pin"; text: menu.t("pin"); on: menu.conf.pin; onClicked: menu.conf.pin = !menu.conf.pin }
    }
    function keyed(event) {
        const v = view, empty = search.text === "";
        event.accepted = true;
        if (event.key === Qt.Key_Escape) { for (const one of [jump, picker, naming, sheet, group]) if (one.open) return one.close(); if (!empty) search.text = ""; else start.expanded = false; }
        else if (event.key === Qt.Key_Down || event.key === Qt.Key_Up) { if (v.currentIndex < 0) v.currentIndex = 0; else if (v.moveCurrentIndexDown) event.key === Qt.Key_Down ? v.moveCurrentIndexDown() : v.moveCurrentIndexUp(); else event.key === Qt.Key_Down ? v.incrementCurrentIndex() : v.decrementCurrentIndex(); }
        else if (empty && v.moveCurrentIndexLeft && (event.key === Qt.Key_Left || event.key === Qt.Key_Right)) { if (v.currentIndex < 0) v.currentIndex = 0; else event.key === Qt.Key_Right ? v.moveCurrentIndexRight() : v.moveCurrentIndexLeft(); }
        else if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) v.currentItem?.open?.();
        else if (event.key === Qt.Key_Menu && v.currentItem?.key) options(v.currentItem.key, v.currentItem.from, v.currentItem.mapToItem(menu, 30, 30));
        else if (event.key === Qt.Key_Tab || event.key === Qt.Key_Backtab) { const i = tabs.findIndex(one => one[0] === shown); if (tabs.length) page = tabs[(i + (event.key === Qt.Key_Tab ? 1 : tabs.length - 1)) % tabs.length][0]; }
        else event.accepted = false;
    }

    // ---- the middle
    Item {
        id: middle
        anchors { left: parent.left; right: parent.right; top: head.bottom; bottom: foot.top; margins: 4 }
        // the column: the groups beside the favorites, the categories beside the programs
        ListView {
            id: column
            readonly property bool on: menu.conf.side && ["liked", "programs"].includes(menu.shown)
            visible: on; width: menu.sideWide - 8; anchors { top: parent.top; bottom: parent.bottom } clip: true; boundsBehavior: Flickable.StopAtBounds
            model: !on ? [] : menu.shown === "liked" ? [{ name: menu.t("liked"), icon: "bookmarks", at: -1 }, ...menu.start.shelf.items.filter(one => one.startsWith("group:")).map(one => ({ group: one.slice(6) }))] : [{ name: menu.t("all"), icon: "view-app-grid-symbolic", at: -1 }, ...menu.start.kinds.map(one => ({ name: one.name, icon: one.icon, at: one.row }))]
            delegate: Mark {
                required property var modelData
                readonly property var mine: modelData.group ? menu.start.shelf.groups[modelData.group] : null
                width: column.width; height: 38; word: true; size: 22; acceptedButtons: Qt.LeftButton | Qt.RightButton
                icon: mine ? mine.icon || "folder" : modelData.icon; text: mine ? mine.name || menu.t("group") : modelData.name; on: !mine && menu.kind === modelData.at
                onClicked: event => { if (event.button === Qt.RightButton) ask(event); else if (mine) menu.openGroup(modelData.group); else menu.kind = modelData.at; }
                onPressAndHold: event => ask(event)
                function ask(event) {
                    const at = mapToItem(menu, event.x, event.y);
                    if (mine) menu.options("group:" + modelData.group, "liked", at);
                    else if (modelData.at > 0) { const row = modelData.at, name = modelData.name, icon = modelData.icon; menu.kind = row; sheet.show([{ text: menu.t("kind_group"), icon: "bookmark-new", act: () => Qt.callLater(() => { const ids = menu.kindIds(); menu.start.arrange(s => { const id = Shelf.group(s, name, ids); if (typeof icon === "string" && !/^applications-/.test(icon)) s.groups[id].icon = icon; }); menu.page = "liked"; }) }], at); }
                }
            }
            PC.ScrollBar.vertical: PC.ScrollBar {}
        }
        Rectangle { visible: column.on; x: menu.sideWide - 4; width: 1; anchors { top: parent.top; bottom: parent.bottom } color: Kirigami.Theme.textColor; opacity: .16 }
        Item {
            id: area
            anchors { fill: parent; leftMargin: column.on ? menu.sideWide : 0 }
            ListModel { id: liked }
            readonly property var wanted: menu.start.shelf.items.filter(one => one.startsWith("group:") || menu.start.known[one])
            onWantedChanged: {
                for (let i = liked.count - 1; i >= 0; i--) if (!wanted.includes(liked.get(i).key)) liked.remove(i);
                wanted.forEach((key, i) => { let at = -1; for (let j = i; j < liked.count; j++) if (liked.get(j).key === key) { at = j; break; } if (at < 0) liked.insert(i, { key }); else if (at !== i) liked.move(at, i, 1); });
            }
            component Cells: GridView {
                readonly property int cols: Math.max(1, menu.conf.cols ? Math.min(menu.conf.cols, Math.floor((width - 10) / 60)) : Math.floor((width - 10) / menu.cellWide))
                clip: true; boundsBehavior: Flickable.DragAndOvershootBounds; cellWidth: Math.floor((width - 10) / cols); cellHeight: menu.cellHigh; currentIndex: -1; highlightFollowsCurrentItem: true; cacheBuffer: 600
                PC.ScrollBar.vertical: PC.ScrollBar {}
            }
            Cells {
                id: likes
                anchors.fill: parent; visible: menu.shown === "liked" || menu.carriedFrom === "liked"; opacity: menu.shown === "liked" ? 1 : 0
                model: liked
                delegate: Tile { required property int index; menu: menu_.it; width: likes.cellWidth; height: likes.cellHeight; current: likes.currentIndex === index }
                move: Transition { NumberAnimation { properties: "x,y"; duration: 180; easing.type: Easing.OutCubic } }
                displaced: Transition { NumberAnimation { properties: "x,y"; duration: 180; easing.type: Easing.OutCubic } }
                add: Transition { NumberAnimation { property: "scale"; from: .6; to: 1; duration: 160; easing.type: Easing.OutCubic } }
                // where it will go
                Rectangle {
                    parent: likes.contentItem; visible: menu.aim?.before !== undefined; width: 3; height: likes.cellHeight - 16; radius: 2; color: Kirigami.Theme.highlightColor; z: 5
                    readonly property int spot: menu.aim?.before ?? 0
                    x: (spot % likes.cols) * likes.cellWidth; y: Math.floor(spot / likes.cols) * likes.cellHeight + 8
                }
                PC.Label { anchors.centerIn: parent; width: parent.width * .8; visible: !liked.count; text: menu.t("empty"); wrapMode: Text.Wrap; horizontalAlignment: Text.AlignHCenter; opacity: .7 }
            }
            QtObject { id: menu_; readonly property var it: menu }
            // one category
            Instantiator { id: ofKind; model: menu.shown === "programs" && menu.kind > 0 ? menu.start.tree.modelForRow(menu.kind) : null; delegate: QtObject { required property var model } onObjectAdded: later.restart(); onObjectRemoved: later.restart(); onModelChanged: later.restart() }
            Timer { id: later; interval: 1; onTriggered: grid.model = menu.kindIds() }
            Cells {
                id: grid
                anchors.fill: parent; visible: menu.conf.side && (menu.shown === "programs" || menu.carriedFrom === "apps"); opacity: menu.shown === "programs" ? 1 : 0
                model: menu.start.order
                Connections { target: menu; function onKindChanged() { later.restart(); } }
                Connections { target: menu.start; function onOrderChanged() { later.restart(); } }
                delegate: Tile { required property string modelData; required property int index; key: modelData; from: "apps"; menu: menu_.it; width: grid.cellWidth; height: grid.cellHeight; current: grid.currentIndex === index }
            }
            // all of them, by letter
            ListView {
                id: letters
                function letter(id) { const c = menu.start.nameOf(id).trim().normalize("NFD")[0]?.toUpperCase() || "#"; return c.toLowerCase() !== c.toUpperCase() || c.charCodeAt(0) > 0x250 ? c : "#"; }
                anchors.fill: parent; visible: !menu.conf.side && (menu.shown === "programs" || menu.carriedFrom === "apps"); opacity: menu.shown === "programs" ? 1 : 0; clip: true; currentIndex: -1; cacheBuffer: 800
                model: { const out = []; let last = ""; for (const id of menu.start.order) { const now = letter(id); if (now !== last) out.push("letter:" + now); last = now; out.push(id); } return out; }
                delegate: Loader {
                    id: line
                    required property string modelData
                    required property int index
                    readonly property string key: modelData.startsWith("letter:") ? "" : modelData
                    readonly property string from: "apps"
                    function open() { if (key) menu.start.run(key); else { jump.open = true; } }
                    width: letters.width - 10; height: key ? 42 : 34
                    sourceComponent: key ? program : sign
                    Component { id: program; Tile { key: line.key; from: "apps"; row: true; menu: menu_.it; current: letters.currentIndex === line.index } }
                    Component { id: sign; Mark { word: true; size: 1; icon: ""; text: line.modelData.slice(7); on: letters.currentIndex === line.index; onClicked: jump.open = true } }
                }
                PC.ScrollBar.vertical: PC.ScrollBar {}
            }
            component Rows: ListView {
                id: rows
                property var source
                anchors.fill: parent; clip: true; currentIndex: -1; boundsBehavior: Flickable.DragAndOvershootBounds
                delegate: Mark {
                    required property var model
                    required property int index
                    function open() { if (rows.source.trigger(index, "", null)) menu.start.away(); else menu.start.away(); }
                    readonly property bool odd: rows.source === menu.start.spots && !String(model.url || "")   // "show KRunner": the search is right above
                    width: rows.width - 10; height: odd ? 0 : 44; visible: !odd; word: true; size: 28; icon: model.decoration; text: model.display || ""; on: rows.currentIndex === index
                    onClicked: open()
                }
                PC.ScrollBar.vertical: PC.ScrollBar {}
            }
            Rows { id: places; visible: menu.shown === "places"; model: menu.start.spots; source: menu.start.spots }
            Rows { id: results; visible: menu.shown === "find"; source: menu.start.finder.count ? menu.start.finder.modelForRow(0) : null; model: source
                onCountChanged: if (count && currentIndex < 0) currentIndex = 0
                PC.Label { anchors.centerIn: parent; visible: !results.count; text: menu.t("nothing"); opacity: .7 } }
        }
    }

    // ---- the bottom
    Item {
        id: foot
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 4 } height: 42
        Rectangle { width: parent.width; height: 1; color: Kirigami.Theme.textColor; opacity: .16 }
        Row {
            id: tabRow
            y: 5; spacing: 2; visible: menu.tabs.length > 1
            Repeater { model: menu.tabs; Mark { required property var modelData; readonly property string page: modelData[0]; word: menu.width > 430 || menu.shown === page; height: 36; icon: modelData[1]; text: menu.t(page); on: menu.shown === page; onClicked: { search.text = ""; menu.page = page; } } }
        }
        Row {
            id: tools
            anchors.right: parent.right; y: 6; spacing: 1
            Rectangle { visible: !!menu.aim?.tool; width: 3; height: 32; radius: 2; color: Kirigami.Theme.highlightColor }
            Repeater {
                model: menu.start.shelf.tools.filter(one => menu.start.known[one]).slice(0, Math.max(0, Math.floor((foot.width - tabRow.width - 50) / 36)))
                Mark { required property string modelData; acceptedButtons: Qt.LeftButton | Qt.RightButton; icon: menu.start.iconOf(modelData); text: menu.nameOf(modelData)
                    onClicked: event => event.button === Qt.RightButton ? menu.options(modelData, "tools", mapToItem(menu, event.x, event.y)) : menu.start.run(modelData); onPressAndHold: event => menu.options(modelData, "tools", mapToItem(menu, event.x, event.y)) }
            }
            Mark { visible: menu.conf.power; icon: "system-shutdown-symbolic"; text: menu.t("power"); onClicked: menu.powerOptions(mapToItem(menu, width, 0)) }
        }
    }

    // ---- what opens over it
    Pane {
        id: group
        menu: menu_.it
        readonly property var it: menu.start.shelf.groups[menu.inGroup] || null
        readonly property var items: (it?.items || []).filter(one => menu.start.known[one])
        readonly property int across: Math.max(3, Math.min(4, Math.ceil(Math.sqrt(items.length)), Math.floor((menu.width - 60) / menu.cellWide)))
        wide: across * menu.cellWide + 34; high: 62 + Math.max(1, Math.ceil(items.length / across)) * menu.cellHigh + 12
        onItChanged: if (!it) open = false
        body: [
            Mark { x: 10; y: 10; width: parent.width - 56; height: 38; word: true; size: 22; icon: group.it?.icon || "folder"; text: group.it?.name || menu.t("group"); onClicked: menu.rename("group:" + menu.inGroup) },
            Mark { x: parent.width - 44; y: 12; icon: "overflow-menu"; text: menu.t("more"); onClicked: menu.options("group:" + menu.inGroup, "liked", mapToItem(menu, 0, height)) },
            Cells { id: inside; anchors { fill: parent; topMargin: 56; leftMargin: 12; rightMargin: 6; bottomMargin: 10 } cellWidth: Math.floor((width - 10) / group.across); model: group.items
                delegate: Tile { required property string modelData; required property int index; key: modelData; from: menu.inGroup; menu: menu_.it; width: inside.cellWidth; height: inside.cellHeight; current: inside.currentIndex === index }
                Rectangle { parent: inside.contentItem; visible: menu.aim?.folder !== undefined; width: 3; height: inside.cellHeight - 16; radius: 2; color: Kirigami.Theme.highlightColor; z: 5; readonly property int spot: menu.aim?.folder ?? 0; x: (spot % group.across) * inside.cellWidth; y: Math.floor(spot / group.across) * inside.cellHeight + 8 } }
        ]
    }
    Pane {
        id: jump
        menu: menu_.it
        readonly property var all: letters.model.filter(one => one.startsWith("letter:")).map(one => one.slice(7))
        readonly property int across: 7
        wide: across * 46 + 24; high: Math.ceil(all.length / across) * 46 + 24
        body: Grid { x: 12; y: 12; columns: jump.across; Repeater { model: jump.all; Mark { required property string modelData; width: 46; height: 46; word: true; size: 6; icon: ""; text: modelData; onClicked: { letters.positionViewAtIndex(letters.model.indexOf("letter:" + modelData), ListView.Beginning); jump.close(); } } } }
    }
    Pane {
        id: sheet
        menu: menu_.it
        property var rows: []
        property var above: []
        function show(list, at) { rows = list; above = []; spot = at; open = list.length > 0; roll.contentY = 0; }
        wide: 268; high: roll.contentHeight + 16
        body: Flickable {
            id: roll
            anchors { fill: parent; margins: 8 } contentHeight: lines.height; clip: true; boundsBehavior: Flickable.StopAtBounds
            PC.ScrollBar.vertical: PC.ScrollBar {}
            Column {
                id: lines
                width: parent.width - (roll.contentHeight > roll.height ? 12 : 0)
                Mark { visible: sheet.above.length > 0; width: parent.width; height: 38; word: true; icon: "go-previous"; text: menu.t("back"); onClicked: { const all = sheet.above.slice(); sheet.rows = all.pop(); sheet.above = all; } }
                Repeater {
                    model: sheet.rows
                    Item {
                        required property var modelData
                        width: lines.width; height: modelData.sep ? 9 : 38
                        Rectangle { visible: !!modelData.sep; anchors.centerIn: parent; width: parent.width - 16; height: 1; color: Kirigami.Theme.textColor; opacity: .16 }
                        Rectangle { visible: !!modelData.tint && modelData.tint !== "none"; z: 1; x: 9; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 18; height: 22; radius: 8; color: modelData.tint && modelData.tint !== "none" ? modelData.tint : "transparent"; border.width: modelData.on ? 2 : 0; border.color: Kirigami.Theme.textColor }
                        Mark {
                            anchors.fill: parent; visible: !modelData.sep; word: true; icon: modelData.icon || ""; text: modelData.text || ""
                            onClicked: { const one = modelData; if (one.more) { sheet.above = [...sheet.above, sheet.rows]; sheet.rows = one.more; roll.contentY = 0; } else { if (!one.stay) sheet.open = false; one.act(); } }
                            Kirigami.Icon { anchors { right: parent.right; rightMargin: 8; verticalCenter: parent.verticalCenter } width: 16; height: 16; visible: !!modelData.more || modelData.tick === true; source: modelData.more ? "go-next" : "checkmark" }
                        }
                    }
                }
            }
        }
    }
    Pane {
        id: naming
        menu: menu_.it
        property string key
        wide: 320; high: 116
        function keep() {
            const word = name_.text.trim(), one = key;
            menu.start.arrange(s => { if (one.startsWith("group:")) { if (s.groups[one.slice(6)]) s.groups[one.slice(6)].name = word; } else s.names[one] = { name: word === menu.start.known[one]?.name ? "" : word, icon: s.names[one]?.icon || "" }; });
            close();
        }
        onClosed: search.forceActiveFocus()
        body: [
            PC.TextField { id: name_; x: 14; y: 16; width: parent.width - 28; placeholderText: menu.t("group_name"); maximumLength: 60; onAccepted: naming.keep(); Keys.onEscapePressed: naming.close() },
            Row { anchors { right: parent.right; bottom: parent.bottom; margins: 12 } spacing: 6
                Mark { word: true; size: 16; icon: "dialog-cancel"; text: menu.t("cancel"); onClicked: naming.close() }
                Mark { word: true; size: 16; icon: "checkmark"; text: menu.t("ok"); on: true; onClicked: naming.keep() } }
        ]
    }
    Pane {
        id: picker
        menu: menu_.it
        property string key
        property bool programs: false
        wide: 560; high: 460
        onClosed: search.forceActiveFocus()
        readonly property var found: { const word = filter.text.trim().toLowerCase(); return programs ? menu.start.order.filter(id => !word || menu.start.nameOf(id).toLowerCase().includes(word)) : Drawings.all.filter(one => !word || one.includes(word)); }
        body: [
            RowLayout { id: bar; x: 12; y: 12; width: parent.width - 24; height: 36; spacing: 6
                Mark { word: true; icon: "preferences-desktop-icons"; text: menu.t("symbols"); on: !picker.programs; onClicked: picker.programs = false }
                Mark { word: true; icon: "view-app-grid-symbolic"; text: menu.t("programs"); on: picker.programs; onClicked: picker.programs = true }
                PC.TextField { id: filter; Layout.fillWidth: true; Layout.minimumWidth: 80; placeholderText: menu.t("search"); Keys.onEscapePressed: picker.close() }
                Mark { icon: "edit-undo"; text: menu.t("as_was"); onClicked: menu.setIcon("") } },
            GridView {
                id: pictures
                anchors { fill: parent; topMargin: 58; leftMargin: 12; rightMargin: 6; bottomMargin: 12 } clip: true; model: picker.found
                readonly property int cols: Math.max(3, Math.floor((width - 10) / 60)); cellWidth: Math.floor((width - 10) / cols); cellHeight: 60
                PC.ScrollBar.vertical: PC.ScrollBar {}
                delegate: Mark { required property string modelData; width: pictures.cellWidth; height: 60; size: 36; quiet: !picker.programs; icon: picker.programs ? menu.start.iconOf(modelData) : modelData; text: picker.programs ? menu.start.nameOf(modelData) : modelData
                    onClicked: menu.setIcon(picker.programs ? (typeof icon === "string" ? icon : "") : modelData) }
            }
        ]
    }
    // what is being carried
    Kirigami.Icon { visible: menu.carried !== ""; width: menu.icon * 1.15; height: width; x: menu.hand.x - width / 2; y: menu.hand.y - height * .7; z: 20; opacity: .92; roundToIconSize: false
        source: !menu.carried ? "" : menu.carried.startsWith("group:") ? menu.start.shelf.groups[menu.carried.slice(6)]?.icon || "folder" : menu.start.iconOf(menu.carried) }
}
