"""What GTK programs take from the folder of the user: highlight, curves and opacity of the menus, in a marked piece of
gtk-3.0/gtk.css and gtk-4.0/gtk.css. What the person wrote there stays as it is."""
import os
import re

BEGIN, END = "/* TuxStyle: begin */", "/* TuxStyle: end */"
PIECE = re.compile(r"\n?" + re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", re.S)


def ink(colour):
    """Black or white, whichever is read better on it."""
    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    return "#000000" if .299 * r + .587 * g + .114 * b > 150 else "#ffffff"


def rgba(light, opacity, skin=""):
    colour = ",".join(str(int(skin[i:i + 2], 16)) for i in (1, 3, 5)) if skin else "250,251,252" if light else "10,10,10"
    return f"rgba({colour},{opacity / 100:g})"


def faint(colour, part):
    """The same colour, seen through when there is a part from 0 to 100."""
    return colour if part is None or not colour.startswith("#") else rgba(False, part, colour)


def around(place, skin="", hem="", thick=None):
    """The border of a menu and the colour of what is written in it."""
    line = f"border: {thick or 1}px solid {hem};" if hem not in ("", "none") else "border: none;" if hem else f"border-width: {thick}px;" if thick else ""
    more = f" color: {ink(skin)};" if skin else ""
    return f"{place} {{ {line}{more} }}" if line or more else ""


def sheet(version, accent="", curve=None, menus=None, light=False, extra="", skin="", hem="", thick=None):
    out = []
    if accent:
        on = ink(accent)
        out += [f"@define-color {name} {value};" for name, value in (("accent_color", accent), ("accent_bg_color", accent), ("accent_fg_color", on), ("theme_selected_bg_color", accent), ("theme_selected_fg_color", on))]
        if version == 4:
            out.append(f":root {{ --accent-color: {accent}; --accent-bg-color: {accent}; --accent-fg-color: {on}; }}")
        else:
            out.append("selection, .view:selected, .view:selected:focus, treeview.view:selected, treeview.view:selected:focus, iconview:selected, iconview:selected:focus, row:selected, flowboxchild:selected, "
                       f"menuitem:hover, .menuitem:hover, button.suggested-action, switch:checked, check:checked, radio:checked, progress, highlight {{ background-color: {accent}; background-image: none; border-color: {accent}; color: {on}; }}")
    if version == 4:
        if curve is not None:
            out += [f":root {{ --window-radius: {curve}px; }}", f"window.csd:not(.maximized):not(.fullscreen):not(.tiled) {{ border-radius: {curve}px; }}", f"popover > contents {{ border-radius: {curve}px; }}", f"popover > contents modelbutton {{ border-radius: {round(curve * .7)}px; }}"]
        if menus is not None:
            out.append(f"popover > contents {{ background-color: {rgba(light, menus, skin)}; }}")
        out.append(around("popover > contents", skin, hem, thick))
    else:
        if curve is not None:
            out += [f"window.csd:not(.maximized):not(.fullscreen):not(.tiled), window.csd:not(.maximized):not(.fullscreen):not(.tiled) > decoration, window.csd:not(.maximized):not(.fullscreen):not(.tiled) headerbar:first-child {{ border-top-left-radius: {curve}px; border-top-right-radius: {curve}px; }}",
                    f"menu, .menu, .context-menu, popover.background, .csd.popup decoration {{ border-radius: {curve}px; }}", f"menuitem {{ border-radius: {round(curve * .7)}px; margin: 0 4px; }}", f"menu {{ padding: {max(4, curve // 3)}px 0; }}"]
        if menus is not None:
            out.append(f"menu, .menu, .context-menu, popover.background {{ background-color: {rgba(light, menus, skin)}; }}")
        out += [around("menu, .menu, .context-menu, popover.background", skin, hem, thick), f"menuitem:not(:hover) {{ color: {ink(skin)}; }}" if skin else ""]
        if extra:
            out.append(extra)
    return "\n".join(filter(None, out))


def _file(config, version): return os.path.join(config, f"gtk-{version}.0", "gtk.css")


def _read(path):
    try:
        with open(path, encoding="utf-8") as file:
            return file.read()
    except (OSError, UnicodeDecodeError):
        return ""


def put(config, version, text):
    """The marked piece becomes this; "" takes it away, and the file too when nothing else was in it."""
    path = _file(config, version)
    before = _read(path)
    rest = PIECE.sub("", before)
    if not text and before == rest:
        return True
    try:
        if not text and not rest.strip():
            os.unlink(path)
            return True
        os.makedirs(os.path.dirname(path), exist_ok=True)
        real = os.path.realpath(path)
        with open(real + ".new", "w", encoding="utf-8") as file:
            file.write(rest + (f"\n{BEGIN}\n{text}\n{END}\n" if text else ""))  # last: @import only works on top, and the last one wins
        os.replace(real + ".new", real)
        return True
    except OSError:
        return False  # the theme of somebody else is linked there: it is not ours to change
