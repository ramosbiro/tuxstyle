"""What is on the bar and beside the clock, one by one: always on the bar, only in the popup of the arrow, or nowhere. Plasma itself
only manages what is inside its notification area; a widget that is loose on the bar stays there whatever is chosen. Here both are one list."""
import json

from . import layout, sizes

HOLD = ("extra", "hidden", "shown", "disabled", "all", "away")
OWN = """
const plain = (w, key) => { w.currentConfigGroup = ["General"]; const v = w.readConfig(key); return Array.isArray(v) ? v.map(String) : String(v ?? "").split(",").filter(Boolean); };
const helper = bar && bar.widgets().find(isHelper), tray = bar && trays(bar)[0];
"""
HAVE = layout.HELP + 'print(panels().some(p => p.widgets().some(isHelper)) ? "yes" : "no");'
ASK = layout.HELP + OWN + f"""
const one = helper || bar && bar.addWidget("{sizes.NAME}");
if (one) {{ const next = (Number(get(one, "asks")) || 0) % 1000 + 1; put(one, "asks", next); print(next); }}
"""
READ = layout.HELP + OWN + """
if (helper) print(JSON.stringify({ seen: get(helper, "seen"), tray: tray ? tray.id : 0, extra: tray ? plain(tray, "extraItems") : [], hidden: tray ? plain(tray, "hiddenItems") : [], shown: tray ? plain(tray, "shownItems") : [],
  disabled: tray ? plain(tray, "disabledStatusNotifiers") : [], all: tray ? get(tray, "showAllItems") === "true" : false, away: plain(helper, "away") }));
"""
PUT = layout.HELP + OWN + """
if (tray) for (const [key, value] of [["extraItems", M.extra], ["hiddenItems", M.hidden], ["shownItems", M.shown], ["disabledStatusNotifiers", M.disabled], ["showAllItems", M.all]]) if (String(value) !== get(tray, key)) put(tray, key, value);
if (helper) put(helper, "away", M.away);
"""
# The start menu, the programs and what only takes room are not chosen here; what shows the desktop has its own place.
FIXED = ("panelspacer", "marginsseparator", "systemtray", "showdesktop", "minimizeall", "taskmanager", "icontasks", "kickoff", "kicker", "kickerdash", "startmenu", "appmenu", sizes.NAME)


def read(text, number):
    """What Plasma told, or None while it is still the answer to an older question."""
    try:
        found = json.loads(text)
        seen = json.loads(found.pop("seen") or "{}")
    except (ValueError, AttributeError, KeyError, TypeError):
        return None
    if not number or str(seen.get("asks")) != number:
        return None
    found["beside"] = {one[0]: one for one in seen["beside"]}
    found["bar"] = {one[0]: one for one in reversed(seen["bar"]) if not any(word in one[0].lower() for word in FIXED)}
    return found


def kept(found): return {key: found[key] for key in HOLD}


def _applet(found, name): return name in found["beside"] and found["beside"][name][3] == "Plasmoid"


def state(found, name):
    if name in found["bar"] and name not in found["away"]:
        return "bar"
    if name not in found["beside"] and name not in found["disabled"] or (name not in found["extra"] if _applet(found, name) else name in found["disabled"]):
        return "off"
    return "bar" if found["all"] or name in found["shown"] else "popup" if name in found["hidden"] else "auto"


def can(found, name):
    beside = name in found["beside"] or name in found["disabled"]
    return [*(("auto",) if beside and name not in found["bar"] else ()), "bar", *(("popup",) if beside else ()), "off"]


def change(found, name, how):
    """Changes what was found; False when it makes no sense."""
    if not isinstance(name, str) or name not in {*found["bar"], *found["beside"], *found["disabled"]} or how not in can(found, name):
        return False
    if found["all"]:  # "always show all" and something in the popup do not go together: the others stay where they are
        found["shown"], found["all"] = list(dict.fromkeys([*found["shown"], *(one for one in found["beside"] if state(found, one) == "bar" and one not in found["bar"])])), False
    loose, applet = name in found["bar"], _applet(found, name)

    def put(key, yes):
        found[key] = [one for one in found[key] if one != name] + ([name] if yes else [])
    if loose:
        put("away", how != "bar")
    if name not in found["beside"] and name not in found["disabled"]:
        return True
    there = how != "off" if not loose or how != "bar" else state({**found, "away": [*found["away"], name]}, name) != "off"  # its copy beside the clock only leaves the bar
    if applet:
        if there != (name in found["extra"]):
            put("extra", there)
    else:
        put("disabled", not there)
    put("shown", how == "bar" and not loose)
    put("hidden", how == "popup" or loose and how == "bar" and there)
    return True


def rows(found):
    """For the page: [name, title, icon, state, what can be chosen], what is on the bar first."""
    names = [*found["bar"], *(one for one in found["beside"] if one not in found["bar"])]
    names += [one for one in found["disabled"] if one not in names]  # a program that is not open now

    def told(one, at): return next((where[one][at] for where in (found["beside"], found["bar"]) if one in where and where[one][at]), "")
    out = [[one, told(one, 1) or one, told(one, 2), state(found, one), can(found, one)] for one in names]
    return sorted(out, key=lambda one: (("bar", "auto", "popup", "off").index(one[3]), one[1].lower()))


def button(config, desk, name, on):
    """One button, from the bar itself: shown on it, or behind the arrow beside the clock, or only hidden when it cannot be there."""
    found = desk.corner()
    if not found:
        return False
    choices = can(found, name) if name in {*found["bar"], *found["beside"], *found["disabled"]} else []
    how = "bar" if on else "popup" if "popup" in choices else "off"
    if how not in choices:
        return False
    if not config["corner"]:
        config.change(corner=found["was"])
    return bool(desk.corner((name, how)))
