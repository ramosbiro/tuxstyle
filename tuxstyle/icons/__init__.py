"""The icon theme: every drawing comes out of here, in the colours of a mode. Nothing is read from other themes."""
import functools
import json
import os
import shutil

from . import pieces, programs
from ..modes import main
from .dress import dress, faint
from .pieces import shade
from .corners import rounded

HERE = os.path.dirname(os.path.realpath(__file__))
HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
BACK = 'M4 24V18A10 10 0 0 1 14 8H22.6C25.4 8 27.4 8.9 29.2 10.8L30.6 12.2C32 13.6 33.6 14.4 36 14.4H50A10 10 0 0 1 60 24.4V44A12 12 0 0 1 48 56H16A12 12 0 0 1 4 44Z'
# the notch of the front is the one of the back mirrored: the same curve, low on the left and rising to the right
FRONT = 'M4 37.4A12 12 0 0 1 16 25.4H22.6C25.4 25.4 27.4 24.5 29.2 22.6L30.6 21.2C32 19.8 33.6 19 36 19H48A12 12 0 0 1 60 31V44A12 12 0 0 1 48 56H16A12 12 0 0 1 4 44Z'
SHINE = 'M8 29A11.4 11.4 0 0 1 16 26H22.6C25.6 26 27.7 25 29.6 23L31 21.6C32.3 20.3 33.8 19.6 36 19.6H48A11.4 11.4 0 0 1 57 24.2'
FOLDER = "#3daee9"
# the piece shown for each thing in the preview of the window
SHOWN = ("folder", "folder-documents", "folder-pictures", "user-trash", "x-office-document", "x-office-spreadsheet", "x-office-presentation", "application-pdf",
         "audio-x-generic", "video-x-generic", "image-x-generic", "application-zip", "text-plain", "text-html", "drive-harddisk", "drive-removable-media",
         "preferences-system", "utilities-terminal", "plasmadiscover", "accessories-calculator", "spectacle", "kdeconnect", "input-gamepad", "printer")

LINES = ("palette", "folder", "device-desktop", "menu-2", "layout-dashboard", "folder-open", "copy", "clipboard", "trash", "cut", "edit", "settings", "plus", "file-import", "external-link", "info-circle", "search", "power", "check", "wifi",
         "volume", "battery-3", "device-floppy", "x", "refresh", "chevron-down", "chevron-up", "chevron-left", "adjustments-horizontal", "arrow-back-up", "arrow-forward-up", "player-play", "arrows-exchange", "repeat", "arrows-shuffle",
         "bookmark", "layout-grid", "terminal-2", "activity", "typography", "language", "keyboard", "history", "code", "bug", "world")


@functools.lru_cache(maxsize=1)
def tables():
    found = []
    for name in ("names", "glyphs"):
        with open(os.path.join(HERE, name + ".json"), encoding="utf-8") as file:
            found.append(json.load(file))
    return found


def _mark(glyph, x, y, side, width=2):
    paths = "".join(f'<path d="{d}"/>' for d in tables()[1]["marks"][glyph])
    return f'<g transform="translate({x - side / 2:g} {y - side / 2:g}) scale({side / 24:g})" fill="none" stroke="#fff" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{paths}</g>'


def _gradients(colour):
    return (f'<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{shade(colour, 1.16)}"/><stop offset="1" stop-color="{shade(colour, .93)}"/></linearGradient>'
            '<linearGradient id="b" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff" stop-opacity=".34"/>'
            '<stop offset=".75" stop-color="#fff" stop-opacity=".34"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>')


def folder(colour, mark=None):
    return (HEAD + _gradients(colour) + f'<path d="{BACK}" fill="{shade(colour, .62)}"/><path d="{FRONT}" fill="url(#f)"/><path d="{SHINE}" fill="none" stroke="url(#b)" stroke-width="1.1"/>'
            + (_mark(mark, 32, 40.5, 24) if mark else "") + "</svg>")


def disk(colour, mark=None):
    return (HEAD + _gradients(colour) + f'<path d="M18 10H46A10 10 0 0 1 55.6 17.2L60 33V42A12 12 0 0 1 48 54H16A12 12 0 0 1 4 42V33L8.4 17.2A10 10 0 0 1 18 10Z" fill="{shade(colour, .62)}"/>'
            '<rect x="4" y="31" width="56" height="23" rx="11.5" fill="url(#f)"/><circle cx="48.5" cy="42.5" r="2.6" fill="#7dffb0"/><path d="M15 42.5H30" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="2.6" stroke-linecap="round"/>'
            + (_mark(mark, 32, 20.8, 15, 2.4) if mark else "") + "</svg>")


