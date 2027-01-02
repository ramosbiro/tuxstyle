"""What changes in the system, for each desktop, always in the folder of the user and always with a way back: the first time,
what was there is noted in `before`, and back() puts it in place again."""
import colorsys
import glob
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time

from gi.repository import Gio, GLib

from . import __version__, contexts, corner, effects, forecast, gtk, icons, layout, overlays, plasma, sizes, start, tasks, windows
from .modes import HAZE, clean, highlight, main, own_buttons
from .modes import menus as around
from .modes import windows as wanted
from .modes import words

ACCENTS = {"blue": "#3584e4", "teal": "#2190a4", "green": "#3a944a", "yellow": "#c88800", "orange": "#ed5b00", "red": "#e62d42", "pink": "#d56199", "purple": "#9141ac", "slate": "#6f8396"}
CORNERS = "kwin4_effect_shapecorners"
GLASSY = "tuxglass"  # the effect of KWin that blurs behind each thing by its own strength
PREFIX = "tuxstyle-"


SESSION = ("WAYLAND_DISPLAY", "DISPLAY", "XAUTHORITY", "XDG_CURRENT_DESKTOP", "XDG_SESSION_TYPE", "XDG_SESSION_DESKTOP", "XDG_DATA_DIRS", "XDG_CONFIG_DIRS", "KDE_FULL_SESSION", "KDE_SESSION_VERSION", "QT_QPA_PLATFORM")


