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
import time

from gi.repository import Gio, GLib

from . import __version__, gtk, icons, plasma
from .modes import highlight

ACCENTS = {"blue": "#3584e4", "teal": "#2190a4", "green": "#3a944a", "yellow": "#c88800", "orange": "#ed5b00", "red": "#e62d42", "pink": "#d56199", "purple": "#9141ac", "slate": "#6f8396"}
CORNERS = "kwin4_effect_shapecorners"
PREFIX = "tuxstyle-"


def _run(*words):
    try:
        return subprocess.run(words, capture_output=True, text=True, timeout=40, check=False)
    except (OSError, subprocess.SubprocessError):
        return None


def _value(settings, key):
    """None when nobody chose it: then the way back is to leave it so again."""
    return settings.get_string(key) if settings.get_user_value(key) else None


def _choose(settings, key, value):
    if value is None:
        settings.reset(key)
    else:
        settings.set_string(key, value)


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
        if not before or before.get("desktop", self.name) != self.name:  # what was noted in another desktop says nothing here
            before = {"desktop": self.name, **self.read()}
        if mode["scheme"] and "scheme" in self.can:
            self.scheme(mode["scheme"] == "light")
        light = self.light()
        code = hashlib.sha256((__version__ + json.dumps(mode, sort_keys=True) + str(light)).encode()).hexdigest()[:8]
        theme, home = PREFIX + code, os.path.join(self.data, "icons")
        icons.write(os.path.join(home, theme), mode, light)
        worked = self.icons(theme)
        if highlight(mode) and "accent" in self.can:
            self.accent(highlight(mode))
        if any(mode[key] is not None for key in ("curve", "bar", "menus")):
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


THEMES = ("/usr/share/themes", "/usr/local/share/themes")


def twin(theme, light, folders):
    """The light or dark brother of a GTK theme (Mint-Y-Aqua and Mint-Y-Dark-Aqua, Yaru and Yaru-dark), when it is installed."""
    have = {name for folder in folders if os.path.isdir(folder) for name in os.listdir(folder)} | {"Adwaita", "Adwaita-dark"}
    plain = re.sub(r"[-_](dark|darker|light)(?=$|[-_])", "", theme, flags=re.I)
    dark = [name for name in sorted(have) if name != plain and re.search(r"[-_]dark(?=$|[-_])", name, re.I) and re.sub(r"[-_]dark(?=$|[-_])", "", name, flags=re.I) == plain]
    if not light:
        return dark[0] if dark else "Adwaita-dark"
    return plain if plain in have else next((name for name in sorted(have) if re.sub(r"[-_]light(?=$|[-_])", "", name, flags=re.I) == plain), "Adwaita")


class Gtk(Desktop):
    """The part that the GTK desktops have in common: a piece of CSS for the programs."""
    can = ("icons", "accent", "curve", "menus")
    bar_css = ""  # how the CSS calls the bar, where it is a GTK 3 program that does not know opacity

    def _folders(self): return (*THEMES, os.path.join(self.data, "themes"), os.path.expanduser("~/.themes"))

    def apply(self, mode, before):
        worked, before = super().apply(mode, before)
        config, light = GLib.get_user_config_dir(), self.light()
        extra = f"{self.bar_css} {{ background-color: {gtk.rgba(light, mode['bar'])}; background-image: none; box-shadow: none; }}" if self.bar_css and mode["bar"] is not None else ""
        for version in (3, 4):
            gtk.put(config, version, gtk.sheet(version, highlight(mode), mode["curve"], mode["menus"], light, extra))
        return worked, before

    def restore(self, before):
        for version in (3, 4):
            gtk.put(GLib.get_user_config_dir(), version, "")


def _shell(mode, light, menus, bar):
    """The CSS of the shells of GNOME and Cinnamon, that has the words of the GTK one but its own names. menus and bar: the names."""
    out = []
    if mode["curve"] is not None:
        out.append(f"{menus} {{ border-radius: {mode['curve']}px; }}")
    if mode["menus"] is not None:
        out.append(f"{menus} {{ background-color: {gtk.rgba(light, mode['menus'])}; background-gradient-direction: none; }}")
    if mode["bar"] is not None:
        out.append(f"{bar} {{ background-color: {gtk.rgba(light, mode['bar'])}; background-gradient-direction: none; border-image: none; box-shadow: none; }}")
    return "\n".join(out) + "\n"


