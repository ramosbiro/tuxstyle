"""The start menu of our own, for Plasma: favorites with groups that open over it, all the programs by letter, and options drawn by us.
The files are in the folder `start`; here they are put in the place of the user, and the one of Plasma gives its place on the bar to it."""
import hashlib
import json
import os
import shutil

from . import i18n, icons, layout

NAME = "io.github.ramosbiro.tuxstyle.startmenu"
FROM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "start")
SWITCHES = ("side", "liked", "programs", "places", "narrow", "recent", "person", "power", "named")
PAGES = ("liked", "programs", "places")
ONES = {"first": PAGES, "ground": ("bar", "popup"), "column": ("left", "right"), "rail": ("bottom", "left", "right")}   # the first is the one of who never changed it
SIZES = {"space": (0, 24, 4), "across": (104, 420, 176)}
OWN = layout.HELP + f"""
const ours = [], plain = []; panels().forEach(p => p.widgets().forEach(w => {{ if (w.type === "{NAME}") ours.push([p, w]); else if (isStart(w)) plain.push([p, w]); }}));
const kept = (w, keys) => {{ const out = {{}}; for (const key of keys) {{ const v = get(w, key); if (v !== "" && v !== "undefined" && v !== "null") out[key] = v; }} return out; }};
"""
READ = OWN + f"""
const w = ours.length ? ours[0][1] : null;
const now = {{ on: !!w, some: ours.length + plain.length > 0 }};
if (w) {{ for (const [key, all] of Object.entries({json.dumps(ONES)})) now[key] = all.includes(get(w, key)) ? get(w, key) : all[0];
  for (const key of {json.dumps(SWITCHES)}) now[key] = (get(w, key) || String(!["narrow", "named"].includes(key))) === "true";
  for (const [key, [,, plain]] of Object.entries({json.dumps(SIZES)})) {{ const size = parseInt(get(w, key)); now[key] = isNaN(size) ? plain : size; }} }}  // Plasma answers nothing for what was never changed
print(JSON.stringify(now));
"""
# What the person chose in ours: it is kept while the one of the system is there.
OWNED = (*SWITCHES, *ONES, *SIZES, "powers", "pin")
# The one of Plasma is remembered by its name and its settings, and comes back to the same place.
SWAP = OWN + f"""
const KEEP = ["icon", "menuLabel", "applicationsDisplay", "favoritesDisplay", "compactMode", "alphaSort", "paneSwap", "primaryActions", "showActionButtonCaptions", "systemFavorites", "favoritesPortedToKAstats", "switchCategoryOnHover", "sideBarWidth", "sideBarIconsOnly", "highlightNewlyInstalledApps"];
let told = null;
if (M.on && !ours.length && plain.length) {{
  const [p, old] = plain[0], all = inOrder(p), at = all.findIndex(w => w.id === old.id), was = {{}};
  for (const key of KEEP) {{ const v = get(old, key); if (v !== "" && v !== "undefined" && v !== "null") was[key] = v; }}
  const one = p.addWidget("{NAME}");
  if (one) {{
    told = {{ type: old.type, from: old.id, to: one.id, shelf: M.shelf || "", was }};
    if (was.icon) put(one, "icon", was.icon);
    put(one, "legacy", String(old.id)); if (M.shelf) put(one, "shelf", M.shelf);
    for (const [key, value] of Object.entries(M.kept || {{}})) put(one, key, value === "true" ? true : value === "false" ? false : /^\\d+$/.test(value) ? Number(value) : value);
    for (const [key, value] of Object.entries(M.set || {{}})) put(one, key, value);
    all[at] = one; old.remove(); place(all);
  }}
}} else if (!M.on && ours.length) {{
  const [p, old] = ours[0], all = inOrder(p), at = all.findIndex(w => w.id === old.id), type = M.type && knownWidgetTypes.includes(M.type) ? M.type : "org.kde.plasma.kickoff";
  const one = p.addWidget(type);
  if (one) {{ told = {{ shelf: get(old, "shelf"), from: old.id, to: one.id, kept: kept(old, {json.dumps(OWNED)}) }}; for (const [key, value] of Object.entries(M.was || {{}})) put(one, key, value === "true" ? true : value === "false" ? false : value); all[at] = one; old.remove(); place(all); }}
}}
print(JSON.stringify(told));
"""
SET = OWN + """
ours.forEach(([, w]) => { for (const [key, value] of Object.entries(M)) if (get(w, key) !== String(value)) put(w, key, value); });
"""


