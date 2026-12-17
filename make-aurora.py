#!/usr/bin/env python3
"""Aurora icon themes: three renderings of NeoLine's drawings (make-icons.py) for Breeze NG Aurora.

    ./make-aurora.py            # writes ./Aurora-Filo, ./Aurora-Vetro, ./Aurora-Gemma and installs them in
                                # ~/.local/share/icons (nothing is applied)
    ./make-aurora.py --sheet    # also aurora-preview.html, the sets on one page
    ./make-aurora.py --accent   # Pieno and Velo, the one-colour themes, with a tinge of the accent colour

Filo   one hairline (1.25 px), no fill; one detail of each drawing in Aurora's blue to violet
Vetro  outline (1.5 px) and the closed shapes filled with a veil of the same gradient
Gemma  the body of each drawing filled in the colour of its kind, the details in white on it
Pieno  one colour, filled: the body of each drawing a solid shape, its details cut out of it
Velo   one colour in two strengths: the body in the full colour, the details a veil of it

The actions of tool bars are one colour in all three (they follow the colour scheme), as are the symbolic icons.
"""
import importlib.util
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("neoline", os.path.join(HERE, "make-icons.py"))
N = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(N)

HEAD = N.HEAD
MONO = N.STYLE_MONO
INK = 'stroke="currentColor" class="ColorScheme-Text"'
AURORA = '<linearGradient id="a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6ea8ff"/><stop offset="1" stop-color="#a98bff"/></linearGradient>'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'

# Gemma needs a body to fill: these drawings are open lines in NeoLine and get one here (body, details on it, details beside it)
BODIES = {
    "home": ("M12 4.3 4.5 10.6v7.9a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1v-7.9z", ["M10 19.5v-5h4v5"], []),
    "trash": ("M6.5 7.5h11l-.8 11a2 2 0 0 1-2 1.9H9.3a2 2 0 0 1-2-1.9z", ["M10.5 11v5.5M13.5 11v5.5"],
              ["M4.5 7.5h15M9.5 7.5V5.2a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v2.3"]),
    # (the lens of the magnifier is a ring, not a disc)
    "search": ("M10.5 3.5a7 7 0 1 1 0 14 7 7 0 0 1 0-14z", ["M10.5 6.4a4.1 4.1 0 1 0 0 8.2 4.1 4.1 0 0 0 0-8.2z"], ["m15.6 15.6 4.4 4.4"]),
    "trash-full": ("M6.5 7.5h11l-.8 11a2 2 0 0 1-2 1.9H9.3a2 2 0 0 1-2-1.9z", ["M9.5 11h5M9.5 13.8h5M10 16.5h4"],
                   ["M4.5 7.5h15M9.5 7.5V5.2a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v2.3"]),
}


# ---- the bounding box of a path, to tell the details that lie on a body from those beside it
def _arc_points(x0, y0, rx, ry, phi, large, sweep, x1, y1):
    if rx == 0 or ry == 0 or (x0 == x1 and y0 == y1):
        return [(x1, y1)]
    rx, ry = abs(rx), abs(ry)
    c, s = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x0 - x1) / 2, (y0 - y1) / 2
    xp, yp = c * dx + s * dy, -s * dx + c * dy
    lam = xp * xp / (rx * rx) + yp * yp / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = max(0.0, rx * rx * ry * ry - rx * rx * yp * yp - ry * ry * xp * xp)
    den = rx * rx * yp * yp + ry * ry * xp * xp
    k = (math.sqrt(num / den) if den else 0.0) * (-1 if large == sweep else 1)
    cxp, cyp = k * rx * yp / ry, -k * ry * xp / rx
    cx, cy = c * cxp - s * cyp + (x0 + x1) / 2, s * cxp + c * cyp + (y0 + y1) / 2
    a0 = math.atan2((yp - cyp) / ry, (xp - cxp) / rx)
    a1 = math.atan2((-yp - cyp) / ry, (-xp - cxp) / rx)
    da = a1 - a0
    if sweep and da < 0:
        da += 2 * math.pi
    elif not sweep and da > 0:
        da -= 2 * math.pi
    points = []
    for i in range(1, 13):
        t = a0 + da * i / 12
        points.append((cx + rx * math.cos(t) * c - ry * math.sin(t) * s, cy + rx * math.cos(t) * s + ry * math.sin(t) * c))
    return points


