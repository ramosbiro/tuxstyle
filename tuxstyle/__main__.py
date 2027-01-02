import sys

from . import __version__

HELP = """tuxstyle                 opens the window
tuxstyle --apply MODE    colorful, dark, light or the name of one of yours, without the window
tuxstyle --back          the system goes back to how it was
tuxstyle --list          the modes
tuxstyle --start on|off  the start menu of TuxStyle, or the one of Plasma
tuxstyle --tasks on|off  the programs of the bar: the ones of TuxStyle, or the ones of Plasma
tuxstyle --contexts on|off  the context menus of the programs in the look of the mode, or as they were
tuxstyle --button NAME on|off  a button of the bar: on it, or behind the arrow beside the clock
tuxstyle --end PID...    ends a program with all that it started, also one that does not answer
tuxstyle --page PAGE     opens the window in a page, such as begin/column
tuxstyle --tray          the icon in the notification area
tuxstyle --update        looks for a new version
tuxstyle --version"""


def _tray():
    """The icon in the notification area: a touch opens the window, and the menu changes the mode."""
    from . import i18n, modes, tray
    from .config import Config

    def menu(start, leave):
        config = Config()
        i18n.chosen = config["language"]
        worn = config["worn"] if config["before"] else {}

        def wear(name):  # an open window does it itself, or it would forget how the system was before
            return lambda: tray.ask_window("wear", name) if tray.window_open() else start("--apply", name)
        ready = [(i18n._("m_" + name), wear(name), bool(worn) and {**modes.clean(what), "name": ""} == {**worn, "name": ""}) for name, what in modes.READY.items()]
        own = [(one["name"], wear(one["name"]), one == worn) for one in config["modes"]]
        back = [None, (i18n._("back"), lambda: tray.ask_window("undress", "") if tray.window_open() else start("--back"), None)] if config["before"] else []
        return [*ready, *([None] if own else []), *own, *back, None, ("TuxStyle", start, None), (i18n._("close"), leave, None)]
    return tray.run(menu)


def main():
    words = sys.argv[1:]
    if "--version" in words:
        print(__version__)
        return 0
    if words[:1] in (["--help"], ["-h"]):
        print(HELP)
        return 0
    if words[:1] == ["--end"]:
        from . import ending
        return 0 if words[1:] and all(word.isdigit() for word in words[1:]) and all([ending.end(int(word)) for word in words[1:]]) else 1
    if words[:1] == ["--tray"]:
        return _tray()
    if words[:1] and words[0] in ("--apply", "--back", "--list", "--start", "--tasks", "--contexts", "--button", "--update", "--renew"):
        from . import contexts, corner, desktop, modes, start, tasks, update
        from .config import Config
        config = Config()
        screen = desktop.session()
        if words[0] == "--renew":
            if screen:  # without one it waits for the next time
                desktop.find().renew(config)
            return 0
        if words[0] == "--update":
            return update.in_background(config)
        ready = {**{name: modes.clean(what, name) for name, what in modes.READY.items()}, **{one["name"]: one for one in config["modes"]}}
        if words[0] == "--list":
            print("\n".join(ready))
            return 0
        if not screen:
            print("tuxstyle: there is no desktop open to work on", file=sys.stderr)
            return 1
        if words[0] == "--button":
            if len(words) != 3 or words[2] not in ("on", "off"):
                print(HELP, file=sys.stderr)
                return 2
            return 0 if corner.button(config, desktop.find(), words[1], words[2] == "on") else 1
        if words[0] in ("--start", "--tasks", "--contexts"):
            part = {"--start": start, "--tasks": tasks, "--contexts": contexts}[words[0]]
            if words[1:] not in (["on"], ["off"]) or "own_" + words[0][2:] not in desktop.find().can:
                print(HELP, file=sys.stderr)
                return 2
            return 0 if part.swap(config, desktop.find(), words[1] == "on", config["worn"] or None)["on"] == (words[1] == "on") else 1
        if words[0] == "--back":
            if config["before"]:
                own = desktop.find()
                if config["corner"]:
                    own.corner(None, config["corner"])
                for name, part in (("start", start), ("tasks", tasks), ("contexts", contexts)):
                    if config[name].get("on"):
                        part.swap(config, own, False)
                own.back(config["before"])
                config.change(before={}, worn={}, corner={})
            return 0
        mode = ready.get(" ".join(words[1:]))
        if not mode:
            print("tuxstyle: there is no such mode; see tuxstyle --list", file=sys.stderr)
            return 2
        worked, before = desktop.find().apply(mode, config["before"])
        config.change(before=before, worn=mode, mode=mode if mode in config["modes"] else {**mode, "name": ""})  # a ready one has no name of its own
        return 0 if worked else 1
    from .app import App
    app = App()
    if words[:1] == ["--page"]:
        return app.at(" ".join(words[1:]), sys.argv[:1])
    return app.run(sys.argv[:1])


if __name__ == "__main__":
    sys.exit(main())
