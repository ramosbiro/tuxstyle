"""The icons of the programs that have their own: the logo stays the one of the maker, inside a frame of the mode, so that they
all sit together. Nothing is taken from the program: it is read from the icons already installed in this computer."""
import base64
import glob
import json
import os
import re

from gi.repository import GLib

SIDE, NAME = 144, re.compile(r"[A-Za-z0-9][\w.+-]*")


def _homes(): return [GLib.get_user_data_dir(), *GLib.get_system_data_dirs(), "/var/lib/flatpak/exports/share", os.path.join(GLib.get_user_data_dir(), "flatpak", "exports", "share")]


def _entries():
    """(name of the file, what is written in it) of each program of this computer, the ones of the user first."""
    for home in dict.fromkeys(_homes()):
        base = os.path.join(home, "applications")
        for path in glob.glob(os.path.join(glob.escape(base), "**", "*.desktop"), recursive=True):
            try:
                with open(path, encoding="utf-8", errors="replace") as file:
                    yield os.path.relpath(path, base).replace(os.sep, "-")[:-8], file.read(1 << 16).split("\n[Desktop Action")[0]
            except OSError:
                continue


def _wanted(known):
    """The names of icon that the programs of this computer ask for and that have no drawing of ours."""
    found = set()
    for _name, entry in _entries():
        icon = re.search(r"^Icon=(.+)$", entry, re.M)
        if icon and NAME.fullmatch(icon[1].strip()) and icon[1].strip() not in known and not re.search(r"^NoDisplay=true", entry, re.M):
            found.add(icon[1].strip())
    return sorted(found)


def where(theme):
    """JSON, for the bar, that only knows the program: its icon, where the two have not the same name, the folder of the theme, and the file of what is not in it."""
    found = {}
    for name, entry in _entries():
        icon = re.search(r"^Icon=(.+)$", entry, re.M)
        if icon and icon[1].strip():
            found.setdefault(name.lower(), (name, icon[1].strip()))
    files = _files({icon for _name, icon in found.values() if not os.path.exists(os.path.join(theme, "apps", icon + ".svg"))})
    return json.dumps({"theme": theme, "apps": {key: icon for key, (name, icon) in found.items() if icon != name}, "files": files})


def _files(names):
    """The best file for each name: a drawing, or the largest picture."""
    best = {}
    for home in dict.fromkeys(_homes()):
        for path in glob.glob(os.path.join(glob.escape(home), "icons", "hicolor", "*", "apps", "*.*")) + glob.glob(os.path.join(glob.escape(home), "pixmaps", "*.*")):
            name, kind = os.path.splitext(os.path.basename(path))
            if name not in names or kind not in (".svg", ".png", ".xpm"):
                continue
            size = re.search(r"/(\d+)x\d+(@2x?)?/", path)
            score = 1000 if kind == ".svg" else min(int(size[1]), 512) if size else 40
            if score > best.get(name, (0, ""))[0]:
                best[name] = (score, path)
    return {name: path for name, (_score, path) in best.items()}


def _picture(path):
    if os.path.getsize(path) > 1 << 22:
        return None
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf
    done, data = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, SIDE, SIDE, True).save_to_bufferv("png", [], [])
    return base64.b64encode(data).decode() if done else None


def logos(known):
    """{name of icon: picture}. A program whose icon cannot be read keeps the one it has."""
    found = {}
    for name, path in _files(set(_wanted(known))).items():
        try:
            picture = _picture(path)
        except (GLib.Error, OSError, ImportError, ValueError):
            continue
        if picture:
            found[name] = picture
    return found


def framed(frame, picture, side=36):
    """frame: the dressed frame, an SVG of 64."""
    image = f'<image x="{32 - side / 2:g}" y="{32 - side / 2:g}" width="{side:g}" height="{side:g}" preserveAspectRatio="xMidYMid meet" xlink:href="data:image/png;base64,{picture}"/>'
    return frame.replace("<svg ", '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ', 1).replace("</svg>", image + "</svg>")
