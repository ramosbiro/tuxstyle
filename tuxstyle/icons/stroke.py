"""Strokes as filled shapes, of any thickness: GTK only knows how to colour filled shapes. Each piece of a line becomes a closed
outline with round ends, all of them turning the same way, so that together they fill as one."""
import functools
import math
import re

SIZES = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}


def _numbers(letter, text):
    if letter not in "aA":
        return [float(n) for n in re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:e[-+]?\d+)?", text)]
    number, found = r"\s*,?\s*([-+]?(?:\d*\.\d+|\d+\.?))", []  # the two flags of an arc may come glued to what follows
    for one in re.finditer(number * 3 + r"\s*,?\s*([01])\s*,?\s*([01])" + number * 2, text):
        found += [float(n) for n in one.groups()]
    return found


def _arc(x, y, rx, ry, turn, large, sweep, u, v):
    """The arc in pieces of a quarter of a turn at most: (centre, radii, turn, from, to)."""
    cos, sin = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    a, b = (cos * (x - u) + sin * (y - v)) / 2, (cos * (y - v) - sin * (x - u)) / 2
    grow = math.sqrt(max(1, (a / rx) ** 2 + (b / ry) ** 2))
    rx, ry = rx * grow, ry * grow
    side = math.sqrt(max(0, (rx * ry) ** 2 / ((rx * b) ** 2 + (ry * a) ** 2) - 1)) * (1 if large != sweep else -1)
    p, q = side * rx * b / ry, -side * ry * a / rx
    start, end = math.atan2((b - q) / ry, (a - p) / rx), math.atan2((-b - q) / ry, (-a - p) / rx)
    if sweep and end < start:
        end += 2 * math.pi
    if not sweep and end > start:
        end -= 2 * math.pi
    centre, n = (cos * p - sin * q + (x + u) / 2, sin * p + cos * q + (y + v) / 2), max(1, math.ceil(abs(end - start) / (math.pi / 2) - 1e-6))
    return [(centre, rx, ry, (cos, sin), start + (end - start) * k / n, start + (end - start) * (k + 1) / n) for k in range(n)]


@functools.lru_cache(maxsize=None)
def pieces(path):
    """A path as ("line", x, y, u, v) and ("arc", centre, radii, turn, from, to)."""
    out, x, y, sx, sy, last = [], 0., 0., 0., 0., None

    def curve(at, steps=10):
        before = at(0)
        for k in range(1, steps + 1):
            after = at(k / steps)
            out.append(("line", *before, *after))
            before = after

    for letter, text in re.findall(r"([a-zA-Z])([^a-zA-Z]*)", path):
        low, own = letter.lower(), letter.islower()
        numbers = _numbers(letter, text)
        for k in range(0, max(1, len(numbers)), SIZES[low] or 1):
            n, dx, dy = numbers[k:k + SIZES[low]], x if own else 0, y if own else 0
            if low == "m" and not k:
                x = sx = n[0] + dx
                y = sy = n[1] + dy
                last = None
                continue
            if low == "a":
                u, v = n[5] + dx, n[6] + dy
                if (u, v) != (x, y):
                    out.extend(("arc", *one) for one in _arc(x, y, abs(n[0]), abs(n[1]), n[2], int(n[3]), int(n[4]), u, v))
            elif low in "csqt":
                points = [(n[i] + dx, n[i + 1] + dy) for i in range(0, len(n), 2)]
                if low in "st":  # the first handle is the one before, mirrored
                    points.insert(0, (2 * x - last[0], 2 * y - last[1]) if last else (x, y))
                last, (u, v) = points[-2], points[-1]
                ends = [(x, y), *points]
                curve(lambda t, e=ends: tuple(sum(math.comb(len(e) - 1, i) * (1 - t) ** (len(e) - 1 - i) * t ** i * e[i][w] for i in range(len(e))) for w in (0, 1)))
            else:
                u, v = {"m": lambda: (n[0] + dx, n[1] + dy), "l": lambda: (n[0] + dx, n[1] + dy), "h": lambda: (n[0] + dx, y), "v": lambda: (x, n[0] + dy), "z": lambda: (sx, sy)}[low]()
                if (u, v) != (x, y) or low != "z":
                    out.append(("line", x, y, u, v))
            if low not in "csqt":
                last = None
            x, y = u, v
    return out


def _capsule(x, y, u, v, h, n):
    long = math.hypot(u - x, v - y)
    a, b = ((v - y) / long * h, (x - u) / long * h) if long else (0, -h)
    return f"M{n(x + a)} {n(y + b)}L{n(u + a)} {n(v + b)}A{n(h)} {n(h)} 0 0 1 {n(u - a)} {n(v - b)}L{n(x - a)} {n(y - b)}A{n(h)} {n(h)} 0 0 1 {n(x + a)} {n(y + b)}Z"


def outline(paths, width):
    """The strokes of that thickness, with round ends and corners, as one path to fill."""
    h, out = width / 2, ""

    def n(value):
        return f"{value:.3f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(value) < .0005 else f"{value:.3f}".rstrip("0").rstrip(".")

    for path in paths:
        for kind, *one in pieces(path):
            if kind == "line":
                out += _capsule(*one, h, n)
                continue
            (cx, cy), rx, ry, (cos, sin), start, end = one
            if abs(rx - ry) < 1e-6 and rx > h + .01:
                start, end = min(start, end), max(start, end)
                (c, s), (d, t) = ((math.cos(w) * cos - math.sin(w) * sin, math.sin(w) * cos + math.cos(w) * sin) for w in (start, end))
                far, near = rx + h, rx - h
                out += (f"M{n(cx + far * c)} {n(cy + far * s)}A{n(far)} {n(far)} 0 0 1 {n(cx + far * d)} {n(cy + far * t)}A{n(h)} {n(h)} 0 0 1 {n(cx + near * d)} {n(cy + near * t)}"
                        f"A{n(near)} {n(near)} 0 0 0 {n(cx + near * c)} {n(cy + near * s)}A{n(h)} {n(h)} 0 0 1 {n(cx + far * c)} {n(cy + far * s)}Z")
                continue
            steps = 6
            points = [(cx + rx * math.cos(w) * cos - ry * math.sin(w) * sin, cy + rx * math.cos(w) * sin + ry * math.sin(w) * cos) for w in (start + (end - start) * k / steps for k in range(steps + 1))]
            for k in range(steps):
                out += _capsule(*points[k], *points[k + 1], h, n)
    return out
