"""The windows themselves: their colours, their border, their buttons and how much is seen through them."""
import json
import os
import re

from .gtk import ink
from .icons.pieces import shade
from .modes import BUTTONS  # noqa: F401
from .plasma import M, nine

GLASS = """// Made by TuxStyle: how much is seen through the windows
var LEVEL = %s;
function dress(w) { if (w && w.normalWindow && !w.fullScreen && !/tuxstyle/i.test(w.resourceClass)) w.opacity = LEVEL; }
function watch(w) {
    if (!w || !w.normalWindow) return;
    dress(w);
    w.fullScreenChanged.connect(function () { if (w.fullScreen) w.opacity = 1; else dress(w); });
}
workspace.windowList().forEach(watch);
workspace.windowAdded.connect(watch);
"""
CLEAR = "workspace.windowList().forEach(function (w) { if (w.normalWindow) w.opacity = 1; });\n"


def rgb(colour): return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, part):
    """a with a part of b."""
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * part) for x, y in zip(rgb(a), rgb(b)))


def outline(frame, rest, rim, frame_o=None, rest_o=None):
    """The border of the window in use and the one of the others: ((colour or None, opacity, thickness), the same), None: leave it.
    frame and rest: a colour, "none" or ""; without a choice for the others, they get a weaker one."""
    def one(colour, alpha, part):
        alpha = alpha if part is None else round(part * 2.55)
        return (None, 0, 0) if colour == "none" else (colour or None, alpha, rim or 1) if colour or rim or part is not None else None
    return one(frame, 255, frame_o), one(rest, 255, rest_o) if rest else one(frame, 90, rest_o)


def dark(colour): return ink(colour) == "#ffffff"


def scheme(parts, paper, title, words=""):
    """The colours of KDE with another background and another title bar. parts: [(header, text)], as in kdeglobals."""
    if paper:
        text, deep = ink(paper), mix(paper, "#000000", .28) if dark(paper) else mix(paper, "#ffffff", .55)
        areas = {"Window": paper, "View": deep, "Button": mix(paper, text, .09), "Tooltip": paper, "Complementary": paper, "Header": title or paper}
    else:
        areas = {"Header": title}
    out, every = [], ("Window", "View", "Button", "Tooltip", "Complementary", "Header", "WM")
    for header, part in parts:
        group = re.match(r"\[Colors:(\w+)\]", header)
        colour = areas.get(group[1]) if group else (title or paper) if header == "[WM]" else None
        if colour:
            text = words or ink(colour)
            if header == "[WM]":
                given = {"activeBackground": colour, "inactiveBackground": mix(colour, text, .04), "activeForeground": text, "inactiveForeground": mix(text, colour, .4)}
            else:
                given = {"BackgroundNormal": colour, "BackgroundAlternate": mix(colour, text, .05), "ForegroundNormal": text, "ForegroundInactive": mix(text, colour, .35)}
            kept = "".join(line for line in part.split("\n", 1)[1].splitlines(True) if line.split("=")[0] not in given and line.strip())
            part = header + "\n" + "".join(f"{key}={','.join(map(str, rgb(value)))}\n" for key, value in given.items()) + kept + "\n"
        elif words and (group[1] if group else header.strip("[]")) in every:
            ground = re.search(r"(?m)^(?:BackgroundNormal|activeBackground)=(\d+),(\d+),(\d+)", part)
            soft = mix(words, "#%02x%02x%02x" % tuple(min(255, int(n)) for n in ground.groups()), .35) if ground else words
            names = ("activeForeground", "inactiveForeground") if header == "[WM]" else ("ForegroundNormal", "ForegroundInactive")
            kept = "".join(line for line in part.split("\n", 1)[1].splitlines(True) if line.split("=")[0] not in names and line.strip())
            part = header + "\n" + "".join(f"{key}={','.join(map(str, rgb(value)))}\n" for key, value in zip(names, (words, soft))) + kept + "\n"
        out.append(part)
    return "".join(out)