class Settings(Gtk):
    """The ones that keep it in GSettings: GNOME, Cinnamon, MATE, Budgie, Unity, Pantheon."""

    def __init__(self, name, schema):
        super().__init__()
        self.name = name
        self._settings, self._keys = self._open(schema)
        self.can = ("icons", *(("accent", "curve", "menus") if "icon-theme" in self._keys else ()), *(("scheme",) if self._keys & {"color-scheme", "gtk-theme"} else ())) if "icon-theme" in self._keys else ()

    @staticmethod
    def _open(schema, path=None, folder=None):
        source = Gio.SettingsSchemaSource.get_default()
        if folder:
            try:
                source = Gio.SettingsSchemaSource.new_from_directory(folder, source, False)
            except GLib.Error:
                return None, set()
        found = source.lookup(schema, True) if source else None
        return (Gio.Settings.new_full(found, None, path), set(found.list_keys())) if found else (None, set())

    def read(self):
        return {key: _value(self._settings, key) for key in ("icon-theme", "gtk-theme", "accent-color", "color-scheme") if key in self._keys}

    def _put(self, key, value):
        worked = key in self._keys and self._settings.set_string(key, value)
        Gio.Settings.sync()
        return bool(worked)

    def light(self):
        if "color-scheme" in self._keys:
            return self._settings.get_string("color-scheme") != "prefer-dark"
        return "gtk-theme" in self._keys and not re.search("dark", self._settings.get_string("gtk-theme"), re.I)

    def icons(self, theme): return self._put("icon-theme", theme)

    def scheme(self, light):
        self._put("color-scheme", "default" if light else "prefer-dark")
        if "gtk-theme" in self._keys and light == bool(re.search("dark", self._settings.get_string("gtk-theme"), re.I)):
            self._put("gtk-theme", twin(self._settings.get_string("gtk-theme"), light, self._folders()))

    def accent(self, colour): self._put("accent-color", nearest(colour))

    def restore(self, before):
        super().restore(before)
        for key in ("icon-theme", "gtk-theme", "accent-color", "color-scheme"):
            if key in before and key in self._keys:
                _choose(self._settings, key, before[key])
        Gio.Settings.sync()


class Gnome(Settings):
    """The top bar and the menus of the shell only through the User Themes extension, that most distributions have in a package."""
    ID = "user-theme@gnome-shell-extensions.gcampax.github.com"

    def __init__(self, name="GNOME", schema="org.gnome.desktop.interface"):
        super().__init__(name, schema)
        place = next((p for p in (os.path.join(self.data, "gnome-shell", "extensions", self.ID), f"/usr/share/gnome-shell/extensions/{self.ID}") if os.path.isdir(p)), None)
        own = os.path.join(place, "schemas") if place else None
        self._theme, keys = self._open("org.gnome.shell.extensions.user-theme", folder=own if own and os.path.exists(os.path.join(own, "gschemas.compiled")) else None) if place else (None, set())
        self._shell, _keys = self._open("org.gnome.shell")
        if self._theme and self._shell and "name" in keys:
            self.can += ("bar",)

    def read(self):
        return {**super().read(), **({"shell": _value(self._theme, "name"), "extensions": self._shell.get_strv("enabled-extensions")} if "bar" in self.can else {})}

    def shape(self, mode, code):
        if "bar" not in self.can:
            return
        home = os.path.join(self.data, "themes")
        folder = os.path.join(home, PREFIX + code, "gnome-shell")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "gnome-shell.css"), "w", encoding="utf-8") as file:
            file.write(_shell(mode, self.light(), ".popup-menu-content, .quick-settings, .candidate-popup-content", "#panel, #panel.solid"))
        on = self._shell.get_strv("enabled-extensions")
        if self.ID not in on:
            self._shell.set_strv("enabled-extensions", [*on, self.ID])
        self._theme.set_string("name", PREFIX + code)
        Gio.Settings.sync()
        self._sweep(home, PREFIX + code)

    def restore(self, before):
        super().restore(before)
        if "bar" in self.can and "shell" in before:
            _choose(self._theme, "name", before["shell"])
            if self.ID not in before["extensions"]:
                self._shell.set_strv("enabled-extensions", [one for one in self._shell.get_strv("enabled-extensions") if one != self.ID])
            Gio.Settings.sync()


