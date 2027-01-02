"""What is remembered, one small JSON file in ~/.config/tuxstyle."""
import json
import os

from gi.repository import GLib

from .modes import COLOR, clean

DEFAULTS = {"modes": [], "mode": {}, "worn": {}, "language": "", "updates": True, "update_checked": 0, "told": "", "size": [1180, 780], "before": {}, "live": False, "colors": [], "since": 0, "invited": False, "corner": {}, "start": {}, "tasks": {}, "contexts": {}}


def colours(given):
    """The colours the person made, the last one first."""
    return list(dict.fromkeys(one for one in given if isinstance(one, str) and COLOR.fullmatch(one)))[:64] if isinstance(given, list) else []


class Config(dict):
    def __init__(self, path=None):
        super().__init__(json.loads(json.dumps(DEFAULTS)))
        self.path = path or os.path.join(GLib.get_user_config_dir(), "tuxstyle", "config.json")
        try:
            with open(self.path, encoding="utf-8") as file:
                saved = json.load(file)
        except (OSError, ValueError):
            saved = {}
        for key, value in saved.items() if isinstance(saved, dict) else ():
            if key in DEFAULTS and type(value) is type(DEFAULTS[key]):
                self[key] = value
        self["modes"] = [clean(one, "?") for one in self["modes"] if isinstance(one, dict)][:60]
        self["colors"] = colours(self["colors"])
        self["mode"] = clean(self["mode"])
        self["worn"] = clean(self["worn"]) if self["worn"] else self["mode"] if self["before"] and "worn" not in saved else {}  # what the system wears, that TuxFiles follows; `mode` is the one being changed
        if len(self["size"]) != 2 or not all(type(one) is int and 300 <= one <= 10000 for one in self["size"]):
            self["size"] = list(DEFAULTS["size"])

    def change(self, **values):
        self.update(values)
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path + ".new", "w", encoding="utf-8") as file:
                json.dump(self, file, indent=1, ensure_ascii=False)
            os.replace(self.path + ".new", self.path)
        except OSError:
            pass
