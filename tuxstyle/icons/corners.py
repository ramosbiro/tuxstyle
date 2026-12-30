"""How round the corners of a drawing are: 0 is a sharp corner, 100 is as it was drawn, more is rounder. Only corners change, the
curves between two straight lines: a circle, a cloud or a drop stay as they are. The same of web/dress.js."""
import functools
import math
import re

SHINE = "M8 29A11.4 11.4 0 0 1 16 26H22.6C25.6 26 27.7 25 29.6 23L31 21.6C32.3 20.3 33.8 19.6 36 19.6H48A11.4 11.4 0 0 1 57 24.2"  # the light on the edge of the folder
CAP = re.compile(r"M([\d.]+) ([\d.]+)H([\d.]+)A([\d.]+) \4 0 0 1 ([\d.]+) ([\d.]+)V([\d.]+)H([\d.]+)V([\d.]+)A\4 \4 0 0 1 \1 \2Z")
MOST = 200


def _n(value):
    return f"{round(value, 2) + 0:g}"


def _cap(found, k):
    """The top of a box, such as a title bar: when the corner is taller than it, only its part of the corner is there."""
    left, top, right, low, r = float(found[8]), float(found[2]), float(found[5]), float(found[7]), float(found[4])
    r = min(r * k, (right - left) / 2)
    high = min(r, low - top)
    cut = r - math.sqrt(max(0, r * r - (r - high) ** 2))
    return f"M{_n(left + r)} {_n(top)}H{_n(right - r)}A{_n(r)} {_n(r)} 0 0 1 {_n(right - cut)} {_n(top + high)}V{_n(low)}H{_n(left + cut)}V{_n(top + high)}A{_n(r)} {_n(r)} 0 0 1 {_n(left + r)} {_n(top)}Z"


def _pieces(d):
    """The path as [kind, from, to, the numbers], one list for each part of it, and whether it closes. None: it has something else in it."""
    parts, here, start = [], (0, 0), (0, 0)
    for kind, rest in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        v = [float(x) for x in re.findall(r"-?\d*\.?\d+", rest)]
        if kind == "M" and len(v) == 2:
            here = start = tuple(v)
            parts.append([[], False])
        elif not parts:
            return None
        elif kind == "Z":
            if math.dist(here, start) > .01:
                parts[-1][0].append(["L", here, start, []])
            parts[-1][1], here = True, start
        elif kind in "LHVCA" and len(v) and len(v) % {"L": 2, "H": 1, "V": 1, "C": 6, "A": 7}[kind] == 0:
            step = {"L": 2, "H": 1, "V": 1, "C": 6, "A": 7}[kind]
            for i in range(0, len(v), step):
                one = v[i:i + step]
                to = (one[0], here[1]) if kind == "H" else (here[0], one[0]) if kind == "V" else (one[-2], one[-1])
                parts[-1][0].append(["L" if kind in "HV" else kind, here, to, one])
                here = to
        else:
            return None
    return parts


def _corner(before, one, after):
    """(where the two lines would meet, how far from there the curve begins, how far it ends), or None when it is not a corner."""
    (_, a, b, _), (_, c, d, _) = before, after
    u, w, lu, lw = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1]), math.dist(a, b), math.dist(c, d)
    if lu < .01 or lw < .01:
        return None
    u, w = (u[0] / lu, u[1] / lu), (w[0] / lw, w[1] / lw)
    cross, turn = u[0] * w[1] - u[1] * w[0], math.acos(max(-1, min(1, u[0] * w[0] + u[1] * w[1])))
    if not .2 < turn < 2.7:
        return None
    t = ((c[0] - b[0]) * w[1] - (c[1] - b[1]) * w[0]) / cross
    v = (b[0] + u[0] * t, b[1] + u[1] * t)
    s = (c[0] - v[0]) * w[0] + (c[1] - v[1]) * w[1]
    if t < .05 or s < .05 or not .5 < t / s < 2:
        return None
    if one[0] == "A":
        r = (t + s) / 2 / math.tan(turn / 2)
        return (v, t, s) if .6 < one[3][0] / r < 1.6 and (one[3][4] == 1) == (cross > 0) else None
    off = lambda x, y, p, way: abs((x - p[0]) * way[1] - (y - p[1]) * way[0])  # noqa: E731
    return (v, t, s) if off(*one[3][:2], b, u) < .9 and off(*one[3][2:4], c, w) < .9 else None