class Cinnamon(Settings):
    def __init__(self):
        super().__init__("Cinnamon", "org.cinnamon.desktop.interface")
        self._theme, keys = self._open("org.cinnamon.theme")
        self._portal, _keys = self._open("org.x.apps.portal")
        if self._theme and "name" in keys:
            self.can += ("bar",)

    def read(self):
        return {**super().read(), **({"shell": _value(self._theme, "name")} if self._theme else {}), **({"portal": _value(self._portal, "color-scheme")} if self._portal else {})}

    def scheme(self, light):
        super().scheme(light)
        if self._portal:
            self._portal.set_string("color-scheme", "prefer-light" if light else "prefer-dark")

    def shape(self, mode, code):
        if "bar" not in self.can:
            return
        used, home = self._theme.get_string("name"), os.path.join(self.data, "themes")
        base = next((p for p in (os.path.join(folder, used, "cinnamon") for folder in self._folders()) if os.path.exists(os.path.join(p, "cinnamon.css"))), "/usr/share/cinnamon/theme")
        folder = os.path.join(home, PREFIX + code)
        if base.startswith(folder):
            return
        shutil.rmtree(folder, ignore_errors=True)
        shutil.copytree(base, os.path.join(folder, "cinnamon"))
        with open(os.path.join(folder, "cinnamon", "cinnamon.css"), "a", encoding="utf-8") as file:
            file.write("\n" + _shell(mode, self.light(), ".menu, .popup-menu-content, .popup-menu", ".panel-top, .panel-bottom, .panel-left, .panel-right, #panel"))
        self._theme.set_string("name", PREFIX + code)
        Gio.Settings.sync()
        self._sweep(home, PREFIX + code)

    def restore(self, before):
        super().restore(before)
        if self._theme and "shell" in before:
            _choose(self._theme, "name", before["shell"])
        if self._portal and "portal" in before:
            _choose(self._portal, "color-scheme", before["portal"])
        Gio.Settings.sync()


class Mate(Settings):
    def __init__(self):
        super().__init__("MATE", "org.mate.interface")
        self._general, keys = self._open("org.mate.panel")
        if self._general and "toplevel-id-list" in keys:
            self.can += ("bar",)

    def _bars(self):
        for one in self._general.get_strv("toplevel-id-list") if "bar" in self.can else ():
            found, _keys = self._open("org.mate.panel.toplevel.background", f"/org/mate/panel/toplevels/{one}/background/")
            if found:
                yield one, found

    def read(self):
        return {**super().read(), "bars": {one: [_value(bar, "type"), _value(bar, "color")] for one, bar in self._bars()}}

    def shape(self, mode, code):
        for _one, bar in self._bars() if mode["bar"] is not None else ():
            bar.set_string("color", gtk.rgba(self.light(), mode["bar"]))
            bar.set_string("type", "color")
        Gio.Settings.sync()

    def restore(self, before):
        super().restore(before)
        for one, bar in self._bars():
            if one in before.get("bars", {}):
                _choose(bar, "type", before["bars"][one][0])
                _choose(bar, "color", before["bars"][one][1])
        Gio.Settings.sync()


class Budgie(Settings):
    bar_css = ".budgie-panel, .budgie-panel.transparent"

    def __init__(self):
        super().__init__("Budgie", "org.gnome.desktop.interface")
        self.can += ("bar",)


