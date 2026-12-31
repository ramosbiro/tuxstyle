"""The look of Plasma panels, menus and tooltips: round corners and opacity, as a Plasma style of the user."""
import json
import os
import shutil

M = 32  # the middle, that stretches
SHEET = '.ColorScheme-Text{color:#fcfcfc;}.ColorScheme-Background{color:#0a0a0a;}.ColorScheme-Highlight{color:#3daee9;}'


def _paint(colour): return f'fill="{colour}"' if colour.startswith("#") else f'class="ColorScheme-{colour}" fill="currentColor"'


def nine(prefix, dx, r, fill, edge, thick=1):
    """The nine pieces of a frame with round corners. fill and edge: (class or colour, opacity) or None."""
    r = max(r, 1)
    a, b, f, e, i = r, r + M, 2 * r + M, thick, max(r - thick, 0)
    shapes = {
        "topleft": (0, 0, r, r, f"M0,{a} A{r},{r} 0 0 1 {a},0 L{a},{a} Z", f"M0,{a} A{r},{r} 0 0 1 {a},0 L{a},{e} A{i},{i} 0 0 0 {e},{a} Z"),
        "topright": (b, 0, r, r, f"M{b},0 A{r},{r} 0 0 1 {f},{a} L{b},{a} Z", f"M{b},0 A{r},{r} 0 0 1 {f},{a} L{f - e},{a} A{i},{i} 0 0 0 {b},{e} Z"),
        "bottomright": (b, b, r, r, f"M{f},{b} A{r},{r} 0 0 1 {b},{f} L{b},{b} Z", f"M{f},{b} A{r},{r} 0 0 1 {b},{f} L{b},{f - e} A{i},{i} 0 0 0 {f - e},{b} Z"),
        "bottomleft": (0, b, r, r, f"M{a},{f} A{r},{r} 0 0 1 0,{b} L{a},{b} Z", f"M{a},{f} A{r},{r} 0 0 1 0,{b} L{e},{b} A{i},{i} 0 0 0 {a},{f - e} Z"),
        "top": (a, 0, M, r, f"M{a},0H{b}V{a}H{a}Z", f"M{a},0H{b}V{e}H{a}Z"),
        "bottom": (a, b, M, r, f"M{a},{b}H{b}V{f}H{a}Z", f"M{a},{f - e}H{b}V{f}H{a}Z"),
        "left": (0, a, r, M, f"M0,{a}H{a}V{b}H0Z", f"M0,{a}H{e}V{b}H0Z"),
        "right": (b, a, r, M, f"M{b},{a}H{f}V{b}H{b}Z", f"M{f - e},{a}H{f}V{b}H{f - e}Z"),
        "center": (a, a, M, M, f"M{a},{a}H{b}V{b}H{a}Z", None),
    }
    out = ""
    for name, (x, y, w, h, whole, line) in shapes.items():
        out += f'<g id="{prefix}{name}" transform="translate({dx},0)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none"/>'
        for d, colour in ((whole, fill), (line, edge)):
            if d and colour:
                out += f'<path d="{d}" {_paint(colour[0])} fill-opacity="{colour[1]:g}"/>'
        out += "</g>\n"
    return out


