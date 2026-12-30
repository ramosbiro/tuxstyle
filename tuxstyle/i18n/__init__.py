"""Interface texts, one JSON file per language: the language of the system, or the one chosen in the settings."""
import json
import os

from gi.repository import GLib

_FOLDER = os.path.dirname(os.path.realpath(__file__))
_CLOSEST = {"zh": "zh_CN", "zh_TW": "zh_CN", "zh_HK": "zh_CN", "zh_SG": "zh_CN"}
chosen = ""  # "" is the one of the system


def available():
    return sorted(f[:-5] for f in os.listdir(_FOLDER) if f.endswith(".json"))


def language():
    have = available()
    if chosen in have:
        return chosen
    for tag in GLib.get_language_names():  # e.g. pt_BR.UTF-8, pt_BR, pt, C
        for name in (tag, tag.split("_")[0]):
            name = _CLOSEST.get(name, name)
            if name in have:
                return name
    return "en"


def read(name):
    with open(os.path.join(_FOLDER, name + ".json"), encoding="utf-8") as file:
        return json.load(file)


def texts():
    return {**read("en"), **read(language())}


def names():
    """Each language by its own name, for the list."""
    return {name: read(name).get("_name", name) for name in available()}


def _(key):
    return texts().get(key, key)
