import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from tuxstyle import desktop, effects, gtk, i18n, icons, layout, modes, plasma, update, windows
from tuxstyle.config import Config

MINE = modes.clean({"name": "Mine", "base": "dark", "tint": "#A855F7", "border": "#c084fc", "curve": 22, "menus": 70, "bar": 35})


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


class Modes(unittest.TestCase):
    def test_nothing_strange_gets_in(self):
        bad = modes.clean({"name": "a\n<b>\0" + "x" * 99, "base": "neon", "tint": 'red" onload="x', "border": "url(#a)", "width": 900, "curve": "9", "bar": -5, "menus": True, "folder": "", "more": 1})
        self.assertEqual(set(bad), set(modes.PLAIN))
        self.assertLessEqual(len(bad["name"]), 40)
        self.assertNotIn("\n", bad["name"])
        self.assertEqual((bad["base"], bad["tint"], bad["border"], bad["width"], bad["curve"], bad["bar"], bad["menus"], bad["folder"]), ("colorful", "", "", 5.0, None, 0, None, "#3daee9"))
        self.assertEqual(modes.clean(["x"]), modes.PLAIN)
        self.assertEqual(MINE["tint"], "#a855f7")

    def test_everything_follows_the_colour_of_the_mode(self):
        self.assertEqual((modes.main(MINE), modes.highlight(MINE)), ("#a855f7", "#a855f7"))
        plain = modes.clean({"folder": "#22c55e", "border": "auto"})
        self.assertEqual((modes.main(plain), modes.highlight(plain), modes.highlight({**plain, "accent": ""}), modes.highlight({**plain, "accent": "#ff0000"})), ("#22c55e", "#22c55e", "", "#ff0000"))
        with tempfile.TemporaryDirectory() as folder:
            for mode, wanted in ((plain, "#22c55e"), ({**plain, "lines": "#ff8800"}, "#ff8800")):
                icons.write(os.path.join(folder, "t"), mode)
                with open(os.path.join(folder, "t", "lines", "edit-cut.svg"), encoding="utf-8") as file:
                    svg = file.read()
                self.assertIn(wanted, svg)
                self.assertNotIn("#3daee9", svg)

    def test_config_survives_a_broken_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "c", "config.json")
            Config(path).change(modes=[MINE])
            self.assertEqual(Config(path)["modes"], [MINE])
            with open(path, "w", encoding="utf-8") as file:
                file.write('{"modes": [3, {"base": 1}], "size": [1], "before": [')
            self.assertEqual(Config(path)["modes"], [])


class Icons(unittest.TestCase):
    def test_every_drawing_in_every_base_is_good_svg(self):
        names = icons.tables()[0]
        whats = {json.dumps(what): what for kind in ("apps", "files") for what in names[kind].values()}
        for given in ({}, {"base": "dark", "border": "auto"}, {"base": "light", "border": "auto"}, MINE):
            mode = modes.clean(given)
            for what in whats.values():
                svg = icons.dressed(what, mode)
                xml.dom.minidom.parseString(svg)
                self.assertNotIn("clip-path", svg)  # Qt does not know it
        for glyph in set(names["lines"].values()):
            svg = icons.line(glyph)
            xml.dom.minidom.parseString(svg)
            self.assertNotIn("stroke", svg)  # GTK only colours what is filled

    def test_the_theme_is_whole(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "tuxstyle-1")
            count = icons.write(path, MINE)
            self.assertEqual(count, sum(len(os.listdir(os.path.join(path, kind))) for kind in ("apps", "files", "lines")))
            self.assertEqual(os.listdir(folder), ["tuxstyle-1"])
            with open(os.path.join(path, "index.theme"), encoding="utf-8") as file:
                self.assertIn("Name=TuxStyle: Mine\n", file.read())
            for name in ("folder", "text-plain", "application-pdf", "org.gnome.Nautilus", "utilities-terminal"):
                self.assertTrue(os.path.exists(os.path.join(path, "apps", name + ".svg")), name)

    def test_names_are_only_names(self):
        for kind in icons.tables()[0].values():
            for name in kind:
                self.assertRegex(name, r"^[A-Za-z0-9][\w.+-]*$")

    def test_the_colour_reaches_the_outline(self):
        self.assertIn('stroke="#c084fc"', icons.dressed(["folder", "main", None], MINE))
        drawings = icons.drawings()
        self.assertEqual(len({name for name, _svg, _main in drawings}), len(drawings))
        self.assertGreater(len(drawings), 150)
        self.assertTrue(all(icons.glyphs().values()))

    def test_programs_in_the_frame(self):
        xml.dom.minidom.parseString(icons.programs.framed(icons.frame(MINE), "AAAA"))


