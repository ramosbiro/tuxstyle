"""A mode is everything the person chose: the colours of the icons and what changes in the system. None: leave it as it is."""
import re

from . import effects

COLOR = re.compile(r"#[0-9a-f]{6}")
BASES = ("colorful", "light", "dark")
BUTTONS = ("dots", "rings", "lines", "tiles", "solid", "pills", "squares", "gems", "hexes", "glass", "neon")
PLAIN = {"name": "", "base": "colorful", "tint": "", "border": "", "width": 1.7, "folder": "#3daee9", "lines": "", "lines_c": "", "lines_w": None, "accent": "auto", "scheme": "", "curve": None, "bar": None, "menus": None,
         "edge": "", "align": "", "start": "", "thick": None, "size": None, "hide": "", "float": "", "peek": "",
         "paper": "", "title": "", "frame": "", "rim": None, "rest": "", "skin": "", "hem": "", "hem_w": None, "strip": "", "gap": None, "launch": None, "apps": None, "cols": None, "rows": None, "weather": "", "glass": None, "buttons": "", "programs": "",
         "air": None, "title_o": None, "frame_o": None, "rest_o": None, "hem_o": None, "strip_o": None, "icons_o": None, "icons_r": None, "touch": "",
         "tx": "", "tx_o": None, "ts": "", "ts_p": None, "ts_d": None, "ts_s": None, "tg": "", "tg_p": None, "tg_r": None, "te": "", "te_o": None, "te_w": None, "font": "", "font_s": None, "font_b": "", "font_i": "",
         "plate": "", "plate_o": None, "plate_e": "", "plate_w": None, "plate_r": None, "plate_s": None,
         "b_min": "", "b_max": "", "b_close": "", "b_sign": "", "b_size": None, "b_o": None, "b_side": "", "menu_w": None, "menu_h": None,
         "gl_folder": None, "gl_win": None, "gl_start": None, "gl_menu": None, "gl_bar": None, "ctx_o": None,
         "moves": {}, "tuned": {}, "cast": {}}
HAZE = ("gl_folder", "gl_win", "gl_start", "gl_menu", "gl_bar")  # the glass: how much what is behind each one is blurred
PLACES = {"edge": ("bottom", "top", "left", "right"), "align": ("start", "center", "end"), "start": ("start", "center", "end"), "weather": ("start", "side", "end"), "hide": ("no", "on", "windows"), "float": ("yes", "no"), "peek": ("line", "dot", "none"), "buttons": BUTTONS, "b_side": ("left", "right"), "touch": ("on",), "font_b": ("on", "off"), "font_i": ("on", "off"), "programs": ("frame",)}
WERE = {"launch": {"small": 22, "large": 48}}  # until 0.5 they had names
OWN = ("plate", "plate_e", "b_min", "b_max", "b_close", "b_sign", "tx", "ts", "tg", "te")  # the colours of the frame of the programs and of each button of the windows
NUMBERS = (*((key, 0, 100) for key in ("air", "title_o", "frame_o", "rest_o", "hem_o", "strip_o", "icons_o")), *((key, 0, 100) for key in (*HAZE, "ctx_o")), ("icons_r", 0, 200), ("plate_o", 0, 100), ("tx_o", 0, 100), ("ts_p", 0, 100), ("ts_d", 0., 8.), ("ts_s", 0., 8.), ("tg_p", 0, 100), ("tg_r", 1., 14.), ("te_o", 0, 100), ("te_w", .2, 5.), ("font_s", 5., 32.), ("plate_w", .5, 10.), ("plate_r", 0, 28), ("plate_s", 20, 100), ("b_size", 10, 48), ("b_o", 0, 100), ("gap", 0, 60), ("launch", 8, 128), ("apps", 8, 128), ("cols", 2, 12), ("rows", 2, 10), ("lines_w", 1.8, 5.0), ("menu_w", 300, 1600), ("menu_h", 260, 1200))
READY = {"colorful": {}, "dark": {"base": "dark", "border": "auto", "scheme": "dark"}, "light": {"base": "light", "border": "auto", "scheme": "light"}}