def session():
    """Whether there is a screen to work on. From ssh, tmux or cron nobody says which one it is, and the tools of the desktop close at once: the
    session of the person knows."""
    if not (os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY")):
        found = _run("systemctl", "--user", "show-environment")
        for line in found.stdout.splitlines() if found and found.returncode == 0 else ():
            key, _is, value = line.partition("=")
            if key in SESSION and value and not os.environ.get(key):
                os.environ[key] = GLib.shell_parse_argv(value)[1][0] if value.startswith(("$'", "'", '"')) and not value.startswith("$") else value
    return bool(os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY"))


def _run(*words):
    try:
        found = subprocess.run(words, capture_output=True, text=True, timeout=40, check=False)
        if found.returncode < 0:  # it did not say no: it broke
            print(f"tuxstyle: {os.path.basename(words[0])} closed by itself ({found.returncode})", file=sys.stderr)
        return found
    except (OSError, subprocess.SubprocessError):
        return None


def _knows(settings, key): return settings.props.settings_schema.has_key(key)  # asking for one that is not there closes the program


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
    def paint(self, mode): pass
    def frames(self, mode, code): pass
    def shape(self, mode, code): pass
    def arrange(self, mode): pass
    def font(self, mode): pass
    def moves(self, mode, before): pass
    def haze(self, mode): pass
    def popups(self, mode): pass  # the context menus, where they are ours
    def restore(self, before): pass
    def settled(self, exact=False): pass
    def drawn(self): return __version__

    def renew(self, config):
        """After an update, what is in use is drawn again as the new version draws it, without anybody asking. Where things are stays as it is now."""
        before = config["before"]
        if not before or before.get("desktop") != self.name or before.get("drawn") == self.drawn():
            return
        mode = clean(before.get("mode") or config["mode"])  # until 0.5.0 the mode in use was not noted
        if not (self.read().get("icons") or "").startswith(PREFIX):  # somebody chose other icons after us: that stays
            config.change(before={**before, "mode": mode, "drawn": self.drawn()})
            return
        self._still = True
        try:
            config.change(before=self.apply(mode, before)[1])
        finally:
            self._still = False

    _still = False
    def _stay(self, mode): pass  # what arrange() put on the disk is written again, and nothing moves
    def forecast(self): pass  # puts our own forecast where there is none
    def weather(self): return "on"  # "ours": put on the bar by us; "off": it can be put there; "missing": it is not installed

    theme = ""  # the folder of the icons that were just drawn
    coming = None  # the mode that takes the place of the one being taken away

    def light(self):
        """Whether the windows are light now."""
        return False

    def apply(self, mode, before):
        """(worked, what was there before the first time)."""
        if before and before.get("desktop", self.name) != self.name:  # what was noted in another desktop says nothing here
            before = {}
        before = {"desktop": self.name, **self.read(), **(before or {})}  # what an older version did not note yet is still as it was
        chosen = [key for key in ("scheme", "curve", "bar", "menus", "paper", "title", "frame", "rim", "rest", "glass", "buttons", "skin", "hem", "hem_w", "strip", "moves", "b_size", "b_o", "b_side", "tx", "tx_o", "ts", "tg", "te", "font", "font_s", "font_b", "font_i", "air", "title_o", "frame_o", "rest_o", "hem_o", "strip_o", "touch", "ctx_o", *HAZE, *layout.MENU, *layout.KEYS, *layout.SIZES) if mode[key] not in ("", None, {})]
        if set(before.get("applied", ())) - set(chosen):  # the mode of before changed things that this one leaves alone: they go back first
            self.coming = mode
            self.restore(before)
            self.coming = None
        before.update(applied=chosen, mode=mode, drawn=self.drawn())
        if mode["skin"]:  # a colour needs an opacity to be painted with
            mode = {**mode, "menus": 95 if mode["menus"] is None else mode["menus"], "bar": 90 if mode["bar"] is None else mode["bar"]}
        if mode["scheme"] and "scheme" in self.can:
            self.scheme(mode["scheme"] == "light")
        if any(mode[key] not in ("", None) for key in ("font", "font_s", "font_b", "font_i")) and "font" in self.can:
            self.font(mode)
        if (any(wanted(mode).values()) or mode["tx"]) and "paper" in self.can:
            self.paint(mode)
        light = self.light()
        code = hashlib.sha256((__version__ + json.dumps(mode, sort_keys=True) + str(light)).encode()).hexdigest()[:8]
        theme, home = PREFIX + code, os.path.join(self.data, "icons")
        self.theme = os.path.join(home, theme)
        icons.write(self.theme, mode, light)
        worked = self.icons(theme)
        if highlight(mode) and "accent" in self.can:
            self.accent(highlight(mode))
        if any(mode[key] not in ("", None) for key in ("curve", "bar", "menus", "skin", "hem", "hem_w", "strip", "hem_o", "strip_o")) or mode["tx"] and "bar" in self.can:
            self.shape(mode, code)
        if any(mode[key] and key in self.can for key in (*layout.KEYS, *layout.SIZES, *layout.MENU)) or "launch" in self.can and any(mode[key] not in ("", None) for key in ("curve", "menus", "hem", "hem_w")):
            (self._stay if self._still else self.arrange)(mode)
        if any(mode[key] not in ("", None) for key in ("frame", "rim", "rest", "buttons", "glass", "title", "b_side", "title_o", "frame_o", "rest_o", "air", "touch", "tx", "tx_o", "ts", "tg", "te")):
            self.frames(mode, code)
        if any(mode[key] is not None for key in (*HAZE, "ctx_o")):
            self.haze(mode)
        self.popups(mode)
        if mode["moves"] and "moves" in self.can:
            self.moves(mode, before)
        self.settled()
        if worked:
            self._sweep(home, theme)
        return worked, before

    @staticmethod
    def _sweep(folder, *keep):
        """The ones of before go, except the last one: programs that are open may still be reading it."""
        old = sorted((p for p in glob.glob(os.path.join(folder, PREFIX + "*")) if os.path.basename(p) not in keep), key=os.path.getmtime)
        for path in old[:-1]:
            shutil.rmtree(path, ignore_errors=True)

    def ground(self, mode):
        """The colour of the bar where the one of its words cannot change: only one on which they are still read."""
        skin, light = around(mode)["skin"], self.light()
        return skin if skin and windows.dark(skin) != light else ""

    def back(self, before):
        self.restore(before)
        self.settled(exact=True)
        self._sweep(os.path.join(self.data, "icons"))


WORDS = ("tx", "tx_o", "ts", "ts_p", "ts_d", "ts_s", "tg", "tg_p", "tg_r", "te", "te_o", "te_w")  # the writing: colour, shadow, glow and edge


def shifted(colour, tone):
    """"r,g,b" in one of 64 tones so near that they look the same."""
    parts = colour.split(",")
    if len(parts) < 3 or not all(part.strip().isdigit() for part in parts[:3]):
        return colour
    return ",".join([*(str(int(part) & 252 | tone >> 2 * i & 3) for i, part in enumerate(parts[:3])), *parts[3:]])


def toned(colours):
    """The colours of the bar, with the ones of the writing in a tone not used lately: see Plasma.settled()."""
    tone = random.randrange(64)
    return re.sub(r"(?m)^(Foreground\w+=)(.+)$", lambda found: found[1] + shifted(found[2], tone), colours)


class Plasma(Desktop):
    name, can = "KDE Plasma", ("icons", "accent", "scheme", "curve", "bar", "menus", *layout.KEYS, "align_end", *layout.SIZES, "paper", "title", "frame", "rim", "rest", "buttons", "glass", "skin", "hem", "hem_w", "strip", "moves", "b_size", "b_o", "b_side", *layout.MENU, *WORDS, "font", "font_s", "font_b", "font_i", "air", "title_o", "frame_o", "rest_o", "hem_o", "strip_o", "touch")

    def __init__(self):
        super().__init__()
        self._readc, self._writec = _tool("kreadconfig6", "kreadconfig5"), _tool("kwriteconfig6", "kwriteconfig5")
        self.styles = os.path.join(self.data, "plasma", "desktoptheme")
        self.can = (*self.can, "corner", *(("own_start", "own_tasks") if (self._readc or "").endswith("6") else ()), *(("own_contexts",) if (self._readc or "").endswith("6") and contexts.there() else ()), "ctx_o", *(HAZE if self._plugin(GLASSY) else HAZE[2:]))  # the blur of KWin itself only takes the menus and the bar

    def get(self, file, group, key):
        found = _run(self._readc, "--file", file, "--group", group, "--key", key) if self._readc else None
        return found.stdout.strip("\n") if found else ""

    def set(self, file, group, key, value):
        if self._writec:
            _run(self._writec, "--file", file, "--group", group, "--key", key, *([str(value)] if value not in ("", None) else ["--delete", ""]))

    def corners(self): return self._plugin(CORNERS)

    @staticmethod
    def _plugin(name):
        return any(glob.glob(os.path.join(folder, "**", name + "*"), recursive=True) for folder in [os.path.join(path, "kwin") for path in os.environ.get("QT_PLUGIN_PATH", "").split(":") if path] + glob.glob("/usr/lib*/qt6/plugins/kwin") + glob.glob("/usr/lib/*/qt6/plugins/kwin"))

    def read(self):
        return {"icons": self.get("kdeglobals", "Icons", "Theme"), "scheme": self.get("kdeglobals", "General", "ColorScheme"), "accent": self.get("kdeglobals", "General", "AccentColor"),
                "style": self.get("plasmarc", "Theme", "name"), "size": self.get("kwinrc", "Round-Corners", "Size"), "idle": self.get("kwinrc", "Round-Corners", "InactiveCornerRadius"),
                "menu": self.get("menumodernorc", "Menu", "Curva"), "colours": self._colours(),
                "layout": self._plasma(layout.ask(layout.READ)), "files": [self.get("dolphinrc", "IconsMode", key) for key in ("IconSize", "PreviewSize")], "middle": self.get("kwinrc", "Plugins", layout.SCRIPT + "Enabled"),
                "glass": self.get("kwinrc", "Plugins", layout.GLASS + "Enabled"), "air": self.get("kwinrc", "Plugins", overlays.AIR + "Enabled"), "touch": self.get("kwinrc", "Plugins", overlays.TOUCH + "Enabled"), "outline": [self.get("kwinrc", "Round-Corners", key) for key in self.OUTLINE], "live": "true" if self._ours() else "", "sides": [self.get("kwinrc", "org.kde.kdecoration2", key) for key in self.SIDES], "deco": [self.get("kwinrc", "org.kde.kdecoration2", key) for key in ("library", "theme")],
                "haze": [self.get(*place) for place in self.GLASS], "effects": self._effects(), "fonts": [self.get("kdeglobals", group, key) for group, key, _less in self.FONTS]}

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

    FONTS = (("General", "font", 0), ("General", "menuFont", 0), ("General", "toolBarFont", 0), ("General", "smallestReadableFont", -2), ("WM", "activeFont", 0))

    def _put_fonts(self, values):
        for (group, key, _less), value in zip(self.FONTS, values):
            self.set("kdeglobals", group, key, value)
        self._say("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", GLib.Variant("(ii)", (1, 0)))
        self._say("/KDEPlatformTheme", "org.kde.KDEPlatformTheme", "refreshFonts", None)

    def font(self, mode):
        found = []
        for group, key, less in self.FONTS:
            parts = (self.get("kdeglobals", group, key) or f"Noto Sans,{10 + less},-1,5,400,0,0,0,0,0,0,0,0,0,0,1").split(",")[:16]
            if len(parts) < 10:
                parts = f"Noto Sans,{10 + less},-1,5,400,0,0,0,0,0,0,0,0,0,0,1".split(",")
            parts[0] = mode["font"] or parts[0]
            parts[1] = f"{max(5, mode['font_s'] + less):g}" if mode["font_s"] else parts[1]
            parts[4] = {"on": "700", "off": "400"}.get(mode["font_b"], parts[4])
            parts[5] = {"on": "1", "off": "0"}.get(mode["font_i"], parts[5])
            found.append(",".join(parts))
        self._put_fonts(found)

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
        return self.get("kdeglobals", "Icons", "Theme") == theme

    def settled(self, exact=False):
        """An open program only paints its icons again when a colour changes; the message of the icons alone leaves the ones of
        before. And Plasma keeps the picture of each icon by the colours it was painted with: with colours it has already seen, the old
        picture comes back. So the ones that are hardly used go to a tone that was not used lately, at most 3 in 255 away, that nobody
        sees. The second time is for the title bars. exact: the colours of the person stay as they are, letter by letter."""
        was = [(area, key, self.get("kdeglobals", "Colors:" + area, key)) for area, key, _plain in self.STEP]
        tone = random.randrange(1, 64)
        for step in (1, 0):
            for (area, key, value), (_area, _key, plain) in zip(was, self.STEP):
                self.set("kdeglobals", "Colors:" + area, key, value if exact and not step else shifted(value or plain, tone ^ step))
            self._say("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", GLib.Variant("(ii)", (0, 0)))
            time.sleep(.5)

    STEP = (("View", "ForegroundVisited", "155,89,182"), ("Window", "ForegroundVisited", "155,89,182"), ("Window", "DecorationFocus", "61,174,233"), ("Window", "ForegroundNormal", "252,252,252"), ("Complementary", "ForegroundNormal", "252,252,252"))

    @staticmethod
    def _say(path, interface, signal, value):
        try:
            bus = Gio.bus_get_sync(Gio.BusType.SESSION)
            bus.emit_signal(None, path, interface, signal, value)
            bus.flush_sync()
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
        folder, found = os.path.join(self.styles, PREFIX + code), around(mode)
        plasma.write(folder, mode["name"], base if base and os.path.isdir(base) else None, mode["curve"], mode["menus"], mode["bar"],
                     found["skin"], found["hem"], mode["hem_w"], found["strip"], toned(windows.scheme(self._scheme_parts(), found["skin"], "", words(mode)[0])) if found["skin"] or mode["tx"] else "", mode["hem_o"], mode["strip_o"])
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

    @staticmethod
    def _bus(name, path, interface, method, value=None):
        try:
            found = Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(name, path, interface, method, value, None, Gio.DBusCallFlags.NONE, 15000, None)
            return found.unpack()[0] if found.n_children() else ""
        except GLib.Error:
            return None

    def _plasma(self, script):
        return self._bus("org.kde.plasmashell", "/PlasmaShell", "org.kde.PlasmaShell", "evaluateScript", GLib.Variant("(s)", (script,))) or ""

    def weather(self):
        found = self._plasma(layout.WEATHER).strip() or "missing"
        return "off" if found == "missing" and os.path.isdir(self._forecast()) else found

    def _forecast(self): return os.path.join(self.data, "plasma", "plasmoids", forecast.NAME)

    def forecast(self):
        forecast.write(self._forecast())
        return self.weather() != "missing"

    def _middle(self, how):
        """The start menu in the middle of the screen, and its size, by a small script of the window manager. how: (centred, width, height)."""
        self._script(layout.SCRIPT, "start menu", layout.MIDDLE.replace("/*HOW*/", json.dumps(how)[1:-1]) if how and any(how) else "")

    def _trace(self, colour, edge="bottom"):
        """The line that a hidden bar leaves at the edge."""
        folder = os.path.join(self.data, "kwin", "scripts", layout.LINE)
        if colour:
            path = layout.write_line(folder, colour, edge if edge in ("top", "left", "right") else "bottom")
            self.set("kwinrc", "Plugins", layout.LINE + "Enabled", "true")
            self._load(layout.LINE, path, "loadDeclarativeScript")
        elif os.path.isdir(folder):
            self.set("kwinrc", "Plugins", layout.LINE + "Enabled", None)
            self._load(layout.LINE, None)
            layout.drop_script(folder)

    def _load(self, name, path, how="loadScript"):
        where = ("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting")
        self._bus(*where, "unloadScript", GLib.Variant("(s)", (name,)))
        if path:
            self._bus(*where, how, GLib.Variant("(ss)", (path, name)))
            self._bus(*where, "start")

    def _script(self, name, title, text):
        folder = os.path.join(self.data, "kwin", "scripts", name)
        if text:
            path = layout.write_script(folder, title, text)
            self.set("kwinrc", "Plugins", name + "Enabled", "true")  # first: "start" throws away the ones that are not on
            self._load(name, path)
        else:
            self._load(name, None)
            layout.drop_script(folder)
            self.set("kwinrc", "Plugins", name + "Enabled", "")

    def _glass(self, level):
        """How much is seen through the windows, or None: whole again."""
        if level is None:
            path = layout.write_script(os.path.join(self.data, "kwin", "scripts", layout.GLASS), "windows", windows.CLEAR)
            self._load(layout.GLASS, path)
            time.sleep(.3)
        self._script(layout.GLASS, "windows", windows.GLASS % f"{level / 100:g}" if level is not None else "")

    GLASS = (("kwinrc", "Plugins", "blurEnabled"), ("kwinrc", "Plugins", GLASSY + "Enabled"), ("kwinrc", "Effect-blur", "BlurStrength"), ("kwinrc", "Effect-blur", "NoiseStrength"), ("breezerc", "Style", "MenuOpacity"), ("menumodernorc", "Menu", "Opacidade"),
             *(("kwinrc", "Effect-" + GLASSY, key) for key in ("Folder", "Windows", "Start", "Menus", "Bar", "CornerRadius", "MenuRadius")))

    def haze(self, mode):
        """What is behind is softly blurred: by our effect, each thing by its own strength, or by the one of KWin, the same for the menus and the bar."""
        if mode["ctx_o"] is not None:
            self.set("breezerc", "Style", "MenuOpacity", mode["ctx_o"])
            self.set("menumodernorc", "Menu", "Opacidade", mode["ctx_o"])
        if all(mode[key] is None for key in HAZE):
            return
        steps = [-(-(mode[key] or 0) * 15 // 100) for key in HAZE]
        curve = mode["curve"] if mode["curve"] is not None else self.get("kwinrc", "Round-Corners", "Size") or 0
        for (*place, _key), value in zip([(*one, None) for one in self.GLASS[6:]], (*steps, curve, self.get("menumodernorc", "Menu", "Curva") or curve)):
            self.set(*place, value)
        if any(steps) and self._plugin(GLASSY):
            self._effect("blur", "false")  # both would blur the same thing twice
            self._effect(GLASSY, "true")
            if self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "isEffectLoaded", GLib.Variant("(s)", (GLASSY,))):
                return
            self._effect(GLASSY, "")  # made for another version of KWin
        if any(steps[2:]):
            self.set("kwinrc", "Effect-blur", "BlurStrength", max(steps[2:]))
            self.set("kwinrc", "Effect-blur", "NoiseStrength", 0)
            self._effect("blur", "true")

    def _clear(self, was):
        """The glass as it was."""
        for place, value in zip(self.GLASS, was):
            self.set(*place, value)
        self._effect(GLASSY, was[1])
        self._effect("blur", was[0])

    WOBBLE = ("MoveWobble", "ResizeWobble", "WobblynessLevel", "AdvancedMode")

    def _others(self):
        """{effect of KWin: the moment it takes care of}, for the ones that would act together with ours."""
        found = {"wobblywindows": "", "magiclamp": "minimize", "squash": "minimize", "maximize": "maximize"}
        groups = {group: moment for moment, group in effects.GROUPS.items()}
        for path in [p for folder in (self.data, *GLib.get_system_data_dirs()) for p in glob.glob(os.path.join(folder, "kwin*", "effects", "*", "metadata.json"))]:
            try:
                what = json.loads(Files._load(path))
                name, group = what["KPlugin"].get("Id") or os.path.basename(os.path.dirname(path)), what.get("X-KWin-Exclusive-Category")
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            if group in groups and name != effects.NAME:
                found[name] = groups[group]
        return found

    def _effects(self):
        """What is on now: "" is what KWin does by itself."""
        return {"on": {name: self.get("kwinrc", "Plugins", name + "Enabled") for name in self._others()}, "wobble": [self.get("kwinrc", "Effect-wobblywindows", key) for key in self.WOBBLE], "lamp": self.get("kwinrc", "Effect-magiclamp", "AnimationDuration")}

    def _effect(self, name, on):
        """Turns one on or off, now and for the next time. "" leaves it as KWin has it by itself."""
        self.set("kwinrc", "Plugins", name + "Enabled", on)
        on = on == "true" or on == "" and name in ("fade", "scale", "squash", "maximize", "blur")
        self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "loadEffect" if on else "unloadEffect", GLib.Variant("(s)", (name,)))
        if on:
            self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "reconfigureEffect", GLib.Variant("(s)", (name,)))

    def _put_effects(self, was, now):
        """From what is on now to what has to be."""
        for key, value, old in zip(self.WOBBLE, was["wobble"], now["wobble"]):
            if value != old:
                self.set("kwinrc", "Effect-wobblywindows", key, value)
        if was["lamp"] != now["lamp"]:
            self.set("kwinrc", "Effect-magiclamp", "AnimationDuration", was["lamp"])
        for name, value in was["on"].items():
            if value != now["on"].get(name, "") or name == "wobblywindows" and was["wobble"] != now["wobble"] or name == "magiclamp" and was["lamp"] != now["lamp"]:
                self._effect(name, value)

    def moves(self, mode, before):
        """The effects of the windows: ours for almost everything, the jelly and the lamp of KWin itself."""
        chosen, was, folder = mode["moves"], before["effects"], os.path.join(self.data, "kwin", "effects", effects.NAME)
        turns = effects.played(mode)
        kinds = {moment: cards[0]["kind"] if len(cards) == 1 else "several" for moment, (cards, _order) in turns.items()}
        on = dict(was["on"])
        for name, moment in self._others().items():
            if moment in kinds and (moment != "open" and moment != "close" or "open" in kinds and "close" in kinds):  # with only one of the two, ours takes its windows and the other one keeps its own
                on[name] = "false"
        old = on.get("wobblywindows") == "true"
        jelly = [kinds[moment] == "jelly" if moment in kinds else old and value != "false" for moment, value in zip(effects.HOLDING, was["wobble"])]
        wobble = was["wobble"]
        if any(moment in kinds for moment in effects.HOLDING):
            level = max([chosen[moment]["power"] for moment in effects.HOLDING if kinds.get(moment) == "jelly"] or [25])
            wobble, on["wobblywindows"] = [*("true" if one else "false" for one in jelly), str(round(level / 25)), "false"], "true" if any(jelly) else "false"
        lamp = was["lamp"]
        if kinds.get("minimize") == "lamp":
            lamp, on["magiclamp"] = str(round(effects.KINDS["lamp"][0] * 100 / chosen["minimize"]["speed"])), "true"
        self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "unloadEffect", GLib.Variant("(s)", (effects.NAME,)))
        own = effects.ours(turns)
        if own:  # written before anything is loaded: KWin remembers for some seconds the list of effects it found
            effects.write(folder, own, main(mode))
        self._put_effects({"on": on, "wobble": wobble, "lamp": lamp}, self._effects())
        if own:
            for _again in range(20):
                self._effect(effects.NAME, "true")
                if self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "isEffectLoaded", GLib.Variant("(s)", (effects.NAME,))):
                    break
                time.sleep(.5)
        else:
            self._no_moves()

    def _no_moves(self):
        self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "unloadEffect", GLib.Variant("(s)", (effects.NAME,)))
        self.set("kwinrc", "Plugins", effects.NAME + "Enabled", "")
        shutil.rmtree(os.path.join(self.data, "kwin", "effects", effects.NAME), ignore_errors=True)

    def _schemes(self): return os.path.join(self.data, "color-schemes")

    def _scheme_parts(self):
        text, used = self._colours(), self.get("kdeglobals", "General", "ColorScheme")
        if "[Colors:Window]" not in text:
            text = next(filter(None, (Files._load(os.path.join(folder, "color-schemes", (used or "BreezeLight") + ".colors")) for folder in (self.data, *GLib.get_system_data_dirs()))), "")
        return [(header, part) for header, part in self._parts(text) if self._is_colour(header)]

    def paint(self, mode):
        """Another background and another title bar, in a colour scheme of its own that starts from the one in use."""
        found, parts = wanted(mode), self._scheme_parts()
        if not (found["paper"] or found["title"] or mode["tx"]) or not parts:
            return
        made = windows.scheme(parts, found["paper"], found["title"], words(mode)[0])
        name = PREFIX + hashlib.sha256(made.encode()).hexdigest()[:8]
        Files._save(os.path.join(self._schemes(), name + ".colors"), f"[General]\nName=TuxStyle: {mode['name']}\nColorScheme={name}\n\n" + made)
        _run("plasma-apply-colorscheme", name)
        for path in glob.glob(os.path.join(self._schemes(), PREFIX + "*.colors")):
            if os.path.basename(path) != name + ".colors":
                os.unlink(path)

    def _reload(self):
        try:
            Gio.bus_get_sync(Gio.BusType.SESSION).emit_signal(None, "/KWin", "org.kde.KWin", "reloadConfig", None)
        except GLib.Error:
            pass

    def frames(self, mode, code):
        found = wanted(mode)
        effect, home = self.corners(), os.path.join(self.data, "aurorae", "themes")
        lines = windows.outline(found["frame"], found["rest"], mode["rim"], mode["frame_o"], mode["rest_o"])
        if any(lines) and effect:
            for keys, line in zip((self.OUTLINE[:5], self.OUTLINE[5:10]), lines):
                if line and line[0]:
                    for key, value in zip(keys, (",".join(map(str, windows.rgb(line[0]))), "true", "false", line[1])):
                        self.set("kwinrc", "Round-Corners", key, value)
                elif line:
                    self.set("kwinrc", "Round-Corners", keys[3], line[1])
                if line:
                    self.set("kwinrc", "Round-Corners", keys[4], line[2])
            self.set("kwinrc", "Round-Corners", "DisableOutlineMaximize", "true")
            self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "reconfigureEffect", GLib.Variant("(s)", (CORNERS,)))
        nudged = ""
        if mode["buttons"] or mode["title_o"] is not None or any(lines) and not effect:
            colours = self.get("kdeglobals", "WM", "activeBackground").split(",")[:3]
            title = found["title"] or found["paper"] or ("#%02x%02x%02x" % tuple(map(int, colours)) if len(colours) == 3 and all(c.isdigit() for c in colours) else "#eff0f1" if self.light() else "#1b1e20")
            if mode["title_o"] is not None and mode["air"] is not None:  # a colour of its own, that nobody sees: so the ground of the window and the title are told apart
                title = nudged = title[:5] + f"{int(title[5:], 16) ^ 5:02x}"
            windows.decoration(os.path.join(home, PREFIX + code), mode["name"], mode["buttons"] or "lines", title, found["frame"], main(mode), bool(mode["tint"]), mode["curve"] if mode["curve"] is not None else 12, not effect, found["rest"], mode["rim"], own_buttons(mode), mode["b_size"] or 24, mode["title_o"], mode["frame_o"], mode["rest_o"], words(mode)[0], mode["b_o"], bool(mode["touch"]), mode["b_side"] == "left")
            self._decorate("org.kde.kwin.aurorae", "__aurorae__svg__" + PREFIX + code)
            self._sweep(home, PREFIX + code)
        if mode["b_side"]:
            self._sides(self.LEFT if mode["b_side"] == "left" else ["M", "IAX"])
        if mode["glass"] is not None:
            self._glass(mode["glass"])
        look = words(mode)[1]
        through = mode["air"] is not None and mode["air"] < 100 or bool(look)
        if through:
            self._air(100 if mode["air"] is None else mode["air"], nudged, look, around(mode)["skin"], words(mode)[0])
        elif effect and (any(lines) or mode["title_o"] is not None):
            self._live(overlays.PLAIN)
        if mode["touch"]:
            self._touch(main(mode), 12 if mode["curve"] is None else mode["curve"])

    def _unload(self, name):
        leaves = name == overlays.AIR and self.get("kwinrc", "Plugins", name + "Enabled")
        if leaves:
            self.set("kwinrc", "Effect-" + name, "Leaving", "true")
            self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "reconfigureEffect", GLib.Variant("(s)", (name,)))
            time.sleep(.2)
            self.set("kwinrc", "Effect-" + name, "Leaving", "")
        self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "unloadEffect", GLib.Variant("(s)", (name,)))
        self.set("kwinrc", "Plugins", name + "Enabled", "")

    def _air(self, level, title="", look=None, skin="", ink=""):
        """How much is seen through the ground of the windows, that is told by its colours, and how the writing on it looks, or None: nothing."""
        folder = os.path.join(self.data, "kwin", "effects", overlays.AIR)
        if os.path.isdir(folder) or self.get("kwinrc", "Plugins", overlays.AIR + "Enabled"):
            self._unload(overlays.AIR)
        overlays.smooth(GLib.get_user_config_dir(), level is not None)
        if level is None:
            shutil.rmtree(folder, ignore_errors=True)
            self._live("")
            return
        text, colour = self._colours(), lambda value: "#%02x%02x%02x" % tuple(min(255, int(part)) for part in value.split(",")[:3])
        found = {}
        for header, part in self._parts(text):
            group = header.removeprefix("[Colors:").strip("[]")
            values = dict(re.findall(r"(?m)^(\w+)=(\d+,\d+,\d+)", part))
            for ground, words_ in (("activeBackground", "activeForeground"), ("inactiveBackground", "inactiveForeground")) if header == "[WM]" else (("BackgroundNormal", "ForegroundNormal"), ("BackgroundAlternate", "ForegroundNormal")) if group in ("Window", "View", "Header") else ():
                if ground in values and words_ in values:
                    found.setdefault(colour(values[ground]), colour(values[words_]))
        plain = {"#eff0f1": "#232629", "#ffffff": "#232629"} if self.light() else {"#202326": "#fcfcfc", "#141618": "#fcfcfc"}
        if title:
            found = {title: ink or gtk.ink(title), **found}
        grounds = list((found or plain).items())[:8]
        menu = [(skin, ink or gtk.ink(skin))] if skin else []
        inside = self._live(overlays.glass(level, grounds, title, look))
        if inside and not look:
            shutil.rmtree(folder, ignore_errors=True)
            return
        overlays.write_air(folder, level, grounds, title, look, [*menu, *grounds], not inside)
        for _again in range(20):
            self._effect(overlays.AIR, "true")
            if self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "isEffectLoaded", GLib.Variant("(s)", (overlays.AIR,))):
                break
            time.sleep(.5)

    def drawn(self):
        """By what the drawing of the windows was made: it is made again when one of the two is another."""
        text = "".join(Files._load(os.path.join(folder, "kwin", "shaders", name)) for name in overlays.CORNER_FILES for folder in GLib.get_system_data_dirs())
        return f"{__version__} {overlays.mark(text)}"

    def renew(self, config):
        """After an update, of TuxStyle or of the round corners, the windows are drawn again as they were asked for."""
        if os.path.isdir(self._forecast()) and forecast.write(self._forecast()) and not os.path.isdir(self._helper()):
            self._reload()
        made = [write(folder) for folder, write in ((self._helper(), sizes.write), (self._start(), start.write), (self._tasks(), tasks.write)) if os.path.isdir(folder)]
        if self._dressed() and contexts.there() and contexts.write(self._menus()):
            made.append(True)
        if any(made):
            self._reload()
        super().renew(config)

    def _stay(self, mode):
        edge = self._plasma(layout.ask(layout.CHANGE, {**dict.fromkeys(layout.KEYS, ""), **dict.fromkeys(layout.SIZES), "thick": None, "size": None, "desk": None, "ours": "", "wide": None, "high": None, "apart": False, "names": icons.programs.where(self.theme)})).strip()
        if self._apart(mode):
            sizes.write(self._helper())
        self._plasma(layout.ask(layout.GROUND, {"ground": around(mode)["skin"] or "", "round": self._apart(mode), "names": icons.programs.where(self.theme)}))
        self._trace(main(mode) if mode["hide"] in ("on", "windows") else "", edge)

    def _shaders(self): return os.path.join(self.data, "kwin", "shaders")

    def _ours(self):
        """The drawings of the round corners that are ours, in the folder of the user."""
        return [path for path in (os.path.join(self._shaders(), name) for name in overlays.CORNER_FILES) if "// Changed by TuxStyle" in Files._load(path)[-80:]]

    def _live(self, part):
        """Puts ours in the drawing of the round corners, that KWin looks for first in the folder of the user, or takes it out.
        That one is drawn at each frame, so nothing is stretched when a window changes its size. True when it is there."""
        ours, made = self._ours(), {}
        if part:
            for name in overlays.CORNER_FILES:
                path = os.path.join(self._shaders(), name)
                if os.path.exists(path) and path not in ours:  # somebody put another one there: it stays
                    return False
                plain = next(filter(None, (Files._load(os.path.join(folder, "kwin", "shaders", name)) for folder in GLib.get_system_data_dirs())), "")
                made[path] = overlays.live(plain, part) if plain else ""
            if not self.corners() or not all(made.values()):
                return False
        elif not ours:
            return False
        if part:
            self._outlined()
        if any(Files._load(path) != text for path, text in made.items()) or not part:
            for path in ours:
                os.unlink(path)
            for path, text in made.items():
                Files._save(path, text)
            for method in ("unloadEffect", "loadEffect"):  # it only reads the file when it starts
                self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", method, GLib.Variant("(s)", (CORNERS,)))
        else:
            self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "reconfigureEffect", GLib.Variant("(s)", (CORNERS,)))
        return bool(part)

    def _outlined(self):
        """A maximized window has no border and square corners, and the drawing knows it by the border that is not there. So for
        the other ones the border is always there, at least with an opacity that nobody sees."""
        for key, value in zip(self.OUTLINE[10:], ("true", "false", "false", "false")):
            self.set("kwinrc", "Round-Corners", key, value)
        for key in ("ActiveOutlineAlpha", "InactiveOutlineAlpha"):
            if self.get("kwinrc", "Round-Corners", key) == "0":
                self.set("kwinrc", "Round-Corners", key, 1)
        for key in ("Size", "InactiveCornerRadius"):  # without corners, KWin takes the window for an opaque one and does not paint what is behind it
            if self.get("kwinrc", "Round-Corners", key) == "0":
                self.set("kwinrc", "Round-Corners", key, 1)

    def _touch(self, colour, curve=12):
        """Edges for the finger, or none."""
        folder, where = os.path.join(self.data, "kwin", "scripts", overlays.TOUCH), ("org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting")
        self._bus(*where, "unloadScript", GLib.Variant("(s)", (overlays.TOUCH,)))
        if not colour:
            layout.drop_script(folder)
            self.set("kwinrc", "Plugins", overlays.TOUCH + "Enabled", "")
            return
        overlays.write_touch(folder, colour, curve)
        self.set("kwinrc", "Plugins", overlays.TOUCH + "Enabled", "true")
        self._bus(*where, "loadDeclarativeScript", GLib.Variant("(ss)", (os.path.join(folder, "contents", "ui", "main.qml"), overlays.TOUCH)))
        self._bus(*where, "start")

    SIDES, LEFT = ("ButtonsOnLeft", "ButtonsOnRight"), ["XIA", ""]

    def _sides(self, given):
        for key, value in zip(self.SIDES, given):
            self.set("kwinrc", "org.kde.kdecoration2", key, value)
            if given == self.LEFT and not value and self._writec:  # empty on purpose: without the key, KWin puts its own there too
                _run(self._writec, "--file", "kwinrc", "--group", "org.kde.kdecoration2", "--key", key, "")
        self._bus("org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure")

    OUTLINE = ("OutlineColor", "ActiveOutlineUseCustom", "ActiveOutlineUsePalette", "ActiveOutlineAlpha", "OutlineThickness", "InactiveOutlineColor", "InactiveOutlineUseCustom", "InactiveOutlineUsePalette", "InactiveOutlineAlpha", "InactiveOutlineThickness", "DisableOutlineMaximize", "DisableRoundMaximize", "DisableRoundTile", "DisableOutlineTile")

    def _decorate(self, library, theme):
        self.set("kwinrc", "org.kde.kdecoration2", "library", library)
        self.set("kwinrc", "org.kde.kdecoration2", "theme", theme)
        self._bus("org.kde.KWin", "/KWin", "org.kde.KWin", "reconfigure")

    def _dress_back(self, before, now):
        if before.get("outline") and before["outline"] != now["outline"]:
            for key, value in zip(self.OUTLINE, [*before["outline"], "", "", ""]):
                self.set("kwinrc", "Round-Corners", key, value)
            self._bus("org.kde.KWin", "/Effects", "org.kde.kwin.Effects", "reconfigureEffect", GLib.Variant("(s)", (CORNERS,)))
        if "deco" in before and before["deco"] != now["deco"]:
            self._decorate(*before["deco"])
        if "sides" in before and before["sides"] != now["sides"]:
            self._sides(before["sides"])
        if (now["air"] or now["live"]) and not before.get("air"):
            self._air(None)
        if now["touch"] and not before.get("touch"):
            self._touch("")
        if now["glass"] and not before.get("glass"):
            self._glass(None)
        self._sweep(os.path.join(self.data, "aurorae", "themes"))

    def corner(self, change=None, was=None):
        """What is on the bar and beside the clock, after one change; None: this Plasma did not tell."""
        new = sizes.write(self._helper())
        if new and self._plasma(corner.HAVE).strip() == "yes":
            self._reload()
        if was is not None:
            self._plasma(layout.ask(corner.PUT, was))
        number = self._plasma(corner.ASK).strip()
        for _again in range(20):
            time.sleep(.15)
            found = corner.read(self._plasma(corner.READ), number)
            if found:
                found["was"] = corner.kept(found)
                if change and corner.change(found, *change):
                    self._plasma(layout.ask(corner.PUT, corner.kept(found)))
                return found
        return None

    def _start(self): return os.path.join(self.data, "plasma", "plasmoids", start.NAME)

    def _tasks(self): return os.path.join(self.data, "plasma", "plasmoids", tasks.NAME)

    def start(self, on=None, was=None, change=None, mode=None):
        """Our own start menu: what it shows now. on: it takes the place of the one of Plasma, or gives it back; told: what left."""
        return self._ours_on_bar(start, self._start(), self._started(mode) if mode else {}, on, was, change)

    def tasks(self, on=None, was=None, change=None, mode=None):
        """The same for the programs of the bar."""
        return self._ours_on_bar(tasks, self._tasks(), {"look": self._started(mode)["look"]} if mode else {}, on, was, change)

    def popups(self, mode):
        if self._dressed():
            self._tell_menus(mode)

    def _menus(self): return os.path.join(self.data, "tuxstyle-qt")

    def _dressed(self): return os.path.isdir(self._menus())

    def contexts(self, on=None, was=None, change=None, mode=None):
        """The context menus of every Qt 6 program in the look of the mode, or as they were: what there is now, and the style of before."""
        config, folder, style = GLib.get_user_config_dir(), self._menus(), self.get("kdeglobals", "KDE", "widgetStyle")
        if on and not contexts.there():
            return {"on": self._dressed(), "some": False}
        if on:
            contexts.write(folder)
            contexts.script(config, folder)
            self._tell_menus(mode or {}, style if style != contexts.NAME else (was or {}).get("was") or "")
            self.set("kdeglobals", "KDE", "widgetStyle", contexts.NAME)
        elif on is False and self._dressed():
            self.set("kdeglobals", "KDE", "widgetStyle", (was or {}).get("was") or "")
            contexts.drop(config, folder)
        if on is not None:
            self._plugin_path(folder, on)
            self._say("/KGlobalSettings", "org.kde.KGlobalSettings", "notifyChange", GLib.Variant("(ii)", (2, 0)))  # the style is another one
            self._reload()  # the programs that the bar opens learn it from the bar
        return {"on": self._dressed(), "some": True, "was": style if style != contexts.NAME else ""}

    def _tell_menus(self, mode, base=None):
        """The look of the mode for the menus; the programs that are open read it with the next menu."""
        mode, config = clean(mode), GLib.get_user_config_dir()
        if base is None:
            try:
                with open(os.path.join(config, "tuxstyle", "menus.conf"), encoding="utf-8") as file:
                    base = (re.findall(r"(?m)^base=(.*)$", file.read()) or [""])[0]
            except OSError:
                base = ""
        level = next((mode[key] for key in ("ctx_o", "bar") if mode[key] is not None), 90)  # the same ground as the bar, unless the mode says another one
        contexts.tell(config, contexts.conf(self._started(mode)["look"], level / 100, base or "breeze"))

    @staticmethod
    def _plugin_path(folder, on):
        """Where Qt looks for its parts, for what opens from now on, without leaving the session."""
        found = _run("systemctl", "--user", "show-environment")
        now = (re.findall(r"(?m)^QT_PLUGIN_PATH=(.*)$", found.stdout if found else "") or [os.environ.get("QT_PLUGIN_PATH", "")])[0]
        new = contexts.paths(now, folder, on)
        _run("systemctl", "--user", *(["set-environment", "QT_PLUGIN_PATH=" + new] if new else ["unset-environment", "QT_PLUGIN_PATH"]))
        Plasma._bus("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus", "UpdateActivationEnvironment", GLib.Variant("(a{ss})", ({"QT_PLUGIN_PATH": new},)))

    def _ours_on_bar(self, part, folder, dressed, on, was, change):
        told = None
        known = os.path.isdir(folder)
        if on and part.write(folder) and known:  # a new one is found at once; only another version needs the bar to start again
            self._reload()
        if on is not None:
            try:
                told = json.loads(self._plasma(layout.ask(part.SWAP, {**(was or {}), "on": on, "set": dressed if on else {}})) or "null")
            except ValueError:
                pass
            time.sleep(.6)
            if told and self._plasma(layout.WHOLE).strip() == "no":
                self._reload()
        elif change:
            self._plasma(layout.ask(part.SET, change))
        try:
            return {**json.loads(self._plasma(part.READ)), "told": told}
        except ValueError:
            return None

    @staticmethod
    def _started(mode):
        found = around(mode)
        return {**start.sizes({**mode, **layout.menu(mode)}), "look": start.look(mode, found["hem"] if found["hem"] != "none" else "", found["skin"])}

    def _reload(self):
        """Plasma reads a widget only when it starts: the bar starts again, by itself, in a few seconds. The programs stay open."""
        service = "plasma-plasmashell.service"
        found = _run("systemctl", "--user", "is-active", service)
        if not found or found.stdout.strip() != "active":
            return
        self._plasma(layout.WAIT)
        _run("systemctl", "--user", "restart", service)
        self._settled()

    def _settled(self):
        """The bar answers before its widgets are in place, and one that changes then leaves it empty: wait for all of them."""
        for _again in range(80):
            time.sleep(.25)
            if self._plasma(layout.READY).strip() == "yes":
                time.sleep(.5)
                return

    def _helper(self): return os.path.join(self.data, "plasma", "plasmoids", sizes.NAME)

    def _come_out(self, edge):
        """How the bar hides, when it is about to change its side: "" when it stays."""
        was = self._plasma(layout.ask(layout.OUT, {"edge": edge})).strip()
        if was not in ("", "none"):
            time.sleep(.8)
        return was

    def _hide(self, how, moved):
        if how:
            if moved and how != "none":
                time.sleep(.8)
            self._plasma(layout.ask(layout.HIDE, {"hide": how}))

    @staticmethod
    def _apart(mode): return any(mode[key] not in ("", None) for key in ("curve", "menus", "hem", "hem_w"))

    def arrange(self, mode):
        size = mode["size"]
        apart = self._apart(mode)
        if apart or any(mode[key] is not None for key in ("launch", "apps", "gap", "cols", "rows")) or mode["peek"] or mode["align"] == "center":
            there = os.path.isdir(self._helper())
            if sizes.write(self._helper()) and there:
                self._reload()
        if os.path.isdir(self._start()):
            self._plasma(layout.ask(start.SET, self._started(mode)))
        if os.path.isdir(self._tasks()):
            self._plasma(layout.ask(tasks.SET, {"look": self._started(mode)["look"]}))
        was = self._come_out(mode["edge"])
        edge = self._plasma(layout.ask(layout.CHANGE, {**{key: mode[key] for key in (*layout.KEYS, *layout.SIZES)}, "ground": around(mode)["skin"] or "", "ours": forecast.NAME if os.path.isdir(self._forecast()) else "", "float": mode["float"], "wide": mode["menu_w"], "high": mode["menu_h"], "apart": apart, "names": icons.programs.where(self.theme), "desk": layout.desk_size(size) if size else None}))
        self._hide(layout.HIDING.get(mode["hide"], was), was)
        self._trace(main(mode) if mode["hide"] in ("on", "windows") else "", mode["edge"] or edge.strip())
        mode = {**mode, **layout.menu(mode)}
        if mode["start"] or mode["menu_w"] or mode["menu_h"]:
            self._middle((mode["start"] == "center" and (mode["edge"] or edge.strip()) in ("top", "bottom"), *((0, 0) if mode["start"] == "end" else (mode["menu_w"] or 0, mode["menu_h"] or 0))))  # beside a bar on the side, the menu stays with its button
        for key in ("IconSize", "PreviewSize") if size else ():
            self.set("dolphinrc", "IconsMode", key, size)

    def restore(self, before):
        now, had = self.read(), before.get("scheme")
        if before.get("layout") and before["layout"] != now["layout"]:
            try:
                had_ = {**json.loads(before["layout"]), "sky": bool(self.coming and self.coming["weather"]), "hid": bool((before.get("mode") or {}).get("hide"))}
                was = self._come_out((had_.get("bar") or {}).get("edge"))
                if self._plasma(layout.ask(layout.BACK, had_)).strip() == "again":
                    time.sleep(.5)
                    if self._plasma(layout.ask(layout.BACK, {**had_, "last": True})).strip() != "kept":
                        sizes.drop(self._helper())
                if was and (had_["bar"].get("hiding") or "none") != "none":
                    self._hide("none", was)
                    self._hide(had_["bar"]["hiding"], was)
            except ValueError:
                pass
        self._dress_back(before, now)
        if self.get("kwinrc", "Plugins", effects.NAME + "Enabled") or before.get("effects", now["effects"]) != now["effects"]:
            self._no_moves()
            self._put_effects(before.get("effects", now["effects"]), now["effects"])
        self._trace("")
        if now["middle"] and not before.get("middle"):
            self._middle(None)
        if before.get("haze", now["haze"]) != now["haze"]:
            self._clear(before["haze"])
        for key, value in zip(("IconSize", "PreviewSize"), before.get("files", ())):
            self.set("dolphinrc", "IconsMode", key, value)
        if "fonts" in before and before["fonts"] != now["fonts"]:
            self._put_fonts(before["fonts"])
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
        for path in glob.glob(os.path.join(self._schemes(), PREFIX + "*.colors")):
            os.unlink(path)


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
    can = ("icons", "accent", "curve", "menus", "paper", "title", "frame", "rim", "rest", "buttons", "skin", "hem", "hem_w", "frame_o", "rest_o", "hem_o", *WORDS)
    bar_css = ""  # how the CSS calls the bar, where it is a GTK 3 program that does not know opacity

    def _folders(self): return (*THEMES, os.path.join(self.data, "themes"), os.path.expanduser("~/.themes"))

    def apply(self, mode, before):
        worked, before = super().apply(mode, before)
        config, light = GLib.get_user_config_dir(), self.light()
        extra = f"{self.bar_css} {{ background-color: {gtk.rgba(light, mode['bar'], self.ground(mode))}; background-image: none; box-shadow: none; }}" if self.bar_css and mode["bar"] is not None else ""
        found = {key: value if key in self.can else "" for key, value in wanted(mode).items()}
        more = windows.sheet(found["paper"], found["title"], found["frame"], mode["buttons"] if "buttons" in self.can else "", main(mode), bool(mode["tint"]), light, found["rest"], mode["rim"] if "rim" in self.can else None, own_buttons(mode), mode["frame_o"], mode["rest_o"], *words(mode), mode["b_o"])
        menu = {"skin": around(mode)["skin"], "hem": gtk.faint(around(mode)["hem"], mode["hem_o"]), "thick": mode["hem_w"]}
        for version in (3, 4):
            gtk.put(config, version, "\n".join(filter(None, (gtk.sheet(version, highlight(mode), mode["curve"], mode["menus"], light, extra, **menu), more))))
        return worked, before

    def restore(self, before):
        for version in (3, 4):
            gtk.put(GLib.get_user_config_dir(), version, "")