class Windows(unittest.TestCase):
    def test_border_of_the_window_in_use(self):
        self.assertEqual(windows.outline("#ff0000", "", 3), (("#ff0000", 255, 3), ("#ff0000", 90, 3)))
        self.assertEqual(windows.outline("none", "", None), ((None, 0, 0), (None, 0, 0)))
        self.assertEqual(windows.outline("", "", None), (None, None))
        self.assertEqual(windows.outline("", "none", None), (None, (None, 0, 0)))

    def test_decoration(self):
        for style in windows.BUTTONS:
            for frame in ("", "none", "#ff0000"):
                with tempfile.TemporaryDirectory() as folder:
                    windows.decoration(os.path.join(folder, "one"), "A & B", style, "#101010", frame, "#22c55e", False, 28, True, "", 5)
                    for name in os.listdir(os.path.join(folder, "one")):
                        if name.endswith(".svg"):
                            xml.dom.minidom.parse(os.path.join(folder, "one", name))

    def test_a_button_goes_behind_the_arrow_or_is_hidden(self):
        from unittest import mock
        from tuxstyle import corner
        found = {"seen": "", "extra": [], "hidden": [], "shown": [], "disabled": [], "all": False, "away": [], "was": {"away": []},
                 "bar": {"a.loose": ["a.loose", "A", "", ""], "b.both": ["b.both", "B", "", ""]}, "beside": {"b.both": ["b.both", "B", "", "Plasmoid"], "c.tray": ["c.tray", "C", "", "Plasmoid"]}}
        for name, on, how in (("a.loose", False, "off"), ("b.both", False, "popup"), ("c.tray", False, "popup"), ("c.tray", True, "bar")):
            desk, config = mock.Mock(corner=mock.Mock(return_value=found)), Config(os.path.join(tempfile.gettempdir(), "none", "c.json"))
            with mock.patch.object(config, "change") as kept:
                self.assertTrue(corner.button(config, desk, name, on))
            self.assertEqual(desk.corner.call_args.args, ((name, how),))
            kept.assert_called_once_with(corner={"away": []})
        self.assertFalse(corner.button({"corner": {}}, mock.Mock(corner=mock.Mock(return_value=found)), "nobody", False))

    def test_the_buttons_of_a_window_answer_in_the_whole_title(self):
        with tempfile.TemporaryDirectory() as folder:
            for finger, wide, high in ((False, 31, 32), (True, 40, 38)):
                windows.decoration(os.path.join(folder, "one"), "A", "lines", "#101010", "", "#22c55e", False, 12, True, finger=finger)
                with open(os.path.join(folder, "one", "onerc"), encoding="utf-8") as file:
                    made = dict(line.strip().split("=", 1) for line in file if "=" in line)
                self.assertEqual([int(made[key]) for key in ("ButtonWidth", "ButtonHeight", "TitleHeight", "ButtonSpacing", "TitleEdgeTop", "TitleEdgeRightMaximized")], [wide, high, high, 0, 0, 0])

    def test_colours(self):
        parts = [("[Colors:Window]", "[Colors:Window]\nBackgroundNormal=1,2,3\nDecorationFocus=9,9,9\n"), ("[WM]", "[WM]\nactiveBackground=1,2,3\n")]
        made = windows.scheme(parts, "#ffffff", "#000000")
        self.assertIn("BackgroundNormal=255,255,255", made)
        self.assertIn("DecorationFocus=9,9,9", made)
        self.assertIn("activeBackground=0,0,0", made)

    def test_the_palette_remembers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "c.json")
            Config(path).change(colors=["#123456"])
            self.assertEqual(Config(path)["colors"], ["#123456"])
            Config(path).change(colors=["#123456", "red;", 4, "#123456"])
            self.assertEqual(Config(path)["colors"], ["#123456"])


class Curvature(unittest.TestCase):
    def test_as_it_was(self):
        from tuxstyle.icons.corners import rounded
        for _name, svg, _main in icons.drawings():
            self.assertEqual(rounded(svg, None), svg)
            self.assertEqual(rounded(svg, 100), svg)

    def test_every_drawing(self):
        from tuxstyle.icons.corners import rounded
        for part in (0, 35, 200):
            changed = 0
            for name, svg, _main in icons.drawings():
                new = rounded(svg, part)
                xml.dom.minidom.parseString(new)
                self.assertNotIn("nan", new, name)
                changed += new != svg
            self.assertGreater(changed, 50)

    def test_limits(self):
        self.assertEqual(modes.clean({"icons_r": 900})["icons_r"], 200)
        self.assertEqual(modes.clean({"icons_r": -5})["icons_r"], 0)
        self.assertIsNone(modes.clean({"icons_r": "x"})["icons_r"])


