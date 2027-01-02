"""The window, and what goes between the page in it (web/) and the system. The page comes from the program itself, by an
address that only exists in this window: nothing listens on the network, and nothing from outside can be opened in it."""
import base64
import json
import mimetypes
import os
import re
import sys
import threading
import time

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk  # noqa: E402

for version in ("4.1", "4.0"):
    try:
        gi.require_version("WebKit2", version)
        break
    except ValueError:
        continue
from gi.repository import WebKit2  # noqa: E402

from . import APP_ID, __version__, contexts, corner, desktop, effects, i18n, icons, modes, start, tasks, tray, update  # noqa: E402
from .config import Config, colours  # noqa: E402
from .update import Updater, lasting, timer  # noqa: E402

HERE = os.path.dirname(os.path.realpath(__file__))
WEB = os.path.join(HERE, "web")
LINKS = {"appindicator": "https://extensions.gnome.org/extension/615/appindicator-support/", "support": "https://ramosbiro.github.io/apoio/", "whats_new": "https://github.com/ramosbiro/tuxstyle/releases", "website": "https://ramosbiro.github.io/tuxstyle/", "code": "https://github.com/ramosbiro/tuxstyle", "report": "https://github.com/ramosbiro/tuxstyle/issues/new/choose"}
POLICY = "default-src tuxstyle:; style-src tuxstyle: 'unsafe-inline'; img-src tuxstyle: data:; object-src 'none'; base-uri 'none'; form-action 'none'"


def fit(window, width, height):
    """The window never opens larger than the screen: what does not fit, with its title and the bar of the desktop, opens
    maximized, that is the size the desktop itself knows."""
    display = Gdk.Display.get_default()
    screens = [display.get_monitor(i).get_geometry() for i in range(display.get_n_monitors())] if display else []
    if screens:
        screen = min(screens, key=lambda one: one.width * one.height)
        most = screen.width - 24, screen.height - 110
        if width > most[0] or height > most[1]:
            window.maximize()
        width, height = min(width, most[0]), min(height, most[1])
    window.set_default_size(width, height)


