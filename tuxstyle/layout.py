"""Where things are: the edge of the bar, its thickness, where the icons and the start menu sit. For KDE it is a script that Plasma
runs in itself, so that nothing has to close; for the others, what goes in their settings."""
import hashlib
import json
import os
import shutil

KEYS = ("edge", "align", "start", "thick", "size", "weather", "hide", "float")
HIDING = {"no": "none", "on": "autohide", "windows": "dodgewindows"}  # the names Plasma has for them
MENU = ("menu_w", "menu_h")
SIZES = ("launch", "apps", "gap", "cols", "rows", "peek")  # only where the desktop has a size of its own for them
DESK = (22, 32, 48, 64, 96, 128, 256)  # the sizes the KDE desktop knows
HELP = """
const isStart = w => /kickoff|kicker|startmenu|start\\.menu|menu\\.?11|simplemenu|tiledmenu|launchpad|andromeda/i.test(w.type), isTasks = w => /taskmanager|icontasks/i.test(w.type);
const get = (w, key, group = "General") => { w.currentConfigGroup = [group]; return String(w.readConfig(key)); }, put = (w, key, value, group = "General") => { w.currentConfigGroup = [group]; w.writeConfig(key, value); w.reloadConfig(); };
const isClock = w => /digitalclock/i.test(w.type), trayOf = w => { const id = get(w, "SystrayContainmentId"); return Number(id) && desktopById(Number(id)) || w; };  // before Plasma 6.5 the settings were in a hidden desktop
const trays = p => p.widgets().filter(w => w.type === "org.kde.plasma.systemtray").map(trayOf).filter(Boolean);
const wide = w => w.type === "org.kde.plasma.panelspacer" && get(w, "expanding") !== "false";
const inOrder = p => p.widgets().slice().sort((a, b) => a.index - b.index);
const bar = panels().find(p => p.widgets().some(isTasks)) || panels()[0];
const SKY = "org.kde.plasma.weather";
const isWeather = w => /weather/i.test(w.type), isHelper = w => w.type === "io.github.ramosbiro.tuxstyle.sizes";
const place = list => { list.forEach((w, i) => { if (w.index !== i) w.index = i; }); };
"""
READ = HELP + """
print(JSON.stringify({
  bar: bar ? { id: bar.id, edge: bar.location, thick: bar.height, hiding: bar.hiding, floating: bar.floating, order: inOrder(bar).map(w => [w.id, wide(w)]), fill: bar.widgets().filter(isTasks).map(w => [w.id, get(w, "fill")]) } : null,
  launch: bar ? bar.widgets().filter(isStart).map(w => [w.id, get(w, "compactMode"), get(w, "applicationsDisplay"), get(w, "favoritesDisplay")]) : [], tray: bar ? trays(bar).map(t => [t.id, get(t, "scaleIconsToFit")]) : [],
  clock: bar ? bar.widgets().filter(isClock).map(w => [w.id, get(w, "autoFontAndSize", "Appearance"), get(w, "fontSize", "Appearance")]) : [],
  apart: panels().map(p => [p.id, p.floatingApplets]), desks: desktops().map(d => [d.id, get(d, "iconSize")]) }));
"""
WEATHER = HELP + """
const sky = bar && bar.widgets().filter(isWeather) || [];
print(sky.length ? sky.every(w => get(w, "tuxstyle") === "true") ? "ours" : "on" : bar && knownWidgetTypes.includes(SKY) ? "off" : "missing");
"""
# The bar writes the order of its widgets again once it has put them all in place, without what is not there: so a number of nobody,
# left in it, tells when it is ready. A widget that changes before that leaves the bar empty.
WAIT = """
panels().forEach(p => { p.currentConfigGroup = ["General"]; const order = String(p.readConfig("AppletOrder") || ""); if (order) { p.writeConfig("AppletOrder", order + ";999999999"); } });
"""
READY = """
print(panels().length && panels().every(p => { p.currentConfigGroup = ["General"]; return !/999999999/.test(String(p.readConfig("AppletOrder"))); }) ? "yes" : "no");
"""
WHOLE = """
print(panels().every(p => p.widgets().every(w => w.index >= 0)) ? "yes" : "no");
"""
CHANGE = HELP + """
if (bar && (M.edge || M.thick !== null || M.apps !== null)) {
  const thick = M.thick === null ? Math.max(bar.height, (M.apps || 0) + 8) : M.thick;  // icons that do not fit make the bar larger
  if (M.edge && bar.location !== M.edge) {
    panels().filter(p => p.id !== bar.id && p.screen === bar.screen && p.location === M.edge).forEach(p => { p.location = bar.location; });
    bar.location = M.edge;
  }
  bar.height = thick;
}
if (bar && M.float && bar.floating !== (M.float === "yes")) bar.floating = M.float === "yes";
const tasks = bar && bar.widgets().find(isTasks);
if (tasks && (M.align || M.start)) {
  let all = inOrder(bar), spaces = all.filter(wide);
  const start = all.find(isStart), first = all.findIndex(wide), at = tasks.index, last = spaces.length ? spaces[spaces.length - 1].index : at;
  const home = M.align || (spaces.length > 1 ? "center" : spaces.length && spaces[0].index < at ? "end" : "start");
  let spot = M.start || (!start || first < 0 && start.index < at || start.index < first ? "start" : start.index > Math.max(at, last) ? "end" : "center");
  if (home === "start" && spot === "center") spot = "start";
  const need = home === "center" || home === "end" && spot === "center" && start ? 2 : home === "end" ? 1 : 0;
  while (spaces.length < need) {
    const one = bar.addWidget("org.kde.plasma.panelspacer");
    put(one, "expanding", true);
    spaces.push(one);
  }
  spaces.splice(need).forEach(w => w.remove());
  const rest = all.filter(w => !wide(w) && w !== start && w !== tasks);  // what was before the icons stays in its corner
  const left = rest.filter(w => w.index < at), right = rest.filter(w => w.index > at), menu = where => start && spot === where ? [start] : [];
  put(tasks, "fill", home === "start");
  place([...menu("start"), ...left, ...(home === "start" ? [tasks] : home === "center" ? [spaces[0], ...menu("center"), tasks, spaces[1]] : need === 2 ? [spaces[0], ...menu("center"), spaces[1], tasks] : [spaces[0], tasks]), ...right, ...menu("end")]);
}
if (bar && M.weather) {
  let sky = bar.widgets().filter(isWeather);
  const kind = knownWidgetTypes.includes(SKY) ? SKY : M.ours;  // Plasma only lists a new widget the next time it opens, but it can already put it on the bar
  if (!sky.length && kind) { const one = bar.addWidget(kind); if (one) { put(one, "tuxstyle", true); sky = [one]; } }  // it was not there: "Back" takes it away
  let all = inOrder(bar).filter(w => !isWeather(w));
  const at = { start: 0, side: all.findIndex(isTasks) + 1, end: all.length - all.slice().reverse().findIndex(w => isClock(w)) - 1 }[M.weather];
  if (sky.length) { all.splice(at >= 0 && at <= all.length ? at : all.length, 0, ...sky); place(all); }
}
if (bar && (M.launch !== null || M.apps !== null || M.gap !== null || M.peek || M.cols !== null || M.rows !== null || M.align === "center" || M.apart)) {  // the sizes that Plasma has no setting for
  const helper = bar.widgets().find(isHelper) || bar.addWidget("io.github.ramosbiro.tuxstyle.sizes");
  if (helper) { for (const key of ["launch", "apps", "cols", "rows"]) put(helper, key, M[key] || 0); put(helper, "gap", M.gap === null ? -1 : M.gap); put(helper, "peek", M.peek || ""); }
  if (helper) { put(helper, "names", M.names || "{}"); put(helper, "ground", M.ground || ""); put(helper, "round", !!M.apart); }
  if (helper) for (const [key, value] of [["wide", M.cols && M.wide], ["high", M.rows && M.high]]) put(helper, key, value || 0);
  if (M.cols !== null || M.rows !== null) bar.widgets().filter(isStart).forEach(w => { put(w, "applicationsDisplay", 0); put(w, "favoritesDisplay", 0); });  // a grid, not a list
  if (M.launch !== null) bar.widgets().filter(isStart).forEach(w => put(w, "compactMode", false));
  if (M.apps !== null || M.gap !== null) trays(bar).forEach(t => put(t, "scaleIconsToFit", true));
}
if (M.apart) panels().forEach(p => { if (p.floatingApplets === false) p.floatingApplets = true; });  // what opens from a bar leaves it a little: only so its four corners are round
if (M.desk !== null) desktops().forEach(d => put(d, "iconSize", M.desk));
print(bar ? bar.location : "");
"""
# Plasma ties a hidden bar to the edge where it was: to change its side it comes out first, and only hides again once it is there.
OUT = HELP + """
if (bar && M.edge && bar.location !== M.edge) { const was = bar.hiding; if (was !== "none") bar.hiding = "none"; print(was); }
"""
HIDE = HELP + """
if (bar && M.hide && bar.hiding !== M.hide) bar.hiding = M.hide;
"""
GROUND = HELP + """
if (M.round && bar && !panels().some(p => p.widgets().some(isHelper))) bar.addWidget("io.github.ramosbiro.tuxstyle.sizes");  // a mode from before there was one
panels().forEach(p => p.widgets().filter(isHelper).forEach(w => { put(w, "round", !!M.round); put(w, "names", M.names || "{}"); }));
panels().forEach(p => p.widgets().filter(isHelper).forEach(w => put(w, "ground", M.ground)));
"""
BACK = HELP + """
const mine = panels().some(p => p.widgets().some(isHelper));
if (mine && !M.last) { panels().forEach(p => p.widgets().filter(isHelper).forEach(w => ["launch", "apps", "cols", "rows", "wide", "high", "gap", "peek", "round"].forEach(key => put(w, key, key === "gap" ? -1 : key === "peek" ? "" : key === "round" ? false : 0)))); print("again"); }  // first the sizes go back, then who changed them goes
else {
if (mine) panels().forEach(p => p.widgets().filter(isHelper).forEach(w => { if (!get(w, "away")) w.remove(); }));  // what the person took from the bar stays away from it
const was = M.bar && panels().find(p => p.id === M.bar.id);
if (was) {
  if (was.location !== M.bar.edge) {
    panels().filter(p => p.id !== was.id && p.screen === was.screen && p.location === M.bar.edge).forEach(p => { p.location = was.location; });
    was.location = M.bar.edge;
  }
  was.height = M.bar.thick;
  if (M.bar.hiding ? was.hiding !== M.bar.hiding : M.hid) was.hiding = M.bar.hiding || "none";
  if (typeof M.bar.floating === "boolean" && was.floating !== M.bar.floating) was.floating = M.bar.floating;
  const known = M.bar.order.map(one => one[0]), have = was.widgets();
  have.filter(w => !known.includes(w.id) && (wide(w) || !M.sky && isWeather(w) && get(w, "tuxstyle") === "true")).forEach(w => w.remove());
  const order = [];
  M.bar.order.forEach(([id, space]) => {
    let one = have.find(w => w.id === id);
    if (!one && space) { one = was.addWidget("org.kde.plasma.panelspacer"); put(one, "expanding", true); }
    if (one) order.push(one);
  });
  // what came to the bar after that stays beside the one it is beside now
  const now = have.slice().sort((a, b) => a.index - b.index);
  now.forEach((w, i) => {
    if (known.includes(w.id) || wide(w) || !M.sky && isWeather(w) && get(w, "tuxstyle") === "true") return;
    let at = -1; for (let j = i - 1; j >= 0 && at < 0; j--) at = order.findIndex(one => one.id === now[j].id);
    order.splice(at + 1, 0, w);
  });
  place(order);
  M.bar.fill.forEach(([id, value]) => { const one = have.find(w => w.id === id); if (one) put(one, "fill", value !== "false"); });
}
const each = (list, act) => (list || []).forEach(([id, ...values]) => { let one = null; panels().forEach(p => { one = one || p.widgets().find(w => w.id === id); }); if (one) act(one, ...values); }), none = v => v === "" || v === "undefined";
each(M.launch, (w, value, apps, liked) => { put(w, "compactMode", value === "true"); for (const [key, was, plain] of [["applicationsDisplay", apps, 1], ["favoritesDisplay", liked, 0]]) if (was !== undefined && String(was) !== get(w, key)) put(w, key, none(was) ? plain : Number(was)); });
(M.tray || []).forEach(([id, value]) => { let one = null; panels().forEach(p => { one = one || trays(p).find(t => t.id === id); }); if (one) put(one, "scaleIconsToFit", value === "true"); });
each(M.clock, (w, auto, size) => { if (!none(size)) put(w, "fontSize", Number(size), "Appearance"); put(w, "autoFontAndSize", auto !== "false", "Appearance"); });
(M.apart || []).forEach(([id, value]) => { const p = panels().find(one => one.id === id); if (p && typeof value === "boolean" && p.floatingApplets !== value) p.floatingApplets = value; });
M.desks.forEach(([id, value]) => { const one = desktops().find(d => d.id === id); if (one) put(one, "iconSize", value === "" || value === "undefined" ? 3 : value); });
print(panels().some(p => p.widgets().some(isHelper)) ? "kept" : "done");
}
"""
# Every popup of Plasma has the same name: the start menu is the wide one that opens on the left side or in the middle.
MIDDLE = """// Made by TuxStyle: where the start menu opens and how large it is
var HOW = [/*HOW*/], CENTRE = HOW[0], WIDE = HOW[1], HIGH = HOW[2];
function put(w, first) {
    if (!w || !w.appletPopup) return;
    var area = workspace.clientArea(KWin.MaximizeArea, w), g = w.frameGeometry;
    if (g.width < 350 || g.width > area.width * 0.9 && !WIDE || g.x + g.width / 2 > area.x + area.width * 0.65) return;
    var wide = first && WIDE ? Math.min(WIDE, area.width - 16) : g.width, high = first && HIGH ? Math.min(HIGH, area.height - 16) : g.height;
    var x = CENTRE ? Math.round(area.x + (area.width - wide) / 2) : Math.max(area.x, Math.min(g.x, area.x + area.width - wide));
    var low = area.y + area.height - g.y - g.height < g.y - area.y, y = low ? g.y + g.height - high : g.y;
    if (Math.abs(g.x - x) > 1 || Math.abs(g.y - y) > 1 || Math.abs(g.width - wide) > 1 || Math.abs(g.height - high) > 1) w.frameGeometry = { x: x, y: y, width: wide, height: high };
}
function watch(w) {
    if (!w || !w.appletPopup) return;
    put(w, true);
    w.frameGeometryChanged.connect(function () { if (CENTRE) put(w, false); });
}
workspace.windowList().forEach(watch);
workspace.windowAdded.connect(watch);
"""
SCRIPT, GLASS = "tuxstyle-start", "tuxstyle-glass"