def _shell(mode, light, menus, bar):
    """The CSS of the shells of GNOME and Cinnamon, that has the words of the GTK one but its own names. menus and bar: the names."""
    out, found = [], around(mode)
    if mode["curve"] is not None:
        out.append(f"{menus} {{ border-radius: {mode['curve']}px; }}")
    if mode["menus"] is not None:
        out.append(f"{menus} {{ background-color: {gtk.rgba(light, mode['menus'], found['skin'])}; background-gradient-direction: none; }}")
    if mode["bar"] is not None:
        out.append(f"{bar} {{ background-color: {gtk.rgba(light, mode['bar'], found['skin'])}; background-gradient-direction: none; border-image: none; box-shadow: none; }}")
    out.append(gtk.around(menus, found["skin"], gtk.faint(found["hem"], mode["hem_o"]), mode["hem_w"]))
    if found["skin"]:
        names = ", ".join(f"{one} {what}" for one in bar.split(", ") for what in (".panel-button", ".applet-label", ".applet-icon"))
        out += [f"{bar}, {names} {{ color: {gtk.ink(found['skin'])}; }}", ", ".join(f"{one} {what}" for one in menus.split(", ") for what in (".popup-menu-item", ".menu-application-button-label", ".menu-category-button-label")) + f" {{ color: {gtk.ink(found['skin'])}; }}"]
    if found["strip"]:
        out.append(f"{bar} {{ border: {'none' if found['strip'] == 'none' else '1px solid ' + gtk.faint(found['strip'], mode['strip_o'])}; }}")
    return "\n".join(filter(None, out)) + "\n"