def _svg(body, w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><style type="text/css" id="current-color-scheme">{SHEET}</style></defs>\n{body}</svg>\n')


def _margins(x, m, prefix=""):
    return "".join(f'<rect id="{prefix}hint-{side}-margin" x="{x + 10 * n}" y="0" width="{m}" height="{m}" fill="none"/>' for n, side in enumerate(("top", "bottom", "left", "right")))


def frame(r, opacity, edge=("Text", .18), margin=4, thick=1, skin=""):
    margin = margin and margin + thick - 1
    step = 2 * r + M + 14
    return _svg(nine("", 0, r, (skin or "Background", opacity), edge, thick) + nine("mask-", step, r, ("Background", 1), None) + (_margins(2 * step, margin) if margin else ""), 2 * step + 50, 2 * r + M)


def _edge(chosen, plain, part=None):
    line = None if chosen == "none" else (chosen, 1) if chosen else plain
    return (line[0], part / 100) if line and part is not None else line


def write(folder, name, base, curve, menus, bar, skin="", hem="", thick=None, strip="", colours="", hem_o=None, strip_o=None):
    """base: the folder of the style in use when it is one of the user, so that what is there stays; else None.
    curve, menus and bar (opacities from 0 to 100) may be None: that part stays.
    skin: the colour of menus and bar. hem and strip: the border of the menus and the one of the bar, a colour, "none" or "".
    colours: a colour scheme for what is written on them."""
    fresh = folder + ".new"
    shutil.rmtree(fresh, ignore_errors=True)
    if base:
        shutil.copytree(base, fresh)
    files, inside = {}, 4
    if base and os.path.exists(os.path.join(base, "widgets/panel-background.svg")):
        with open(os.path.join(base, "widgets/panel-background.svg"), encoding="utf-8", errors="replace") as file:
            inside = 4 if "hint-" in file.read() else 0  # a bar without margins of its own keeps the size of its icons
    if curve is not None or menus is not None or hem or thick or hem_o is not None:
        r, opacity = 8 if curve is None else curve, .8 if menus is None else menus / 100
        for file in ("dialogs/background.svg", "widgets/tooltip.svg", "translucent/dialogs/background.svg", "translucent/widgets/tooltip.svg", "solid/dialogs/background.svg", "solid/widgets/tooltip.svg"):
            files[file] = frame(r, 1 if file.startswith("solid") else opacity, _edge(hem, ("Text", .18), hem_o), thick=thick or 1, skin=skin)
        inner = round(r * .7)
        step = 2 * max(inner, 1) + M + 8
        item = "".join(nine(p + "-", step * n, inner, fill, edge) for n, (p, fill, edge) in enumerate((
            ("normal", None, None), ("hover", ("Highlight", .25), ("Highlight", 1)), ("selected", ("Highlight", .25), ("Highlight", 1)), ("selected+hover", ("Highlight", .35), ("Highlight", 1)))))
        # The search field, and every other one where something is written, follows the same curve; more than half of its height would not fit.
        round_, wide = min(inner, 13), 2 * min(max(inner, 1), 13) + M + 14
        files["widgets/lineedit.svg"] = _svg("".join(nine(p + "-", wide * n, round_, fill, edge, line) + _margins(4 * wide + 50 * n, m, p + "-") for n, (p, fill, edge, line, m) in enumerate((
            ("base", ("ViewBackground", 1), ("Text", .25), 1, 6), ("hover", None, ("Highlight", .7), 1, .001), ("focus", None, ("Highlight", 1), 1, .001), ("focusframe", None, ("Highlight", 1), 2, .001))))
            + '<rect id="hint-focus-over-base" x="0" y="0" width="2" height="2" fill="none"/>', 4 * wide + 200, 2 * max(round_, 1) + M)
        files["widgets/viewitem.svg"] = _svg(item + _margins(4 * step, 4), 4 * step + 50, 2 * max(inner, 1) + M)
    if bar is not None or strip or strip_o is not None:
        bar = 85 if bar is None else bar
        for file in ("widgets/panel-background.svg", "translucent/widgets/panel-background.svg", "solid/widgets/panel-background.svg"):
            files[file] = frame(1 if curve is None else curve if inside else min(curve, 16), bar / 100, _edge(strip, ("Text", .12) if bar else None, strip_o), inside, skin=skin)
    if colours:
        files["colors"] = colours
    for file, text in files.items():
        path = os.path.join(fresh, file)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.exists(path + "z"):
            os.unlink(path + "z")
        with open(path, "w", encoding="utf-8") as out:
            out.write(text)
    with open(os.path.join(fresh, "metadata.json"), "w", encoding="utf-8") as out:
        json.dump({"KPlugin": {"Id": os.path.basename(folder), "Name": "TuxStyle: " + name, "Description": "Made by TuxStyle", "License": "GPL-3.0-or-later"}, "X-Plasma-API": "5.0"}, out, ensure_ascii=False)
    shutil.rmtree(folder, ignore_errors=True)
    os.replace(fresh, folder)