def ask(script, mode=None):
    return f"const M = {json.dumps(mode)};\n{script}"


def menu(mode):
    """How large the start menu is: with so many columns and rows it has room for them, unless the person chose its size."""
    cell = max(100, (mode["launch"] or 48) + 52)
    return {"menu_w": mode["menu_w"] or (min(1200, max(360, 230 + mode["cols"] * cell)) if mode["cols"] else None),
            "menu_h": mode["menu_h"] or (min(1000, max(320, 150 + mode["rows"] * cell)) if mode["rows"] else None)}


def desk_size(pixels):
    return min(range(len(DESK)), key=lambda i: abs(DESK[i] - pixels))


# A bar that is hidden leaves a small line at its edge, where the mouse, or the finger, calls it back.
LINE, LINE_QML = "tuxstyle-line", """// Made by TuxStyle: the line of a hidden bar. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Window as Q
import org.kde.kwin

Item {
    id: root
    property var bars: []
    function look() { const now = Workspace.windows.filter(one => one.dock); if (now.length !== root.bars.length || now.some((one, i) => one !== root.bars[i])) root.bars = now; }
    Component.onCompleted: look()
    Connections { target: Workspace; function onWindowAdded() { root.look(); } function onWindowRemoved() { root.look(); } }
    // A finger never "leaves" the bar as the mouse does, and Plasma would keep it there: after a while with nothing open it goes away.
    DBusCall { id: again; service: "org.kde.plasmashell"; path: "/PlasmaShell"; dbusInterface: "org.kde.PlasmaShell"; method: "evaluateScript"
        arguments: ["panels().forEach(p => { const was = p.hiding; if (was === 'autohide' || was === 'dodgewindows') { p.hiding = 'windowsgobelow'; p.hiding = was; } })"] }
    Instantiator {
        model: root.bars
        delegate: Q.Window {
            id: strip
            required property var modelData
            readonly property rect all: modelData.output ? modelData.output.geometry : Qt.rect(0, 0, 0, 0)
            readonly property string edge: "/*EDGE*/"
            readonly property bool up: edge === "left" || edge === "right"
            readonly property int far: 2
            width: up ? 5 : Math.min(180, all.width * .16); height: up ? Math.min(180, all.height * .24) : 5
            x: edge === "left" ? all.x + far : edge === "right" ? all.x + all.width - width - far : all.x + (all.width - width) / 2
            y: edge === "top" ? all.y + far : edge === "bottom" ? all.y + all.height - height - far : all.y + (all.height - height) / 2
            flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowTransparentForInput
            color: "transparent"
            visible: modelData.hidden && !(Workspace.activeWindow && Workspace.activeWindow.fullScreen)
            property bool asked: false
            readonly property bool out: !modelData.hidden
            onOutChanged: asked = false
            Timer {
                interval: 3000; repeat: true; running: strip.out && !strip.asked
                onTriggered: {
                    const p = Workspace.cursorPos, g = strip.modelData.frameGeometry;
                    if (Workspace.windows.some(one => one.appletPopup && !one.hidden) || p.x >= g.x && p.x < g.x + g.width && p.y >= g.y && p.y < g.y + g.height) return;
                    strip.asked = true; again.call();
                }
            }
            Rectangle { anchors.fill: parent; radius: 2.5; color: "/*COLOUR*/"; border.color: "#60000000"; border.width: 1 }
        }
    }
}
"""