def bbox(d, parts=False):
    tokens = re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", d)
    counts = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7}
    xs, ys = [], []
    starts = [] # where each subpath begins in xs/ys
    x = y = sx = sy = 0.0
    i, cmd = 0, None
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in "Zz":
                x, y = sx, sy
                continue
        if cmd is None:
            break
        n = counts[cmd.lower()]
        try:
            a = [float(t) for t in tokens[i:i + n]]
        except ValueError:
            break
        if len(a) < n:
            break
        i += n
        rel = cmd.islower()
        low = cmd.lower()
        if low == "m":
            starts.append(len(xs))
        if low == "h":
            x = x + a[0] if rel else a[0]
        elif low == "v":
            y = y + a[0] if rel else a[0]
        elif low == "a":
            ex, ey = (x + a[5], y + a[6]) if rel else (a[5], a[6])
            for px, py in _arc_points(x, y, a[0], a[1], a[2], int(a[3]), int(a[4]), ex, ey):
                xs.append(px)
                ys.append(py)
            x, y = ex, ey
        else:
            for j in range(0, n, 2):
                px, py = (x + a[j], y + a[j + 1]) if rel else (a[j], a[j + 1])
                xs.append(px)
                ys.append(py)
            x, y = xs[-1], ys[-1]
        xs.append(x)
        ys.append(y)
        if low == "m":
            sx, sy = x, y
            cmd = "l" if rel else "L"
    if not xs:
        return [] if parts else (0, 0, 0, 0)
    if parts:
        # one box for each subpath: a path of two small squares far apart is not one large shape
        ends = starts[1:] + [len(xs)]
        return [(min(xs[a:b]), min(ys[a:b]), max(xs[a:b]), max(ys[a:b])) for a, b in zip(starts, ends) if b > a]
    return (min(xs), min(ys), max(xs), max(ys))


def closed(d):
    return "z" in d.lower()


def find_body(paths):
    """The body of a drawing: the closed path with the largest single shape, and the boxes of its shapes. A path of
    several small shapes far apart (two handles of a curve) is not a body, however large the box round them all:
    taken for one, the lines between them were cut out of nothing and the icon lost them."""
    best, largest, shapes = None, 0, []
    for k, d in enumerate(paths):
        if not closed(d):
            continue
        parts = bbox(d, True)
        area = max([(b[2] - b[0]) * (b[3] - b[1]) for b in parts], default=0)
        if area > largest:
            best, largest, shapes = k, area, parts
    if largest < 60:
        return None, []
    return best, [b for b in shapes if (b[2] - b[0]) * (b[3] - b[1]) >= 20]


def on_body(c, shapes):
    return any(c[0] >= b[0] - 0.6 and c[1] >= b[1] - 0.6 and c[2] <= b[2] + 0.6 and c[3] <= b[3] + 0.6 for b in shapes)


def mix(colour, other, amount):
    a = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(a[k] + (b[k] - a[k]) * amount) for k in range(3))


# ---- the three renderings
def mono(paths, width):
    body = "".join(f'<path d="{N.soften(d)}" fill="none" {INK} stroke-width="{width}" {ROUND}/>' for d in paths)
    return HEAD + MONO + body + "</svg>\n"


def filo(paths, colour=None):
    out = ""
    for i, d in enumerate(paths):
        accent = len(paths) > 1 and i == len(paths) - 1
        out += f'<path d="{N.soften(d)}" fill="none" {"stroke=" + chr(34) + "url(#a)" + chr(34) if accent else INK} stroke-width="1.25" {ROUND}/>'
    return HEAD + "<defs>" + AURORA + "</defs>" + MONO + out + "</svg>\n"


def vetro(paths, colour=None):
    out = ""
    for i, d in enumerate(paths):
        accent = len(paths) > 1 and i == len(paths) - 1
        soft = N.soften(d)
        if closed(d):
            out += f'<path d="{soft}" fill="url(#a)" fill-opacity="0.26"/>'
        out += f'<path d="{soft}" fill="none" {"stroke=" + chr(34) + "url(#a)" + chr(34) if accent else INK} stroke-width="1.5" {ROUND}/>'
    return HEAD + "<defs>" + AURORA + "</defs>" + MONO + out + "</svg>\n"