class Places(unittest.TestCase):
    ROW = ["panel1:left:0:menu@cinnamon.org:0", "panel1:left:1:grouped-window-list@cinnamon.org:1", "panel1:right:0:systray@cinnamon.org:2", "panel1:right:1:calendar@cinnamon.org:3"]

    def zone(self, applets, zone): return [r[3].split("@")[0] for r in sorted((one.split(":") for one in applets if one.split(":")[1] == zone), key=lambda r: int(r[2]))]

    def test_right_side(self):
        row = layout.cinnamon(self.ROW, "end", "end")
        self.assertEqual(self.zone(row, "right"), ["grouped-window-list", "systray", "calendar", "menu"])
        self.assertEqual(self.zone(layout.cinnamon(self.ROW, "end", "start"), "left"), ["menu"])
        self.assertEqual(self.zone(layout.cinnamon(self.ROW, "center", "end"), "center"), ["grouped-window-list"])

    def test_grid(self):
        mode = modes.clean({"cols": 40, "rows": 1})
        self.assertEqual((mode["cols"], mode["rows"]), (12, 2))
        self.assertEqual(layout.menu(modes.clean({})), {"menu_w": None, "menu_h": None})
        self.assertEqual(layout.menu(modes.clean({"cols": 5, "menu_h": 700})), {"menu_w": 730, "menu_h": 700})
        self.assertEqual(layout.menu(modes.clean({"cols": 5, "menu_w": 500}))["menu_w"], 500)

    def test_what_leaves_is_over_the_others(self):
        self.assertIn("setElevatedWindow", effects.SCRIPT)


class Glass(unittest.TestCase):
    def test_each_one_by_itself(self):
        kde, asked, told = desktop.Plasma(), {}, []
        kde.set = lambda *where: asked.__setitem__(where[:3], where[3])
        kde.get, kde._bus = lambda *_where: "", lambda *what: told.append(what[3]) or True
        kde._plugin = lambda _name: True
        kde.haze(modes.clean({"gl_folder": 1, "gl_win": 0, "gl_menu": 100, "gl_bar": 300, "curve": 9}))
        self.assertEqual([asked["kwinrc", "Effect-tuxglass", key] for key in ("Folder", "Windows", "Start", "Menus", "Bar", "CornerRadius")], [1, 0, 0, 15, 15, 9])
        self.assertEqual((asked["kwinrc", "Plugins", "blurEnabled"], asked["kwinrc", "Plugins", "tuxglassEnabled"]), ("false", "true"))

    def test_without_the_effect(self):
        """The menus and the bar still have the blur of KWin itself; a mode without glass touches nothing."""
        kde, asked = desktop.Plasma(), {}
        kde.set = lambda *where: asked.__setitem__(where[:3], where[3])
        kde.get, kde._bus, kde._plugin = lambda *_where: "", lambda *_what: None, lambda _name: False
        kde.haze(modes.clean({"air": 40}))
        self.assertEqual(asked, {})
        kde.haze(modes.clean({"gl_win": 90, "gl_bar": 20}))
        self.assertEqual((asked["kwinrc", "Effect-blur", "BlurStrength"], asked["kwinrc", "Plugins", "blurEnabled"]), (3, "true"))
        self.assertNotIn(("kwinrc", "Plugins", "tuxglassEnabled"), asked)


class Effects(unittest.TestCase):
    def test_nothing_strange_gets_in(self):
        bad = effects.clean({"open": {"kind": "fire", "speed": 9999, "power": True, "opacity": -4, "angle": "1); x", "color": "red); }", "color2": "AUTO"}, "move": {"kind": "fire"}, "close": {"kind": ["none"]}, "resize": "jelly", "other": {"kind": "fade"}})
        self.assertEqual(bad, {"open": {"kind": "fire", "speed": 300, "power": 50, "grain": 50, "many": 50, "glow": 50, "tail": 50, "opacity": 0, "angle": None, "color": "", "color2": ""}})
        self.assertEqual(effects.clean(None), {})

    def test_every_effect_is_whole(self):
        drawn = effects.parts()
        for kind, (_ms, uses, moments, *_rest) in effects.KINDS.items():
            for moment in moments:
                with self.subTest(kind=kind, moment=moment), tempfile.TemporaryDirectory() as folder:
                    effects.write(folder, effects.ours(effects.played({"moves": effects.clean({moment: {"kind": kind, "color": "auto"}}), "cast": {}})), "#22c55e")
                    with open(os.path.join(folder, "contents", "code", "main.js"), encoding="utf-8") as file:
                        self.assertNotIn("/*", file.read())
                    path = os.path.join(folder, "contents", "shaders", moment + "0_core.frag")
                    self.assertEqual(os.path.exists(path), kind in drawn)
                    if kind in drawn:
                        with open(path, encoding="utf-8") as file:
                            text = file.read()
                        self.assertEqual(text.count("{"), text.count("}"))
                        self.assertIn("hold(vec2" if kind.startswith("hold_") else "go(vec2", text)
                        self.assertEqual("color" in uses, bool(re.search(r"\bA\b", drawn[kind])))
                        self.assertEqual("color2" in uses, bool(re.search(r"\bB\b", drawn[kind])))
                        for key in ("power", "grain", "many", "glow", "tail"):
                            self.assertEqual(key in uses.split(), key.upper() in drawn[kind] or key == "glow" and "shine(" in drawn[kind], key)
                        self.assertEqual("angle" in uses, bool(re.search(r"along|across|front\(|DIR", drawn[kind])))

    def test_every_effect_has_a_name(self):
        with open(os.path.join(os.path.dirname(effects.__file__), "web", "app.js"), encoding="utf-8") as file:
            named = dict(re.findall(r'(\w+): "(k_\w+)"', file.read()))
        for kind in effects.KINDS:
            self.assertIn(named.get(kind, "k_" + kind.replace("hold_", "")), i18n.read("en"))