class Settings(Gtk):
    """The ones that keep it in GSettings: GNOME, Cinnamon, MATE, Budgie, Unity, Pantheon."""
    own = ("paper", "title", "frame", "rim", "rest", "buttons")  # where another program draws the title bars, only the background
    files, sizes = "org.gnome.nautilus.icon-view", ("small", "small-plus", "medium", "large", "extra-large")  # the file manager and its sizes

    def __init__(self, name, schema):
        super().__init__()
        self.name = name
        self._settings, self._keys = self._open(schema)
        self._zoom, _keys = self._open(self.files)
        self.can = ("icons", *(("accent", "curve", "menus", "skin", "hem", "hem_w", "hem_o", *self.own) if "icon-theme" in self._keys else ()), *(("scheme",) if self._keys & {"color-scheme", "gtk-theme"} else ()), *(("font", "font_s", "font_b", "font_i", *WORDS) if "font-name" in self._keys else ()), *(("size",) if self._zoom else ())) if "icon-theme" in self._keys else ()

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
        return {**{key: _value(self._settings, key) for key in ("icon-theme", "gtk-theme", "accent-color", "color-scheme", "font-name") if key in self._keys}, **({"zoom": _value(self._zoom, "default-zoom-level")} if self._zoom else {})}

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

    def font(self, mode):
        """GTK writes a font as "Family Bold Italic 11"."""
        found = re.match(r"(.*?)((?: (?:Bold|Italic|Regular))*) (\d+(?:\.\d+)?)$", self._settings.get_string("font-name")) if "font-name" in self._keys else None
        if not found:
            return
        name, style, size = found.groups()
        bold = " Bold" if mode["font_b"] == "on" or not mode["font_b"] and "Bold" in style else ""
        italic = " Italic" if mode["font_i"] == "on" or not mode["font_i"] and "Italic" in style else ""
        self._put("font-name", f"{mode['font'] or name}{bold}{italic} {mode['font_s'] or float(size):g}")

    def arrange(self, mode):
        if mode["size"] and self._zoom:
            self._zoom.set_string("default-zoom-level", layout.step(mode["size"], *self.sizes))
        Gio.Settings.sync()

    def restore(self, before):
        super().restore(before)
        for key in ("icon-theme", "gtk-theme", "accent-color", "color-scheme", "font-name"):
            if key in before and key in self._keys:
                _choose(self._settings, key, before[key])
        if self._zoom and "zoom" in before:
            _choose(self._zoom, "default-zoom-level", before["zoom"])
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
            self.can += ("bar", "strip", "strip_o")
        self._dock = self._find_dock()
        if self._dock:
            self.can += ("edge", "thick", "align", "start", "hide")

    def _find_dock(self):
        """Dash to Dock, or the one of Ubuntu, that is the same: GNOME has no bar with the programs of its own."""
        on = self._shell.get_strv("enabled-extensions") if self._shell else []
        for name in ("dash-to-dock@micxgx.gmail.com", "ubuntu-dock@ubuntu.com"):
            place = next((p for p in (os.path.join(self.data, "gnome-shell", "extensions", name), f"/usr/share/gnome-shell/extensions/{name}") if os.path.isdir(p)), None)
            if place and (name in on or name.startswith("ubuntu")):
                own = os.path.join(place, "schemas")
                found, keys = self._open("org.gnome.shell.extensions.dash-to-dock", folder=own if os.path.exists(os.path.join(own, "gschemas.compiled")) else None)
                if set(self.DOCK) <= keys:
                    return found
        return None

    def arrange(self, mode):
        super().arrange(mode)
        if self._dock:
            for key, value in (("dock-position", mode["edge"].upper() and GLib.Variant("s", mode["edge"].upper())), ("dash-max-icon-size", mode["thick"] and GLib.Variant("i", max(16, mode["thick"] - 8))),
                               *((key, mode["hide"] and GLib.Variant("b", on)) for key, on in (("dock-fixed", mode["hide"] == "no"), ("autohide", True), ("intellihide", mode["hide"] == "windows"))),
                               ("always-center-icons", mode["align"] and GLib.Variant("b", mode["align"] == "center")), ("show-apps-at-top", mode["start"] and GLib.Variant("b", True))):
                if value:
                    self._dock.set_value(key, value)
            Gio.Settings.sync()

    DOCK = ("dock-position", "dash-max-icon-size", "always-center-icons", "show-apps-at-top", "dock-fixed", "autohide", "intellihide")

    def read(self):
        return {**super().read(), **({"dock": {key: self._dock.get_user_value(key) and self._dock.get_user_value(key).print_(True) for key in self.DOCK}} if self._dock else {}), **({"shell": _value(self._theme, "name"), "extensions": self._shell.get_strv("enabled-extensions")} if "bar" in self.can else {})}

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
        for key, text in before.get("dock", {}).items() if self._dock else ():
            if text:
                self._dock.set_value(key, GLib.Variant.parse(None, text, None, None))
            else:
                self._dock.reset(key)
        Gio.Settings.sync()


