#!/usr/bin/env python3
"""Puts the window of the program in docs/app/, working by itself: tools/demo.js answers what the program would answer."""
import json
import os
import shutil
import sys

HOME = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, HOME)
from tuxstyle import __version__, effects, i18n, icons, layout, modes  # noqa: E402

OUT, WEB = os.path.join(HOME, "docs", "app"), os.path.join(HOME, "tuxstyle", "web")
os.makedirs(OUT, exist_ok=True)
for name in ("index.html", "style.css", "app.js", "dress.js", "motion.js"):
    shutil.copy(os.path.join(WEB, name), OUT)
english = i18n.read("en")
data = {"version": __version__, "drawings": icons.drawings(), "glyphs": icons.glyphs(), "languages": i18n.names(), "all": {name: {**english, **i18n.read(name)} for name in i18n.available()},
        "ready": {key: modes.clean(what) for key, what in modes.READY.items()}, "plain": modes.PLAIN, "places": modes.PLACES, "own": modes.OWN, "numbers": modes.NUMBERS,
        "can": ["icons", "accent", "scheme", "curve", "bar", "menus", *layout.KEYS, "align_end", *layout.SIZES, "paper", "title", "frame", "rim", "rest", "buttons", "glass", "skin", "hem", "hem_w", "strip", "moves", "b_size", "b_o", "b_side", *layout.MENU, "air", "title_o", "frame_o", "rest_o", "hem_o", "strip_o", "touch", "font", "font_s", "font_b", "font_i", "tx", "tx_o", "ts", "ts_p", "ts_d", "ts_s", "tg", "tg_p", "tg_r", "te", "te_o", "te_w", "ctx_o", *modes.HAZE], "effects": effects.for_page()}
with open(os.path.join(HOME, "tools", "demo.js"), encoding="utf-8") as file:
    code = file.read()
with open(os.path.join(OUT, "demo.js"), "w", encoding="utf-8") as file:
    file.write(code.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":"))))
