import io
import json
import os
import re
import tempfile
import unittest
import xml.dom.minidom
from unittest import mock

from tuxstyle import desktop, i18n, icons, modes, plasma, update
from tuxstyle.config import Config

MINE = modes.clean({"name": "Mine", "base": "dark", "tint": "#A855F7", "border": "#c084fc", "curve": 22, "menus": 70, "bar": 35})


class Modes(unittest.TestCase):
    def test_nothing_strange_gets_in(self):
        bad = modes.clean({"name": "a\n<b>\0" + "x" * 99, "base": "neon", "tint": 'red" onload="x', "border": "url(#a)", "width": 900, "curve": "9", "bar": -5, "menus": True, "folder": "", "more": 1})
        self.assertEqual(set(bad), set(modes.PLAIN))
        self.assertLessEqual(len(bad["name"]), 40)
        self.assertNotIn("\n", bad["name"])
        self.assertEqual((bad["base"], bad["tint"], bad["border"], bad["width"], bad["curve"], bad["bar"], bad["menus"], bad["folder"]), ("colorful", "", "", 3.0, None, 0, None, "#3daee9"))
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
        self.assertTrue({"folder", "logo", "application-pdf"} <= set(icons.preview(MINE)))


class Plasma(unittest.TestCase):
    def test_style(self):
        with tempfile.TemporaryDirectory() as folder:
            base = os.path.join(folder, "base")
            os.makedirs(os.path.join(base, "widgets"))
            for name in ("tasks.svg", "panel-background.svg"):
                with open(os.path.join(base, "widgets", name), "w", encoding="utf-8") as file:
                    file.write("<svg/>")
            out = os.path.join(folder, "tuxstyle-2")
            plasma.write(out, 'My "one"', base, 0, 70, 35)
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
            self.assertEqual(one.apply({**MINE, "tint": "#22c55e"}, before)[1], before)  # what is remembered is the first
            one.back(before)
            with open(path, encoding="utf-8") as file:
                self.assertEqual(file.read(), text)

    def test_the_colours_of_kde_are_cut_whole(self):
        text = "[Colors:Window]\nBackgroundNormal=1,2,3\n\n[General]\nColorScheme=X\n\n[WM]\na=b\n"
        parts = desktop.Plasma._parts(text)
        self.assertEqual("".join(part for _h, part in parts), text)
        self.assertEqual([h for h, _p in parts if desktop.Plasma._is_colour(h)], ["[Colors:Window]", "[WM]"])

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


if __name__ == "__main__":
    unittest.main()