class Cinnamon(Settings):
    own = ("paper",)
    files, sizes = "org.nemo.icon-view", ("smaller", "small", "standard", "large", "larger")
    PANELS = ("panels-enabled", "panels-height", "enabled-applets", "panels-autohide")

    def __init__(self):
        super().__init__("Cinnamon", "org.cinnamon.desktop.interface")
        self._theme, keys = self._open("org.cinnamon.theme")
        self._portal, _keys = self._open("org.x.apps.portal")
        if self._theme and "name" in keys:
            self.can += ("bar",)
        self._panels, keys = self._open("org.cinnamon")
        if set(self.PANELS) <= keys:
            self.can += ("edge", "thick", "align", "start", "align_end", "hide")
        else:
            self._panels = None

    def arrange(self, mode):
        super().arrange(mode)
        if not self._panels:
            return
        applets = self._panels.get_strv("enabled-applets")
        main = next((a.split(":")[0].removeprefix("panel") for a in applets if "window-list@" in a), "1")
        rows = [row.split(":") for row in self._panels.get_strv("panels-enabled")]
        mine = next((row for row in rows if row[0] == main), None)
        if mode["edge"] and mine and mine[2] != mode["edge"]:
            for row in rows:
                if row is not mine and row[1:] == [mine[1], mode["edge"]]:
                    row[2] = mine[2]
            mine[2] = mode["edge"]
            self._panels.set_strv("panels-enabled", [":".join(row) for row in rows])
        if mode["thick"]:
            others = [row for row in self._panels.get_strv("panels-height") if row.split(":")[0] != main]
            self._panels.set_strv("panels-height", [*others, f"{main}:{mode['thick']}"])
        if mode["hide"]:
            others = [row for row in self._panels.get_strv("panels-autohide") if row.split(":")[0] != main]
            self._panels.set_strv("panels-autohide", [*others, f"{main}:" + {"no": "false", "on": "true", "windows": "intel"}[mode["hide"]]])
        if mode["align"] or mode["start"]:
            self._panels.set_strv("enabled-applets", layout.cinnamon(applets, mode["align"], mode["start"]))
        Gio.Settings.sync()

    def read(self):
        return {**super().read(), **({"panels": {key: self._panels.get_strv(key) if self._panels.get_user_value(key) else None for key in self.PANELS}} if self._panels else {}), **({"shell": _value(self._theme, "name")} if self._theme else {}), **({"portal": _value(self._portal, "color-scheme")} if self._portal else {})}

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
        for key, value in before.get("panels", {}).items() if self._panels else ():
            if value is None:
                self._panels.reset(key)
            elif value != self._panels.get_strv(key):
                self._panels.set_strv(key, value)
        Gio.Settings.sync()