def texts(mark, apart):
    """The words of a widget of ours: the ones that begin with `mark`, but not the ones that only the window uses."""
    out = {}
    for language in i18n.available():
        with open(os.path.join(os.path.dirname(i18n.__file__), language + ".json"), encoding="utf-8") as file:
            out[language] = {key[3:]: value for key, value in json.load(file).items() if key.startswith(mark) and not key.startswith(apart)}
    return (".pragma library\nconst all = " + json.dumps(out, ensure_ascii=False, indent=0) + ";\n"
            "function of(name) { return all[name] || all[name.split(/[_-]/)[0]] || Object.entries(all).find(([key]) => key.split('_')[0] === name.split(/[_-]/)[0])?.[1] || all.en; }\n")


def drawings():
    """One name for each drawing of ours, the shortest one that the themes have."""
    found, lines = {}, icons.tables()[0]["lines"]
    for name, drawing in lines.items():
        plain = name.removesuffix("-symbolic")
        if name != plain and plain in lines or name != name.lower() or name.startswith("action-"):
            continue
        if drawing not in found or len(name) < len(found[drawing]):
            found[drawing] = name
    return sorted(set(found.values()))


def read(where):
    """{where: what} of a folder of ours."""
    out = {}
    for folder, _folders, names in os.walk(where):
        for name in names:
            with open(os.path.join(folder, name), encoding="utf-8") as file:
                out[os.path.relpath(os.path.join(folder, name), where)] = file.read()
    return out


def files():
    """{where: what} of the whole widget."""
    out, ui = read(FROM), os.path.join("contents", "ui", "")
    out[ui + "texts.js"] = texts("st_", "st_own")
    out[ui + "icons.js"] = ".pragma library\nconst all = " + json.dumps(drawings()) + ";\n"
    return out


def write(folder): return put(folder, files())


def put(folder, made):
    """Whether something changed on the disk: then Plasma has to read it again."""
    code = hashlib.sha256(json.dumps(made, sort_keys=True).encode()).hexdigest()
    try:
        with open(os.path.join(folder, "made"), encoding="utf-8") as file:
            if file.read() == code:
                return False
    except OSError:
        pass
    shutil.rmtree(folder, ignore_errors=True)
    for name, text in {**made, "made": code}.items():
        place = os.path.join(folder, name)
        os.makedirs(os.path.dirname(place), exist_ok=True)
        with open(place, "w", encoding="utf-8") as file:
            file.write(text)
    return True


def look(mode, edge, paper):
    """What the mode gives to what opens over the menu: the same curve and the same line."""
    width = mode["hem_w"] if mode["hem_w"] is not None else 1
    return json.dumps({"curve": mode["curve"] if mode["curve"] is not None else 12, "edge": edge or "", "edge_w": 0 if mode["hem"] == "none" else width, "paper": paper or "",
                       "under": .8 if mode["menus"] is None else mode["menus"] / 100, **({} if mode["bar"] is None else {"bar": mode["bar"] / 100})})


def sizes(mode):
    return {"launch": mode["launch"] or 0, "cols": mode["cols"] or 0, "rows": mode["rows"] or 0, "wide": mode["menu_w"] or 0, "high": mode["menu_h"] or 0}


def moved(text, told):
    """What is remembered of the bar as it was, with the menu that is there now in the place of the one that left."""
    try:
        was = json.loads(text)
        for rows in ((was.get("bar") or {}).get("order") or [], was.get("launch") or [], (was.get("bar") or {}).get("fill") or []):
            for row in rows:
                if row[0] == told["from"]:
                    row[0] = told["to"]
        return json.dumps(was)
    except (ValueError, TypeError, KeyError, AttributeError):
        return text


def swap(config, desk, on, worn=None):
    """Puts ours on the bar, or the one of Plasma back. What left is remembered with its settings; returns what the menu shows now."""
    found = desk.start(on, config["start"], None, worn) or {"on": False, "some": False}
    told = found.pop("told", None)
    if told:
        before = config["before"]
        config.change(start={"type": told["type"], "was": told["was"], "shelf": told["shelf"], "on": True} if on else {"shelf": told["shelf"], "kept": told.get("kept") or {}},
                      **({"before": {**before, "layout": moved(before["layout"], told)}} if before.get("layout") else {}))
    return found


def clean(key, value):
    """What the page may change: (key, value), or None."""
    if key in SWITCHES and isinstance(value, bool) or key in ONES and value in ONES[key] or key in SIZES and type(value) is int and SIZES[key][0] <= value <= SIZES[key][1]:
        return key, value
    return None
