"""A mode is everything the person chose: the colours of the icons and what changes in the system. None: leave it as it is."""
import re

COLOR = re.compile(r"#[0-9a-f]{6}")
BASES = ("colorful", "light", "dark")
PLAIN = {"name": "", "base": "colorful", "tint": "", "border": "", "width": 1.7, "folder": "#3daee9", "lines": "", "accent": "auto", "scheme": "", "curve": None, "bar": None, "menus": None}
READY = {"colorful": {}, "dark": {"base": "dark", "border": "auto", "scheme": "dark"}, "light": {"base": "light", "border": "auto", "scheme": "light"}}


def _between(value, low, high):
    return None if type(value) not in (int, float) or value != value else type(low)(min(high, max(low, value)))


def clean(given, name=""):
    """Only what makes sense gets in: it may come from a file of somebody else."""
    given = given if isinstance(given, dict) else {}
    mode = dict(PLAIN)
    text = given.get("name")
    mode["name"] = " ".join("".join(c if c.isprintable() else " " for c in (text if isinstance(text, str) else name)).split())[:40] or name
    if given.get("base") in BASES:
        mode["base"] = given["base"]
    for key in ("tint", "border", "folder", "lines", "accent"):
        value = given.get(key)
        if isinstance(value, str) and (COLOR.fullmatch(value.lower()) or key in ("border", "accent") and value == "auto" or value == "" and key != "folder"):
            mode[key] = value.lower()
    if given.get("scheme") in ("light", "dark"):
        mode["scheme"] = given["scheme"]
    mode["width"] = _between(given.get("width"), .6, 3.0) or PLAIN["width"]
    for key, low, high in (("curve", 0, 28), ("bar", 0, 100), ("menus", 20, 100)):
        mode[key] = _between(given.get(key), low, high)
    return mode


def main(mode):
    """The colour of a mode, that everything without a colour of its own follows: the details of the line icons, the highlight."""
    return mode["tint"] or (mode["border"] if mode["border"] not in ("", "auto") else "") or mode["folder"]


def highlight(mode):
    """The one for the system, or "" to leave it as it is."""
    return main(mode) if mode["accent"] == "auto" else mode["accent"]