class Mate(Settings):
    own = ("paper",)
    files, sizes = "org.mate.caja.icon-view", ("smaller", "small", "standard", "large", "larger")

    def __init__(self):
        super().__init__("MATE", "org.mate.interface")
        self._general, keys = self._open("org.mate.panel")
        if self._general and "toplevel-id-list" in keys:
            self.can += ("bar", "edge", "thick", "hide")

    def _tops(self):
        """[(the panel, its settings)], the one with the list of windows first."""
        tops = {one: self._open("org.mate.panel.toplevel", f"/org/mate/panel/toplevels/{one}/")[0] for one in self._general.get_strv("toplevel-id-list")} if "edge" in self.can else {}
        main = ""
        for one in self._general.get_strv("object-id-list") if tops else ():
            found, _keys = self._open("org.mate.panel.object", f"/org/mate/panel/objects/{one}/")
            if found and "WindowListApplet" in found.get_string("applet-iid"):
                main = found.get_string("toplevel-id")
        return sorted(((one, top) for one, top in tops.items() if top), key=lambda pair: pair[0] != main)

    def arrange(self, mode):
        super().arrange(mode)
        tops = self._tops()
        if mode["edge"] and tops and tops[0][1].get_string("orientation") != mode["edge"]:
            was = tops[0][1].get_string("orientation")
            for _one, top in tops[1:]:
                if top.get_string("orientation") == mode["edge"]:
                    top.set_string("orientation", was)
            tops[0][1].set_string("orientation", mode["edge"])
        for _one, top in tops if mode["thick"] else ():
            top.set_int("size", mode["thick"])
        for _one, top in tops[:1] if mode["hide"] else ():
            if _knows(top, "auto-hide"):
                top.set_boolean("auto-hide", mode["hide"] != "no")
        Gio.Settings.sync()

    def _bars(self):
        for one in self._general.get_strv("toplevel-id-list") if "bar" in self.can else ():
            found, _keys = self._open("org.mate.panel.toplevel.background", f"/org/mate/panel/toplevels/{one}/background/")
            if found:
                yield one, found

    def read(self):
        return {**super().read(), "bars": {one: [_value(bar, "type"), _value(bar, "color")] for one, bar in self._bars()},
                "tops": {one: [_value(top, "orientation"), top.get_int("size") if top.get_user_value("size") else None, top.get_boolean("auto-hide") if _knows(top, "auto-hide") and top.get_user_value("auto-hide") else None] for one, top in self._tops()}}

    def shape(self, mode, code):
        for _one, bar in self._bars() if mode["bar"] is not None else ():
            bar.set_string("color", gtk.rgba(self.light(), mode["bar"], self.ground(mode)))
            bar.set_string("type", "color")
        Gio.Settings.sync()

    def restore(self, before):
        super().restore(before)
        for one, bar in self._bars():
            if one in before.get("bars", {}):
                _choose(bar, "type", before["bars"][one][0])
                _choose(bar, "color", before["bars"][one][1])
        for one, top in self._tops():
            if one in before.get("tops", {}):
                edge, size, *hidden = before["tops"][one]
                if hidden and _knows(top, "auto-hide"):
                    top.reset("auto-hide") if hidden[0] is None else top.set_boolean("auto-hide", hidden[0])
                _choose(top, "orientation", edge)
                top.reset("size") if size is None else top.set_int("size", size)
        Gio.Settings.sync()