class Xfce(Gtk):
    name, can = "Xfce", ("icons", "accent", "scheme", "curve", "bar", "menus")

    @staticmethod
    def _ask(channel, key, *words): return _run("xfconf-query", "-c", channel, "-p", key, *words)

    def _get(self, channel, key):
        """None when it was never set: then the way back is to take it away."""
        found = self._ask(channel, key)
        return found.stdout.strip() if found and found.returncode == 0 else None

    def _bars(self):
        found = _run("xfconf-query", "-c", "xfce4-panel", "-l")
        return sorted(set(re.findall(r"^/panels/panel-\d+(?=/)", found.stdout if found else "", re.M)))

    def _theme(self): return self._get("xsettings", "/Net/ThemeName") or "Adwaita"

    def read(self):
        return {"icons": self._get("xsettings", "/Net/IconThemeName"), "theme": self._get("xsettings", "/Net/ThemeName"),
                "bars": {bar: [self._get("xfce4-panel", bar + "/background-style"), re.findall(r"^[\d.,]+$", self._get("xfce4-panel", bar + "/background-rgba") or "", re.M)] for bar in self._bars()}}

    def light(self): return not re.search("dark", self._theme(), re.I)

    def _set(self, key, value):
        found = self._ask("xsettings", key, *(("-n", "-t", "string", "-s", value) if value is not None else ("-r",)))
        return bool(found and found.returncode == 0)

    def icons(self, theme): return self._set("/Net/IconThemeName", theme)

    def scheme(self, light):
        if light != self.light():
            self._set("/Net/ThemeName", twin(self._theme(), light, self._folders()))

    def _bar(self, bar, style, colour):
        self._ask("xfce4-panel", bar + "/background-rgba", *(("-n", "-a", *(word for v in colour for word in ("-t", "double", "-s", v))) if len(colour) == 4 else ("-r",)))
        self._ask("xfce4-panel", bar + "/background-style", *(("-n", "-t", "uint", "-s", style) if style is not None else ("-r",)))

    def shape(self, mode, code):
        for bar in self._bars() if mode["bar"] is not None else ():
            self._bar(bar, "1", [*(["0.98"] * 3 if self.light() else ["0.04"] * 3), f"{mode['bar'] / 100:g}"])

    def restore(self, before):
        super().restore(before)
        self._set("/Net/IconThemeName", before.get("icons") or None)
        if "theme" in before:
            self._set("/Net/ThemeName", before["theme"])
        for bar, (style, colour) in before.get("bars", {}).items():
            self._bar(bar, style, colour)


