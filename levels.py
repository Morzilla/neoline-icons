# SPDX-License-Identifier: MIT
"""The status icons that tell a level: the volume (as many waves out of the speaker as it is loud), the microphone,
the battery (as full as it is charged, with a bolt while charging), the Wi-Fi signal.

Asked for on 2026-12-09: with an icon theme that had one "volume" and one "battery", the tray showed the same picture
whatever the level, or fell back to another theme's for the names it did not find. Here is every name the desktops
ask for, each drawn for its level, in two ways: as lines (NeoLine, Aurora Filo, Vetro, Gemma: `filled=False`) and
as solid shapes (Aurora Pieno and Velo: `filled=True`). One colour, the text's, as the rest of the panel.

Names: Plasma's (battery-000 … battery-100 with -charging, audio-volume-low/medium/high/muted, microphone-sensitivity-*,
network-wireless-connected-NN, network-wireless-NN) and the freedesktop ones GTK programs ask for (battery-full,
battery-good…, network-wireless-signal-*). Longer names Plasma builds (…-profile-performance, …-locked) fall back to
these by themselves.
"""

HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
STYLE = '<defs><style type="text/css" id="current-color-scheme">.ColorScheme-Text { color:#dfdfdf; }</style></defs>'
INK = 'class="ColorScheme-Text"'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
LOW = "#e5484d"  # the battery at 10 % or less, not charging (asked for, 2026-12-09)
LOW_CHARGING = "#f08a2e"  # the same, while charging
OFF = 0.3  # how much of a part that is "off" still shows, where the icon would not be told without it (the Wi-Fi's arcs)


def _line(d, width, opacity=1.0):
    faint = f' stroke-opacity="{opacity}"' if opacity < 1 else ""
    return f'<path d="{d}" fill="none" stroke="currentColor"{faint} stroke-width="{width}" {ROUND} {INK}/>'


def _shape(d, width=0.0, opacity=1.0):
    faint = f' fill-opacity="{opacity}" stroke-opacity="{opacity}"' if opacity < 1 else ""
    stroke = f' stroke="currentColor" stroke-width="{width}" stroke-linejoin="round"' if width else ""
    return f'<path d="{d}" fill="currentColor"{faint}{stroke} {INK}/>'


def _svg(body, defs=""):
    return HEAD + STYLE + (f"<defs>{defs}</defs>" if defs else "") + body + "</svg>\n"


# ---- the volume: a speaker and one, two or three waves
SPEAKER = "M4 9.5h3l4-3.5v12l-4-3.5H4z"
WAVES = ["M14.2 10.2a2.6 2.6 0 0 1 0 3.6", "M16.4 8.2a5.4 5.4 0 0 1 0 7.6", "M18.6 6.2a8.2 8.2 0 0 1 0 11.6"]
CROSS = "M15.5 9.5l4.5 5M20 9.5l-4.5 5"


def volume(waves, filled, width, muted=False):
    speaker = _shape(SPEAKER, 1.4) if filled else _line(SPEAKER, width)
    more = _line(CROSS, max(width, 1.7)) if muted else "".join(_line(d, max(width, 1.7) if filled else width) for d in WAVES[:waves])
    return _svg(speaker + more)


# ---- the microphone: its capsule as full as the level
MIC = "M12 3.5a2.5 2.5 0 0 1 2.5 2.5v5.5a2.5 2.5 0 0 1-5 0V6A2.5 2.5 0 0 1 12 3.5z"
MIC_STAND = "M6.5 11.5a5.5 5.5 0 0 0 11 0M12 17v3.5M9 20.5h6"
SLASH = "M4.5 4.5l15 15"


def microphone(level, filled, width, muted=False):
    """level 0..3; the capsule fills from the bottom (it runs from y 3.5 to 14)"""
    stand = _line(MIC_STAND, max(width, 1.7) if filled else width)
    outline = _line(MIC, width if not filled else 1.5)
    top = 14.0 - 10.5 * level / 3.0
    defs = f'<clipPath id="mic"><path d="{MIC}"/></clipPath>'
    inside = f'<rect x="8" y="{top:.2f}" width="8" height="{14.5 - top:.2f}" fill="currentColor" clip-path="url(#mic)" {INK}/>' if level > 0 and not muted else ""
    slash = _line(SLASH, max(width, 1.7)) if muted else ""
    return _svg(inside + outline + stand + slash, defs)


# ---- the battery: lying down, its pole on the right
CASE = "M4.5 8h13A1.5 1.5 0 0 1 19 9.5v5a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 3 14.5v-5A1.5 1.5 0 0 1 4.5 8z"
POLE = "M21 10.5v3"
BOLT = "M12.9 6.2 8.7 12.7h2.9l-1.3 5.1 4.9-6.7h-3z"
INNER = (4.9, 9.9, 12.2, 4.2)  # the room inside the case: x, y, width, height