class Budgie(Settings):
    bar_css = ".budgie-panel, .budgie-panel.transparent"

    def __init__(self):
        super().__init__("Budgie", "org.gnome.desktop.interface")
        self.can += ("bar",)
        self._general, keys = self._open("com.solus-project.budgie-panel")
        if self._general and "panels" in keys:
            self.can += ("edge", "thick", "align", "start", "align_end", "hide")

    def _pieces(self):
        """(the settings of the panel with the list of windows, {applet: its settings})."""
        for one in self._general.get_strv("panels") if "edge" in self.can else ():
            panel, _keys = self._open("com.solus-project.budgie-panel.panel", f"/com/solus-project/budgie-panel/panels/{{{one.strip('{}')}}}/")
            applets = {name: self._open("com.solus-project.budgie-panel.applet", f"/com/solus-project/budgie-panel/applets/{{{name.strip('{}')}}}/")[0] for name in panel.get_strv("applets")} if panel else {}
            if any("Task List" in a.get_string("name") for a in applets.values() if a):
                return panel, applets
        return None, {}

    def arrange(self, mode):
        super().arrange(mode)
        panel, applets = self._pieces()
        if not panel:
            return
        if mode["edge"]:
            panel.set_string("location", mode["edge"])
        if mode["thick"]:
            panel.set_int("size", mode["thick"])
        if mode["hide"] and _knows(panel, "autohide"):
            panel.set_string("autohide", {"no": "none", "on": "automatic", "windows": "intelligent"}[mode["hide"]])
        if mode["align"] or mode["start"]:
            tasks = next(a for a in applets.values() if "Task List" in a.get_string("name"))
            menu = next((a for a in applets.values() if "Menu" in a.get_string("name")), None)
            home = mode["align"] or tasks.get_string("alignment")
            place = mode["start"] or (menu.get_string("alignment") if menu else "")
            if place == "center" and home == "start":
                place = "start"
            if menu:
                menu.set_string("alignment", place)
                menu.set_int("position", 0 if place != "end" else 1 + max((a.get_int("position") + (home == "end") for a in applets.values() if a is not menu and a.get_string("alignment") == "end"), default=0))
            others = sorted((a for a in applets.values() if a not in (tasks, menu) and a.get_string("alignment") == home), key=lambda a: a.get_int("position"))
            row = [*others, tasks] if home == "start" else [tasks, *others]
            tasks.set_string("alignment", home)
            for i, one in enumerate(row):
                one.set_int("position", i + (place == home != "end"))
        self._again()

    @staticmethod
    def _again():
        """The panel only reads its places when it opens."""
        Gio.Settings.sync()
        if _tool("budgie-panel"):
            subprocess.Popen(["budgie-panel", "--replace"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)

    def _places(self):
        panel, applets = self._pieces()
        return {"panel": [_value(panel, "location"), panel.get_int("size"), *([_value(panel, "autohide")] if _knows(panel, "autohide") else [])], "applets": {name: [a.get_string("alignment"), a.get_int("position")] for name, a in applets.items()}} if panel else {}

    def read(self): return {**super().read(), "places": self._places()}

    def restore(self, before):
        super().restore(before)
        was = before.get("places")
        if was and was != self._places():
            panel, applets = self._pieces()
            _choose(panel, "location", was["panel"][0])
            panel.set_int("size", was["panel"][1])
            if len(was["panel"]) > 2:
                _choose(panel, "autohide", was["panel"][2])
            for name, (side, position) in was["applets"].items():
                if name in applets:
                    applets[name].set_string("alignment", side)
                    applets[name].set_int("position", position)
            self._again()


class Xfce(Gtk):
    name, can = "Xfce", ("icons", "accent", "scheme", "curve", "bar", "menus", "skin", "hem", "hem_w", "paper", *(key for key in layout.KEYS if key not in ("weather", "float")), "align_end")
    EDGES = {"top": ("6", "9", "0"), "bottom": ("8", "10", "0"), "left": ("6", "7", "2"), "right": ("2", "3", "2")}  # where Xfce snaps a long bar and a short one, and its mode
    ZOOM = tuple(f"THUNAR_ZOOM_LEVEL_{n}_PERCENT" for n in (50, 75, 100, 150, 200))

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
                "places": {key: self._get("xfce4-panel", key) for bar in self._bars() for key in (bar + "/position", bar + "/mode", bar + "/size", bar + "/icon-size", bar + "/autohide-behavior")},
                "row": self._row(), "zoom": self._get("thunar", "/last-icon-view-zoom-level"), "desk": self._get("xfce4-desktop", "/desktop-icons/icon-size"),
                "bars": {bar: [self._get("xfce4-panel", bar + "/background-style"), re.findall(r"^[\d.,]+$", self._get("xfce4-panel", bar + "/background-rgba") or "", re.M)] for bar in self._bars()}}

    def light(self): return not re.search("dark", self._theme(), re.I)

    def _set(self, key, value):
        found = self._ask("xsettings", key, *(("-n", "-t", "string", "-s", value) if value is not None else ("-r",)))
        return bool(found and found.returncode == 0)

    def icons(self, theme): return self._set("/Net/IconThemeName", theme)

    def scheme(self, light):
        if light != self.light():
            self._set("/Net/ThemeName", twin(self._theme(), light, self._folders()))

    def _write(self, channel, key, kind, value):
        self._ask(channel, key, *(("-n", "-t", kind, "-s", str(value)) if value is not None else ("-r",)))

    def _kind(self, number): return self._get("xfce4-panel", f"/plugins/plugin-{number}") or ""

    def _row(self):
        """The panel with the list of windows and what is in it: [panel, [numbers]]."""
        for bar in self._bars():
            row = re.findall(r"^\d+$", self._get("xfce4-panel", bar + "/plugin-ids") or "", re.M)
            if any(self._kind(n).split("\n")[0] in ("tasklist", "docklike") for n in row):
                return [bar, row]
        return ["", []]

    def _set_row(self, bar, row):
        self._ask("xfce4-panel", bar + "/plugin-ids", "-n", "-a", *(word for n in row for word in ("-t", "int", "-s", n)))

    def _long(self, bar): return (self._get("xfce4-panel", bar + "/length") or "100").split(".")[0].split(",")[0] not in ("0", "1")

    def _snap(self, bar, edge):
        long, short, way = self.EDGES[edge]
        self._write("xfce4-panel", bar + "/mode", "uint", way)
        self._write("xfce4-panel", bar + "/position", "string", f"p={long if self._long(bar) else short};x=0;y=0")

    def _edge(self, bar):
        where, way = (self._get("xfce4-panel", bar + "/position") or "").split(";")[0].removeprefix("p="), self._get("xfce4-panel", bar + "/mode") or "0"
        return next((edge for edge, (long, short, mode) in self.EDGES.items() if where in (long, short) and (mode == "0") == (way == "0")), "bottom" if where == "12" else "top")

    def arrange(self, mode):
        bar, row = self._row()
        if bar and mode["edge"]:
            was = self._edge(bar)
            for other in self._bars():
                if other != bar and was != mode["edge"] == self._edge(other):
                    self._snap(other, was)
            self._snap(bar, mode["edge"])
        if bar and mode["thick"]:
            self._write("xfce4-panel", bar + "/size", "uint", mode["thick"])
            self._write("xfce4-panel", bar + "/icon-size", "uint", 0)
        if bar and mode["hide"]:
            self._write("xfce4-panel", bar + "/autohide-behavior", "uint", {"no": 0, "windows": 1, "on": 2}[mode["hide"]])
        if bar and (mode["align"] or mode["start"]):
            self._centre(bar, row, mode["align"], mode["start"])
            _run("xfce4-panel", "-r")
        if mode["size"]:
            self._write("thunar", "/last-icon-view-zoom-level", "string", layout.step(mode["size"], *self.ZOOM))
            self._write("xfce4-desktop", "/desktop-icons/icon-size", "uint", mode["size"])

    def _centre(self, bar, row, align, start):
        wide = [n for n in row if self._kind(n) == "separator" and self._get("xfce4-panel", f"/plugins/plugin-{n}/expand") == "true"]
        tasks = next(n for n in row if self._kind(n) in ("tasklist", "docklike"))
        menu = next((n for n in row if self._kind(n) in ("applicationsmenu", "whiskermenu")), None)
        first = row.index(wide[0]) if wide else len(row)
        here, last = row.index(tasks), row.index(wide[-1]) if wide else len(row)
        home = align or ("start" if first > here else "center" if last > here else "end")
        spot = start or ("start" if menu is None or row.index(menu) < min(first, here) else "end" if wide and row.index(menu) > max(here, last) else "center")
        if home == "start" and spot == "center":
            spot = "start"
        found = _run("xfconf-query", "-c", "xfce4-panel", "-l")
        number = max((int(n) for n in re.findall(r"^/plugins/plugin-(\d+)", found.stdout if found else "", re.M)), default=0)
        while len(wide) < (2 if home == "center" or home == "end" and spot == "center" else 1):
            number += 1
            self._write("xfce4-panel", f"/plugins/plugin-{number}", "string", "separator")
            self._write("xfce4-panel", f"/plugins/plugin-{number}/expand", "bool", "true")
            self._write("xfce4-panel", f"/plugins/plugin-{number}/style", "uint", 0)
            wide.append(str(number))
        rest = [n for n in row if n not in (*wide, tasks, menu)]
        left, right, head = [n for n in rest if row.index(n) < here], [n for n in rest if row.index(n) > here], [menu] if menu else []
        begin, end, middle = head if spot == "start" else [], head if spot == "end" else [], head if spot == "center" else []
        if home == "start":
            self._set_row(bar, [*begin, *left, tasks, *wide, *right, *end])
        elif home == "end":
            self._set_row(bar, [*begin, *left, *([wide[0], *middle, *wide[1:]] if middle else wide), tasks, *right, *end])
        elif middle:
            self._set_row(bar, [wide[0], *middle, *left, tasks, *wide[1:], *right])
        else:
            self._set_row(bar, [*begin, *left, wide[0], tasks, *wide[1:], *right, *end])

    def _put_back(self, before):
        for key, value in before.get("places", {}).items():
            if value != self._get("xfce4-panel", key):
                self._write("xfce4-panel", key, "string" if key.endswith("position") else "uint", value)
        bar, row = before.get("row") or ["", []]
        now = self._row()[1]
        if bar and row != now:
            self._set_row(bar, row)
            for number in set(now) - set(row):
                if self._kind(number) == "separator":
                    self._ask("xfce4-panel", f"/plugins/plugin-{number}", "-r", "-R")
            _run("xfce4-panel", "-r")
        if "zoom" in before:
            self._write("thunar", "/last-icon-view-zoom-level", "string", before["zoom"])
            self._write("xfce4-desktop", "/desktop-icons/icon-size", "uint", before["desk"])

    def _bar(self, bar, style, colour):
        self._ask("xfce4-panel", bar + "/background-rgba", *(("-n", "-a", *(word for v in colour for word in ("-t", "double", "-s", v))) if len(colour) == 4 else ("-r",)))
        self._ask("xfce4-panel", bar + "/background-style", *(("-n", "-t", "uint", "-s", style) if style is not None else ("-r",)))

    def shape(self, mode, code):
        for bar in self._bars() if mode["bar"] is not None else ():
            self._bar(bar, "1", [*((f"{c / 255:.3g}" for c in windows.rgb(self.ground(mode) or ("#fafafa" if self.light() else "#0a0a0a")))), f"{mode['bar'] / 100:g}"])

    def restore(self, before):
        super().restore(before)
        self._set("/Net/IconThemeName", before.get("icons") or None)
        if "theme" in before:
            self._set("/Net/ThemeName", before["theme"])
        for bar, (style, colour) in before.get("bars", {}).items():
            self._bar(bar, style, colour)
        self._put_back(before)


