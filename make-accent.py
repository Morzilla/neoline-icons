#!/usr/bin/env python3
"""Writes NeoLine-Accent-Light and NeoLine-Accent-Dark: NeoLine in one colour, the accent, the icons of the tray included.

    ./make-accent.py                  from ./NeoLine and the Breeze icons installed here, in Breeze NG's blue
    ./make-accent.py --accent HEX     from another accent; "desktop" for the one this desktop has now
    ./make-accent.py --out FOLDER     into another folder (~/.local/share/icons)

The accent's hue, deeper than the accent itself in the theme for light looks, lighter in the one for dark looks: see
tones(). The colour is written into the files, and in index.theme (X-NG-Accent) for who has to change it: Breeze NG's
settings write it again when a new accent is applied there. KDE gives an icon the scheme's text and highlight only, and the highlight is the
colour under selected text: on a dark scheme a blue too dark for lines (measured 2026-12-16, Breeze NG: #2f4f73).

The small icons NeoLine does not draw would come from Breeze in the text's colour, black among the blue ones (the side
bars of Elisa and System Monitor, the clipboard in the tray). They are taken in from Breeze, in the accent too, under
breeze/: those files are KDE's, LGPL-3.0-or-later (see breeze/README in the theme). Hence the two themes are not kept
in the repository: packages and the installer run this script.
"""
import argparse
import colorsys
import os
import re
import shutil

import smooth

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "NeoLine")
BREEZE = "/usr/share/icons/breeze"
DEFAULT = "#4280c0"  # Breeze NG's blue
KEPT = {"#1b1d20", "#e5484d"}  # the unread mark and its ring keep their colours


def tones(accent):
    """The two colours of an accent: deep for a light look, light for a dark one (as ngIconTones in Breeze NG's settings)."""
    red, green, blue = (int(accent[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hue, _, saturation = colorsys.rgb_to_hls(red, green, blue)
    grey = saturation < 0.15  # (an accent with no colour to speak of stays so)
    result = []
    for lightness, more, least, most in ((0.35, 1.2, 0.45, 0.80), (0.87, 1.6, 0.60, 0.95)):
        strength = saturation if grey else min(most, max(least, saturation * more))
        result.append("#" + "".join(f"{round(c * 255):02x}" for c in colorsys.hls_to_rgb(hue, lightness, strength)))
    return result


def desktop_accent():
    """The accent of this desktop: the one that was picked, or the selection of the colour scheme."""
    found = {}
    config = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    for place in ("kdedefaults/kdeglobals", "kdeglobals"):  # (what a global theme set, then what the user did)
        group = ""
        try:
            with open(os.path.join(config, place), encoding="utf-8") as f:
                for line in f:
                    if line.startswith("["):
                        group = line.strip()
                    elif "=" in line:
                        key, value = line.strip().split("=", 1)
                        found[group + key] = value
        except OSError:
            pass
    if "[General]AccentColor" not in found and found.get("[General]ColorScheme", "").startswith("BreezeNG"):
        return DEFAULT  # (its selection is another blue in the light scheme than in the dark one)
    for key in ("[General]AccentColor", "[Colors:Selection]BackgroundNormal"):
        value = found.get(key, "")
        if re.fullmatch(r"#[0-9a-fA-F]{6}", value):
            return value
        if re.fullmatch(r"\d+,\d+,\d+(,\d+)?", value):
            return "#" + "".join(f"{min(255, int(part)):02x}" for part in value.split(",")[:3])
    return DEFAULT


def own(text, colour):
    """One of NeoLine's own drawings: plain shapes, each with its fill and stroke."""
    text = re.sub(r"<defs><style\b.*?</style></defs>", "", text, flags=re.S).replace(' class="ColorScheme-Text"', "")
    return re.sub(r'(fill|stroke)="(#[0-9a-fA-F]{3,8}|currentColor)"', lambda m: m[0] if m[2] in KEPT else f'{m[1]}="{colour}"', text)


def from_breeze(text, colour):
    """A monochrome icon of Breeze's: what it draws in the text's colour goes in the accent, a red or a green stays."""
    return re.sub(r"(\.ColorScheme-Text\s*\{[^}]*?)color\s*:\s*[^;}]+", lambda m: f"{m[1]}color:{colour}",
                  text.replace('id="current-color-scheme"', 'id="ng-accent"'))


def build(OUT, title, colour):
    corners = smooth.step_of(OUT)  # (the corners chosen in Breeze NG's settings stay when the theme is made again)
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
    for context in ("actions", "status", "devices", "preferences", "places", "apps", "categories", "emblems", "mimetypes", "emotes", "applets"):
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
    # (the categories of programs, in Discover's side bar and the launcher: Breeze has them in many colours under the
    # plain name and in one under "-symbolic": the one colour for both)
    target = os.path.join(OUT, "breeze", "categories")
    for file in sorted(os.listdir(target)):
        plain = file.replace("-symbolic.svg", ".svg")
        if plain != file and plain not in names:
            shutil.copyfile(os.path.join(target, file), os.path.join(target, plain))
            names.add(plain)
    with open(os.path.join(OUT, "breeze", "README"), "w") as f:
        f.write("The icons in this folder are KDE's Breeze icons (https://invent.kde.org/frameworks/breeze-icons), licensed under\n"
                "LGPL-3.0-or-later, recoloured by make-accent.py of NeoLine. They keep that licence.\n")
    with open(os.path.join(SOURCE, "index.theme")) as f:
        index = f.read()
    index = re.sub(r"(?m)^Name=.*", "Name=" + title, index, count=1)
    index = re.sub(r"(?m)^Comment=.*", "Comment=Outline icons in one colour, the accent\nX-NG-Accent=" + colour, index, count=1)
    index = re.sub(r"(?m)^(Directories=.*)$", lambda m: m[1] + "".join(",breeze/" + c for c in contexts), index, count=1)
    index = index.rstrip("\n") + "\n"
    for context in contexts:
        index += f"\n[breeze/{context}]\nSize=22\nType=Scalable\nMinSize=8\nMaxSize=512\nContext={ {'apps': 'Applications', 'mimetypes': 'MimeTypes'}.get(context, context.capitalize())}\n"
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write(index)
    shutil.copyfile(smooth.TABLE, os.path.join(OUT, "round.json"))  # (for rounder corners: make-smooth.py)
    if corners:
        smooth.round_theme(OUT, corners)
    print(drawn, "icons of NeoLine,", len(names) - drawn, "of Breeze ->", OUT)


def main():
    options = argparse.ArgumentParser(description="NeoLine in the accent colour")
    options.add_argument("--accent", default=DEFAULT, help="#rrggbb, or desktop for this desktop's own")
    options.add_argument("--out", default=HERE)
    chosen = options.parse_args()
    accent = desktop_accent() if chosen.accent == "desktop" else chosen.accent
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", accent):
        options.error(f"not a colour: {accent}")
    for kind, colour in zip(("Light", "Dark"), tones(accent)):
        build(os.path.join(chosen.out, "NeoLine-Accent-" + kind), "NeoLine Accent " + kind, colour)


if __name__ == "__main__":
    main()
