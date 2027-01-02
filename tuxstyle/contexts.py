"""The context menus of every Qt 6 program in the look of the mode: a small style of Qt, made from the folder `menus`.
It is copied to the home folder, and Plasma tells the programs where it is. Who does not find it draws the menus as before."""
import json
import os
import platform
import shutil

NAME = "TuxStyle"
FILE = "tuxstyle.so"
FROM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qt", FILE)
SCRIPT = os.path.join("plasma-workspace", "env", "tuxstyle-menus.sh")


def there():
    """Whether this copy brought the style, for this machine."""
    return platform.machine() == "x86_64" and os.path.isfile(FROM)


def _put(path, content):
    """Whole or not at all: an open program may be using the one of before."""
    try:
        with open(path, "rb") as file:
            if file.read() == content:
                return False
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "wb") as file:
        file.write(content)
    os.replace(path + ".new", path)
    return True


def conf(look, under, base, on=True):
    """What the style reads, from the same look that the start menu and the bar receive."""
    found = json.loads(look)
    return (f"[Menus]\non={'true' if on else 'false'}\nbase={base}\ncurve={found['curve']}\nedge=\"{found['edge']}\"\nedge_w={found['edge_w']}\n"
            f"paper=\"{found['paper']}\"\nunder={under:g}\n")


def write(folder):
    """The style in its place: whether it changed."""
    with open(FROM, "rb") as file:
        return _put(os.path.join(folder, "styles", FILE), file.read())


def tell(config, text): return _put(os.path.join(config, "tuxstyle", "menus.conf"), text.encode())


def script(config, folder):
    """Plasma reads it when the session starts."""
    return _put(os.path.join(config, SCRIPT), f"""# Made by TuxStyle: where the programs find the style of the menus
if [ -f '{folder}/styles/{FILE}' ]; then export QT_PLUGIN_PATH='{folder}'"${{QT_PLUGIN_PATH:+:$QT_PLUGIN_PATH}}"; fi
""".encode())


def paths(now, folder, on):
    """QT_PLUGIN_PATH with our folder first, or without it."""
    rest = [one for one in (now or "").split(":") if one and one != folder]
    return ":".join([folder, *rest] if on else rest)


def drop(config, folder):
    shutil.rmtree(folder, ignore_errors=True)
    for path in (os.path.join(config, SCRIPT), os.path.join(config, "tuxstyle", "menus.conf")):
        if os.path.exists(path):
            os.remove(path)


def swap(config, desk, on, worn=None):
    """Our menus in every program, or the ones of before. Returns what is there now."""
    found = desk.contexts(on, config["contexts"], None, worn) or {"on": False, "some": False}
    was = found.pop("was", None)
    config.change(contexts={"on": True, "was": config["contexts"].get("was", was) if config["contexts"].get("on") else was or ""} if found["on"] else {})
    return found


def clean(_key, _value): return None