def battery(percent, filled, width, charging=False, missing=False):
    x, y, w, h = INNER
    charge = max(0.0, min(1.0, percent / 100.0))
    if filled:
        # a solid battery; what is not charged is hollow (an empty one is its outline)
        hollow = ""
        if charge < 0.999 or missing:
            left = x + (0 if missing else w * charge)
            hollow = f'<rect x="{left:.2f}" y="{y}" width="{x + w - left:.2f}" height="{h}" rx="0.7" fill="#000"/>'
        case = (f'<mask id="case" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24"><path d="{CASE}" fill="#fff" stroke="#fff" stroke-width="1" stroke-linejoin="round"/>{hollow}</mask>',
                f'<rect x="0" y="0" width="24" height="24" fill="currentColor" mask="url(#case)" {INK}/>')
        body = case[1] + _line(POLE, 2.0)
        defs = case[0]
    else:
        level = f'<rect x="{x}" y="{y}" width="{w * charge:.2f}" height="{h}" rx="0.7" fill="currentColor" {INK}/>' if charge > 0.001 and not missing else ""
        body = _line(CASE, width) + _line(POLE, width) + level
        defs = ""
    if missing:
        # no battery there: a cross in its case
        return _svg(body + _line("M9 10.2l4 3.6M13 10.2l-4 3.6", max(1.5, width)), defs)
    if not charging:
        # (nearly flat and not charging: the whole battery in red. A colour of its own, not the scheme's text colour:
        # the shapes lose the class that follows the scheme, and the tinge of the accent that goes with it)
        text = _svg(body, defs)
        return text.replace("currentColor", LOW).replace(" " + INK, "") if percent <= 10 else text
    # charging: a bolt over it, with a clear rim round it so that it reads on a full battery as on an empty one
    defs += (f'<mask id="bolt" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24"><rect x="0" y="0" width="24" height="24" fill="#fff"/>'
             f'<path d="{BOLT}" fill="#000" stroke="#000" stroke-width="2.6" stroke-linejoin="round"/></mask>')
    text = _svg(f'<g mask="url(#bolt)">{body}</g>' + _shape(BOLT, 0.6), defs)
    # (nearly flat but charging: orange, between the red of "flat" and the colour of everything else)
    return text.replace("currentColor", LOW_CHARGING).replace(" " + INK, "") if percent <= 10 else text


# ---- the Wi-Fi: a dot and up to three arcs; the arcs the signal does not reach stay, faint
DOT = "M12 18.5h.01"
ARCS = ["M9.2 15.7a4 4 0 0 1 5.6 0", "M6.3 12.8a8 8 0 0 1 11.4 0", "M3.5 10a12 12 0 0 1 17 0"]


def wifi(arcs, filled, width, dot=True, off=False):
    """arcs 0..3 lit. off: not connected (everything faint, a slash)"""
    w = max(width, 1.9) if filled else width
    body = _line(DOT, w + 0.6, OFF if (off or not dot) else 1.0)
    for k, d in enumerate(ARCS):
        body += _line(d, w, 1.0 if (k < arcs and not off) else OFF)
    if off:
        body += _line(SLASH, w)
    return _svg(body)


def build(filled, width):
    """name -> SVG text, for one way of drawing (lines of that width, or solid shapes)"""
    icons = {}
    for name, waves in (("low", 1), ("medium", 2), ("high", 3), ("overamplified", 3), ("high-warning", 3), ("high-danger", 3)):
        icons["audio-volume-" + name] = volume(waves, filled, width)
    icons["audio-volume-muted"] = volume(0, filled, width, muted=True)
    for name, level in (("low", 1), ("medium", 2), ("high", 3), ("high-warning", 3), ("high-danger", 3)):
        icons["microphone-sensitivity-" + name] = microphone(level, filled, width)
    icons["microphone-sensitivity-muted"] = microphone(0, filled, width, muted=True)
    # Plasma: battery-000 … battery-100 in steps of ten, -charging while plugged in
    for percent in range(0, 101, 10):
        icons[f"battery-{percent:03d}"] = battery(percent, filled, width)
        icons[f"battery-{percent:03d}-charging"] = battery(percent, filled, width, charging=True)
        icons[f"battery-level-{percent}"] = icons[f"battery-{percent:03d}"]
        icons[f"battery-level-{percent}-charging"] = icons[f"battery-{percent:03d}-charging"]
    icons["battery-level-100-charged"] = icons["battery-100-charging"]
    icons["battery-missing"] = battery(0, filled, width, missing=True)
    icons["battery"] = icons["battery-100"]
    # the freedesktop names
    for name, percent in (("full", 100), ("good", 70), ("low", 30), ("caution", 10), ("empty", 0)):
        icons["battery-" + name] = battery(percent, filled, width)
        icons["battery-" + name + "-charging"] = battery(percent, filled, width, charging=True)
    icons["battery-full-charged"] = icons["battery-100-charging"]
    # the Wi-Fi: Plasma's tray (connected-NN), its list of networks (NN), the freedesktop names
    for percent, arcs in ((0, 0), (20, 1), (25, 1), (40, 1), (50, 2), (60, 2), (75, 2), (80, 3), (100, 3)):
        icons[f"network-wireless-{percent}"] = wifi(arcs, filled, width)
        icons[f"network-wireless-connected-{percent:02d}"] = wifi(arcs, filled, width)
    icons["network-wireless-connected"] = wifi(3, filled, width)
    icons["network-wireless"] = wifi(3, filled, width)
    for name, arcs in (("none", 0), ("weak", 1), ("ok", 2), ("good", 2), ("excellent", 3)):
        icons["network-wireless-signal-" + name] = wifi(arcs, filled, width)
    icons["network-wireless-disconnected"] = wifi(0, filled, width, off=True)
    icons["network-wireless-offline"] = icons["network-wireless-disconnected"]
    icons["network-wireless-available"] = wifi(0, filled, width, dot=False)
    return icons
