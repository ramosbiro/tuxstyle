"""Where things are: the edge of the bar, its thickness, where the icons and the start menu sit. For KDE it is a script that Plasma
runs in itself, so that nothing has to close; for the others, what goes in their settings."""
import json
import os
import shutil

KEYS = ("edge", "align", "start", "thick", "size")
MENU = ("menu_w", "menu_h")
SIZES = ("tray", "launch", "clock")  # only where the desktop has a size of its own for them
DESK = (22, 32, 48, 64, 96, 128, 256)  # the sizes the KDE desktop knows
HELP = """
const isStart = w => /kickoff|kicker|startmenu|start\\.menu|menu\\.?11|simplemenu|tiledmenu|launchpad|andromeda/i.test(w.type), isTasks = w => /taskmanager|icontasks/i.test(w.type);
const get = (w, key, group = "General") => { w.currentConfigGroup = [group]; return String(w.readConfig(key)); }, put = (w, key, value, group = "General") => { w.currentConfigGroup = [group]; w.writeConfig(key, value); w.reloadConfig(); };
const isClock = w => /digitalclock/i.test(w.type), trayOf = w => { const id = get(w, "SystrayContainmentId"); return Number(id) && desktopById(Number(id)) || w; };  // before Plasma 6.5 the settings were in a hidden desktop
const trays = p => p.widgets().filter(w => w.type === "org.kde.plasma.systemtray").map(trayOf).filter(Boolean);
const wide = w => w.type === "org.kde.plasma.panelspacer" && get(w, "expanding") !== "false";
const inOrder = p => p.widgets().slice().sort((a, b) => a.index - b.index);
const bar = panels().find(p => p.widgets().some(isTasks)) || panels()[0];
const place = list => { list.forEach((w, i) => { if (w.index !== i) w.index = i; }); };
"""
READ = HELP + """
print(JSON.stringify({
  bar: bar ? { id: bar.id, edge: bar.location, thick: bar.height, order: inOrder(bar).map(w => [w.id, wide(w)]), fill: bar.widgets().filter(isTasks).map(w => [w.id, get(w, "fill")]) } : null,
  launch: bar ? bar.widgets().filter(isStart).map(w => [w.id, get(w, "compactMode")]) : [], tray: bar ? trays(bar).map(t => [t.id, get(t, "scaleIconsToFit")]) : [],
  clock: bar ? bar.widgets().filter(isClock).map(w => [w.id, get(w, "autoFontAndSize", "Appearance"), get(w, "fontSize", "Appearance")]) : [],
  apart: panels().map(p => [p.id, p.floatingApplets]), desks: desktops().map(d => [d.id, get(d, "iconSize")]) }));
"""
CHANGE = HELP + """
if (bar && (M.edge || M.thick !== null)) {
  const thick = M.thick === null ? bar.height : M.thick;
  if (M.edge && bar.location !== M.edge) {
    panels().filter(p => p.id !== bar.id && p.screen === bar.screen && p.location === M.edge).forEach(p => { p.location = bar.location; });
    bar.location = M.edge;
  }
  bar.height = thick;
}
const tasks = bar && bar.widgets().find(isTasks);
if (tasks && (M.align || M.start)) {
  let all = inOrder(bar), spaces = all.filter(wide);
  const start = all.find(isStart), first = all.findIndex(wide);
  const centre = M.align ? M.align === "center" : spaces.length > 1;
  const corner = M.start ? M.start === "start" : !start || first < 0 || start.index < first || !centre;
  while (spaces.length < (centre ? 2 : 0)) {
    const one = bar.addWidget("org.kde.plasma.panelspacer");
    put(one, "expanding", true);
    spaces.push(one);
  }
  spaces.splice(centre ? 2 : 0).forEach(w => w.remove());
  const rest = all.filter(w => !wide(w) && w !== start && w !== tasks), at = tasks.index;
  const left = rest.filter(w => w.index < at), right = rest.filter(w => w.index > at), menu = start ? [start] : [];
  put(tasks, "fill", !centre);
  place(!centre ? [...menu, ...left, tasks, ...right] : corner ? [...menu, ...left, spaces[0], tasks, spaces[1], ...right] : [spaces[0], ...menu, ...left, tasks, spaces[1], ...right]);
}
if (bar && M.launch) bar.widgets().filter(isStart).forEach(w => put(w, "compactMode", M.launch === "small"));
if (bar && M.tray) trays(bar).forEach(t => put(t, "scaleIconsToFit", M.tray === "large"));
if (bar && M.clock !== null) bar.widgets().filter(isClock).forEach(w => { put(w, "fontSize", M.clock, "Appearance"); put(w, "autoFontAndSize", false, "Appearance"); });
if (M.apart) panels().forEach(p => { if (p.floatingApplets === false) p.floatingApplets = true; });  // what opens from a bar leaves it a little: only so its four corners are round
if (M.desk !== null) desktops().forEach(d => put(d, "iconSize", M.desk));
print(bar ? bar.location : "");
"""
BACK = HELP + """
const was = M.bar && panels().find(p => p.id === M.bar.id);
if (was) {
  if (was.location !== M.bar.edge) {
    panels().filter(p => p.id !== was.id && p.screen === was.screen && p.location === M.bar.edge).forEach(p => { p.location = was.location; });
    was.location = M.bar.edge;
  }
  was.height = M.bar.thick;
  const known = M.bar.order.map(one => one[0]), have = was.widgets();
  have.filter(w => wide(w) && !known.includes(w.id)).forEach(w => w.remove());
  const order = [];
  M.bar.order.forEach(([id, space]) => {
    let one = have.find(w => w.id === id);
    if (!one && space) { one = was.addWidget("org.kde.plasma.panelspacer"); put(one, "expanding", true); }
    if (one) order.push(one);
  });
  place([...order, ...have.filter(w => !known.includes(w.id) && !wide(w))]);
  M.bar.fill.forEach(([id, value]) => { const one = have.find(w => w.id === id); if (one) put(one, "fill", value !== "false"); });
}
const each = (list, act) => (list || []).forEach(([id, ...values]) => { let one = null; panels().forEach(p => { one = one || p.widgets().find(w => w.id === id); }); if (one) act(one, ...values); }), none = v => v === "" || v === "undefined";
each(M.launch, (w, value) => put(w, "compactMode", value === "true"));
(M.tray || []).forEach(([id, value]) => { let one = null; panels().forEach(p => { one = one || trays(p).find(t => t.id === id); }); if (one) put(one, "scaleIconsToFit", value === "true"); });
each(M.clock, (w, auto, size) => { if (!none(size)) put(w, "fontSize", Number(size), "Appearance"); put(w, "autoFontAndSize", auto !== "false", "Appearance"); });
(M.apart || []).forEach(([id, value]) => { const p = panels().find(one => one.id === id); if (p && typeof value === "boolean" && p.floatingApplets !== value) p.floatingApplets = value; });
M.desks.forEach(([id, value]) => { const one = desktops().find(d => d.id === id); if (one) put(one, "iconSize", value === "" || value === "undefined" ? 3 : value); });
print("done");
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


def desk_size(pixels):
    return min(range(len(DESK)), key=lambda i: abs(DESK[i] - pixels))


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
    home, place = {"center": "center", "start": "left", "": tasks[1]}[align], {"center": "center", "start": "left", "": menu[1] if menu else ""}[start]
    if place == "center" and home == "left":
        place = "left"
    zones[home].insert(0 if home == "center" else len(zones[home]), tasks)
    if menu:
        zones[place].insert(0, menu)
    for zone, found in zones.items():
        for i, row in enumerate(found):
            row[1], row[2] = zone, str(i)
    return [":".join(r) for r in rows]
