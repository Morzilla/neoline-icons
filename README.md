# NeoLine

**Fedora 44 and 45: there are ready-made packages on COPR**, no building needed:

```
sudo dnf copr enable morzilla/desktop-ng
sudo dnf install neoline-icons
```

Then pick NeoLine in System Settings > Icons. The same repository has the rest of the NG desktop: `breeze-ng`, `dolphin-ng`, `dialog-ng`, `neoline-icons` ([project page](https://copr.fedorainfracloud.org/coprs/morzilla/desktop-ng/)).

**Kubuntu 26.04: there are packages in a PPA too**:

```
sudo add-apt-repository ppa:mori-daniele/desktop-ng
sudo apt install neoline-icons
```

The same PPA has `breeze-ng`, `dolphin-ng`, `dialog-ng`, `neoline-icons`, `ng-recent` and `ng-fsevents` ([project page](https://launchpad.net/~mori-daniele/+archive/ubuntu/desktop-ng)).

![NeoLine White](preview/neoline-2-white.png)

An outline icon theme for KDE Plasma: 24 px grid, 1.7 px round strokes. Action icons follow the colour scheme;
places and file types come in three variants:

- **NeoLine** – each kind in its own colour
- **NeoLine White** – places and devices in white, file types in colour
- **NeoLine Yellow** – places and devices in yellow, file types in colour
- **NeoLine Accent Light / Accent Dark** – everything in one colour, the accent, deep for light desktops and light for
  dark ones: tool bars, side bars and the system tray too. Made by `./make-accent.py` (`--accent HEX` for another
  accent or `--accent desktop` for yours, `--out ~/.local/share/icons` to install them); it takes in the small icons of Breeze that NeoLine
  does not draw, recoloured (LGPL-3.0-or-later), so these two are in the packages but not in this repository

**Rounder corners.** Every NeoLine and Aurora theme can have its corners rounder, in three steps, the line as thick as
before. On KDE with [Breeze NG](https://github.com/Morzilla/breeze-ng) it is a choice in its settings (Look › Corners of
the icons). For the other desktops there are ready-made themes, **NeoLine Smooth**, **NeoLine White Smooth** and **NeoLine
Yellow Smooth**, in the packages or made by hand:

```
./make-smooth.py --round 1 --out ~/.local/share/icons    # 1 the mildest, 2, 3 the roundest
```

It also draws the best-known applications (browsers, terminal, editors, chat, media players, office, virtual
machines…) as one plain glyph each, in a colour that recalls the program; they keep that colour in every variant.

It has the **symbolic** icons too, the small monochrome ones that panels, bars and GTK applications ask for
(network and Wi-Fi with their signal levels, Bluetooth, volume, microphone, battery levels and charging,
brightness, notifications, window buttons, and a symbolic twin of every action and place): 336 of them, so the
theme also works outside Plasma, on niri, Sway, GNOME and the like.

It draws the pages of System Settings too (75 names: keyboard, mouse, display, sound, network, Bluetooth, colours,
fonts, windows, users, energy…), so that its sidebar is in the theme's own style instead of Breeze's coloured icons.

Everything it does not draw is inherited from Breeze Dark, or from Adwaita where Breeze is not installed.

```
./make-icons.py            # writes the three themes here and installs them in ~/.local/share/icons
./make-icons.py --sheet    # also writes preview.html with every icon
./make-icons.py --symbolic # after changing a symbolic drawing in symbolic.py: turns the strokes into filled shapes (needs inkscape)
./make-smooth.py --table   # after changing any drawing: works out its rounder corners again (needs inkscape); then ./make-icons.py and ./make-aurora.py
```

The installer of the NG desktop also sets the theme up, next to [Breeze NG](https://github.com/Morzilla/breeze-ng)
and [Dolphin NG](https://github.com/Morzilla/dolphin-ng), and lets you choose the variant:

```sh
bash <(curl -fsSL https://raw.githubusercontent.com/Morzilla/breeze-ng/ng/ng/install-gui.sh)
```

<img src="https://raw.githubusercontent.com/Morzilla/breeze-ng/ng/ng/screenshots/installer-look.png" width="560" alt="The graphical installer: choosing the look and the icon variant">

The icons are the tile **NeoLine icons** on its second page, and the theme (NeoLine White, NeoLine, NeoLine
Yellow, or one of the three Aurora themes below) is chosen on the third. What each page and each part does:
[Breeze NG → The graphical installer](https://github.com/Morzilla/breeze-ng/blob/ng/NG.md#the-graphical-installer).

Then pick one in System Settings › Colours & Themes › Icons, or `/usr/libexec/plasma-changeicons NeoLine-White`.
To add an icon, put its path data in the `P` dictionary of the script and its name in `PLACES`, `MIMES` or
the actions list, and run the script again. Licence: MIT (see LICENSE). Drawn with Claude (Anthropic).

## Aurora icons (new)

The same drawings in five more themes, made to sit on the glass of
[Breeze NG](https://github.com/Morzilla/breeze-ng)'s Aurora look, on dark and on light:

- **Aurora Filo** – one hairline (1.25 px), no fill, one detail of each icon in Aurora's blue to violet
- **Aurora Vetro** – a 1.5 px outline, the closed shapes filled with a veil of the same gradient
- **Aurora Gemma** – the body of each icon filled in the colour of its kind, the details in white on it
- **Aurora Pieno** – one colour, filled: solid shapes with their details cut out, as the glyph packs of phone launchers
- **Aurora Velo** – the same in two strengths of the one colour: the body in full, its details a veil

![Aurora Filo, Vetro and Gemma on dark and on light](preview/aurora-icons.png)

![Aurora Pieno and Velo on dark and on light](preview/aurora-icons-filled.png)

525 icons each, with NeoLine's symbolic ones. The actions of tool bars are one colour in all of them; Pieno and Velo
are one colour throughout and follow the colour scheme, and fill their actions too. They are new: the
installer of the NG desktop offers them beside the NeoLine variants; they are not in the packages yet. By hand:

```
git clone https://github.com/Morzilla/neoline-icons
cp -r neoline-icons/Aurora-* ~/.local/share/icons/
```

Then pick one in System Settings › Colours & Themes › Icons, or `/usr/libexec/plasma-changeicons Aurora-Filo`.
`./make-aurora.py --accent` writes Pieno and Velo with a tinge of the colour scheme's accent (each shape once more in
the highlight colour, at a third of its strength: it follows a new accent as it follows a new scheme); the installer
has a box for it.
They are generated by `./make-aurora.py` from the drawings of `make-icons.py` (`--sheet` also writes
`aurora-preview.html` with every icon of the three).

## Part of the NG desktop

- [Breeze NG](https://github.com/Morzilla/breeze-ng) – widget style and window decoration ([KDE Store](https://store.kde.org/p/2381557/))
- [Dolphin NG](https://github.com/Morzilla/dolphin-ng) – the file manager ([KDE Store](https://store.kde.org/p/2381561/))
- NeoLine on the KDE Store: https://store.kde.org/p/2381562/

The other variants: [colour](preview/neoline-1-colour.png), [yellow](preview/neoline-3-yellow.png).