def write_line(folder, colour, edge):
    """KWin opens main.qml when the session starts; while it runs it keeps what it has read by its path, so each look also has a folder of its own."""
    text = LINE_QML.replace("/*COLOUR*/", colour).replace("/*EDGE*/", edge)
    ui = os.path.join(folder, "contents", "ui")
    now = os.path.join(ui, hashlib.sha256(text.encode()).hexdigest()[:8])
    drop_script(folder)
    os.makedirs(now)
    for place in (ui, now):
        with open(os.path.join(place, "main.qml"), "w", encoding="utf-8") as file:
            file.write(text)
    with open(os.path.join(folder, "metadata.json"), "w", encoding="utf-8") as file:
        json.dump({"KPackageStructure": "KWin/Script", "KPlugin": {"Id": os.path.basename(folder), "Name": "TuxStyle: line of the hidden bar", "License": "GPL-3.0-or-later"}, "X-Plasma-API": "declarativescript", "X-Plasma-MainScript": "ui/main.qml"}, file)
    return os.path.join(now, "main.qml")


def write_script(folder, title, text):
    """A small script of the window manager, as a package of the user."""
    code = os.path.join(folder, "contents", "code")
    os.makedirs(code, exist_ok=True)
    with open(os.path.join(code, "main.js"), "w", encoding="utf-8") as file:
        file.write(text)
    with open(os.path.join(folder, "metadata.json"), "w", encoding="utf-8") as file:
        json.dump({"KPackageStructure": "KWin/Script", "KPlugin": {"Id": os.path.basename(folder), "Name": "TuxStyle: " + title, "License": "GPL-3.0-or-later"}, "X-Plasma-API": "javascript", "X-Plasma-MainScript": "code/main.js"}, file)
    return os.path.join(code, "main.js")