class Plasma(unittest.TestCase):
    def test_style(self):
        with tempfile.TemporaryDirectory() as folder:
            base = os.path.join(folder, "base")
            os.makedirs(os.path.join(base, "widgets"))
            for name in ("tasks.svg", "panel-background.svg"):
                with open(os.path.join(base, "widgets", name), "w", encoding="utf-8") as file:
                    file.write("<svg/>")
            out = os.path.join(folder, "tuxstyle-2")
            plasma.write(out, 'My "one"', base, 0, 70, 35, "#123456", "none", 3, "#ff0000", "[WM]\n")
            for here, _folders, files in os.walk(out):
                for name in files:
                    if name.endswith(".svg"):
                        xml.dom.minidom.parse(os.path.join(here, name))
            self.assertTrue(os.path.exists(os.path.join(out, "widgets", "tasks.svg")))
            with open(os.path.join(out, "metadata.json"), encoding="utf-8") as file:
                self.assertEqual(json.load(file)["KPlugin"]["Id"], "tuxstyle-2")


class Desktops(unittest.TestCase):
    def test_file_settings_come_back(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(desktop.GLib, "get_user_config_dir", lambda: folder), mock.patch.object(desktop.GLib, "get_user_data_dir", lambda: folder):
            path = os.path.join(folder, "gtk-3.0", "settings.ini")
            os.makedirs(os.path.dirname(path))
            text = "[Settings]\ngtk-icon-theme-name=Old\ngtk-font-name=Sans 11\n"
            with open(path, "w", encoding="utf-8") as file:
                file.write(text)
            one = desktop.find("sway")
            worked, before = one.apply(MINE, {})
            self.assertTrue(worked)
            with open(path, encoding="utf-8") as file:
                self.assertRegex(file.read(), r"gtk-icon-theme-name=tuxstyle-[0-9a-f]{8}\ngtk-font-name=Sans 11")
            after = one.apply({**MINE, "tint": "#22c55e"}, dict(before))[1]
            self.assertEqual(after.pop("mode")["tint"], "#22c55e")
            self.assertEqual(after, {key: value for key, value in before.items() if key != "mode"})  # what is remembered is the first
            self.assertEqual(before["applied"], ["curve", "bar", "menus"])
            one.back(before)
            with open(path, encoding="utf-8") as file:
                self.assertEqual(file.read(), text)

    def test_the_desktop_is_found_without_the_session(self):
        with mock.patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": ""}), mock.patch.object(desktop, "running", lambda: "KDE"):
            self.assertIsInstance(desktop.find(), desktop.Plasma)
        with mock.patch.dict(os.environ, {"XDG_CURRENT_DESKTOP": ""}), mock.patch.object(desktop, "running", lambda: ""), tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(desktop.GLib, "get_user_config_dir", lambda: folder):
            self.assertFalse(desktop.find().icons("x"))  # it does not say that it worked

    def test_the_colours_of_kde_are_cut_whole(self):
        text = "[Colors:Window]\nBackgroundNormal=1,2,3\n\n[General]\nColorScheme=X\n\n[WM]\na=b\n"
        parts = desktop.Plasma._parts(text)
        self.assertEqual("".join(part for _h, part in parts), text)
        self.assertEqual([h for h, _p in parts if desktop.Plasma._is_colour(h)], ["[Colors:Window]", "[WM]"])

    def test_the_css_of_the_person_stays(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "gtk-3.0", "gtk.css")
            os.makedirs(os.path.dirname(path))
            with open(path, "w", encoding="utf-8") as file:
                file.write("@import 'mine.css';\nmenu { color: red; }\n")
            for colour in ("#22c55e", "#a855f7"):  # twice: the piece is changed, not added again
                self.assertTrue(gtk.put(folder, 3, gtk.sheet(3, colour, 16, 80)))
            with open(path, encoding="utf-8") as file:
                text = file.read()
            self.assertEqual((text.count(gtk.BEGIN), text.startswith("@import"), "#22c55e" in text, "#a855f7" in text), (1, True, False, True))
            gtk.put(folder, 3, "")
            with open(path, encoding="utf-8") as file:
                self.assertEqual(file.read(), "@import 'mine.css';\nmenu { color: red; }\n")
            gtk.put(folder, 4, gtk.sheet(4, "#22c55e", 16, 80))
            gtk.put(folder, 4, "")
            self.assertFalse(os.path.exists(os.path.join(folder, "gtk-4.0", "gtk.css")))

    def test_the_css_is_whole(self):
        for version in (3, 4):
            for light in (True, False):
                text = gtk.sheet(version, "#22c55e", 16, 80, light)
                self.assertEqual(text.count("{"), text.count("}"))
        self.assertEqual((gtk.ink("#ffffff"), gtk.ink("#101010")), ("#000000", "#ffffff"))

    def test_the_brother_of_a_theme(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("Mint-Y-Aqua", "Mint-Y-Dark-Aqua", "Yaru", "Yaru-dark", "Plain"):
                os.mkdir(os.path.join(folder, name))
            for theme, light, wanted in (("Mint-Y-Aqua", False, "Mint-Y-Dark-Aqua"), ("Mint-Y-Dark-Aqua", True, "Mint-Y-Aqua"), ("Yaru", False, "Yaru-dark"), ("Yaru-dark", True, "Yaru"), ("Plain", False, "Adwaita-dark")):
                self.assertEqual(desktop.twin(theme, light, [folder]), wanted)

    def test_the_panel_of_lxqt(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch("gi.repository.GLib.get_user_config_dir", return_value=folder), mock.patch.object(desktop, "_run", return_value=None):
            os.makedirs(os.path.join(folder, "lxqt"))
            look, panel = os.path.join(folder, "lxqt", "lxqt.conf"), os.path.join(folder, "lxqt", "panel.conf")
            for path, text in ((look, "[General]\ntheme=Clearlooks\nicon_theme=breeze\n"), (panel, "[General]\n__userfile__=true\n\n[panel1]\nopacity=100\nposition=Bottom\n\n[tray]\ntype=tray\n")):
                with open(path, "w", encoding="utf-8") as file:
                    file.write(text)
            was = {path: read(path) for path in (look, panel)}
            one = desktop.find("LXQt")
            before = one.read()
            one.scheme(False)
            one.accent("#22c55e")
            one.shape({**MINE, "bar": 40}, "x")
            self.assertFalse(one.light())
            text = read(panel)
            self.assertEqual((text.count("opacity="), "opacity=40" in text, "position=Bottom" in text, "type=tray" in text), (1, True, True, True))
            one.restore(before)
            self.assertEqual({path: read(path) for path in was}, was)
            one.restore({"desktop": "LXQt"})  # noted by a version that did not know the panel
            self.assertEqual(read(panel), was[panel])

    def test_office_files_are_not_notes(self):
        apps = json.loads(read(os.path.join(os.path.dirname(icons.__file__), "names.json")))["apps"]
        word, office = "application-vnd.openxmlformats-officedocument.", {"wordprocessingml.document": "texto", "spreadsheetml.sheet": "planilha", "presentationml.presentation": "slides"}
        for name, piece in office.items():
            self.assertEqual(apps[word + name], ["piece", piece])
        self.assertLess(sum(what == ["piece", "nota"] for what in apps.values()), 40)

    def test_nearest(self):
        self.assertEqual([desktop.nearest(c) for c in ("#a855f7", "#22c55e", "#f97316", "#808080", "#ff0000")], ["purple", "green", "orange", "slate", "red"])


class Texts(unittest.TestCase):
    def test_every_language_is_whole(self):
        english = i18n.read("en")
        for name in i18n.available():
            words = i18n.read(name)
            self.assertEqual(set(words), set(english), name)
            for key, text in english.items():
                self.assertTrue(words[key].strip(), (name, key))
                self.assertEqual(sorted(re.findall(r"\{\w+\}", text)), sorted(re.findall(r"\{\w+\}", words[key])), (name, key))

    def test_the_chosen_one_wins_and_the_system_is_the_rule(self):
        with mock.patch.object(i18n, "chosen", "ja"):
            self.assertEqual(i18n.language(), "ja")
        with mock.patch.object(i18n, "chosen", ""):
            for system, wanted in ((["pt_BR.UTF-8", "pt_BR", "pt", "C"], "pt"), (["zh_TW", "zh", "C"], "zh_CN"), (["xx", "C"], "en"), (["C"], "en")):
                with mock.patch.object(i18n.GLib, "get_language_names", lambda system=system: system):
                    self.assertEqual(i18n.language(), wanted)


class Update(unittest.TestCase):
    def test_versions(self):
        sums = "\n".join(f"{c * 64}  {name}" for c, name in (("a", "tuxstyle_0.2.0_all.deb"), ("b", "tuxstyle-0.2.0-1.noarch.rpm"), ("c", "tuxstyle-0.2.0.tar.gz")))
        self.assertEqual([update.newest(sums, kind)[2][0] for kind in ("deb", "rpm", "home")], ["a", "b", "c"])
        self.assertLess(update.numbers("0.9.9"), update.numbers("0.10.0"))
        self.assertLess(update.EVERY, 3600)

    def test_only_the_program_leaves_the_archive(self):
        import tarfile
        with tempfile.TemporaryDirectory() as folder:
            data = io.BytesIO()
            with tarfile.open(fileobj=data, mode="w:gz") as archive:
                for name in ("t-1/tuxstyle/app.py", "t-1/tuxstyle/web/a.js", "t-1/tuxstyle/../../../evil", "t-1/README.md"):
                    one = tarfile.TarInfo(name)
                    one.size = 2
                    archive.addfile(one, io.BytesIO(b"ok"))
            place = os.path.join(folder, "tuxstyle")
            os.makedirs(place)
            update.replace_home(data.getvalue(), place)
            self.assertEqual(sorted(os.listdir(place)), ["app.py", "web"])
            self.assertEqual(os.listdir(folder), ["tuxstyle"])


class Writing(unittest.TestCase):
    def test_the_look_of_the_writing(self):
        from tuxstyle import overlays
        colour, look = modes.words(modes.clean({"name": "x", "tx": "#ffffff", "ts": "#000000", "ts_p": 0, "te": "#ff0000", "te_w": 2}))
        self.assertEqual((colour, set(look), look["shadow"][1]), ("#ffffff", {"shadow", "edge"}, 0))
        self.assertEqual(modes.words(modes.clean({"name": "x"})), ("", {}))
        for core in (True, False):
            made = overlays.shader(40, [("#000000", "#ffffff")], core, "", look)
            self.assertIn("LEVEL = 0.400", made)
            self.assertNotIn("%(", made)
            self.assertEqual(made.count("{"), made.count("}"))

    def test_the_font_is_only_a_name(self):
        self.assertEqual(modes.clean({"name": "x", "font": 'Noto Sans"; } * {'})["font"].strip(), "Noto Sans")

    def test_the_sizes_that_had_names(self):
        old = modes.clean({"name": "x", "tray": "large", "launch": "small"})
        self.assertEqual((old["launch"], old["apps"]), (22, None))
        self.assertEqual(modes.clean({"name": "x", "tray": 36})["apps"], 36)  # each part of the bar had its own size
        self.assertEqual([modes.clean({"name": "x", key: 1.5})[key] for key in ("ts_d", "ts_s", "tg_r", "te_w")], [1.5] * 4)  # halves stay halves
        self.assertEqual(modes.clean({"name": "x", "font_s": 10.3})["font_s"], 10.3)

    def test_every_line_drawing_that_is_asked_for_exists(self):
        names, glyphs = icons.tables()
        for name, asked in names["lines"].items():
            for one in [asked] if isinstance(asked, str) else asked:
                self.assertIn(one, glyphs["lines"], name)
        self.assertEqual(set(icons.LINES) - set(glyphs["lines"]), set())

    def test_the_start_menu_is_written_only_when_it_is_another(self):
        from tuxstyle import start
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(start.write(folder))
            self.assertFalse(start.write(folder))
            self.assertTrue(os.path.exists(os.path.join(folder, "metadata.json")))
        made, ui = start.files(), os.path.join("contents", "ui", "")
        for name, text in made.items():
            if name.endswith(".qml"):
                self.assertEqual(text.count("{"), text.count("}"), name)
        asked = set(re.findall(r'[^\w.]t\("(\w+)"\)|[^\w]menu\.t\("(\w+)"\)', made[ui + "Menu.qml"]))
        for language in i18n.available():
            with open(os.path.join(os.path.dirname(i18n.__file__), language + ".json"), encoding="utf-8") as file:
                have = json.load(file)
            for pair in asked:
                self.assertIn("st_" + (pair[0] or pair[1]), have, language)

    def test_the_task_bar_has_every_word_and_every_piece(self):
        from tuxstyle import tasks
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(tasks.write(folder))
            self.assertFalse(tasks.write(folder))
        made, ui = tasks.files(), os.path.join("contents", "ui", "")
        self.assertEqual(json.loads(made["metadata.json"])["KPlugin"]["Id"], tasks.NAME)
        code = "".join(text for name, text in made.items() if name.endswith(".qml"))
        for name, text in made.items():
            if name.endswith(".qml"):
                self.assertEqual(text.count("{"), text.count("}"), name)
                self.assertNotRegex(text, r"\{ ?\.\.\.", name)  # Plasma does not read a spread object
        for piece in re.findall(r"\b(Mark|Slim|Ground|Glance|Sheet|Windows|Task|Row_) \{", code):
            self.assertIn(ui + piece + ".qml", made)
        asked = {one for pair in re.findall(r'\bt\((?:\w+ \? )?"(\w+)"(?: : "(\w+)")?\)', code) for one in pair if one} | {"set_" + key for key in tasks.SWITCHES} | {"sign_" + one for one in tasks.SIGNS}
        asked |= set(re.findall(r'flip\(R\.\w+, [\w.]+, "(\w+)"', code))
        self.assertGreater(len(asked), 20)
        for language in i18n.available():
            with open(os.path.join(os.path.dirname(i18n.__file__), language + ".json"), encoding="utf-8") as file:
                have = json.load(file)
            for key in asked:
                self.assertIn("tb_" + key, have, language)
        self.assertEqual((tasks.clean("peek", False), tasks.clean("sign", "dot"), tasks.clean("sign", "x"), tasks.clean("launchers", "x")), (("peek", False), ("sign", "dot"), None, None))

    def test_a_program_is_ended_with_all_that_it_started(self):
        from tuxstyle import ending
        known = {1: (0, "systemd"), 5: (1, "plasmashell"), 10: (5, "bwrap"), 11: (10, "chrome"), 12: (11, "chrome"), 20: (5, "kate"), 30: (5, "steam"), 31: (30, "steamwebhelper"), 32: (31, "steamwebhelper"), 33: (30, "reaper"),
                 40: (33, "game.exe"), 41: (1, "wineserver")}
        home = {40: b"/p/1", 41: b"/p/1"}.get
        self.assertEqual(ending.family(11, known, home), [10, 11, 12])
        self.assertEqual(ending.family(20, known, home), [20])
        self.assertEqual(set(ending.family(32, known, home)), {30, 31, 32, 33, 40})
        self.assertEqual(set(ending.family(40, known, home)), {40, 41})
        for never in (1, 5, 99):
            self.assertEqual(ending.family(never, known, home), [])
        stuck = subprocess.Popen([sys.executable, "-c", "import signal,time,subprocess; signal.signal(15, signal.SIG_IGN); subprocess.Popen(['sleep','60']); print(1, flush=True); time.sleep(60)"], stdout=subprocess.PIPE)
        stuck.stdout.readline()
        self.assertTrue(ending.end(stuck.pid, .3))
        self.assertEqual(stuck.wait(3), -9)
        stuck.stdout.close()

    def test_the_menus_of_the_programs_follow_the_mode(self):
        from tuxstyle import contexts
        look = json.dumps({"curve": 18, "edge": "#112233", "edge_w": 2, "paper": "", "under": .8})
        self.assertEqual(contexts.conf(look, .9, "breeze").splitlines(), ["[Menus]", "on=true", "base=breeze", "curve=18", 'edge="#112233"', "edge_w=2", 'paper=""', "under=0.9"])
        self.assertEqual(contexts.paths("/a:/b", "/x", True), "/x:/a:/b")
        self.assertEqual(contexts.paths("/x:/a", "/x", False), "/a")
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(contexts.script(folder, "/x"))
            self.assertFalse(contexts.script(folder, "/x"))
            self.assertTrue(contexts.tell(folder, "a"))
            contexts.drop(folder, os.path.join(folder, "none"))
            self.assertFalse(os.path.exists(os.path.join(folder, contexts.SCRIPT)))

    def test_the_menu_that_left_the_bar_is_remembered_in_its_place(self):
        from tuxstyle import start
        was = json.dumps({"bar": {"order": [[3, False], [5, False]]}, "launch": [[3, "", "", ""]]})
        now = json.loads(start.moved(was, {"from": 3, "to": 9}))
        self.assertEqual(now["bar"]["order"][0][0], 9)
        self.assertEqual(now["launch"][0][0], 9)
        self.assertEqual(start.moved("", {"from": 3, "to": 9}), "")
        self.assertEqual(start.clean("side", True), ("side", True))
        self.assertEqual(start.clean("ground", "popup"), ("ground", "popup"))
        for good in (("column", "right"), ("rail", "left"), ("named", False), ("across", 200), ("space", 0)):
            self.assertEqual(start.clean(*good), good)
        for bad in (("column", "bottom"), ("rail", "top"), ("across", 20), ("across", True), ("named", "yes")):
            self.assertIsNone(start.clean(*bad))
        self.assertEqual(json.loads(start.look(modes.clean({"bar": 60, "menus": 37}), "", ""))["bar"], .6)
        self.assertNotIn("bar", json.loads(start.look(modes.clean({}), "", "")))
        for wrong in (("ground", "x"), ("side", 1), ("first", "x"), ("space", 99), ("space", True), ("shelf", "{}"), (None, None)):
            self.assertIsNone(start.clean(*wrong))

    def test_swapping_the_start_menu_keeps_what_left(self):
        from tuxstyle import start
        asked = []

        class Desk:
            def start(self, on, was, change=None, mode=None):
                asked.append((on, dict(was)))
                return {"on": on, "told": {"type": "org.kde.plasma.kickoff", "was": {"icon": "a"}, "shelf": "s", "from": 3, "to": 9} if on else {"shelf": "s2", "from": 9, "to": 10, "kept": {"rail": "left"}}}
        with tempfile.TemporaryDirectory() as folder:
            config = Config(os.path.join(folder, "config.json"))
            config.change(before={"layout": json.dumps({"bar": {"order": [[3, False]]}})})
            self.assertTrue(start.swap(config, Desk(), True)["on"])
            self.assertEqual(config["start"], {"type": "org.kde.plasma.kickoff", "was": {"icon": "a"}, "shelf": "s", "on": True})
            start.swap(config, Desk(), False)
            self.assertEqual(config["start"], {"shelf": "s2", "kept": {"rail": "left"}})
            start.swap(config, Desk(), True)
            self.assertEqual(asked[-1][1]["kept"], {"rail": "left"})
            self.assertEqual(json.loads(config["before"]["layout"])["bar"]["order"][0][0], 10)

    def test_the_widget_of_the_sizes_is_written_only_when_it_is_another(self):
        from tuxstyle import sizes
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(sizes.write(folder))
            self.assertFalse(sizes.write(folder))
            with open(os.path.join(folder, "contents/ui/main.qml"), "w") as file:
                file.write("old")
            self.assertTrue(sizes.write(folder))
        self.assertEqual(sizes.QML.count("{"), sizes.QML.count("}"))

    def test_every_button_is_a_drawing(self):
        for style in windows.BUTTONS:
            for kind in ("minimize", "maximize", "close"):
                for state in ("active", "inactive", "hover"):
                    drawn = windows.button(kind, style, "#22c55e", "#ffffff", state)
                    self.assertNotIn("%s", drawn)
                    xml.dom.minidom.parseString(f"<svg>{drawn}</svg>")
        self.assertIn('opacity="0.4"', windows.faint("<g/>", 40, "active"))
        self.assertEqual(windows.faint("<g/>", 40, "hover"), "<g/>")

    def test_line_icons_with_two_colours(self):
        glyph = next(iter(icons.glyphs()))
        drawn = icons.line(glyph, detail="#ff0000", colour="#00ff00", width=3, size=80)
        self.assertIn("#00ff00", drawn)
        self.assertNotEqual(drawn, icons.line(glyph, detail="#ff0000", colour="#00ff00", width=.1, size=80))
        from tuxstyle.icons.stroke import outline
        self.assertEqual(outline(["M4 6h8"], 2), "M4 5L12 5A1 1 0 0 1 12 7L4 7A1 1 0 0 1 4 5Z")
        for name in icons.tables()[1]["lines"]:
            for width in (.1, 1.8, 5):
                self.assertNotRegex(icons.line(name, width=width), "nan|inf")
        xml.dom.minidom.parseString(drawn)

    def test_a_window_with_the_shader_is_kept_up_to_date(self):
        from tuxstyle import overlays
        self.assertIn("windowDamaged.connect", overlays.DRESS)
        self.assertNotIn("animationEnded", overlays.DRESS)  # KWin closes when an animation is put from there

    def test_the_drawing_of_the_round_corners(self):
        from tuxstyle import overlays
        plain = """uniform vec4 outlineColor1; uniform float displayScale; uniform vec2 windowExpandedSize;
vec2 pixel_to_tex(vec2 p) { return p; }
vec4 shapeCorner(vec2 coord0, vec4 tex) {
    return vec4(mix(tex.rgb, outlineColor.rgb, outlineColor.a), 1.0);
}
vec4 run(vec2 texcoord0, vec4 tex)
{
    if (tex.a == 0.0) {
        return tex;
    }
    return shapeCorner(coord0, tex);
}
"""
        for part in (overlays.PLAIN, overlays.glass(30, [("#202326", "#fcfcfc")], "#202321")):
            made = overlays.live(plain, part)
            self.assertIn("inked(outlineColor, tex)", made)
            self.assertLess(made.index("vec4 glassy("), made.index("vec4 run("))
            self.assertEqual(made.count("{"), made.count("}"))
            self.assertIn("// Changed by TuxStyle", made[-80:])
        self.assertEqual(overlays.live(plain.replace("tex.a == 0.0", "tex.a < 0.1"), overlays.PLAIN), "")  # one that we do not know stays as it is


class HiddenBar(unittest.TestCase):
    def test_line_has_a_folder_for_each_look(self):
        with tempfile.TemporaryDirectory() as home:
            folder = os.path.join(home, layout.LINE)
            first, other = layout.write_line(folder, "#112233", "left"), layout.write_line(folder, "#112233", "top")
            self.assertNotEqual(first, other)
            self.assertFalse(os.path.exists(first))
            with open(other, encoding="utf-8") as file, open(os.path.join(folder, "contents", "ui", "main.qml"), encoding="utf-8") as same:
                text = file.read()
                self.assertEqual(text, same.read())
            self.assertIn('"top"', text)
            self.assertNotIn("/*", text.replace("/*!", ""))


if __name__ == "__main__":
    unittest.main()
