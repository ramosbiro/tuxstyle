"""What changes in the system, for each desktop, always in the folder of the user and always with a way back: the first time,
what was there is noted in `before`, and back() puts it in place again."""
import colorsys
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess

from gi.repository import Gio, GLib

from . import __version__, icons, plasma
from .modes import highlight

ACCENTS = {"blue": "#3584e4", "teal": "#2190a4", "green": "#3a944a", "yellow": "#c88800", "orange": "#ed5b00", "red": "#e62d42", "pink": "#d56199", "purple": "#9141ac", "slate": "#6f8396"}
CORNERS = "kwin4_effect_shapecorners"
PREFIX = "tuxstyle-"


def _run(*words):
    try:
        return subprocess.run(words, capture_output=True, text=True, timeout=40, check=False)
    except (OSError, subprocess.SubprocessError):
        return None


def _tool(*names):
    return next((path for path in map(shutil.which, names) if path), None)


def nearest(colour):
    """GNOME has nine highlight colours: the one with the closest hue."""
    def hls(c):
        return colorsys.rgb_to_hls(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    h, _l, s = hls(colour)
    if s < .15:
        return "slate"
    return min((n for n in ACCENTS if n != "slate"), key=lambda n: min(abs(hls(ACCENTS[n])[0] - h), 1 - abs(hls(ACCENTS[n])[0] - h)))


class Desktop:
    """The common part: the icon theme."""
    name, can = "", ("icons",)

    def __init__(self):
        self.data = GLib.get_user_data_dir()

    def read(self): return {}
    def icons(self, theme): return False
    def scheme(self, light): pass
    def accent(self, colour): pass
    def shape(self, mode, code): pass
    def restore(self, before): pass

    def light(self):
        """Whether the windows are light now."""
        return False

    def apply(self, mode, before):
        """(worked, what was there before the first time)."""
        before = before or {"desktop": self.name, **self.read()}
        if mode["scheme"] and "scheme" in self.can:
            self.scheme(mode["scheme"] == "light")
        light = self.light()
        code = hashlib.sha256((__version__ + json.dumps(mode, sort_keys=True) + str(light)).encode()).hexdigest()[:8]
        theme, home = PREFIX + code, os.path.join(self.data, "icons")
        icons.write(os.path.join(home, theme), mode, light)
        worked = self.icons(theme)
        if highlight(mode) and "accent" in self.can:
            self.accent(highlight(mode))
        if any(mode[key] is not None for key in ("curve", "bar", "menus")) and "curve" in self.can:
            self.shape(mode, code)
        if worked:
            self._sweep(home, theme)
        return worked, before

    @staticmethod
    def _sweep(folder, *keep):
        """The ones of before go, except the last one: programs that are open may still be reading it."""
        old = sorted((p for p in glob.glob(os.path.join(folder, PREFIX + "*")) if os.path.basename(p) not in keep), key=os.path.getmtime)
        for path in old[:-1]:
            shutil.rmtree(path, ignore_errors=True)

    def back(self, before):
        self.restore(before)
        self._sweep(os.path.join(self.data, "icons"))


class Plasma(Desktop):
    name, can = "KDE Plasma", ("icons", "accent", "scheme", "curve", "bar", "menus")

    def __init__(self):
        super().__init__()
        self._readc, self._writec = _tool("kreadconfig6", "kreadconfig5"), _tool("kwriteconfig6", "kwriteconfig5")
        self.styles = os.path.join(self.data, "plasma", "desktoptheme")

    def get(self, file, group, key):
        found = _run(self._readc, "--file", file, "--group", group, "--key", key) if self._readc else None
        return found.stdout.strip("\n") if found else ""

    def set(self, file, group, key, value):
        if self._writec:
            _run(self._writec, "--file", file, "--group", group, "--key", key, *([str(value)] if value not in ("", None) else ["--delete", ""]))

    def corners(self):
        return any(glob.glob(os.path.join(folder, "**", CORNERS + "*"), recursive=True) for folder in glob.glob("/usr/lib*/qt6/plugins/kwin") + glob.glob("/usr/lib/*/qt6/plugins/kwin"))

    def read(self):
        return {"icons": self.get("kdeglobals", "Icons", "Theme"), "scheme": self.get("kdeglobals", "General", "ColorScheme"), "accent": self.get("kdeglobals", "General", "AccentColor"),
                "style": self.get("plasmarc", "Theme", "name"), "size": self.get("kwinrc", "Round-Corners", "Size"), "idle": self.get("kwinrc", "Round-Corners", "InactiveCornerRadius"),
                "menu": self.get("menumodernorc", "Menu", "Curva"), "colours": self._colours()}

    @staticmethod
    def _parts(text):
        """A KDE file in pieces: [(header or "", text)]."""
        found = re.split(r"(?m)^(?=\[)", text)
        return [(part.split("\n", 1)[0] if part.startswith("[") else "", part) for part in found if part]

    def _globals(self):
        try:
            with open(os.path.join(GLib.get_user_config_dir(), "kdeglobals"), encoding="utf-8") as file:
                return file.read()
        except OSError:
            return ""

    @staticmethod
    def _is_colour(header): return header.startswith(("[Colors:", "[ColorEffects:", "[WM]"))

    def _colours(self):
        """The colours in use, letter by letter: a scheme may have been changed by hand, or its file may be gone."""
        return "".join(part.rstrip("\n") + "\n\n" for header, part in self._parts(self._globals()) if self._is_colour(header))

    def _put_colours(self, text):
        rest = "".join(part for header, part in self._parts(self._globals()) if not self._is_colour(header))
        Files._save(os.path.join(GLib.get_user_config_dir(), "kdeglobals"), rest.rstrip("\n") + "\n\n" + text)
        self._say("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", GLib.Variant("(ii)", (0, 0)))

    def _has_scheme(self, name):
        return bool(name) and any(os.path.exists(os.path.join(folder, "color-schemes", name + ".colors")) for folder in (self.data, *GLib.get_system_data_dirs()))

    def light(self):
        colour = self.get("kdeglobals", "Colors:Window", "BackgroundNormal").split(",")
        try:
            return sum(int(c) for c in colour[:3]) > 384
        except ValueError:
            return False

    def icons(self, theme):
        tool = next((p for pattern in ("/usr/libexec", "/usr/lib/*/libexec", "/usr/lib", "/usr/lib/*/libexec/kf6", "/usr/libexec/kf6", "/usr/lib64/libexec") for p in glob.glob(pattern + "/plasma-changeicons")), None)
        if tool:
            _run(tool, theme)
        if self.get("kdeglobals", "Icons", "Theme") != theme:
            self.set("kdeglobals", "Icons", "Theme", theme)
            for group in range(6):  # old programs listen to this, one message for each kind of icon
                self._say("/KIconLoader", "org.kde.KIconLoader", "iconChanged", GLib.Variant("(i)", (group,)))
        return self.get("kdeglobals", "Icons", "Theme") == theme

    @staticmethod
    def _say(path, interface, signal, value):
        try:
            Gio.bus_get_sync(Gio.BusType.SESSION).emit_signal(None, path, interface, signal, value)
        except GLib.Error:
            pass

    def scheme(self, light):
        if light != self.light():
            _run("plasma-apply-colorscheme", "BreezeLight" if light else "BreezeDark")

    def accent(self, colour):
        if self._has_scheme(self.get("kdeglobals", "General", "ColorScheme") or "BreezeLight"):  # without the file, KDE would empty every colour
            _run("plasma-apply-colorscheme", "--accent-color", colour)

    def shape(self, mode, code):
        used = self.get("plasmarc", "Theme", "name")
        base = os.path.join(self.styles, used) if used else None
        folder = os.path.join(self.styles, PREFIX + code)
        plasma.write(folder, mode["name"], base if base and os.path.isdir(base) else None, mode["curve"], mode["menus"], mode["bar"])
        _run("plasma-apply-desktoptheme", PREFIX + code)
        if self.get("plasmarc", "Theme", "name") == PREFIX + code:
            self._sweep(self.styles, PREFIX + code)
        if mode["curve"] is not None:
            self._curve(mode["curve"], mode["curve"], mode["curve"])

    def _curve(self, size, idle, menu):
        self.set("menumodernorc", "Menu", "Curva", menu)
        if self.corners():
            self.set("kwinrc", "Round-Corners", "Size", size)
            self.set("kwinrc", "Round-Corners", "InactiveCornerRadius", idle)
            try:
                Gio.bus_get_sync(Gio.BusType.SESSION).call_sync("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "reconfigureEffect", GLib.Variant("(s)", (CORNERS,)), None, Gio.DBusCallFlags.NONE, 5000, None)
            except GLib.Error:
                pass

    def restore(self, before):
        now, had = self.read(), before.get("scheme")
        if before.get("icons") != now["icons"]:
            self.icons(before.get("icons") or "breeze")
        if [before.get(key) for key in ("scheme", "accent", "colours")] != [now[key] for key in ("scheme", "accent", "colours")]:
            for key in ("AccentColor", "LastUsedCustomAccentColor", "ColorScheme"):  # empty: else it says that the scheme is already in use, and does nothing
                self.set("kdeglobals", "General", key, "")
            if self._has_scheme(had):
                _run("plasma-apply-colorscheme", had)  # this one tells every open program
            for key, value in (("ColorScheme", had), ("AccentColor", before.get("accent"))):
                self.set("kdeglobals", "General", key, value)
            if before.get("colours"):
                self._put_colours(before["colours"])
        if before.get("style") != now["style"]:
            _run("plasma-apply-desktoptheme", before.get("style") or "default")
        if (before.get("size"), before.get("idle"), before.get("menu")) != (now["size"], now["idle"], now["menu"]):
            self._curve(before.get("size"), before.get("idle"), before.get("menu"))
        self._sweep(self.styles)


class Settings(Desktop):
    """The ones that keep it in GSettings: GNOME, Cinnamon, MATE, Budgie, Unity, Pantheon."""

    def __init__(self, name, schema):
        super().__init__()
        self.name, source = name, Gio.SettingsSchemaSource.get_default()
        found = source.lookup(schema, True) if source else None
        self._keys = set(found.list_keys()) if found else set()
        self._settings = Gio.Settings.new(schema) if found else None
        self.can = tuple(what for what, key in (("icons", "icon-theme"), ("accent", "accent-color"), ("scheme", "color-scheme")) if key in self._keys)

    def read(self):
        return {key: self._settings.get_string(key) for key in ("icon-theme", "accent-color", "color-scheme") if key in self._keys}

    def _put(self, key, value):
        worked = key in self._keys and self._settings.set_string(key, value)
        Gio.Settings.sync()
        return bool(worked)

    def light(self): return "color-scheme" in self._keys and self._settings.get_string("color-scheme") != "prefer-dark"
    def icons(self, theme): return self._put("icon-theme", theme)
    def scheme(self, light): self._put("color-scheme", "default" if light else "prefer-dark")
    def accent(self, colour): self._put("accent-color", nearest(colour))

    def restore(self, before):
        for key in ("icon-theme", "accent-color", "color-scheme"):
            if key in before:
                self._put(key, before[key])


class Xfce(Desktop):
    name = "Xfce"

    def _ask(self, *words): return _run("xfconf-query", "-c", "xsettings", "-p", "/Net/IconThemeName", *words)
    def read(self):
        found = self._ask()
        return {"icons": found.stdout.strip() if found else ""}

    def icons(self, theme):
        found = self._ask("-n", "-t", "string", "-s", theme)
        return bool(found and found.returncode == 0)

    def restore(self, before): self.icons(before.get("icons") or "Adwaita")


class Files(Desktop):
    """LXQt, COSMIC and the window managers without a desktop: a line in a file."""

    def __init__(self, name):
        super().__init__()
        self.name, config = name, GLib.get_user_config_dir()
        self._files = [(os.path.join(config, "gtk-3.0", "settings.ini"), "Settings", "gtk-icon-theme-name"), (os.path.join(config, "gtk-4.0", "settings.ini"), "Settings", "gtk-icon-theme-name")]
        if name == "LXQt":
            self._files.append((os.path.join(config, "lxqt", "lxqt.conf"), "General", "icon_theme"))
        self._cosmic = os.path.join(config, "cosmic", "com.system76.CosmicTk", "v1", "icon_theme") if name == "COSMIC" else None

    @staticmethod
    def _load(path):
        try:
            with open(path, encoding="utf-8") as file:
                return file.read()
        except OSError:
            return ""

    @staticmethod
    def _save(path, text):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".new", "w", encoding="utf-8") as file:
            file.write(text)
        os.replace(path + ".new", os.path.realpath(path))

    def read(self):
        found = {}
        for path, _group, key in self._files:
            line = re.search(rf"^{key}\s*=\s*(.*)$", self._load(path), re.M)
            found[path] = line[1].strip() if line else ""
        if self._cosmic:
            found[self._cosmic] = self._load(self._cosmic)
        return found

    def _line(self, path, group, key, value):
        text, line = self._load(path), f"{key}={value}" if value else ""
        if re.search(rf"^{key}\s*=", text, re.M):
            text = re.sub(rf"^{key}\s*=.*$\n?", lambda _m: line + "\n" if line else "", text, count=1, flags=re.M)
        elif line and f"[{group}]" in text:
            text = text.replace(f"[{group}]", f"[{group}]\n{line}", 1)
        elif line:
            text = text + ("\n" if text and not text.endswith("\n") else "") + f"[{group}]\n{line}\n"
        self._save(path, text)

    def icons(self, theme):
        try:
            for file in self._files:
                self._line(*file, theme)
            if self._cosmic:
                self._save(self._cosmic, json.dumps(theme))
            return True
        except OSError:
            return False

    def restore(self, before):
        for path, group, key in self._files:
            self._line(path, group, key, before.get(path, ""))
        if self._cosmic:
            if before.get(self._cosmic):
                self._save(self._cosmic, before[self._cosmic])
            elif os.path.exists(self._cosmic):
                os.unlink(self._cosmic)


def find(names=None):
    """The desktop in use."""
    names = (os.environ.get("XDG_CURRENT_DESKTOP", "") if names is None else names).lower().split(":")
    if "kde" in names:
        return Plasma()
    if "xfce" in names:
        return Xfce()
    for word, name, schema in (("x-cinnamon", "Cinnamon", "org.cinnamon.desktop.interface"), ("cinnamon", "Cinnamon", "org.cinnamon.desktop.interface"), ("mate", "MATE", "org.mate.interface"),
                               ("budgie", "Budgie", "org.gnome.desktop.interface"), ("pantheon", "Pantheon", "org.gnome.desktop.interface"), ("unity", "Unity", "org.gnome.desktop.interface"), ("gnome", "GNOME", "org.gnome.desktop.interface")):
        if word in names:
            found = Settings(name, schema)
            if "icons" in found.can:
                return found
    return Files("LXQt" if "lxqt" in names else "COSMIC" if "cosmic" in names else (names[0].capitalize() or "Linux"))