def drop_script(folder):
    shutil.rmtree(folder, ignore_errors=True)


def step(pixels, *names):
    """The name for a size, in the words of a file manager: from 32 to 128 pixels."""
    return names[min(len(names) - 1, max(0, round((pixels - 32) / 96 * (len(names) - 1))))]


def cinnamon(applets, align, start):
    """The list of applets with the windows and the menu in the wanted part of the bar."""
    rows = [one.split(":") for one in applets]
    tasks = next((r for r in rows if r[3].startswith(("grouped-window-list@", "window-list@"))), None)
    if not tasks:
        return applets
    menu = next((r for r in rows if r[0] == tasks[0] and r[3].split("@")[0].lower() in ("menu", "cinnamenu", "cinnvirtualdesktopmenu")), None)
    zones = {zone: sorted((r for r in rows if r[0] == tasks[0] and r[1] == zone and r is not tasks and r is not menu), key=lambda r: int(r[2])) for zone in ("left", "center", "right")}
    home, place = {"center": "center", "start": "left", "end": "right", "": tasks[1]}[align], {"center": "center", "start": "left", "end": "right", "": menu[1] if menu else ""}[start]
    if place == "center" and home == "left":
        place = "left"
    zones[home].insert(len(zones[home]) if home == "left" else 0, tasks)
    if menu:
        zones[place].insert(len(zones[place]) if place == "right" else 0, menu)
    for zone, found in zones.items():
        for i, row in enumerate(found):
            row[1], row[2] = zone, str(i)
    return [":".join(r) for r in rows]
