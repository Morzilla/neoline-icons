# SPDX-License-Identifier: MIT
"""Rounder corners for the drawings: smooth() gives a path back with every corner between two straight edges rounded, the
small arcs that already stand for a corner included (soften() in make-icons.py leaves alone any path with an arc in it, the
folder among them). LEVELS are the steps of the setting; 0 is the theme as it is drawn."""
import json
import math
import os
import re

LEVELS = (0, 2.6, 3.6, 5.0)
SMALL = 2.0  # an arc up to this radius is a rounded corner, a larger one a shape of its own
_NUMBER = r"-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?"


def _commands(d):
    for name, rest in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        values = []
        while rest.strip(" ,\n"):
            rest = rest.lstrip(" ,\n")
            flag = name in "Aa" and len(values) % 7 in (3, 4)  # (an arc's two flags may be written without spaces)
            m = re.match(r"[01]" if flag else _NUMBER, rest)
            values.append(float(m[0]))
            rest = rest[m.end():]
        yield name, values


def subpaths(d):
    """[(segments, closed)], absolute: ("L", p, q), ("A", p, q, (rx, ry, turn, large, sweep)), ("C"|"S"|"Q"|"T", p, q, points)."""
    out, segments, cur, start = [], [], (0.0, 0.0), (0.0, 0.0)
    step = {"M": 2, "L": 2, "H": 1, "V": 1, "A": 7, "C": 6, "S": 4, "Q": 4, "T": 2}

    def finish(closed):
        nonlocal segments
        if segments or closed:
            out.append((segments, closed))
        segments = []

    for name, values in _commands(d):
        kind, relative = name.upper(), name.islower()
        if kind == "Z":
            if segments and math.dist(cur, start) > 1e-6:
                segments.append(("L", cur, start))
            finish(True)
            cur = start
            continue
        for i in range(0, len(values), step[kind]):
            v = values[i:i + step[kind]]
            ox, oy = cur if relative else (0.0, 0.0)
            if kind == "H":
                q = (v[0] + ox, cur[1])
            elif kind == "V":
                q = (cur[0], v[0] + oy)
            else:
                q = (v[-2] + ox, v[-1] + oy)
            if kind == "M" and i == 0:
                finish(False)
                start = q
            elif kind in "MLHV":
                if math.dist(cur, q) > 1e-9:
                    segments.append(("L", cur, q))
                else:
                    segments.append(("D", cur, q))  # (a dot: "h.01" and the like are longer, this is a point)
            elif kind == "A":
                segments.append(("A", cur, q, tuple(v[:5])))
            else:
                points = [(v[k] + ox, v[k + 1] + oy) for k in range(0, len(v) - 2, 2)]
                segments.append((kind, cur, q, points))
            cur = q
    finish(False)
    return out


def _arc_corner(segment):
    """Where the edges a small arc joins would meet, or None for an arc that is not a corner."""
    _, p, q, (rx, ry, _turn, large, sweep) = segment
    if rx > SMALL or abs(rx - ry) > 1e-6 or large:
        return None
    chord = math.dist(p, q)
    r = max(rx, chord / 2)
    if chord < 1e-6:
        return None
    half = math.asin(min(1.0, chord / 2 / r))  # half the angle the arc turns by
    if half > math.radians(80) or half < math.radians(8):
        return None
    ux, uy = (q[0] - p[0]) / chord, (q[1] - p[1]) / chord
    side = 1 if sweep else -1
    height = chord / 2 * math.tan(half)
    return ((p[0] + q[0]) / 2 + side * uy * height, (p[1] + q[1]) / 2 - side * ux * height)


def _along(a, b):
    length = math.dist(a, b)
    return ((b[0] - a[0]) / length, (b[1] - a[1]) / length)


def _straight(a, b):
    """Two edges one after the other that are one line."""
    u, v = _along(a[1], a[2]), _along(b[1], b[2])
    return abs(u[0] * v[1] - u[1] * v[0]) < 0.03 and u[0] * v[0] + u[1] * v[1] > 0


def _corners(segments, closed):
    """The small arcs as corners, and the edges they cut short whole again."""
    out = []
    n = len(segments)
    for k, s in enumerate(segments):
        before = segments[k - 1] if k or closed else None
        after = segments[(k + 1) % n] if k < n - 1 or closed else None
        corner = _arc_corner(s) if s[0] == "A" else None
        if corner and (before is None or before[0] == "L") and (after is None or after[0] == "L"):
            first, last = ("L", s[1], corner), ("L", corner, s[2])
            # (only where it goes on as the edges do: an arc that is a bump stays one)
            if (before is None or _straight(before, first)) and (after is None or _straight(last, after)):
                out += [first, last]
                continue
        out.append(s)
    k = 0
    while k < len(out) and len(out) > 2:
        a, b = out[k - 1], out[k]
        if (k or closed) and a[0] == b[0] == "L" and _straight(a, b):
            out[k] = ("L", a[1], b[2])
            out.pop(k - 1 if k else len(out) - 1)
            k = max(0, k - 1)
        else:
            k += 1
    return out