class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        GLib.set_prgname(APP_ID)  # by which Wayland finds the icon
        self.window, self._ready, self._busy, self._leave, self._page = None, False, False, False, ""

    def do_startup(self):
        Gtk.Application.do_startup(self)
        self.config = Config()
        i18n.chosen = self.config["language"]
        self.desktop = desktop.find()
        for name, act in (("wear", self._wear), ("undress", lambda _name: self._do_back(None)), ("page", self._turn)):  # asked by the icon in the notification area
            action = Gio.SimpleAction.new(name, GLib.VariantType.new("s"))
            action.connect("activate", lambda _a, value, act=act: act(value.unpack()))
            self.add_action(action)
        self.updater = Updater(self.config, self._unseen, lambda _v: None, self._restart)  # with the window in use it waits for the button, or for the end
        GLib.timeout_add_seconds(30, self._newer)
        self.updater.watch = self._updating
        self.updater.start()
        command = os.path.realpath(sys.argv[0])
        if os.path.basename(command) == "tuxstyle" and lasting(command):
            threading.Thread(target=timer, args=(self.config["updates"], command), daemon=True).start()

    def at(self, page, words):
        """Opens the window in that page, also when it is already open."""
        self.register(None)
        self.activate_action("page", GLib.Variant("s", page))
        return self.run(words)

    def _turn(self, page):
        self._page = page if re.fullmatch(r"[a-z]+(/[a-z]+)?", page) else ""
        if self._ready:
            self.tell(page=self._page)

    def do_activate(self):
        if not self.window:
            self._open()
        self.window.present()

    def do_shutdown(self):
        self.updater.finish()
        Gtk.Application.do_shutdown(self)

    def _open(self):
        context = WebKit2.WebContext.new_ephemeral()  # it keeps nothing: no cookies, no history
        context.register_uri_scheme("tuxstyle", self._serve)
        context.get_security_manager().register_uri_scheme_as_secure("tuxstyle")
        view = self.view = WebKit2.WebView.new_with_context(context)
        manager = view.get_user_content_manager()
        manager.register_script_message_handler("tuxstyle")
        manager.connect("script-message-received::tuxstyle", self._asked)
        look = bool(os.environ.get("TUXSTYLE_INSPECT"))
        view.get_settings().set_property("enable-developer-extras", look)
        view.get_settings().set_property("enable-write-console-messages-to-stdout", look)
        view.set_background_color(Gdk.RGBA(0, 0, 0, 1))
        view.connect("decide-policy", self._decide)
        view.connect("context-menu", lambda *_a: not look)
        view.connect("web-process-terminated", self._again)
        view.load_uri("tuxstyle:///index.html")
        self.window = Gtk.ApplicationWindow(application=self, title="TuxStyle", icon_name=APP_ID)
        fit(self.window, *self.config["size"])
        self.window.set_size_request(360, 480)
        self.window.connect("delete-event", self._closing)
        self.window.add(view)
        self.window.show_all()

    def _closing(self, *_a):
        """The page knows whether something was not saved: it asks, and says when the window can go. One that does not answer is closed."""
        if not self.window.is_maximized():
            self.config.change(size=list(self.window.get_size()))
        if self._ready and not self._leave:
            self._leave = True
            GLib.timeout_add_seconds(3, self._stay)
            self.tell(closing=True)
            return True
        return False

    def _stay(self):
        """The page did not even say that it is asking: it no longer answers, and the window goes."""
        if self._leave and self.window:
            self.window.destroy()
        return False

    def _again(self, view, _why):
        """The process of the page is gone: another one, with what was being changed."""
        self._ready = self._leave = False
        view.load_uri("tuxstyle:///index.html")

    def _do_asking(self, _what): self._leave = False
    def _do_quit(self, _what): self.window.destroy()

    def _serve(self, request):
        name = os.path.normpath(request.get_path().lstrip("/"))
        try:
            if name.startswith("..") or os.path.isabs(name):
                raise OSError(name)
            with open(os.path.join(WEB, name), "rb") as file:
                content = file.read()
        except OSError:
            request.finish_error(GLib.Error.new_literal(GLib.quark_from_string("tuxstyle"), name, 404))
            return
        kind = {".js": "text/javascript", ".woff2": "font/woff2"}.get(os.path.splitext(name)[1]) or mimetypes.guess_type(name)[0] or "application/octet-stream"
        if name == "index.html":
            content = content.replace(b"<head>", f'<head><meta http-equiv="Content-Security-Policy" content="{POLICY}">'.encode())
        request.finish(Gio.MemoryInputStream.new_from_bytes(GLib.Bytes.new(content)), len(content), kind)

    @staticmethod
    def _decide(_view, decision, kind):
        if kind == WebKit2.PolicyDecisionType.RESPONSE or kind == WebKit2.PolicyDecisionType.NAVIGATION_ACTION and decision.get_navigation_action().get_request().get_uri().startswith("tuxstyle:///"):
            return False
        decision.ignore()
        return True

    def tell(self, **what):
        if self._ready:
            words = f"tuxstyle.receive({json.dumps(what)})"
            if hasattr(self.view, "evaluate_javascript"):
                self.view.evaluate_javascript(words, -1, None, None, None, None, None)
            else:
                self.view.run_javascript(words, None, None, None)

    def _asked(self, _manager, message):
        try:
            what = json.loads(message.get_js_value().to_string())
            action = getattr(self, "_do_" + str(what.get("do")), None)
        except (ValueError, AttributeError):
            return
        if action:
            action(what)

    # ---- what the page may ask for ----------------------------------------

    def _do_hello(self, _what):
        self._ready = True
        self.tell(hello={"version": __version__, "texts": i18n.texts(), "language": i18n.language(), "languages": i18n.names(), "chosen": self.config["language"], "updates": self.config["updates"], "tray": tray.enabled(), "gnome": tray.needs_extension(),
                         "ready": {key: modes.clean(what) for key, what in modes.READY.items()}, "modes": self.config["modes"], "mode": self.config["mode"],
                         "desktop": self.desktop.name, "can": self.desktop.can, "changed": bool(self.config["before"]), "light": self.desktop.light(), "fonts": self._fonts(), "drawings": icons.drawings(), "glyphs": icons.glyphs(), "weather": self.desktop.weather(), "live": self.config["live"], "effects": effects.for_page(), "colors": self.config["colors"], "invite": self._invite()})
        if self._page:
            self.tell(page=self._page)
        threading.Thread(target=self._logos, daemon=True).start()
        self._in_back(lambda: self.desktop.renew(self.config), lambda _found: None)
        self._updating()

    def _fonts(self):
        return sorted({one.get_name() for one in self.window.get_pango_context().list_families()}, key=str.lower)

    def _logos(self):
        """Some programs of this computer, to show how they look in the frame."""
        names = icons.tables()[0]
        found = icons.programs.logos({*names["apps"], *names["files"]})
        GLib.idle_add(lambda: self.tell(logos=list(found.values())[:12]) and False)

    def _do_keep(self, what):
        """The mode being changed, so that closing the window loses nothing."""
        self.config.change(mode=modes.clean(what.get("mode")))

    def _do_save(self, what):
        mode = modes.clean(what.get("mode"))
        if mode["name"]:
            self.config.change(modes=[one for one in self.config["modes"] if one["name"] not in (mode["name"], what.get("old"))] + [mode], mode=mode)
            self.tell(modes=self.config["modes"])

    def _do_delete(self, what):
        self.config.change(modes=[one for one in self.config["modes"] if one["name"] != what.get("name")])
        self.tell(modes=self.config["modes"])

    def _in_back(self, work, done):
        if self._busy:
            return False
        self._busy = True

        def run():
            try:
                found = work()
            except Exception as error:  # noqa: BLE001 -- the window has to tell that it failed, whatever it was
                print("tuxstyle:", error, file=sys.stderr)
                found = None
            GLib.idle_add(finish, found)

        def finish(found):
            self._busy = False
            done(found)
        threading.Thread(target=run, daemon=True).start()
        return True

    def _do_apply(self, what):
        mode = modes.clean(what.get("mode"))
        mode["name"] = mode["name"] or "TuxStyle"
        self.tell(state="applying")

        def done(found):
            if found:
                self.config.change(before=found[1], mode=mode, worn=mode)
            self.tell(state="applied" if found and found[0] else "failed", changed=bool(self.config["before"]), weather=self.desktop.weather())
        self._in_back(lambda: self.desktop.apply(mode, self.config["before"]), done)

    def _wear(self, name):
        mode = next((one for one in self.config["modes"] if one["name"] == name), None) or modes.READY.get(name)
        if mode is not None:
            self._do_apply({"mode": {"name": name, **mode}})

    def _do_tray(self, what): tray.enable(what.get("on") is True)

    def _do_corner(self, what):
        """The list of what is beside the clock, after one change, or as it was before the first one."""
        change, was = (what.get("id"), what.get("how")) if what.get("id") else None, self.config["corner"] if what.get("back") else None

        def done(found):
            if found and change and not self.config["corner"]:
                self.config.change(corner=found["was"])
            elif found and was:
                self.config.change(corner={})
            self.tell(corner=[[*one[:2], self._picture(one[2]), *one[3:]] for one in corner.rows(found)] if found else [], cornered=bool(self.config["corner"]))
        if not self._in_back(lambda: self.desktop.corner(change, was or None), done):
            GLib.timeout_add(300, lambda: self._do_corner(what) and False)

    def _do_start(self, what):
        """Our own start menu: on, off, or one of its parts. What left the bar is remembered, and comes back with its settings."""
        self._ours("start", start, what)

    def _do_tasks(self, what):
        """The same for the programs of the bar."""
        self._ours("tasks", tasks, what)

    def _do_contexts(self, what):
        """The same for the context menus of the programs."""
        self._ours("contexts", contexts, what)

    def _ours(self, name, part, what):
        on, change = what.get("on") if isinstance(what.get("on"), bool) else None, dict(filter(None, (part.clean(*one) for one in (what.get("set") or {}).items())))

        def work():
            if on is not None:
                return part.swap(self.config, self.desktop, on, self.config["worn"] or None)
            return getattr(self.desktop, name)(change=change or None) or {"on": False, "some": False}
        if not self._in_back(work, lambda found: self.tell(**{name: found or {"on": False, "some": False}})):
            GLib.timeout_add(300, lambda: self._ours(name, part, what) and False)

    def _picture(self, name):
        """An icon of the system, by its name, for the page."""
        light = self.desktop.light()
        try:
            info = Gtk.IconTheme.get_default().lookup_icon(name, 48, 0) if name else None
            drawn = info and (info.load_symbolic(Gdk.RGBA(.1, .1, .1, 1) if light else Gdk.RGBA(.95, .95, .95, 1))[0] if info.is_symbolic() else info.load_icon())
            return "data:image/png;base64," + base64.b64encode(drawn.save_to_bufferv("png", [], [])[1]).decode() if drawn else ""
        except GLib.Error:
            return ""

    def _do_forecast(self, _what):
        def done(found):
            self.tell(weather=self.desktop.weather(), forecast="ready" if found else "failed")
        self._in_back(self.desktop.forecast, done)

    def _do_back(self, _what):
        if not self.config["before"]:
            return
        self.tell(state="applying")

        was = self.config["corner"]

        def work():
            if was:
                self.desktop.corner(None, was)
            for name, part in (("start", start), ("tasks", tasks), ("contexts", contexts)):
                if self.config[name].get("on"):
                    part.swap(self.config, self.desktop, False)
            self.desktop.back(self.config["before"])
            return True

        def done(found):
            if found:
                self.config.change(before={}, worn={}, corner={})
                self.tell(corner=None, start=None)
            self.tell(state="went_back" if found else "failed", changed=bool(self.config["before"]), weather=self.desktop.weather())
        self._in_back(work, done)

    def _do_export(self, what):
        mode = modes.clean(what.get("mode"), "TuxStyle")
        dialog = Gtk.FileChooserNative.new(i18n._("export"), self.window, Gtk.FileChooserAction.SAVE, None, None)
        dialog.set_do_overwrite_confirmation(True)
        dialog.set_current_name(re.sub(r"[/\0]", "-", mode["name"]) + ".tuxstyle")
        if dialog.run() == Gtk.ResponseType.ACCEPT:
            try:
                with open(dialog.get_filename(), "w", encoding="utf-8") as file:
                    json.dump({"tuxstyle": 1, **mode}, file, indent=1, ensure_ascii=False)
            except OSError:
                self.tell(state="failed")
        dialog.destroy()

    def _do_import(self, _what):
        dialog = Gtk.FileChooserNative.new(i18n._("import"), self.window, Gtk.FileChooserAction.OPEN, None, None)
        some = Gtk.FileFilter()
        some.set_name("TuxStyle")
        some.add_pattern("*.tuxstyle")
        dialog.add_filter(some)
        if dialog.run() == Gtk.ResponseType.ACCEPT:
            try:
                with open(dialog.get_filename(), encoding="utf-8") as file:
                    found = json.loads(file.read(1 << 16))
                self._do_save({"mode": modes.clean(found, "TuxStyle")})
                self.tell(open=self.config["mode"])
            except (OSError, ValueError):
                self.tell(state="failed")
        dialog.destroy()

    def _do_language(self, what):
        name = what.get("language")
        i18n.chosen = name if name in i18n.available() else ""
        self.config.change(language=i18n.chosen)
        self.tell(texts=i18n.texts(), language=i18n.language(), languages=i18n.names())

    def _do_colors(self, what): self.config.change(colors=colours(what.get("colors")))

    def _do_live(self, what): self.config.change(live=what.get("on") is True)

    def _do_updates(self, what):
        self.config.change(updates=what.get("on") is True)
        threading.Thread(target=timer, args=(self.config["updates"], os.path.realpath(sys.argv[0])), daemon=True).start()

    def _invite(self):
        """Once, after two weeks of use, and never again."""
        now = int(time.time())
        if not self.config["since"]:
            self.config.change(since=now)
        if self.config["invited"] or now - self.config["since"] < 15 * 86400:
            return False
        self.config.change(invited=True)
        return True

    def _do_look(self, _what): self.updater.look(True)
    def _do_install(self, _what): self.updater.install()

    def _do_link(self, what):
        if what.get("to") in LINKS:
            Gtk.show_uri_on_window(self.window, LINKS[what["to"]], Gdk.CURRENT_TIME)

    def _updating(self):
        self.tell(update={"state": self.updater.state, "version": self.updater.version, "progress": self.updater.progress})

    def _unseen(self):
        """Nobody is at the window now. What was being changed is kept at each step, and is there again when it opens."""
        return bool(self.window) and not self.window.is_active() and not self._busy

    def _newer(self):
        """The hourly update may have put a new version in place while the window is open: it opens again by itself."""
        try:
            with open(os.path.join(os.path.dirname(os.path.realpath(__file__)), "__init__.py"), encoding="utf-8") as file:
                found = re.search(r'__version__ = "([^"]+)"', file.read())
        except OSError:
            found = None
        if found and found[1] != __version__ and self._unseen():
            self._restart()
        return True

    def _restart(self):
        os.execv(sys.executable, [sys.executable, *sys.orig_argv[1:]])