def gemma(paths, colour, name=None):
    gid = "k" + colour[1:]
    defs = f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix(colour, "#ffffff", 0.34)}"/><stop offset="1" stop-color="{colour}"/></linearGradient></defs>'
    deep = mix(colour, "#000000", 0.06)

    def body_of(d):
        return f'<path d="{d}" fill="url(#{gid})"/><path d="{d}" fill="none" stroke="#ffffff" stroke-opacity="0.38" stroke-width="1" {ROUND}/>'

    def on(d):
        return f'<path d="{d}" fill="none" stroke="#ffffff" stroke-opacity="0.92" stroke-width="1.5" {ROUND}/>'

    def beside(d, fill):
        return f'<path d="{d}" fill="{"url(#" + gid + ")" if fill else "none"}" stroke="{deep}" stroke-width="1.6" {ROUND}/>'

    if name in BODIES:
        body, inside, outside = BODIES[name]
        return HEAD + defs + "".join(beside(d, False) for d in outside) + body_of(body) + "".join(on(d) for d in inside) + "</svg>\n"
    boxes = [bbox(d) for d in paths]
    best, shapes = find_body(paths)
    if best is None:
        # no body: lines in the colour of the kind, the small closed shapes filled
        return HEAD + defs + "".join(beside(N.soften(d), closed(d)) for d in paths) + "</svg>\n"
    out = body_of(N.soften(paths[best]))
    before = ""
    for k, d in enumerate(paths):
        if k == best:
            continue
        c = boxes[k]
        inside = on_body(c, shapes)
        if inside:
            out += on(N.soften(d))
        else:
            before += beside(N.soften(d), closed(d))
    return HEAD + defs + before + out + "</svg>\n"


# ---- the two filled renderings in one colour (they follow the colour scheme, as the actions do)
_mask = 0


# drawings whose largest closed shape is not a body to fill (found by drawing every detail over its body and looking
# for those that fall off it): all lines
NO_BODY = set()
# details that the boxes take for "on the body" and are not (the same audit): the baseline under the pencil
OFF_BODY = {"edit-rename": {0}}


def _parts(paths, name):
    """The body of a drawing, its details that lie on the body and those beside it (soft paths)."""
    if name in NO_BODY:
        return None, [], [(N.soften(d), closed(d)) for d in paths]
    if name in BODIES:
        body, inside, outside = BODIES[name]
        # (a closed detail given by hand is cut out whole)
        return body, [(d, closed(d), 1 if closed(d) else 0) for d in inside], [(d, closed(d)) for d in outside]
    boxes = [bbox(d) for d in paths]
    best, shapes = find_body(paths)
    if best is None:
        return None, [], [(N.soften(d), closed(d)) for d in paths]
    inside, outside = [], []
    for k, d in enumerate(paths):
        if k == best:
            continue
        c = boxes[k]
        if on_body(c, shapes) and k not in OFF_BODY.get(name, ()):
            inside.append((N.soften(d), closed(d), (c[2] - c[0]) * (c[3] - c[1])))
        else:
            outside.append((N.soften(d), closed(d)))
    return N.soften(paths[best]), inside, outside


def _beside(outside, width):
    # what lies beside the body, or a drawing without one: bold lines, the closed shapes filled
    return "".join(f'<path d="{d}" fill="{"currentColor" if shut else "none"}" {INK} stroke-width="{width}" {ROUND}/>' for d, shut in outside)


def pieno(paths, colour=None, name=None):
    global _mask
    body, inside, outside = _parts(paths, name)
    if body is None:
        return HEAD + MONO + _beside(outside, 2.0) + "</svg>\n"
    _mask += 1
    mid = "m%d" % _mask
    cuts = ""
    for d, shut, area in inside:
        # a small closed detail (a sun, a dot) is cut out whole; anything else as a line
        if shut and 0 < area < 30:
            cuts += f'<path d="{d}" fill="#000"/>'
        else:
            cuts += f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.5" {ROUND}/>'
    mask = f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24"><path d="{body}" fill="#fff" stroke="#fff" stroke-width="1" {ROUND}/>{cuts}</mask>'
    return (HEAD + "<defs>" + mask + "</defs>" + MONO + _beside(outside, 1.9)
            + f'<rect x="0" y="0" width="24" height="24" fill="currentColor" class="ColorScheme-Text" mask="url(#{mid})"/>' + "</svg>\n")


