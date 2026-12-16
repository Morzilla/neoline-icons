#!/usr/bin/env python3
"""Writes NeoLine-Accent-Light and NeoLine-Accent-Dark: NeoLine in one colour, the accent, the icons of the tray included.

    ./make-accent.py                           from ./NeoLine and the Breeze icons installed here, in Breeze NG's blue
    ./make-accent.py --light HEX --dark HEX    in another accent: deep for the light looks, light for the dark ones
    ./make-accent.py --out FOLDER              into another folder (~/.local/share/icons)

The colour is written into the files. KDE gives an icon the scheme's text and highlight only, and the highlight is the
colour under selected text: on a dark scheme a blue too dark for lines (measured 2026-12-16, Breeze NG: #2f4f73).

The small icons NeoLine does not draw would come from Breeze in the text's colour, black among the blue ones (the side
bars of Elisa and System Monitor, the clipboard in the tray). They are taken in from Breeze, in the accent too, under
breeze/: those files are KDE's, LGPL-3.0-or-later (see breeze/README in the theme). Hence the two themes are not kept
in the repository: packages and the installer run this script.
"""
import argparse
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "NeoLine")
BREEZE = "/usr/share/icons/breeze"
KEPT = {"#1b1d20", "#e5484d"}  # the unread mark and its ring keep their colours


def own(text, colour):
    """One of NeoLine's own drawings: plain shapes, each with its fill and stroke."""
    text = re.sub(r"<defs><style\b.*?</style></defs>", "", text, flags=re.S).replace(' class="ColorScheme-Text"', "")
    return re.sub(r'(fill|stroke)="(#[0-9a-fA-F]{3,8}|currentColor)"', lambda m: m[0] if m[2] in KEPT else f'{m[1]}="{colour}"', text)


def from_breeze(text, colour):
    """A monochrome icon of Breeze's: what it draws in the text's colour goes in the accent, a red or a green stays."""
    return re.sub(r"(\.ColorScheme-Text\s*\{[^}]*?)color\s*:\s*[^;}]+", lambda m: f"{m[1]}color:{colour}",
                  text.replace('id="current-color-scheme"', 'id="ng-accent"'))


def build(OUT, title, colour):
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    names = set()
    for folder, _, files in os.walk(SOURCE):
        for file in files:
            if not file.endswith(".svg"):
                continue
            target = os.path.join(OUT, os.path.relpath(folder, SOURCE))
            os.makedirs(target, exist_ok=True)
            with open(os.path.join(folder, file)) as f:
                text = own(f.read(), colour)
            with open(os.path.join(target, file), "w") as f:
                f.write(text)
            names.add(file)
    # (the tray icon of Recent Files NG, monochrome as the others there: extra/, CC0-1.0, from the ng-recent repository)
    for file in sorted(os.listdir(os.path.join(HERE, "extra"))):
        with open(os.path.join(HERE, "extra", file)) as f:
            text = from_breeze(f.read(), colour)
        with open(os.path.join(OUT, "scalable", "apps", file), "w") as f:
            f.write(text)
        names.add(file)
    drawn = len(names)
    contexts = []
    for context in ("actions", "status", "devices", "preferences", "places", "apps"):
        target = os.path.join(OUT, "breeze", context)
        os.makedirs(target)
        contexts.append(context)
        for size in ("24", "22", "16"):
            folder = os.path.join(BREEZE, context, size)
            for file in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
                if file in names or not file.endswith(".svg"):
                    continue
                with open(os.path.realpath(os.path.join(folder, file)), encoding="utf-8") as f:
                    text = f.read()
                if "ColorScheme-Text" not in text or text.count("</svg>") != 1 or "<image" in text:
                    continue
                with open(os.path.join(target, file), "w") as f:
                    f.write(from_breeze(text, colour))
                names.add(file)
    with open(os.path.join(OUT, "breeze", "README"), "w") as f:
        f.write("The icons in this folder are KDE's Breeze icons (https://invent.kde.org/frameworks/breeze-icons), licensed under\n"
                "LGPL-3.0-or-later, recoloured by make-accent.py of NeoLine. They keep that licence.\n")
    with open(os.path.join(SOURCE, "index.theme")) as f:
        index = f.read()
    index = re.sub(r"(?m)^Name=.*", "Name=" + title, index, count=1)
    index = re.sub(r"(?m)^Comment=.*", "Comment=Outline icons in one colour, the accent", index, count=1)
    index = re.sub(r"(?m)^(Directories=.*)$", lambda m: m[1] + "".join(",breeze/" + c for c in contexts), index, count=1)
    index = index.rstrip("\n") + "\n"
    for context in contexts:
        index += f"\n[breeze/{context}]\nSize=22\nType=Scalable\nMinSize=8\nMaxSize=512\nContext={ {'apps': 'Applications'}.get(context, context.capitalize())}\n"
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write(index)
    print(drawn, "icons of NeoLine,", len(names) - drawn, "of Breeze ->", OUT)


def main():
    options = argparse.ArgumentParser(description="NeoLine in the accent colour")
    options.add_argument("--light", default="#25598f", help="the accent on light looks, deep")
    options.add_argument("--dark", default="#9cc8f2", help="the accent on dark looks, light")
    options.add_argument("--out", default=HERE)
    chosen = options.parse_args()
    for kind, colour in (("Light", chosen.light), ("Dark", chosen.dark)):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", colour):
            options.error(f"not a colour: {colour}")
        build(os.path.join(chosen.out, "NeoLine-Accent-" + kind), "NeoLine Accent " + kind, colour)


if __name__ == "__main__":
    main()