@functools.lru_cache(maxsize=4096)
def path(d, k):
    parts = _pieces(d)
    if parts is None:
        return d
    out, touched = "", False
    for row, closed in parts:
        n, found = len(row), {}
        for i, one in enumerate(row):
            if one[0] in "CA" and (closed or 0 < i < n - 1) and n > 2 and row[i - 1][0] == "L" == row[(i + 1) % n][0]:
                corner = _corner(row[i - 1], one, row[(i + 1) % n])
                if corner:
                    found[i] = corner
        factor = dict.fromkeys(found, k)
        for i, one in enumerate(row):  # rounder only as far as the line between two corners goes
            if one[0] == "L" and k > 1:
                first, second = (i - 1) % n if (i - 1) % n in found else None, (i + 1) % n if (i + 1) % n in found else None
                before, after = found[first][2] if first is not None else 0, found[second][1] if second is not None else 0
                if before + after:
                    most = max(1, (math.dist(one[1], one[2]) + before + after) / (before + after))
                    for other in (first, second):
                        if other is not None:
                            factor[other] = min(factor[other], most)
        near = lambda i, p: tuple(v + (x - v) * factor[i] for x, v in zip(p, found[i][0]))  # noqa: E731
        ends = [[near(i, one[1]), near(i, one[2])] if i in found else [one[1], one[2]] for i, one in enumerate(row)]
        for i in found:
            touched = True
            if closed or i:
                ends[i - 1][1] = ends[i][0]
            if closed or i < n - 1:
                ends[(i + 1) % n][0] = ends[i][1]
        text = f"M{_n(ends[0][0][0])} {_n(ends[0][0][1])}" if row else ""
        for i, one in enumerate(row):
            x, y = ends[i][1]
            if one[0] == "L" or i in found and factor[i] < .001:
                text += f"L{_n(x)} {_n(y)}"
            elif one[0] == "A":
                part = factor.get(i, 1)
                text += f"A{_n(one[3][0] * part)} {_n(one[3][1] * part)} {_n(one[3][2])} {one[3][3]:g} {one[3][4]:g} {_n(x)} {_n(y)}"
            else:
                inside = [near(i, one[3][j:j + 2]) if i in found else one[3][j:j + 2] for j in (0, 2)]
                text += "C" + " ".join(f"{_n(a)} {_n(b)}" for a, b in (*inside, (x, y)))
        out += text + ("Z" if closed else "")
    return out if touched else d


def rounded(svg, part):
    if part is None or part == 100:
        return svg
    k = max(0, min(MOST, part)) / 100

    def box(found):
        side = {name: float(value) for name, value in re.findall(r' (width|height|rx)="([\d.]+)"', found[0])}
        return re.sub(r' rx="[\d.]+"', f' rx="{_n(min(side["rx"] * k, side["width"] / 2, side["height"] / 2))}"', found[0], count=1) if len(side) == 3 else found[0]

    def shape(found):
        if 'fill="none"' in found[0] or "fill=" not in found[0]:
            return found[0]
        cap = CAP.fullmatch(found[1])
        return found[0].replace(found[1], _cap(cap, k) if cap else path(found[1], k), 1)

    svg = re.sub(r"<rect\b[^>]*/>", box, svg)
    svg = re.sub(r'<path d="([^"]*)"[^>]*/>', shape, svg)
    return svg.replace(SHINE, path(f"M{_n(4 + 12 * min(k, 1.27))} 26H22.6C25.6 26 27.7 25 29.6 23L31 21.6C32.3 20.3 33.8 19.6 36 19.6H{_n(60 - 12 * min(k, 1.5))}", k))