def velo(paths, colour=None, name=None):
    """The body in the full colour, the details a veil of it (2026-12-03, asked for: it was the other way round, a
    veiled body under full details, and the body read as greyed out). The details are cut out of the body, as in
    Pieno, and laid again at 40 %."""
    global _mask
    if name in BODIES and any(closed(d) for d in BODIES[name][1]):
        return pieno(paths, colour, name) # (a body with a hole given by hand, the magnifier's ring: the hole stays a hole)
    body, inside, outside = _parts(paths, name)
    if body is None:
        return HEAD + MONO + _beside(outside, 2.0) + "</svg>\n"
    if not inside:
        return pieno(paths, colour, name)
    _mask += 1
    mid = "m%d" % _mask
    cuts = veil = ""
    for d, shut, area in inside:
        if shut and 0 < area < 30:
            cuts += f'<path d="{d}" fill="#000"/>'
            veil += f'<path d="{d}" fill="currentColor" fill-opacity="0.4" class="ColorScheme-Text"/>'
        else:
            cuts += f'<path d="{d}" fill="none" stroke="#000" stroke-width="1.5" {ROUND}/>'
            veil += f'<path d="{d}" fill="none" {INK} stroke-opacity="0.4" stroke-width="1.5" {ROUND}/>'
    mask = f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24"><path d="{body}" fill="#fff" stroke="#fff" stroke-width="1" {ROUND}/>{cuts}</mask>'
    return (HEAD + "<defs>" + mask + "</defs>" + MONO + _beside(outside, 1.9)
            + f'<rect x="0" y="0" width="24" height="24" fill="currentColor" class="ColorScheme-Text" mask="url(#{mid})"/>' + veil + "</svg>\n")


# --accent: the one-colour themes take a tinge of the scheme's accent. An icon theme has no colours to mix: every
# shape in the text colour is drawn once more over itself in the highlight colour, at a third of its strength, which
# reads as the text colour tinged by the accent (and follows a new accent as it follows a new scheme).
# (Breeze NG's settings switch the same tinge on and off in the installed files: the group's marker is theirs to find)
ACCENT = "--accent" in sys.argv
MONO_ACCENT = MONO.replace("</style>", " .ColorScheme-Highlight { color:#6ea8ff; }</style>")


def tinge(text):
    # (the copies in one group: tinged one by one, two shapes that overlap, a note's stem and its head, were tinged twice there)
    shapes = re.findall(r'<(?:path|rect)\b[^>]*class="ColorScheme-Text"[^>]*/>', text)
    if not shapes:
        return text
    copies = "".join(shape.replace('class="ColorScheme-Text"', 'class="ColorScheme-Highlight"') for shape in shapes)
    return text.replace("</svg>", f'<g opacity="0.35" data-ng-tinge="1">{copies}</g></svg>').replace(MONO, MONO_ACCENT)


