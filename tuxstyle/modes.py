"""A mode is everything the person chose: the colours of the icons and what changes in the system. None: leave it as it is."""
import re

from . import effects

COLOR = re.compile(r"#[0-9a-f]{6}")
BASES = ("colorful", "light", "dark")
PLAIN = {"name": "", "base": "colorful", "tint": "", "border": "", "width": 1.7, "folder": "#3daee9", "lines": "", "accent": "auto", "scheme": "", "curve": None, "bar": None, "menus": None,
         "edge": "", "align": "", "start": "", "thick": None, "size": None,
         "paper": "", "title": "", "frame": "", "rim": None, "rest": "", "skin": "", "hem": "", "hem_w": None, "strip": "", "tray": "", "launch": "", "clock": None, "glass": None, "buttons": "", "programs": "", "moves": {}}
PLACES = {"edge": ("bottom", "top", "left", "right"), "align": ("start", "center"), "start": ("start", "center"), "buttons": ("dots", "lines", "tiles"), "programs": ("frame",), "tray": ("small", "large"), "launch": ("small", "large")}
READY = {"colorful": {}, "dark": {"base": "dark", "border": "auto", "scheme": "dark"}, "light": {"base": "light", "border": "auto", "scheme": "light"}}


def _between(value, low, high):
    return None if type(value) not in (int, float) or value != value else type(low)(min(high, max(low, value)))


def clean(given, name=""):
    """Only what makes sense gets in: it may come from a file of somebody else."""
    given = given if isinstance(given, dict) else {}
    mode = {**PLAIN, "moves": effects.clean(given.get("moves"))}
    text = given.get("name")
    mode["name"] = " ".join("".join(c if c.isprintable() else " " for c in (text if isinstance(text, str) else name)).split())[:40] or name
    if given.get("base") in BASES:
        mode["base"] = given["base"]
    for key in ("tint", "border", "folder", "lines", "accent", "paper", "title", "frame", "rest", "skin", "hem", "strip"):
        value = given.get(key)
        if isinstance(value, str) and (COLOR.fullmatch(value.lower()) or key in ("border", "accent", "title", "frame", "paper", "skin", "hem", "strip") and value == "auto" or key in ("frame", "rest", "hem", "strip") and value == "none" or value == "" and key != "folder"):
            mode[key] = value.lower()
    if given.get("scheme") in ("light", "dark"):
        mode["scheme"] = given["scheme"]
    for key, allowed in PLACES.items():
        if given.get(key) in allowed:
            mode[key] = given[key]
    mode["width"] = _between(given.get("width"), .6, 3.0) or PLAIN["width"]
    for key, low, high in (("curve", 0, 28), ("bar", 0, 100), ("menus", 20, 100), ("thick", 24, 96), ("size", 32, 128), ("glass", 40, 100), ("rim", 1, 8), ("hem_w", 1, 6), ("clock", 6, 28)):
        mode[key] = _between(given.get(key), low, high)
    return mode


def main(mode):
    """The colour of a mode, that everything without a colour of its own follows: the details of the line icons, the highlight."""
    return mode["tint"] or (mode["border"] if mode["border"] not in ("", "auto") else "") or mode["folder"]


def highlight(mode):
    """The one for the system, or "" to leave it as it is."""
    return main(mode) if mode["accent"] == "auto" else mode["accent"]


def windows(mode):
    """The colours of the windows, already known: "auto" is made from the colour of the mode."""
    colour, light = main(mode), mode["scheme"] == "light" or not mode["scheme"] and mode["base"] == "light"
    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    base, part = ((255, 255, 255), .13) if light else ((8, 9, 11), .16)
    soft = "#%02x%02x%02x" % tuple(round(x + (y - x) * part) for x, y in zip(base, (r, g, b)))
    return {"paper": soft if mode["paper"] == "auto" else mode["paper"], "title": colour if mode["title"] == "auto" else mode["title"], "frame": colour if mode["frame"] == "auto" else mode["frame"], "rest": mode["rest"]}


def menus(mode):
    """The same for the start menu, the other menus and the bar: their colour, the border of the menus and the one of the bar."""
    colour, soft = main(mode), windows({**mode, "paper": "auto"})["paper"]
    return {"skin": soft if mode["skin"] == "auto" else mode["skin"], "hem": colour if mode["hem"] == "auto" else mode["hem"], "strip": colour if mode["strip"] == "auto" else mode["strip"]}