class Files(Gtk):
    """LXQt, COSMIC and the window managers without a desktop: a line in a file."""

    def __init__(self, name):
        super().__init__()
        self.name, config = name, GLib.get_user_config_dir()
        self._files = [(os.path.join(config, "gtk-3.0", "settings.ini"), "Settings", "gtk-icon-theme-name"), (os.path.join(config, "gtk-4.0", "settings.ini"), "Settings", "gtk-icon-theme-name")]
        if name == "LXQt":
            self._files.append((os.path.join(config, "lxqt", "lxqt.conf"), "General", "icon_theme"))
            self._panel, self._look = os.path.join(config, "lxqt", "panel.conf"), os.path.join(config, "lxqt", "lxqt.conf")
            self.can = (*self.can, "bar", "scheme")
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
        if self.name == "LXQt":
            found["panel"], found["look"] = self._load(self._panel), self._load(self._look)
        return found

    def light(self):
        """By the colour of the windows; without one, LXQt is light."""
        if self.name != "LXQt":
            return False
        colour = re.search(r"^window_color=(#[0-9a-fA-F]{6})", self._load(self._look), re.M)
        return not colour or gtk.ink(colour[1]) == "#000000"

    def scheme(self, light):
        if light == self.light():
            return
        window, base, text = ("#f0f1f2", "#ffffff", "#1b1e22") if light else ("#1b1d20", "#101113", "#eceef0")
        for key, value in (("window_color", window), ("base_color", base), ("text_color", text), ("window_text_color", text), ("tooltip_base_color", window), ("tooltip_text_color", text), ("highlighted_text_color", "#ffffff"),
                           ("link_color", "#2f7fd6" if light else "#7db7f5"), ("link_visited_color", "#8a56c2" if light else "#c4a2ee")):
            self._line(self._look, "Palette", key, value)
        theme = "light" if light else "dark"  # the one of the panel
        if any(os.path.isdir(os.path.join(place, "lxqt", "themes", theme)) for place in ("/usr/share", "/usr/local/share", self.data)):
            self._line(self._look, "General", "theme", theme)

    def accent(self, colour):
        if self.name == "LXQt":
            self._line(self._look, "Palette", "highlight_color", colour)
            self._line(self._look, "Palette", "highlighted_text_color", gtk.ink(colour))

    def _panels(self, change):
        """change: gets the text of the file, gives the new one. The panel writes its file when it closes and only reads it when
        it opens: so it is closed, the file changes, and it opens again."""
        def there():
            found = _run("pgrep", "-u", str(os.getuid()), "-x", "lxqt-panel")
            return bool(found and found.returncode == 0)
        was = there()
        if was:
            _run("pkill", "-u", str(os.getuid()), "-x", "lxqt-panel")
            for _wait in range(30):
                if not there():
                    break
                time.sleep(.1)
        self._save(self._panel, change(self._load(self._panel)))
        if was:
            time.sleep(1)
            if there():  # the session brought it back, maybe before the file was ready
                return
            subprocess.Popen(["lxqt-panel"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    @staticmethod
    def _bare(text): return sorted(text.split("\n"))

    def _bar(self, text, opacity, colour):
        text = text or next((t for t in map(self._load, ("/etc/xdg/lxqt/panel.conf", "/usr/share/lxqt/panel.conf")) if t), "")
        listed = re.findall(r"[\w-]+", (re.findall(r"^panels=(.*)$", text, re.M) or [""])[0])
        for panel in listed or re.findall(r"^\[(panel\d+)\]$", text, re.M):  # it leaves the list out when there is only one
            piece = re.search(rf"^\[{re.escape(panel)}\]\n(?:(?!\[).*\n?)*", text, re.M)
            if piece:
                kept = re.sub(r"^(?:opacity|background-color)=.*\n?", "", piece[0], flags=re.M)
                text = text.replace(piece[0], kept.replace(f"[{panel}]\n", f"[{panel}]\nopacity={opacity}\nbackground-color={colour}\n", 1))
        return text

    def shape(self, mode, code):
        if self.name == "LXQt" and mode["bar"] is not None:
            self._panels(lambda text: self._bar(text, mode["bar"], "#fafbfc" if self.light() else "#0a0a0a"))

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
            return self.name != "Linux"  # without knowing the desktop, nothing sure was changed: do not say that it was
        except OSError:
            return False

    def restore(self, before):
        super().restore(before)
        for path, group, key in self._files:
            self._line(path, group, key, before.get(path, ""))
        if self.name == "LXQt":
            if "look" in before:
                self._save(self._look, before["look"])
            if "panel" in before and self._bare(before["panel"]) != self._bare(self._load(self._panel)):
                self._panels(lambda _text: before["panel"])
        if self._cosmic:
            if before.get(self._cosmic):
                self._save(self._cosmic, before[self._cosmic])
            elif os.path.exists(self._cosmic):
                os.unlink(self._cosmic)


SHELLS = {"plasmashell": "KDE", "gnome-shell": "GNOME", "cinnamon": "X-Cinnamon", "mate-panel": "MATE", "budgie-panel": "Budgie", "xfce4-panel": "XFCE", "lxqt-panel": "LXQt",
          "cosmic-panel": "COSMIC", "Hyprland": "Hyprland", "sway": "sway", "niri": "niri", "labwc": "labwc", "wayfire": "Wayfire"}


def running():
    """Opened from somewhere that does not know the session (another program, a remote shell): what is running tells the desktop."""
    for path in glob.glob("/proc/[0-9]*/comm"):
        try:
            if os.stat(path).st_uid == os.getuid():
                with open(path, encoding="utf-8", errors="replace") as file:
                    found = SHELLS.get(file.read().strip())
                if found:
                    return found
        except OSError:
            continue
    return ""


def find(names=None):
    """The desktop in use."""
    names = (os.environ.get("XDG_CURRENT_DESKTOP", "") or running() if names is None else names).lower().split(":")
    if "kde" in names:
        return Plasma()
    if "xfce" in names:
        return Xfce()
    for word, make in (("x-cinnamon", Cinnamon), ("cinnamon", Cinnamon), ("mate", Mate), ("budgie", Budgie), ("pantheon", lambda: Settings("Pantheon", "org.gnome.desktop.interface")),
                       ("unity", lambda: Settings("Unity", "org.gnome.desktop.interface")), ("gnome", Gnome)):
        if word in names:
            found = make()
            if "icons" in found.can:
                return found
    return Files("LXQt" if "lxqt" in names else "COSMIC" if "cosmic" in names else (names[0].capitalize() or "Linux"))