class Files(Gtk):
    """LXQt, COSMIC and the window managers without a desktop: a line in a file."""

    def __init__(self, name):
        super().__init__()
        self.name, config = name, GLib.get_user_config_dir()
        self._files = [(os.path.join(config, "gtk-3.0", "settings.ini"), "Settings", "gtk-icon-theme-name"), (os.path.join(config, "gtk-4.0", "settings.ini"), "Settings", "gtk-icon-theme-name")]
        if name == "LXQt":
            self._files.append((os.path.join(config, "lxqt", "lxqt.conf"), "General", "icon_theme"))
            self._panel, self._look = os.path.join(config, "lxqt", "panel.conf"), os.path.join(config, "lxqt", "lxqt.conf")
            self.can = ("icons", "accent", "curve", "menus", "skin", "hem", "hem_w", "paper", "bar", "scheme", "edge", "thick", "size", "hide")
            self._view = os.path.join(config, "pcmanfm-qt", "lxqt", "settings.conf")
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
            found["panel"], found["look"], found["view"] = self._load(self._panel), self._load(self._look), {key: (re.findall(rf"^{key}=(.*)$", self._load(self._view), re.M) or [""])[0] for key in ("BigIconSize", "DesktopIconSize")}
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
        was, around_it = there(), None
        if was:
            try:  # the panel finds its list of parts by what the session told it
                with open(f"/proc/{_run('pgrep', '-u', str(os.getuid()), '-o', '-x', 'lxqt-panel').stdout.strip()}/environ", encoding="utf-8", errors="surrogateescape") as file:
                    around_it = dict(one.split("=", 1) for one in file.read().split("\0") if "=" in one)
            except (OSError, AttributeError):
                pass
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
            subprocess.Popen(["lxqt-panel"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=around_it)

    @staticmethod
    def _bare(text): return sorted(text.split("\n"))

    def _bar(self, text, **values):
        """The same lines in each panel."""
        text = text or next((t for t in map(self._load, ("/etc/xdg/lxqt/panel.conf", "/usr/share/lxqt/panel.conf")) if t), "")
        listed = re.findall(r"[\w-]+", (re.findall(r"^panels=(.*)$", text, re.M) or [""])[0])
        for panel in listed or re.findall(r"^\[(panel\d+)\]$", text, re.M):  # it leaves the list out when there is only one
            piece = re.search(rf"^\[{re.escape(panel)}\]\n(?:(?!\[).*\n?)*", text, re.M)
            if piece:
                kept = re.sub(rf"^(?:{'|'.join(map(re.escape, values))})=.*\n?", "", piece[0], flags=re.M)
                text = text.replace(piece[0], kept.replace(f"[{panel}]\n", f"[{panel}]\n" + "".join(f"{key}={value}\n" for key, value in values.items()), 1))
        return text

    def shape(self, mode, code):
        if self.name == "LXQt" and mode["bar"] is not None:
            self._panels(lambda text: self._bar(text, **{"opacity": mode["bar"], "background-color": self.ground(mode) or ("#fafbfc" if self.light() else "#0a0a0a")}))

    def arrange(self, mode):
        lines = {**({"position": mode["edge"].capitalize()} if mode["edge"] else {}), **({"panelSize": mode["thick"], "iconSize": max(16, round(mode["thick"] * .7))} if mode["thick"] else {}), **({"hidable": str(mode["hide"] != "no").lower(), "hide-on-overlap": str(mode["hide"] == "windows").lower(), "visible-margin": "true"} if mode["hide"] else {})}
        if lines:
            self._panels(lambda text: self._bar(text, **lines))
        if mode["size"]:
            self._line(self._view, "FolderView", "BigIconSize", str(mode["size"]))
            self._line(self._view, "Desktop", "DesktopIconSize", str(mode["size"]))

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
            for (key, value), group in zip(before.get("view", {}).items(), ("FolderView", "Desktop")):
                self._line(self._view, group, key, value)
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