def _between(value, low, high):
    return None if type(value) not in (int, float) or value != value else type(low)(min(high, max(low, value)))


def clean(given, name=""):
    """Only what makes sense gets in: it may come from a file of somebody else."""
    given = given if isinstance(given, dict) else {}
    mode = {**PLAIN, "moves": effects.clean(given.get("moves")), "tuned": effects.tuned(given.get("tuned"))}
    if isinstance(given.get("font"), str):  # only a name: it goes to files of settings and of CSS
        mode["font"] = re.sub(r"[^\w \-.&+]", "", given["font"]).strip()[:60]
    mode["cast"] = effects.cast(given.get("cast"), mode["moves"])
    text = given.get("name")
    mode["name"] = " ".join("".join(c if c.isprintable() else " " for c in (text if isinstance(text, str) else name)).split())[:40] or name
    if given.get("base") in BASES:
        mode["base"] = given["base"]
    for key in ("tint", "border", "folder", "lines", "lines_c", "accent", "paper", "title", "frame", "rest", "skin", "hem", "strip", *OWN):
        value = given.get(key)
        if isinstance(value, str) and (COLOR.fullmatch(value.lower()) or key in ("border", "lines_c", "accent", "title", "frame", "paper", "skin", "hem", "strip", *OWN) and value == "auto" or key in ("frame", "rest", "hem", "strip", "plate", "plate_e") and value == "none" or value == "" and key != "folder"):
            mode[key] = value.lower()
    if given.get("scheme") in ("light", "dark"):
        mode["scheme"] = given["scheme"]
    given = {**given, **{key: names[given[key]] for key, names in WERE.items() if isinstance(given.get(key), str) and given[key] in names}}
    if given.get("apps") is None and type(given.get("tray")) in (int, float):  # until 0.7 each part of the bar had its own size
        given["apps"] = given["tray"]
    for key, allowed in PLACES.items():
        if given.get(key) in allowed:
            mode[key] = given[key]
    mode["width"] = _between(given.get("width"), .2, 5.0) or PLAIN["width"]
    for key, low, high in (("curve", 0, 28), ("bar", 0, 100), ("menus", 0, 100), ("thick", 16, 128), ("size", 16, 256), ("glass", 0, 100), ("rim", 1, 8), ("hem_w", 1, 6), *NUMBERS):
        mode[key] = _between(given.get(key), low, high)
    return mode


def main(mode):
    """The colour of a mode, that everything without a colour of its own follows: the details of the line icons, the highlight."""
    return mode["tint"] or (mode["border"] if mode["border"] not in ("", "auto") else "") or mode["folder"]


def highlight(mode):
    """The one for the system, or "" to leave it as it is."""
    return main(mode) if mode["accent"] == "auto" else mode["accent"]


def words(mode):
    """How the writing looks: its colour, and what overlays.shader() takes."""
    own, value = main(mode), lambda key, plain: plain if mode[key] is None else mode[key]
    colour = {key: own if mode[key] == "auto" else mode[key] for key in ("tx", "ts", "tg", "te")}
    look = {**({"text": mode["tx_o"]} if value("tx_o", 100) < 100 else {}), **({"shadow": (colour["ts"], value("ts_p", 70), value("ts_d", 1.5), value("ts_s", 2))} if colour["ts"] else {}),
            **({"glow": (colour["tg"], value("tg_p", 70), value("tg_r", 5))} if colour["tg"] else {}), **({"edge": (colour["te"], value("te_o", 100), value("te_w", 1))} if colour["te"] else {})}
    return colour["tx"], look


def own_buttons(mode):
    """The colours chosen for each button of the windows and for the signs on them, only the ones that were chosen."""
    return {kind: main(mode) if mode[key] == "auto" else mode[key] for kind, key in (("minimize", "b_min"), ("maximize", "b_max"), ("restore", "b_max"), ("close", "b_close"), ("sign", "b_sign")) if mode[key]}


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