def trash(full):
    c = "#8d99a6"
    inside = ('<path d="M20 18L25 7.5A3 3 0 0 1 29 6L37 9.5V18Z" fill="#fff"/><path d="M34 18V9A3 3 0 0 1 37 6H43A3 3 0 0 1 46 9V18Z" fill="#cfd8e0"/>' if full
              else f'<path d="M24 14V11A5 5 0 0 1 29 6H35A5 5 0 0 1 40 11V14" fill="none" stroke="{shade(c, .75)}" stroke-width="4"/>')
    return (HEAD + _gradients(c) + inside + f'<path d="M12 18H52L49.3 49.9A11 11 0 0 1 38.3 60H25.7A11 11 0 0 1 14.7 49.9Z" fill="url(#f)"/><rect x="7" y="13" width="50" height="9" rx="4.5" fill="{shade(c, .62)}"/>'
            '<path d="M25 31L26 49M39 31L38 49M32 31V49" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="3" stroke-linecap="round"/></svg>')


def draw(what, main=FOLDER):
    """what: one entry of names.json, such as ["piece", "terminal"]."""
    kind, *rest = what
    if kind == "piece":
        return getattr(pieces, rest[0])().svg()
    if kind == "trash":
        return trash(rest[0])
    return {"folder": folder, "disk": disk}[kind](main if rest[0] == "main" else rest[0], rest[1])


def line(glyph, text="#fcfcfc", detail=FOLDER, colour="", width=None, size=None):
    """Two colours: the one of the text, that the desktop changes with its scheme, or another one, and the one of the mode.
    width: of the lines, that are 1.8 as they are drawn. size: a part of 100."""
    parts = tables()[1]["lines"][glyph]
    more = (width or 1.8) - 1.8
    fat = lambda ink: f' stroke="{ink}" stroke-width="{more:g}" stroke-linejoin="round"' if more > .01 else ""  # noqa: E731
    first = f'fill="{colour}"{fat(colour)}' if colour else f'class="ColorScheme-Text" fill="currentColor"{fat("currentColor")}'
    inside = f'<path {first} d="{parts[0]}"/>' + (f'<path fill="{detail}"{fat(detail)} d="{parts[1]}"/>' if len(parts) > 1 else "")
    if size and size != 100:
        inside = f'<g transform="translate({12 - 12 * size / 100:g} {12 - 12 * size / 100:g}) scale({size / 100:g})">{inside}</g>'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24"><defs><style type="text/css" id="current-color-scheme">'
            f'.ColorScheme-Text{{color:{text};}}</style></defs>{inside}</svg>')


def _plate(mode):
    return min(28, round(17 * (100 if mode["icons_r"] is None else mode["icons_r"]) / 100, 2))


def frame(mode):
    """The frame of the icons of programs: light, dark or in the colour of the mode, or as the person wants it."""
    if mode["plate"] or mode["plate_e"] or any(mode[key] is not None for key in ("plate_o", "plate_w", "plate_r")):
        own = main(mode)
        ground = {"none": "", "auto": own, "": {"dark": shade(own, .24), "light": shade(own, 1.75)}.get(mode["base"], mode["tint"] or "#dfe6ee")}.get(mode["plate"], mode["plate"])
        edge = {"none": "", "auto": own, "": own if mode["border"] == "auto" else mode["border"]}.get(mode["plate_e"], mode["plate_e"])
        wide, r = (mode["plate_w"] or mode["width"]) if edge else 0, _plate(mode) if mode["plate_r"] is None else mode["plate_r"]
        return (f'{HEAD}<rect x="{4 + wide / 2:g}" y="{4 + wide / 2:g}" width="{56 - wide:g}" height="{56 - wide:g}" rx="{max(0, r - wide / 2):g}" fill="{ground or "none"}" fill-opacity="{(100 if mode["plate_o"] is None else mode["plate_o"]) / 100:g}"'
                + (f' stroke="{edge}" stroke-width="{wide:g}"' if edge else "") + "/></svg>")
    colour = mode["tint"] or {"colorful": "#dfe6ee"}.get(mode["base"], mode["folder"])
    return dress(HEAD + _gradients(colour) + '<rect x="4" y="4" width="56" height="56" rx="' + f'{_plate(mode):g}' + '" fill="url(#f)"/></svg>', mode["base"], mode["tint"] or None, mode["border"] or None, mode["width"])