SIGNS = {"close": "M23 23L41 41M41 23L23 41", "minimize": "M22 36H42", "maximize": "M23 26.500A3.500 3.500 0 0 1 26.500 23H37.500A3.500 3.500 0 0 1 41 26.500V37.500A3.500 3.500 0 0 1 37.500 41H26.500A3.500 3.500 0 0 1 23 37.500Z",
         "restore": "M27 23H37.500A3.500 3.500 0 0 1 41 26.500V37M23 30.500A3.500 3.500 0 0 1 26.500 27H33.500A3.500 3.500 0 0 1 37 30.500V37.500A3.500 3.500 0 0 1 33.500 41H26.500A3.500 3.500 0 0 1 23 37.500Z"}
DOTS = {"close": "#ff5f57", "minimize": "#febc2e", "maximize": "#28c840", "restore": "#28c840"}


FULL = {"pills": ('<rect x="4" y="18" width="56" height="28" rx="14" fill="%s"/>', .62), "squares": ('<rect x="8" y="8" width="48" height="48" rx="3" fill="%s"/>', .85),
        "gems": ('<path d="M32 7L57 32L32 57L7 32Z" fill="%s" stroke="%s" stroke-width="7" stroke-linejoin="round"/>', .72), "hexes": ('<path d="M32 7L53.500 19.500V44.500L32 57L10.500 44.500V19.500Z" fill="%s" stroke="%s" stroke-width="5" stroke-linejoin="round"/>', .78)}


def _sign(kind, colour, width, scale=1, opacity=1):
    place = f' transform="translate({32 - 32 * scale:g} {32 - 32 * scale:g}) scale({scale:g})"' if scale != 1 else ""
    faded = f' stroke-opacity="{opacity:g}"' if opacity != 1 else ""
    return f'<path d="{SIGNS[kind]}" fill="none" stroke="{colour}"{faded} stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"{place}/>'


def button(kind, style, colour, text, state="active", tinted=False, own=None):
    """One button in a square of 64: kind of SIGNS, style of BUTTONS. own: the colours chosen one by one, by kind, and "sign"."""
    own = own or {}
    mine, mark = own.get(kind), own.get("sign")
    rest, near = state == "inactive", state in ("hover", "pressed")
    if style == "dots":
        base = {"close": colour, "minimize": shade(colour, .78), "maximize": shade(colour, 1.22), "restore": shade(colour, 1.22)}[kind] if tinted else DOTS[kind]
        base = mine or base
        fill = mix(base, "#808080", .75) if rest else base
        sign = f'<path d="{SIGNS[kind]}" fill="none" stroke="{mark or "#000000"}" stroke-opacity="{1 if mark else .62}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>' if near or mark else ""
        return f'<circle cx="32" cy="32" r="{22 if state != "pressed" else 20}" fill="{fill}"/>{sign}'
    colour = mine or colour
    danger = "#ff5f57" if kind == "close" and not mine else colour
    if style in ("rings", "solid"):
        back = mix(colour, "#808080", .7) if rest else danger if near else colour
        sign = mark or (ink(back) if style == "solid" or near else back)
        shape = 'x="8" y="8" width="48" height="48" ' + (f'rx="24" fill="{back}" fill-opacity="{1 if near else 0}" stroke="{back}" stroke-width="3.6"' if style == "rings" else f'rx="15" fill="{shade(back, 1.12) if near else back}"')
        return f'<rect {shape}/><path d="{SIGNS[kind]}" fill="none" stroke="{sign}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round" transform="translate(4.800 4.800) scale(.85)"/>'
    if style in FULL:
        shape, scale = FULL[style]
        back = mix(colour, "#808080", .7) if rest else danger if near else colour
        back = shade(back, 1.12) if near and mine else back
        return shape.replace("%s", back) + _sign(kind, mark or ink(back), 5, scale)
    if style == "glass":
        back = danger if near else colour
        return (f'<circle cx="32" cy="32" r="25" fill="{back}" fill-opacity="{.75 if near else .12 if rest else .3}" stroke="{mix(back, "#ffffff", .5)}" stroke-opacity="{.3 if rest else .7}" stroke-width="2"/>'
                f'<path d="M13.500 25A20 20 0 0 1 50.500 25" fill="none" stroke="#ffffff" stroke-opacity="{.2 if rest else .5}" stroke-width="2.600" stroke-linecap="round"/>' + _sign(kind, mark or (ink(back) if near else text), 4.6, .8, .6 if rest else 1))
    if style == "neon":
        back = mix(colour, "#808080", .6) if rest else danger if near else colour
        glow = "" if rest else "".join(f'<rect x="10" y="10" width="44" height="44" rx="14" fill="none" stroke="{back}" stroke-opacity="{part:g}" stroke-width="{wide}"/>' for wide, part in ((14, .12), (9, .2), (6, .3)))
        core = back if rest else mix(back, text, .12 if dark(text) else .55)
        return (glow + f'<rect x="10" y="10" width="44" height="44" rx="14" fill="{back}" fill-opacity="{.35 if near else .06}" stroke="{core}" stroke-width="2.600"/>'
                + ("" if rest else _sign(kind, mark or back, 9, .8, .35)) + _sign(kind, mark or core, 4.4, .8))
    line = mix(text, "#808080", .6) if rest else "#ffffff" if near and style == "lines" and kind == "close" else text if near or style == "lines" and not mine else colour
    line = mark if mark and not rest else line
    if style == "tiles":
        frame = (f'<rect x="8" y="8" width="48" height="48" rx="15" fill="{danger if near else colour}" fill-opacity="{.34 if near else .13}"/>'
                 f'<rect x="8" y="8" width="48" height="48" rx="15" fill="none" stroke="{line if rest else danger if near else colour}" stroke-opacity="{.45 if rest else 1}" stroke-width="3.4"/>')
    else:
        frame = f'<rect x="4" y="4" width="56" height="56" rx="18" fill="{danger}" fill-opacity="{(1 if kind == "close" else .3) if near else 0}"/>'
    larger = ' transform="translate(-19.2 -19.2) scale(1.6)"' if style == "lines" else ""  # with nothing around it, the sign is the whole button
    return f'{frame}<path d="{SIGNS[kind]}" fill="none" stroke="{line}" stroke-width="{3.6 if larger else 4.6}" stroke-linecap="round" stroke-linejoin="round"{larger}/>'


