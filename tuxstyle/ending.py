"""Ends a program with all that it started, also one that does not answer: first it is asked, and two seconds later it is over.
What belongs to the session, or to somebody else, is never touched."""
import os
import signal
import time

SAFE = {"systemd", "plasmashell", "kwin_wayland", "kwin_wayland_wr", "kwin_x11", "Xwayland", "Xorg", "startplasma-way", "startplasma-x11", "plasma_session", "ksmserver", "kded6", "kded5", "dbus-daemon",
        "dbus-broker", "dbus-broker-lau", "gnome-shell", "gamescope", "gamescope-wl", "sddm-helper", "plasmalogin-hel", "sshd", "login", "pipewire", "wireplumber"}
WRAPS = {"bwrap", "flatpak-bwrap"}  # what holds a program of Flatpak


def table():
    """{pid: (parent, name)} of the programs of this person."""
    out, me = {}, os.getuid()
    for name in os.listdir("/proc"):
        if name.isdigit():
            try:
                if os.stat("/proc/" + name).st_uid != me:
                    continue
                with open(f"/proc/{name}/stat", encoding="utf-8", errors="replace") as file:
                    text = file.read()
                out[int(name)] = (int(text[text.rindex(")") + 2:].split()[1]), text[text.index("(") + 1:text.rindex(")")])
            except (OSError, ValueError, IndexError):
                pass
    return out


def prefix(pid):
    """The folder of a Windows game: all that runs in it belongs to the game."""
    try:
        with open(f"/proc/{pid}/environ", "rb") as file:
            known = dict(one.split(b"=", 1) for one in file.read().split(b"\0") if b"=" in one)
    except OSError:
        return None
    return known.get(b"STEAM_COMPAT_DATA_PATH") or known.get(b"WINEPREFIX") or None


def family(pid, known, home=prefix):
    """The program of that window and all that it started, the oldest first. Nothing when it is not one that can be ended."""
    if pid not in known or known[pid][1] in SAFE:
        return []
    first = pid
    while known.get(first, (0, ""))[0] in known:
        above = known[first][0]
        if known[above][1] in WRAPS or known[first][1] == "steamwebhelper" and known[above][1] not in SAFE and (known[above][1].startswith("steam") or known[above][1] in ("srt-bwrap", "pressure-vessel")):
            first = above
        else:
            break
    found, place = [first], home(pid)
    if place:
        found += [one for one in known if one != first and home(one) == place]
    for one in found:  # it grows while it is read
        found += [child for child, (above, _name) in known.items() if above == one and child not in found]
    mine = os.getpid()
    return [one for one in found if known[one][1] not in SAFE and one != mine]


def end(pid, patience=2):
    """Whether nothing of it is left."""
    def send(one, what):
        try:
            os.kill(one, what)
        except OSError:
            pass
    all_ = family(pid, table())
    names = {one: known for one, known in table().items() if one in all_}
    for one in all_:
        send(one, signal.SIGTERM)

    def left():
        now = table()
        return [one for one in all_ if one in now and now[one][1] == names.get(one, (0, ""))[1] and not _gone(one)]
    until = time.monotonic() + patience
    while left() and time.monotonic() < until:
        time.sleep(.1)
    for one in {*left(), *(family(pid, table()) if pid in left() else ())}:
        send(one, signal.SIGKILL)
    time.sleep(.2)
    return bool(all_) and not left()


def _gone(pid):
    """It is over, and only waits for the one that started it to notice."""
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as file:
            return file.read().rpartition(")")[2].split()[0] == "Z"
    except (OSError, IndexError):
        return True
