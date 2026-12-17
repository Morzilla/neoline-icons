#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""NeoLine with rounder corners, in three steps (smooth.py).

    ./make-smooth.py --round 2 [--out FOLDER]    NeoLine Smooth, White and Yellow (1 the mildest, 3 the roundest)
    ./make-smooth.py --table                     after a change of the drawings: writes round.json again (needs inkscape)

round.json is the list of the shapes that change: each as it is drawn and at the three steps. Any NeoLine or Aurora theme
(the drawings are the same) is made rounder by putting one in the place of the other, whatever its colours: Breeze NG's
settings do it to the themes installed, and here the same is done for the desktops without them."""
import argparse
import importlib.util
import json
import os
import re
import shutil
import sys

import smooth

HERE = os.path.dirname(os.path.abspath(__file__))
SHAPE = re.compile(r'(<path[^>]*? d=")([^"]*)(")')


def drawings():
    """make-icons.py, as a module."""
    spec = importlib.util.spec_from_file_location("make_icons", os.path.join(HERE, "make-icons.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def icons(m, radius):
    """Every icon as text, at a radius (0: as the theme is): {name: text}. The colours do not matter here."""
    plain, svg, status_svg = m.soften, m.svg, m.status_svg
    touched = []
    out = {}

    def round_(d):
        return smooth.smooth(d, radius, touched) if radius else plain(d)

    def draw(name, function, paths, *more):
        touched[:] = smooth.ends(paths)
        out[name] = function(paths, *more)

    m.soften = lambda d, _radius=0: round_(d)
    try:
        for name in m.ACTIONS:
            draw("actions/" + name, svg, m.P[name])
        for group, table in (("places", m.PLACES), ("mimetypes", m.MIMES), ("preferences", m.PREFS)):
            for name, (drawing, _kind) in table.items():
                draw(f"{group}/{name}", svg, m.P[drawing], "#000000")
        for name, (drawing, colour) in m.APPS.items():
            draw("apps/" + name, svg, m.P.get("app-" + drawing) or m.P[drawing], colour)
        for name, (paths, extra) in m.STATUS.items():
            draw("status/" + name, status_svg, paths, extra)
        # the symbolic ones: the outlines of the same lines, which inkscape works out (kept in a file of their own)
        ready = {}
        for name, (context, layers) in m.SYMBOLIC.items():
            touched[:] = smooth.ends([d for paths, _opacity, mode in layers if mode != "fill" for d in paths])
            ready[name] = (context, [([round_(d) if mode != "fill" else plain(d) for d in paths], opacity, mode) for paths, opacity, mode in layers])
        m.symbolic.CACHE = os.path.join(HERE, "symbolic-paths.json" if not radius else f"symbolic-paths-{radius}.json")
        if radius:
            print(f"radius {radius}:", m.symbolic.convert(ready, lambda d: d), "outlines from inkscape")
        cache = m.symbolic.load_cache()
        for name, (context, layers) in ready.items():
            out[f"{context}/{name}-symbolic"] = m.symbolic.svg(layers, lambda d: d, cache, "")
    finally:
        m.soften = plain
    # (of the icons that tell a level only the speaker has corners to round: a battery is as round as its charge lets it be)
    out["status/speaker"] = f'<path d="{smooth.smooth(m.levels.SPEAKER, radius) if radius else m.levels.SPEAKER}"/>'
    return out


def table():
    m = drawings()
    steps = [icons(m, radius) for radius in smooth.LEVELS]
    rows, other = {}, 0
    for name, text in steps[0].items():
        if any(step.get(name) is None for step in steps):
            print("not in every step:", name)
            continue
        shapes = [[d for _a, d, _b in SHAPE.findall(step[name])] for step in steps]
        assert len({len(s) for s in shapes}) == 1, name
        for row in zip(*shapes):
            if len(set(row)) == 1:
                continue
            if rows.setdefault(row[0], row) != row:
                other += 1  # (the same line in two drawings, one with something standing on its corner: the first holds)
    # a shape must tell its row at every step: from the theme as it is now one goes to any other
    seen, kept = {}, []
    for row in rows.values():
        if any(seen.get(d, row) != row for d in row):
            continue
        for d in row:
            seen[d] = row
        kept.append(row)
    with open(smooth.TABLE, "w", encoding="utf-8") as f:
        json.dump(kept, f, separators=(",", ":"), indent=0)
        f.write("\n")
    print(len(kept), "shapes,", len(rows) - len(kept), "left out as ambiguous,", other, "drawn in two ways,", os.path.getsize(smooth.TABLE) // 1024, "KiB")


def rounded(source, target, step, name):
    """The theme in a folder at a step, written in another folder under a name of its own."""
    if os.path.isdir(target):
        shutil.rmtree(target)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("round.json"))
    changed = smooth.round_theme(target, step)
    index = os.path.join(target, "index.theme")
    with open(index, encoding="utf-8") as f:
        text = re.sub(r"(?m)^Name=.*$", "Name=" + name, f.read(), count=1)
    with open(index, "w", encoding="utf-8") as f:
        f.write(text)
    print(changed, "icons rounded ->", target)


def main():
    options = argparse.ArgumentParser(description="NeoLine with rounder corners")
    options.add_argument("--round", type=int, choices=(1, 2, 3), default=1, help="how round: 1 (the mildest) to 3")
    options.add_argument("--out", default=HERE, help="where the themes go, e.g. ~/.local/share/icons")
    options.add_argument("--table", action="store_true", help="write round.json again")
    chosen = options.parse_args()
    if chosen.table:
        return table()
    for variant in ("", "-White", "-Yellow"):
        rounded(os.path.join(HERE, "NeoLine" + variant), os.path.join(os.path.expanduser(chosen.out), f"NeoLine{variant}-Smooth"), chosen.round,
                f"NeoLine{variant.replace('-', ' ')} Smooth")


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