STYLES = {
    "Aurora-Filo": (filo, 1.25, "One hairline, one detail in Aurora's blue to violet"),
    "Aurora-Vetro": (vetro, 1.5, "Outlines with a veil of Aurora's gradient"),
    "Aurora-Gemma": (gemma, 1.5, "Bodies filled in the colour of their kind"),
    "Aurora-Pieno": (pieno, 1.9, "One colour, filled: solid shapes with their details cut out"),
    "Aurora-Velo": (velo, 1.9, "One colour in two strengths: a full body, its details a veil"),
}


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def build(theme):
    render, width, comment = STYLES[theme]
    out = os.path.join(HERE, theme)
    if os.path.isdir(out):
        shutil.rmtree(out)
    sheet = []

    def draw(drawing, colour):
        paths = N.P[drawing]
        if render in (pieno, velo):
            return tinge(render(paths, None, drawing)) if ACCENT else render(paths, None, drawing)
        return gemma(paths, colour, drawing) if render is gemma else render(paths)

    for name in N.ACTIONS:
        # (the filled themes fill their actions too: one kind of icon everywhere)
        text = render(N.P[name], None, name) if render in (pieno, velo) else mono(N.P[name], width)
        if ACCENT and render in (pieno, velo):
            text = tinge(text)
        write(os.path.join(out, "scalable", "actions", name + ".svg"), text)
        sheet.append(("actions", name, text))
    for name, (drawing, kind) in N.PLACES.items():
        text = draw(drawing, N.KINDS[kind])
        write(os.path.join(out, "scalable", "places", name + ".svg"), text)
        sheet.append(("places", name, text))
    for name, (drawing, kind) in N.MIMES.items():
        text = draw(drawing, N.KINDS[kind])
        write(os.path.join(out, "scalable", "mimetypes", name + ".svg"), text)
        sheet.append(("mimetypes", name, text))
    for name, (drawing, colour) in N.APPS.items():
        glyph = "app-" + drawing if "app-" + drawing in N.P else drawing
        text = draw(glyph, colour)
        write(os.path.join(out, "scalable", "apps", name + ".svg"), text)
        sheet.append(("apps", name, text))
    for name, (drawing, kind) in N.PREFS.items():
        if render in (pieno, velo):
            # (2026-12-03: System Settings' own icons as lines in the filled themes too. A sidebar of thirty filled
            # shapes, one a row beside its label, read as heavy and bold; the same list in line icons, as Discover's
            # categories fall back to, did not)
            text = mono(N.P[drawing], 1.5)
            text = tinge(text) if ACCENT else text
        else:
            text = draw(drawing, N.KINDS[kind])
        write(os.path.join(out, "scalable", "preferences", name + ".svg"), text)
        sheet.append(("preferences", name, text))
    for name, (paths, extra) in N.STATUS.items():
        text = N.status_svg(paths, extra)
        write(os.path.join(out, "scalable", "status", name + ".svg"), text)
    for name in ("drive-harddisk", "drive-removable-media", "media-optical", "smartphone", "computer", "network-server"):
        drawing, kind = N.PLACES[name]
        write(os.path.join(out, "scalable", "devices", name + ".svg"), draw(drawing, N.KINDS[kind]))
    cache = N.symbolic.load_cache()
    for name, (context, layers) in N.SYMBOLIC.items():
        text = N.symbolic.svg(layers, N.soften, cache, MONO)
        if text is not None:
            write(os.path.join(out, "symbolic", context, name + "-symbolic.svg"), text)
    # the icons that tell a level (volume, microphone, battery, Wi-Fi), drawn for each level (NeoLine's levels.py):
    # solid in the filled themes, lines of the theme's own width in the others. After the symbolic twins, whose
    # places they take under the "-symbolic" names
    for name, text in N.levels.build(render in (pieno, velo), width).items():
        if ACCENT and render in (pieno, velo):
            text = tinge(text)
        write(os.path.join(out, "scalable", "status", name + ".svg"), text)
        write(os.path.join(out, "symbolic", "status", name + "-symbolic.svg"), text)
        sheet.append(("status", name, text))
    dirs = ["scalable/actions", "scalable/places", "scalable/mimetypes", "scalable/devices", "scalable/apps", "scalable/preferences", "scalable/status",
            "symbolic/actions", "symbolic/places", "symbolic/devices", "symbolic/status"]
    contexts = {"actions": "Actions", "places": "Places", "mimetypes": "MimeTypes", "devices": "Devices", "apps": "Applications", "preferences": "Applications", "status": "Status"}
    index = ["[Icon Theme]", "Name=" + theme.replace("-", " "), "Comment=" + comment + " (Breeze NG Aurora)",
             "Inherits=" + ",".join(N.PORTABLE_INHERITS), "Example=folder", "FollowsColorScheme=true", "Directories=" + ",".join(dirs), ""]
    for d in dirs:
        index += [f"[{d}]", "Size=16" if d.startswith("symbolic/") else "Size=24", "Type=Scalable", "MinSize=8", "MaxSize=512",
                  "Context=" + contexts[d.split("/")[1]], ""]
    write(os.path.join(out, "index.theme"), "\n".join(index))
    shutil.copyfile(N.smooth.TABLE, os.path.join(out, "round.json"))  # (for rounder corners: make-smooth.py)
    install = os.path.expanduser("~/.local/share/icons/" + theme)
    corners = N.smooth.step_of(install)  # (the corners chosen in Breeze NG's settings stay when the theme is installed again)
    if os.path.islink(install):
        os.unlink(install)
    elif os.path.isdir(install):
        shutil.rmtree(install)
    shutil.copytree(out, install)
    if corners:
        N.smooth.round_theme(install, corners)
    print(f"{len(sheet)} icons -> {out} and {install}")
    return sheet


def main():
    sheets = {theme: build(theme) for theme in STYLES}
    if "--sheet" in sys.argv:
        import json
        data = {}
        for theme, sheet in sheets.items():
            # (inline in a page: without each drawing's own style block, which would set the ink for the whole page)
            data[theme.split("-")[1]] = [[c, n, s.replace(MONO, "").replace(HEAD, '<svg viewBox="0 0 24 24">').strip()] for c, n, s in sheet]
        with open(os.path.join(HERE, "aurora-preview.template.html")) as f:
            page = f.read()
        write(os.path.join(HERE, "aurora-preview.html"), page.replace("/*DATA*/", json.dumps(data, separators=(",", ":"))))
        print("aurora-preview.html written")


if __name__ == "__main__":
    main()
