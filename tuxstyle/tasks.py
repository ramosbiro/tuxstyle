"""The programs of the bar, drawn by us: the icons, the signs of their windows, what shows over them and their options.
The files are in the folder `tasks`, with some of the ones of the start menu; the one of Plasma gives its place on the bar to it."""
import json
import os

from . import layout, start

NAME = "io.github.ramosbiro.tuxstyle.taskmanager"
FROM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks")
SHARED = ("Mark.qml", "Slim.qml", "Ground.qml")  # the same pieces as in the start menu
SWITCHES = {"together": True, "peek": True, "here": True, "screen": False, "wheel": True}
SIGNS = ("line", "dot", "none")
OWN = layout.HELP + f"""
const ours = [], plain = []; panels().forEach(p => p.widgets().forEach(w => {{ if (w.type === "{NAME}") ours.push([p, w]); else if (isTasks(w)) plain.push([p, w]); }}));
"""
READ = OWN + f"""
const w = ours.length ? ours[0][1] : null, plainly = {json.dumps(SWITCHES)};
const now = {{ on: !!w, some: ours.length + plain.length > 0 }};
if (w) {{ now.sign = get(w, "sign") || "line"; for (const key of Object.keys(plainly)) now[key] = (get(w, key) || String(plainly[key])) === "true"; }}  // Plasma answers nothing for what was never changed
print(JSON.stringify(now));
"""
# What is fixed on the bar goes along, in both directions; the rest of the one of Plasma is remembered, and comes back with it.
SWAP = OWN + f"""
const KEEP = ["fill", "iconSpacing", "maxStripes", "forceStripes", "groupingStrategy", "groupedTaskVisualization", "groupPopups", "onlyGroupWhenFull", "sortingStrategy", "separateLaunchers", "hideLauncherOnStart", "showToolTips", "wheelEnabled", "wheelSkipMinimized", "highlightWindows", "indicateAudioStreams", "tooltipControls", "interactiveMute", "middleClickAction", "showOnlyCurrentScreen", "showOnlyCurrentDesktop", "showOnlyCurrentActivity", "showOnlyMinimized", "reverseMode", "minimizeActiveTaskOnClick", "unhideOnAttention"];
const FIRST = ["preferred://browser", "preferred://filemanager"], known = v => v !== "" && v !== "undefined" && v !== "null", typed = v => v === "true" ? true : v === "false" ? false : /^\\d+$/.test(v) ? Number(v) : v;
const fixed = w => {{ const v = get(w, "launchers"); return known(v) ? v.split(",") : null; }};
let told = null;
if (M.on && !ours.length && plain.length) {{
  const [p, old] = plain[0], all = inOrder(p), at = all.findIndex(w => w.id === old.id), was = {{}};
  for (const key of KEEP) {{ const v = get(old, key); if (known(v)) was[key] = v; }}
  const one = p.addWidget("{NAME}");
  if (one) {{
    told = {{ type: old.type, from: old.id, to: one.id, was }};
    put(one, "launchers", fixed(old) || FIRST); if (known(was.fill || "")) put(one, "fill", was.fill === "true");
    for (const [key, value] of Object.entries(M.kept || {{}})) put(one, key, typed(value));
    for (const [key, value] of Object.entries(M.set || {{}})) put(one, key, value);
    all[at] = one; old.remove(); place(all);
  }}
}} else if (!M.on && ours.length) {{
  const [p, old] = ours[0], all = inOrder(p), at = all.findIndex(w => w.id === old.id), type = M.type && knownWidgetTypes.includes(M.type) ? M.type : "org.kde.plasma.icontasks";
  const one = p.addWidget(type);
  if (one) {{ told = {{ from: old.id, to: one.id, kept: {{}} }}; for (const key of {json.dumps([*SWITCHES, "sign"])}) {{ const v = get(old, key); if (known(v)) told.kept[key] = v; }} for (const [key, value] of Object.entries(M.was || {{}})) put(one, key, typed(value)); const pins = fixed(old); if (pins) put(one, "launchers", pins); all[at] = one; old.remove(); place(all); }}
}}
print(JSON.stringify(told));
"""
SET = OWN + """
ours.forEach(([, w]) => { for (const [key, value] of Object.entries(M)) if (get(w, key) !== String(value)) put(w, key, value); });
"""


def files():
    """{where: what} of the whole widget."""
    out, ui = start.read(FROM), os.path.join("contents", "ui", "")
    for name in SHARED:
        with open(os.path.join(start.FROM, ui + name), encoding="utf-8") as file:
            out[ui + name] = file.read()
    out[ui + "texts.js"] = start.texts("tb_", "tb_own")
    return out


def write(folder): return start.put(folder, files())


def swap(config, desk, on, worn=None):
    """Puts ours on the bar, or the one of Plasma back. What left is remembered with its settings; returns what ours shows now."""
    found = desk.tasks(on, config["tasks"], None, worn) or {"on": False, "some": False}
    told = found.pop("told", None)
    if told:
        before = config["before"]
        config.change(tasks={"type": told["type"], "was": told["was"], "on": True} if on else {"kept": told.get("kept") or {}}, **({"before": {**before, "layout": start.moved(before["layout"], told)}} if before.get("layout") else {}))
    return found


def clean(key, value):
    """What the page may change: (key, value), or None."""
    return (key, value) if key in SWITCHES and isinstance(value, bool) or key == "sign" and value in SIGNS else None