def faint(drawing, level, state):
    """With an opacity of its own; under the pointer it is whole."""
    return drawing if level is None or level >= 100 or state in ("hover", "pressed") else f'<g opacity="{level / 100:g}">{drawing}</g>'


def _svg(inside, width, height): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">\n{inside}</svg>\n'


def decoration(folder, name, style, title, frame, colour, tinted, curve, line, rest="", rim=None, own=None, size=24, title_o=None, frame_o=None, rest_o=None, words="", b_o=None, finger=False, left=False):
    """A window decoration of KDE (Aurorae). line: draws the border too, where nothing else can. finger: the buttons are also for a touch screen. left: they are on that side,
    where otherwise the icon of the program is."""
    os.makedirs(folder, exist_ok=True)
    text, r = words or ink(title), max(4, min(curve, 20))
    plain, thick = mix(title, text, .16), rim or 1
    edge = plain if frame in ("", "none") else frame
    idle = mix(edge, title, .5) if rest in ("", "none") else rest
    line = line and not (frame == "none" and rest in ("", "none"))
    shown = (line and frame != "none", line and rest != "none")
    pieces, step = "", 2 * r + M + 8
    for n, (prefix, fill, border) in enumerate((("decoration-", title, edge), ("decoration-inactive-", mix(title, text, .03), idle))):
        pieces += nine(prefix, n * step, r, (fill, (100 if title_o is None else title_o) / 100), (border, (100 if (frame_o, rest_o)[n] is None else (frame_o, rest_o)[n]) / 100) if shown[n] else None, thick)
    for n, (prefix, fill) in enumerate((("decoration-maximized", title), ("decoration-maximized-inactive", mix(title, text, .03)))):
        pieces += f'<rect id="{prefix}-center" x="{n * 40}" y="{step + 60}" width="32" height="32" fill="{fill}" fill-opacity="{(100 if title_o is None else title_o) / 100:g}"/>\n'
    files = {"decoration.svg": _svg(pieces, 2 * step, step + 100)}
    # Each button answers in the whole height of the title and up to its neighbour, not only where it is drawn
    wide, high = size + max(4, round(size * .29)), max(24, size) + 8
    if finger:
        wide, high = max(wide, 40), max(high, 38)
    w, h = round(64 * wide / size, 3), round(64 * high / size, 3)
    for kind in SIGNS:
        row = "".join(f'<g id="{state}-center" transform="translate({n * (w + 6):g},0)"><rect width="{w:g}" height="{h:g}" fill="#000" fill-opacity="0"/><g transform="translate({(w - 64) / 2:g} {(h - 64) / 2:g})">{faint(button(kind, style, colour, text, state, tinted, own), b_o, state)}</g></g>\n'
                      for n, state in enumerate(("active", "inactive", "hover", "pressed")))
        files[kind + ".svg"] = _svg(row, round(4 * (w + 6)), round(h))
    side, edge_ = thick if line else 0, max(2, 9 - (wide - size) // 2)
    colours = ",".join(map(str, rgb(text)))
    files[os.path.basename(folder) + "rc"] = (f"[General]\nActiveTextColor={colours},255\nInactiveTextColor={colours},150\nTitleAlignment=Center\nTitleVerticalAlignment=Center\nAnimation=120\n\n"
        f"[Layout]\nBorderLeft={side}\nBorderRight={side}\nBorderBottom={side}\nTitleEdgeTop=0\nTitleEdgeBottom=0\nTitleEdgeLeft={edge_ if left else 9}\nTitleEdgeRight={edge_}\nTitleEdgeTopMaximized=0\nTitleEdgeBottomMaximized=0\nTitleEdgeLeftMaximized={0 if left else 9}\nTitleEdgeRightMaximized=0\n"
        f"TitleBorderLeft=8\nTitleBorderRight=8\nTitleHeight={high}\nButtonWidth={wide}\nButtonWidthMenu={size}\nButtonHeight={high}\nButtonSpacing=0\nButtonMarginTop=0\nExplicitButtonSpacer=10\nPaddingTop=0\nPaddingBottom=0\nPaddingLeft=0\nPaddingRight=0\n")
    files["metadata.desktop"] = f"[Desktop Entry]\nName=TuxStyle: {name}\nType=Service\nX-KDE-PluginInfo-Name={os.path.basename(folder)}\nX-KDE-PluginInfo-License=GPL-3.0-or-later\n"
    files["metadata.json"] = json.dumps({"KPlugin": {"Id": os.path.basename(folder), "Name": "TuxStyle: " + name, "License": "GPL-3.0-or-later"}})
    for file, content in files.items():
        with open(os.path.join(folder, file), "w", encoding="utf-8") as out:
            out.write(content)


def sheet(paper, title, frame, buttons, colour, tinted, light, rest="", rim=None, own=None, frame_o=None, rest_o=None, words="", look=None, b_o=None):
    """The same for the programs of GTK that draw their own title bar."""
    out, look = [], look or {}
    lines = []
    if "edge" in look:
        colour_, part, wide = look["edge"]
        lines += [f"{x * wide:g}px {y * wide:g}px 0 alpha({colour_}, {part / 100:g})" for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]
    if "glow" in look:
        colour_, part, wide = look["glow"]
        lines += [f"0 0 {wide:g}px alpha({colour_}, {part / 100:g})"] * 2
    if "shadow" in look:
        colour_, part, far, soft = look["shadow"]
        lines.append(f"{far:g}px {far:g}px {soft:g}px alpha({colour_}, {part / 100:g})")
    if lines:
        out.append(f"window, popover, menu, headerbar, headerbar .title {{ text-shadow: {', '.join(lines)}; }}")
    if words or "text" in look:
        faded = f"alpha({words or '@theme_fg_color'}, {look.get('text', 100) / 100:g})"
        out.append(f"window label:not(:disabled), textview text, headerbar .title {{ color: {faded}; }}")
    if paper:
        text = words or ink(paper)
        out.append(f"window.background, dialog.background, popover > contents {{ background-color: {paper}; color: {text}; }}\n"
                   f".view, iconview, textview text, list, treeview.view {{ background-color: {mix(paper, '#000000', .2) if dark(paper) else mix(paper, '#ffffff', .5)}; color: {text}; }}\n"
                   f".sidebar, .navigation-sidebar, toolbar, statusbar {{ background-color: {mix(paper, text, .04)}; color: {text}; }}\n"
                   f"@define-color window_bg_color {paper};\n@define-color window_fg_color {text};\n@define-color view_bg_color {mix(paper, '#000000', .2) if dark(paper) else mix(paper, '#ffffff', .5)};\n"
                   f"@define-color view_fg_color {text};\n@define-color sidebar_bg_color {mix(paper, text, .04)};\n@define-color sidebar_fg_color {text};\n@define-color theme_bg_color {paper};\n@define-color theme_fg_color {text};")
    if title or paper:
        bar = title or paper
        out.append(f"@define-color headerbar_bg_color {bar};\n@define-color headerbar_fg_color {ink(bar)};\nheaderbar, .titlebar {{ background-color: {bar}; background-image: none; color: {ink(bar)}; }}")
    for state, found in zip(("", ":backdrop"), outline(frame, rest, rim, frame_o, rest_o)):
        if found:
            line = f"0 0 0 {found[2]}px alpha({found[0] or ('#000000' if light else '#ffffff')}, {found[1] / 255 if found[0] else .2:.2g}), " if found[2] else ""
            out.append(f"decoration{state}, window.csd{state} {{ box-shadow: {line}0 6px 22px rgba(0,0,0,.4); outline: 0; }}")
    if buttons:
        text, chosen, plain, own = ink(title or paper or ("#ffffff" if light else "#101010")), buttons, colour, own or {}
        for name in ("close", "minimize", "maximize"):
            old, new = f"headerbar button.titlebutton.{name}", f"windowcontrols > button.{name}"
            bare = "background: none; box-shadow: none; border: none; outline: none; -gtk-icon-shadow: none;"
            colour, buttons, mark = own.get(name, plain), chosen if chosen in ("dots", "lines") else "tiles", own.get("sign")
            if buttons == "dots":  # painted, not sized: whoever is taller than it is wide would stretch it
                base = {"close": colour, "minimize": shade(colour, .78), "maximize": shade(colour, 1.22)}[name] if tinted else DOTS[name]
                base = own.get(name, base)
                for sign, over in ((mark or "transparent", ""), (mark or "rgba(0,0,0,.65)", ":hover")):
                    out.append(f"{old}{over}, {new}{over} {{ {bare} background-image: radial-gradient(circle, {base} 7px, transparent 8px); color: {sign}; min-width: 24px; padding: 0; margin: 0; }}\n"
                               f"{new}{over} > image {{ {bare} color: {sign}; -gtk-icon-size: 12px; }}")
                continue
            hover = "#ff5f57" if name == "close" and name not in own else colour
            line, ground = (f"border: 1px solid {colour};", f"alpha({colour}, .13)") if buttons == "tiles" else ("border: none;", "transparent")
            full = chosen == "solid" or chosen in FULL
            ground = colour if full else {"rings": "transparent", "glass": f"alpha({colour}, .3)"}.get(chosen, ground)
            sign = mark or (ink(colour) if full else colour if buttons == "tiles" or name in own else text)
            round_ = 99 if chosen in ("rings", "pills", "glass") else 2 if chosen == "squares" else 9
            shape = f"background-image: none; background-color: {ground}; color: {sign}; {line} border-radius: {round_}px; min-width: 22px; min-height: 22px; padding: 0; box-shadow: none;"
            lit = f"background-color: {hover}; color: {ink(hover)};"
            out.append(f"{old} {{ {shape} margin: 0 3px; }}\n{old}:hover {{ {lit} }}\n{new}, {new}:hover {{ {bare} padding: 5px 0; margin: 0 3px; }}\n{new} > image {{ {shape} margin: 0; -gtk-icon-size: 14px; }}\n{new}:hover > image {{ {lit} }}")
        if b_o is not None and b_o < 100:
            out.append(f"headerbar button.titlebutton:not(:hover), windowcontrols > button:not(:hover) {{ opacity: {b_o / 100:g}; }}")
    return "\n".join(out)