def ends(paths):
    """The loose ends of all the lines of a drawing: where one of them stands on a corner of another, that corner moves little."""
    found = []
    for d in paths:
        for segments, closed in subpaths(d):
            if segments and not closed and math.dist(segments[0][1], segments[-1][2]) > 1e-6:
                found += [segments[0][1], segments[-1][2]]
    return found


def _g(*values):
    return " ".join("%g" % round(v, 3) for v in values)


def smooth(d, radius, touched=()):
    out = []
    for segments, closed in subpaths(d):
        if not segments:
            continue
        segments = _corners(segments, closed)
        n = len(segments)

        def standing(point):
            return any(math.dist(point, t) < 0.05 for t in touched)

        def turn(a, b):
            u, v = _along(a[1], a[2]), _along(b[1], b[2])
            return math.degrees(math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1]))))

        # (a box with lines standing on its square corners, an envelope: those stay, and the others not much rounder)
        edges = [(segments[k], segments[(k + 1) % n]) for k in range(n if closed else n - 1)]
        square = sum(1 for a, b in edges if a[0] == b[0] == "L" and standing(a[2]) and 80 < turn(a, b) < 100)
        limit = min(radius, LEVELS[1]) if square > 1 else radius

        def cut(a, b):
            """How far from their common point two edges are left for the curve (0: not a corner)."""
            if a[0] != "L" or b[0] != "L" or _straight(a, b):
                return 0.0
            la, lb = math.dist(a[1], a[2]), math.dist(b[1], b[2])
            most = 0.9 if standing(a[2]) else limit * (0.6 if turn(a, b) > 100 else 1.0)  # (a sharp point, as a triangle's, loses more)
            r = min(most, la / 2.1, lb / 2.1)
            return r if r >= 0.35 else 0.0

        cuts = [cut(segments[k], segments[(k + 1) % n]) if k < n - 1 or closed else 0.0 for k in range(n)]
        first = segments[0]
        p = first[1]
        if closed and cuts[-1]:
            u = _along(first[1], first[2])
            p = (p[0] + u[0] * cuts[-1], p[1] + u[1] * cuts[-1])
        text = "M" + _g(*p)
        for k, s in enumerate(segments):
            if s[0] == "A":
                rx, ry, turn, large, sweep = s[3]
                text += "A" + _g(rx, ry, turn) + " %d %d " % (large, sweep) + _g(*s[2])
            elif s[0] in "CSQT":
                text += s[0] + _g(*[c for point in s[3] + [s[2]] for c in point])
            elif not cuts[k]:
                text += "L" + _g(*s[2])
            else:
                u, after = _along(s[1], s[2]), segments[(k + 1) % n]
                v = _along(after[1], after[2])
                q = s[2]
                text += "L" + _g(q[0] - u[0] * cuts[k], q[1] - u[1] * cuts[k]) + "Q" + _g(*q, q[0] + v[0] * cuts[k], q[1] + v[1] * cuts[k])
        out.append(text + ("z" if closed else ""))
    return "".join(out)


# A theme's folder at a step. round.json (make-smooth.py --table) has each shape that changes, as drawn and at every step.
TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "round.json")
_SHAPE = re.compile(r'(<path[^>]*? d=")([^"]*)(")')


def step_of(folder):
    """The step a theme's folder is at (Breeze NG's settings change it too), 0 for one that is not there."""
    try:
        with open(os.path.join(folder, "index.theme"), encoding="utf-8") as f:
            found = re.search(r"(?m)^X-NG-Round=([0-3])$", f.read())
    except OSError:
        return 0
    return int(found[1]) if found else 0


def round_theme(folder, step):
    """Puts every icon of a theme's folder at a step, from whichever it is at. Gives back how many files changed."""
    with open(TABLE, encoding="utf-8") as f:
        change = {d: row[step] for row in json.load(f) for d in row}
    changed = 0
    for where, _dirs, files in os.walk(folder):
        for file in files:
            if not file.endswith(".svg"):
                continue
            path = os.path.join(where, file)
            with open(path, encoding="utf-8") as f:
                text = f.read()
            new = _SHAPE.sub(lambda m: m[1] + change.get(m[2], m[2]) + m[3], text)
            if new != text:
                changed += 1
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
    index = os.path.join(folder, "index.theme")
    with open(index, encoding="utf-8") as f:
        text = re.sub(r"(?m)^X-NG-Round=.*\n", "", f.read())
    if step:
        text = text.replace("[Icon Theme]\n", f"[Icon Theme]\nX-NG-Round={step}\n", 1)
    with open(index, "w", encoding="utf-8") as f:
        f.write(text)
    return changed