def dressed(what, mode):
    return faint(dress(rounded(draw(what, mode["folder"]), mode["icons_r"]), mode["base"], mode["tint"] or None, mode["border"] or None, mode["width"]), mode["icons_o"])


def entry(name):
    names = tables()[0]
    return names["apps"].get(name) or names["files"][name]


def drawings():
    """Every drawing, not dressed yet, for the preview, that dresses them itself: [[id, svg, whether the colour of the folders is
    in it]], the ones people know first."""
    names, found = tables()[0], {}
    for what in [entry(name) for name in SHOWN] + sorted((what for kind in ("apps", "files") for what in names[kind].values()), key=lambda w: (w[0] == "folder", json.dumps(w))):
        found.setdefault(json.dumps(what), what)
    return [["-".join(str(part) for part in what if part is not None), draw(what), what[1] == "main"] for what in found.values()]


def glyphs():
    """The line icons that the preview and the window use."""
    lines = tables()[1]["lines"]
    return {**{name: lines[name] for name in LINES}, "sparkles": ["M9 4.5Q9.9 12.1 17.500 13Q9.900 13.900 9 21.50Q8.100 13.900 .500 13Q8.100 12.100 9 4.500Z", "M18 1.50Q18.500 5.500 22.500 6Q18.500 6.500 18 10.50Q17.500 6.500 13.500 6Q17.500 5.500 18 1.500Z"]}


def write(folder_path, mode, light=False):
    """The whole theme, next to its final place first: nobody ever sees half of it."""
    fresh = folder_path + ".new"
    shutil.rmtree(fresh, ignore_errors=True)
    names, done = tables()[0], {}
    for kind in ("apps", "files", "lines"):
        os.makedirs(os.path.join(fresh, kind))
        for name, what in names[kind].items():
            key = json.dumps(what)
            if key not in done:
                done[key] = line(what, "#232629" if light else "#fcfcfc", mode["lines"] or main(mode), main(mode) if mode["lines_c"] == "auto" else mode["lines_c"], mode["lines_w"]) if kind == "lines" else dressed(what, mode)
            with open(os.path.join(fresh, kind, name + ".svg"), "w", encoding="utf-8") as file:
                file.write(done[key])
    os.makedirs(os.path.join(fresh, "symbols"))  # asked for by their name, the line icons stay line icons, however large
    for name in names["lines"]:
        plain = name.removesuffix("-symbolic") + "-symbolic"
        if name == plain or plain not in names["lines"]:
            os.symlink(os.path.join("..", "lines", name + ".svg"), os.path.join(fresh, "symbols", plain + ".svg"))
    if mode["programs"]:
        around = frame(mode)
        for name, picture in programs.logos({*names["apps"], *names["files"]}).items():
            with open(os.path.join(fresh, "apps", name + ".svg"), "w", encoding="utf-8") as file:
                file.write(faint(programs.framed(around, picture, 56 * (mode["plate_s"] or 64) / 100), mode["icons_o"]))
    first = "breeze,breeze-dark" if light else "breeze-dark,breeze"
    sections = "".join(f"\n[{kind}]\nSize={size}\nMinSize={least}\nMaxSize={most}\nType=Scalable\nContext={context}\n"
                       for kind, size, least, most, context in (("apps", 48, 8, 512, "Applications"), ("lines", 22, 8, 30, "Actions"), ("files", 64, 31, 512, "Places"), ("symbols", 48, 8, 512, "Actions")))
    with open(os.path.join(fresh, "index.theme"), "w", encoding="utf-8") as file:
        file.write(f"[Icon Theme]\nName=TuxStyle: {mode['name']}\nComment=Made by TuxStyle\nInherits={first},Adwaita,hicolor\nExample=folder\nFollowsColorScheme=true\n"
                   "DesktopDefault=48\nToolbarDefault=22\nMainToolbarDefault=22\nSmallDefault=16\nPanelDefault=48\nDialogDefault=32\nDirectories=apps,lines,symbols,files\n" + sections)
    shutil.copy(os.path.join(HERE, "LICENSE-tabler"), os.path.join(fresh, "LICENSE-tabler"))
    shutil.rmtree(folder_path, ignore_errors=True)
    os.replace(fresh, folder_path)
    return sum(len(names[kind]) for kind in names)
