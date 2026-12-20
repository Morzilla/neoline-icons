#!/usr/bin/env python3
"""NeoLine: an outline icon theme in the style of the Dolphin NG mockups.

Every icon is drawn on a 24 x 24 grid with a 1.7 px round stroke. Action icons are monochrome and follow the
colour scheme (KIconLoader recolours the ColorScheme-Text class); places and file types are drawn in the
colour of their kind with a faint fill of the same colour. Names follow the freedesktop / Breeze names, so the
theme can inherit Breeze for everything it does not draw.

    ./make-icons.py            writes the theme into ./NeoLine and installs it in ~/.local/share/icons/NeoLine
    ./make-icons.py --sheet    also writes preview.html with every icon
"""
import os
import shutil
import sys

import levels
import smooth
import symbolic

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "NeoLine")
INSTALL = os.path.expanduser("~/.local/share/icons/NeoLine")

# ---- the palette of kinds (as in Dolphin NG's cards)
C = {
    "dir": "#4f93d9", "img": "#5b7bb0", "vid": "#a66b9c", "aud": "#c98a4b", "arc": "#c0894b", "doc": "#4a8fe0", "mail": "#8f99a6",
    "sheet": "#4caf6a", "pres": "#e07a45", "code": "#c9a24d", "pdf": "#e0524a", "pkg": "#8a6fc9", "exe": "#6aa0b8",
    "text": "#9aa3ad", "gif": "#c86f6f", "web": "#4fa3c9", "font": "#b48ead", "book": "#b08a5a", "key": "#d9b44a", "disk": "#8fa0b3", "trash": "#8f99a6", "net": "#5ba3a3",
}

# ---- the drawings: SVG path data on the 24 grid (stroke only; "fill" entries are drawn filled)
P = {
    # places
    "folder": ["M3 6.5A1.5 1.5 0 0 1 4.5 5h4l2 2h9A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z"],
    "folder-open": ["M3 6.5A1.5 1.5 0 0 1 4.5 5h4l2 2h8.5A1.5 1.5 0 0 1 19.5 8.5V10", "M3 17.5V10.5h17.2a1 1 0 0 1 .95 1.3l-1.9 6A1.5 1.5 0 0 1 17.8 19H4.5A1.5 1.5 0 0 1 3 17.5z"],
    "home": ["M3.5 10.5 12 3.5l8.5 7", "M5.5 9v10.5h13V9", "M10 19.5v-6h4v6"],
    "documents": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M9 12h6M9 15.5h6"],
    "download": ["M12 3.5v11", "m8 10.5 4 4 4-4", "M4 15.5v3A1.5 1.5 0 0 0 5.5 20h13a1.5 1.5 0 0 0 1.5-1.5v-3"],
    "pictures": ["M3.5 4.5h17v15h-17z", "M9 9.5m-1.6 0a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0-3.2 0", "m4 17 5-5 4 4 3-3 4 4"],
    "music": ["M9 18.5V6l11-2.5v12", "M9 18.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z", "M20 15.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z"],
    "videos": ["M3.5 5.5h13v13h-13z", "m16.5 10 4-2.5v9l-4-2.5z"],
    "desktop": ["M3.5 4.5h17v11h-17z", "M9 20h6M12 15.5V20"],
    "templates": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M9 12h3M9 15.5h6"],
    "public": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M3.5 12h17M12 3.5c3 3 3 14 0 17M12 3.5c-3 3-3 14 0 17"],
    "trash": ["M4 6.5h16", "M9.5 6.5V4.5h5v2", "M6 6.5l1 13h10l1-13", "M10 10v6M14 10v6"],
    "trash-full": ["M4 6.5h16", "M9.5 6.5V4.5h5v2", "M6 6.5l1 13h10l1-13", "M9 10.5h6M9 13.5h6M9.5 16.5h5"],
    "network": ["M4.5 15.5h15v5h-15z", "M9.5 3.5h5v5h-5z", "M12 8.5v4M7 15.5v-3h10v3"],
    "server": ["M4 4.5h16v6H4zM4 13.5h16v6H4z", "M7.5 7.5h.01M7.5 16.5h.01"],
    "remote": ["M3 6.5A1.5 1.5 0 0 1 4.5 5h4l2 2h9A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z", "M9 14.5a4.5 4.5 0 0 1 6 0M7 12.5a7 7 0 0 1 10 0M12 16.5h.01"],
    "recent": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 7.5V12l3 2"],
    "root": ["M12 3.5 4 8v8l8 4.5 8-4.5V8z", "M4 8l8 4.5L20 8M12 12.5v8"],
    "cloud": ["M7.5 18.5h10a4 4 0 0 0 .5-8 6 6 0 0 0-11.5 1.5A3.3 3.3 0 0 0 7.5 18.5z"],
    "git": ["M12 4v16", "M12 8a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM12 20a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM18 11a2 2 0 1 0 0-4 2 2 0 0 0 0 4z", "M18 11c0 3-3 3-6 5"],
    "drive": ["M3.5 11.5h17v8h-17z", "M5 11.5l2.5-7h9l2.5 7", "M16.5 15.5h.01M7 15.5h6"],
    "removable": ["M7.5 3.5h9v6h-9z", "M5.5 9.5h13v11h-13z", "M9.5 3.5v3M14.5 3.5v3"],
    "optical": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z", "M5.5 10a7 7 0 0 1 3-4"],
    "phone": ["M7.5 3.5h9a1.5 1.5 0 0 1 1.5 1.5v14a1.5 1.5 0 0 1-1.5 1.5h-9A1.5 1.5 0 0 1 6 19V5a1.5 1.5 0 0 1 1.5-1.5z", "M11 17.5h2"],
    # file types
    "file": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4"],
    "file-text": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M9 12h6M9 15.5h6"],
    "file-image": ["M3.5 4.5h17v15h-17z", "M9 9.5m-1.6 0a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0-3.2 0", "m4 17 5-5 4 4 3-3 4 4"],
    "file-gif": ["M3.5 4.5h17v15h-17z", "M9.5 10.5H8a1 1 0 0 0-1 1v1a1 1 0 0 0 1 1h1.5v-1.5H9M12 10.5v3M15 13.5v-3h2.5M15 12h2"],
    "file-video": ["M3.5 5.5h13v13h-13z", "m16.5 10 4-2.5v9l-4-2.5z"],
    "file-audio": ["M9 18.5V6l11-2.5v12", "M9 18.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z", "M20 15.5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0z"],
    "file-archive": ["M4.5 3.5h15v17h-15z", "M10 3.5v3h2v2h-2v2h2v2h-2v2h2", "M9.5 15.5h3v3h-3z"],
    "file-pdf": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M8.5 17v-5h1.5a1.5 1.5 0 0 1 0 3H8.5M12.5 17v-5h1a2.5 2.5 0 0 1 0 5h-1M16.5 17v-5h2M16.5 14.5h1.5"],
    "file-sheet": ["M3.5 4.5h17v15h-17z", "M3.5 10h17M3.5 15h17M9.5 4.5v15"],
    "file-pres": ["M3.5 4.5h17v11h-17z", "M9 20h6M12 15.5V20", "M7.5 12l3-3 2.5 2 3.5-3.5"],
    "file-code": ["M9 4.5c-2 0-2.5 1-2.5 2.5v3C6.5 11.5 5 12 4 12c1 0 2.5.5 2.5 2v3C6.5 18.5 7 19.5 9 19.5", "M15 4.5c2 0 2.5 1 2.5 2.5v3c0 1.5 1.5 2 2.5 2-1 0-2.5.5-2.5 2v3c0 1.5-.5 2.5-2.5 2.5"],
    "file-script": ["M4.5 4.5h15v15h-15z", "m8 9 3 3-3 3M13 15h4"],
    "file-source": ["m8.5 8-4 4 4 4M15.5 8l4 4-4 4", "m13.5 5-3 14"],
    "file-web": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M3.5 12h17M12 3.5c3 3 3 14 0 17M12 3.5c-3 3-3 14 0 17"],
    "file-package": ["M12 3.5 4 8v8l8 4.5 8-4.5V8z", "M4 8l8 4.5L20 8M12 12.5v8M8 6l8 4.5"],
    "file-exe": ["M4.5 4.5h15v15h-15z", "M4.5 8.5h15", "M7 6.5h.01M9.5 6.5h.01", "m9 12 2.5 2.5L9 17"],
    "file-iso": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z"],
    "file-font": ["M5 19.5 11 5h2l6 14.5", "M8 13h8", "M4 19.5h3M17 19.5h3"],
    "file-markdown": ["M3.5 5.5h17v13h-17z", "M6.5 15.5v-7l2.5 3 2.5-3v7", "M16 8.5v7M13.5 13l2.5 2.5 2.5-2.5"],
    "file-unknown": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M10.3 11a1.8 1.8 0 1 1 2.6 1.6c-.6.3-.9.7-.9 1.4M12 16.5h.01"],
    "file-log": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M9 11h2M9 13.5h4M9 16h6"],
    "file-config": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M12 11.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z", "M12 9.5v2M12 16.5v2M9.5 14h2M12.5 14h2"],
    "file-desktop": ["M4.5 4.5h15v15h-15z", "M8 8.5h3v3H8zM13 8.5h3v3h-3zM8 13.5h3v3H8z"],
    "file-vector": ["M4.5 4.5h3v3h-3zM16.5 16.5h3v3h-3z", "M7.5 6C14 6 18 10 18 16.5", "M6 7.5c0 6.5 4 10.5 10.5 10.5"],
    "file-ebook": ["M4.5 4.5h13a2 2 0 0 1 2 2v13h-13a2 2 0 0 1-2-2z", "M6.5 16.5h13", "M8 8.5h7M8 11.5h5"],
    "file-disk-image": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 9.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z", "M5.5 10a7 7 0 0 1 3-4"],
    "file-torrent": ["M12 3.5v9", "m8.5 9 3.5 3.5L15.5 9", "M4.5 15.5a7.5 7.5 0 0 0 15 0"],
    "file-mail": ["M3.5 5.5h17v13h-17z", "m3.5 7 8.5 6 8.5-6"],
    "file-calendar": ["M4.5 5.5h15v14h-15z", "M4.5 10h15M8.5 3.5v4M15.5 3.5v4"],
    "file-sub": ["M4.5 5.5h15v13h-15z", "M7.5 12h9M7.5 15h5"],
    "file-database": ["M5 6.5c0-1.7 3.1-3 7-3s7 1.3 7 3-3.1 3-7 3-7-1.3-7-3z", "M5 6.5v11c0 1.7 3.1 3 7 3s7-1.3 7-3v-11", "M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"],
    "file-key": ["M8 11.5a4 4 0 1 0 0 8 4 4 0 0 0 0-8z", "m11 12.5 8.5-8.5", "m16 7.5 2.5 2.5M18.5 5l2 2"],
    "file-notebook": ["M6.5 3.5h12v17h-12z", "M4.5 7.5h4M4.5 12h4M4.5 16.5h4", "M11.5 9h4M11.5 12.5h4"],
    # actions (monochrome)
    "view-grid": ["M4.5 4.5h6v6h-6zM13.5 4.5h6v6h-6zM4.5 13.5h6v6h-6zM13.5 13.5h6v6h-6z"],
    "view-list-icons": ["M4.5 4.5h4v4h-4zM10 4.5h4v4h-4zM15.5 4.5h4v4h-4zM4.5 10h4v4h-4zM10 10h4v4h-4zM15.5 10h4v4h-4zM4.5 15.5h4v4h-4zM10 15.5h4v4h-4zM15.5 15.5h4v4h-4z"],
    "view-list-details": ["M4.5 6.5h2v2h-2zM9.5 7.5h10M4.5 11h2v2h-2zM9.5 12h10M4.5 15.5h2v2h-2zM9.5 16.5h10"],
    "view-list-tree": ["M4.5 5.5h4v4h-4z", "M6.5 9.5v8h3M6.5 13.5h3", "M12 10.5h7.5M12 15.5h7.5M12 6h7.5"],
    "view-list-text": ["M4.5 7h15M4.5 12h15M4.5 17h15"],
    "view-sort-ascending": ["M5.5 19.5V5", "m9 8.5-3.5-3.5L2 8.5", "M11 7h3M11 12h5.5M11 17h8"],
    "view-sort-descending": ["M5.5 4.5V19", "m9 15.5-3.5 3.5L2 15.5", "M11 7h8M11 12h5.5M11 17h3"],
    "view-filter": ["M3.5 5.5h17l-6.5 7.5v5l-4 2v-7z"],
    # groups: titled rows of items (Dolphin NG's Groups button)
    "view-group": ["M4.5 4.5h15", "M4.5 7.5h4v3.5h-4zM10.5 7.5h4v3.5h-4z", "M4.5 14h15", "M4.5 17h4v3h-4zM10.5 17h4v3h-4z"],
    "search": ["M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z", "m15.5 15.5 4.5 4.5"],
    "tab-close": ["m7 7 10 10M17 7 7 17"],
    "folder-copy": ["M6.5 8.5A1.5 1.5 0 0 1 8 7h3l1.5 1.5H19A1.5 1.5 0 0 1 20.5 10v7.5A1.5 1.5 0 0 1 19 19H8a1.5 1.5 0 0 1-1.5-1.5z", "M3.5 15.5V6a1.5 1.5 0 0 1 1.5-1.5h3l1.5 1.5"],
    "window-pin": ["M9.5 3.5h5l-1 5 3.5 3.5H7l3.5-3.5z", "M12 12v8.5"],
    "window-unpin": ["M9.5 3.5h5l-1 5 3.5 3.5H7l3.5-3.5z", "M12 12v8.5", "M4 4l16 16"],
    "view-refresh": ["M4 12a8 8 0 0 1 13.7-5.6L20 8.5", "M20 3.5v5h-5", "M20 12a8 8 0 0 1-13.7 5.6L4 15.5", "M4 20.5v-5h5"],
    "view-preview": ["M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6z", "M12 9.4a2.6 2.6 0 1 0 0 5.2 2.6 2.6 0 0 0 0-5.2z"],
    "view-hidden": ["M3 3l18 18", "M10 10.6a2.6 2.6 0 0 0 3.5 3.5", "M6.5 6.9C4 8.5 2.5 12 2.5 12s3.5 6 9.5 6c1.6 0 3-.4 4.2-1", "M9.5 6.3c.8-.2 1.6-.3 2.5-.3 6 0 9.5 6 9.5 6s-.9 1.6-2.6 3.1"],
    "go-up": ["M12 19.5v-15", "m6 10.5 6-6 6 6"],
    "go-down": ["M12 4.5v15", "m6 13.5 6 6 6-6"],
    "go-previous": ["M19.5 12h-15", "m10.5 6-6 6 6 6"],
    "go-next": ["M4.5 12h15", "m13.5 6 6 6-6 6"],
    "go-home": ["M3.5 10.5 12 3.5l8.5 7", "M5.5 9v10.5h13V9", "M10 19.5v-6h4v6"],
    "go-jump": ["M4.5 17.5c0-5 3-8 8-8h5", "m14 5.5 4 4-4 4"],
    "edit-find": ["M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z", "m15.5 15.5 5 5"],
    "folder-new": ["M3 6.5A1.5 1.5 0 0 1 4.5 5h4l2 2h9A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z", "M12 10.5v6M9 13.5h6"],
    "document-new": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M12 10.5v6M9 13.5h6"],
    "document-open": ["M3 6.5A1.5 1.5 0 0 1 4.5 5h4l2 2h8.5A1.5 1.5 0 0 1 19.5 8.5V10", "M3 17.5V10.5h17.2a1 1 0 0 1 .95 1.3l-1.9 6A1.5 1.5 0 0 1 17.8 19H4.5A1.5 1.5 0 0 1 3 17.5z"],
    "document-save": ["M4.5 4.5h12l3 3v12h-15z", "M8 4.5v5h7v-5M8 19.5v-5h8v5"],
    "document-properties": ["M6.5 3.5h7l4 4v13h-11z", "M13.5 3.5v4h4", "M9 12h6M9 15.5h3"],
    "edit-copy": ["M9.5 9.5h10v10h-10z", "M14.5 9.5v-5h-10v10h5"],
    "edit-cut": ["M6.5 14a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM6.5 5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z", "M20 4 8.3 15.7M20 20 8.3 8.3"],
    "edit-paste": ["M8.5 5.5h-2a1 1 0 0 0-1 1v12a1 1 0 0 0 1 1h11a1 1 0 0 0 1-1v-12a1 1 0 0 0-1-1h-2", "M9 3.5h6v4H9z"],
    "edit-delete": ["M4 6.5h16", "M9.5 6.5V4.5h5v2", "M6 6.5l1 13h10l1-13", "M10 10v6M14 10v6"],
    "edit-rename": ["M4 20h16", "m14.5 4.5 5 5L9 20H4v-5z", "m12 7 5 5"],
    "edit-select-all": ["M4.5 4.5h15v15h-15z", "m8 12 3 3 5-6"],
    "edit-undo": ["M9 14 4 9l5-5", "M4 9h10a6 6 0 0 1 0 12h-4"],
    "edit-redo": ["m15 14 5-5-5-5", "M20 9H10a6 6 0 0 0 0 12h4"],
    "list-add": ["M12 5v14M5 12h14"],
    "list-remove": ["M5 12h14"],
    "dialog-close": ["M6 6l12 12M18 6 6 18"],
    "dialog-ok": ["m4.5 12.5 5 5 10-11"],
    "window-close": ["M6 6l12 12M18 6 6 18"],
    "tab-new": ["M3.5 7.5h8l2 2h7v10h-17z", "M12 11.5v5M9.5 14h5"],
    "view-split-left-right": ["M3.5 4.5h17v15h-17z", "M12 4.5v15"],
    "view-split-top-bottom": ["M3.5 4.5h17v15h-17z", "M3.5 12h17"],
    "application-menu": ["M4.5 7h15M4.5 12h15M4.5 17h15"],
    "configure": ["M12 8.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z", "M12 3.5v2.5M12 18v2.5M3.5 12H6M18 12h2.5M6 6l1.8 1.8M16.2 16.2 18 18M6 18l1.8-1.8M16.2 7.8 18 6"],
    "zoom-in": ["M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z", "m15.5 15.5 5 5", "M10.5 8v5M8 10.5h5"],
    "zoom-out": ["M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z", "m15.5 15.5 5 5", "M8 10.5h5"],
    "zoom-original": ["M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13z", "m15.5 15.5 5 5", "M9 13V8l-1.2 1M12.5 8.5v4.5"],
    "view-fullscreen": ["M4.5 9.5v-5h5M19.5 9.5v-5h-5M4.5 14.5v5h5M19.5 14.5v5h-5"],
    "bookmarks": ["M6.5 3.5h11v17l-5.5-4-5.5 4z"],
    "help-about": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 11v5M12 8h.01"],
    "dialog-information": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 11v5M12 8h.01"],
    "dialog-warning": ["M12 3.5 2.5 20h19z", "M12 10v4M12 17h.01"],
    "dialog-error": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "m9 9 6 6M15 9l-6 6"],
    "media-playback-start": ["M8 5.5v13l10-6.5z"],
    "media-playback-pause": ["M7.5 5.5h3v13h-3zM13.5 5.5h3v13h-3z"],
    "media-playback-stop": ["M6 6h12v12H6z"],
    "audio-volume-high": ["M4.5 9.5h3l4-3.5v12l-4-3.5h-3z", "M15 9a4 4 0 0 1 0 6M17.5 6.5a7.5 7.5 0 0 1 0 11"],
    "audio-volume-muted": ["M4.5 9.5h3l4-3.5v12l-4-3.5h-3z", "m15 9.5 5 5M20 9.5l-5 5"],
    # output devices: headphones, a headset (with its microphone), speakers
    "audio-headphones": ["M4.5 14.5v-2.5a7.5 7.5 0 0 1 15 0v2.5", "M3.5 13.5h4v7h-4z", "M16.5 13.5h4v7h-4z"],
    "audio-headset": ["M4.5 14.5v-2.5a7.5 7.5 0 0 1 15 0v2.5", "M3.5 13.5h4v7h-4z", "M16.5 13.5h4v7h-4z", "M18.5 20.5v.5a2.5 2.5 0 0 1-2.5 2.5h-3"],
    "audio-speakers": ["M5.5 2.5h13v19h-13z", "M12 5.4a1.6 1.6 0 1 0 0 3.2 1.6 1.6 0 0 0 0-3.2z",
                       "M12 11a4 4 0 1 0 0 8 4 4 0 0 0 0-8z", "M12 14.1a.9.9 0 1 0 0 1.8.9.9 0 0 0 0-1.8z"],
    "mail-send": ["m3.5 11 17-7.5-4 17-5-6.5z", "m11.5 14 9-10.5"],
    "link": ["M10 14a4 4 0 0 0 5.6.4l2.9-2.9a4 4 0 0 0-5.6-5.6l-1.4 1.4", "M14 10a4 4 0 0 0-5.6-.4l-2.9 2.9a4 4 0 0 0 5.6 5.6l1.4-1.4"],
    "emblem-symbolic-link": ["M10 14a4 4 0 0 0 5.6.4l2.9-2.9a4 4 0 0 0-5.6-5.6l-1.4 1.4", "M14 10a4 4 0 0 0-5.6-.4l-2.9 2.9a4 4 0 0 0 5.6 5.6l1.4-1.4"],
    "view-choose": ["M4.5 4.5h6v6h-6zM13.5 4.5h6v6h-6zM4.5 13.5h6v6h-6zM13.5 13.5h6v6h-6z"],
    "show-menu": ["M4.5 7h15M4.5 12h15M4.5 17h15"],
    "overflow-menu": ["M6 12h.01M12 12h.01M18 12h.01"],
    "dots": ["M6 12h.01M12 12h.01M18 12h.01"],
    "process-stop": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "m9 9 6 6M15 9l-6 6"],
    "kt-show-statusbar": ["M3.5 4.5h17v15h-17z", "M3.5 15.5h17"],
    "view-sidetree": ["M3.5 4.5h17v15h-17z", "M9 4.5v15", "M5.5 8h1.5M5.5 11h1.5M5.5 14h1.5"],
    "window-new": ["M3.5 4.5h17v15h-17z", "M3.5 8.5h17"],
    "system-run": ["M4.5 4.5h15v15h-15z", "m9 12 2.5 2.5L9 17M13 17h4"],
    "preferences-system": ["M12 8.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z", "M12 3.5v2.5M12 18v2.5M3.5 12H6M18 12h2.5M6 6l1.8 1.8M16.2 16.2 18 18M6 18l1.8-1.8M16.2 7.8 18 6"],
    "tag": ["M3.5 12.5v-9h9l8 8-9 9z", "M8 8h.01"],
    "flag": ["M5.5 20.5v-16", "M5.5 4.5h12l-3 4 3 4h-12"],
    "rating": ["m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.9L12 17l-5.2 2.7 1-5.9-4.3-4.1 5.9-.9z"],
    "edit-clear": ["M4.5 12 10 5.5h9.5v13H10z", "m13 9.5 4 4M17 9.5l-4 4"],
    "image-x-generic-symbolic": ["M3.5 4.5h17v15h-17z", "M9 9.5m-1.6 0a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0-3.2 0", "m4 17 5-5 4 4 3-3 4 4"],
}

# ---- which icon names map to which drawing, and their colour
PLACES = {
    "folder": ("folder", "dir"), "inode-directory": ("folder", "dir"), "folder-open": ("folder-open", "dir"),
    "user-home": ("home", "dir"), "folder-home": ("home", "dir"), "folder-documents": ("documents", "dir"),
    "folder-download": ("download", "dir"), "folder-downloads": ("download", "dir"), "folder-pictures": ("pictures", "dir"),
    "folder-images": ("pictures", "dir"), "folder-music": ("music", "dir"), "folder-sound": ("music", "dir"),
    "folder-videos": ("videos", "dir"), "folder-video": ("videos", "dir"), "folder-desktop": ("desktop", "dir"),
    "user-desktop": ("desktop", "dir"), "folder-templates": ("templates", "dir"), "folder-publicshare": ("public", "dir"),
    "folder-public": ("public", "dir"), "user-trash": ("trash", "trash"), "user-trash-full": ("trash-full", "trash"),
    "network-workgroup": ("network", "net"), "network-server": ("server", "net"), "folder-remote": ("remote", "net"),
    "folder-network": ("network", "net"), "folder-cloud": ("cloud", "net"), "document-open-recent": ("recent", "dir"),
    "folder-recent": ("recent", "dir"), "folder-root": ("root", "dir"), "folder-git": ("git", "dir"), "folder-gitignored": ("git", "dir"),
    "drive-harddisk": ("drive", "disk"), "drive-harddisk-root": ("drive", "disk"), "drive-removable-media": ("removable", "disk"),
    "drive-removable-media-usb": ("removable", "disk"), "media-optical": ("optical", "disk"), "media-removable": ("removable", "disk"),
    "smartphone": ("phone", "disk"), "phone": ("phone", "disk"), "computer": ("desktop", "disk"), "folder-favorites": ("rating", "dir"),
    "folder-tar": ("file-archive", "arc"), "folder-script": ("file-script", "code"), "folder-code": ("file-code", "code"),
    "folder-text": ("file-text", "dir"), "folder-print": ("documents", "dir"),
    "folder-temp": ("folder", "dir"), "folder-temporary": ("folder", "dir"),
}
MIMES = {
    "image-x-generic": ("file-image", "img"), "image-png": ("file-image", "img"), "image-jpeg": ("file-image", "img"),
    "image-webp": ("file-image", "img"), "image-bmp": ("file-image", "img"), "image-tiff": ("file-image", "img"),
    "image-x-xcf": ("file-image", "img"), "image-avif": ("file-image", "img"), "image-heif": ("file-image", "img"),
    "image-gif": ("file-gif", "gif"), "image-apng": ("file-gif", "gif"), "image-svg+xml": ("file-vector", "img"),
    "video-x-generic": ("file-video", "vid"), "video-mp4": ("file-video", "vid"), "video-x-matroska": ("file-video", "vid"),
    "video-webm": ("file-video", "vid"), "video-quicktime": ("file-video", "vid"), "video-x-msvideo": ("file-video", "vid"),
    "video-mpeg": ("file-video", "vid"), "audio-x-generic": ("file-audio", "aud"), "audio-mpeg": ("file-audio", "aud"),
    "audio-flac": ("file-audio", "aud"), "audio-x-wav": ("file-audio", "aud"), "audio-x-vorbis+ogg": ("file-audio", "aud"),
    "audio-ogg": ("file-audio", "aud"), "audio-mp4": ("file-audio", "aud"), "audio-x-opus+ogg": ("file-audio", "aud"), "audio-aac": ("file-audio", "aud"),
    "application-zip": ("file-archive", "arc"), "application-x-tar": ("file-archive", "arc"), "application-x-compressed-tar": ("file-archive", "arc"),
    "application-x-bzip-compressed-tar": ("file-archive", "arc"), "application-x-xz-compressed-tar": ("file-archive", "arc"),
    "application-x-zstd-compressed-tar": ("file-archive", "arc"), "application-x-7z-compressed": ("file-archive", "arc"),
    "application-vnd.rar": ("file-archive", "arc"), "application-x-rar": ("file-archive", "arc"), "application-gzip": ("file-archive", "arc"),
    "application-x-bzip": ("file-archive", "arc"), "application-x-xz": ("file-archive", "arc"), "application-zstd": ("file-archive", "arc"),
    "application-x-archive": ("file-archive", "arc"), "package-x-generic": ("file-archive", "arc"), "application-x-lzma": ("file-archive", "arc"), "application-x-cpio": ("file-archive", "arc"),
    "application-pdf": ("file-pdf", "pdf"), "application-epub+zip": ("file-ebook", "book"), "application-postscript": ("file-pdf", "pdf"),
    "text-plain": ("file-text", "text"), "text-x-generic": ("file-text", "text"), "text-x-readme": ("file-text", "text"),
    "text-x-log": ("file-log", "text"), "text-markdown": ("file-markdown", "text"), "text-csv": ("file-sheet", "sheet"),
    "text-html": ("file-web", "web"), "application-xhtml+xml": ("file-web", "web"), "text-xml": ("file-code", "code"), "application-xml": ("file-code", "code"),
    "application-json": ("file-code", "code"), "application-yaml": ("file-code", "code"), "application-x-yaml": ("file-code", "code"), "application-toml": ("file-code", "code"),
    "text-x-python": ("file-source", "code"), "text-x-python3": ("file-source", "code"), "text-x-script": ("file-script", "code"),
    "application-x-shellscript": ("file-script", "code"), "text-x-c++src": ("file-source", "code"), "text-x-csrc": ("file-source", "code"),
    "text-x-chdr": ("file-source", "code"), "text-x-c++hdr": ("file-source", "code"), "text-x-java": ("file-source", "code"),
    "text-x-rust": ("file-source", "code"), "text-x-go": ("file-source", "code"), "text-javascript": ("file-source", "code"),
    "application-javascript": ("file-source", "code"), "text-x-typescript": ("file-source", "code"), "text-css": ("file-code", "code"),
    "text-x-cmake": ("file-script", "code"), "text-x-makefile": ("file-script", "code"), "text-x-patch": ("file-source", "code"),
    "text-x-ini": ("file-config", "text"), "application-x-ini": ("file-config", "text"), "text-x-conf": ("file-config", "text"),
    "application-x-desktop": ("file-desktop", "exe"), "application-x-executable": ("file-exe", "exe"), "application-x-sharedlib": ("file-exe", "exe"),
    "application-x-ms-dos-executable": ("file-exe", "exe"), "application-x-msdownload": ("file-exe", "exe"), "application-x-pie-executable": ("file-exe", "exe"),
    "application-vnd.appimage": ("file-exe", "exe"), "application-x-object": ("file-exe", "exe"),
    "application-x-rpm": ("file-package", "pkg"), "application-vnd.debian.binary-package": ("file-package", "pkg"), "application-x-deb": ("file-package", "pkg"),
    "application-vnd.flatpak": ("file-package", "pkg"), "application-vnd.flatpak.ref": ("file-package", "pkg"), "application-vnd.snap": ("file-package", "pkg"),
    "application-x-iso9660-image": ("file-disk-image", "disk"), "application-x-cd-image": ("file-disk-image", "disk"), "application-x-raw-disk-image": ("file-disk-image", "disk"),
    "application-x-qemu-disk": ("file-disk-image", "disk"), "application-x-bittorrent": ("file-torrent", "net"),
    "application-vnd.ms-excel": ("file-sheet", "sheet"), "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet": ("file-sheet", "sheet"),
    "application-vnd.oasis.opendocument.spreadsheet": ("file-sheet", "sheet"), "x-office-spreadsheet": ("file-sheet", "sheet"),
    "application-msword": ("file-text", "doc"), "application-vnd.openxmlformats-officedocument.wordprocessingml.document": ("file-text", "doc"),
    "application-vnd.oasis.opendocument.text": ("file-text", "doc"), "application-rtf": ("file-text", "doc"), "x-office-document": ("file-text", "doc"),
    "application-vnd.ms-powerpoint": ("file-pres", "pres"), "application-vnd.openxmlformats-officedocument.presentationml.presentation": ("file-pres", "pres"),
    "application-vnd.oasis.opendocument.presentation": ("file-pres", "pres"), "x-office-presentation": ("file-pres", "pres"),
    "font-x-generic": ("file-font", "font"), "font-ttf": ("file-font", "font"), "font-otf": ("file-font", "font"), "font-woff": ("file-font", "font"), "application-x-font-ttf": ("file-font", "font"),
    "message-rfc822": ("file-mail", "mail"), "text-calendar": ("file-calendar", "mail"), "text-vcard": ("file-text", "mail"),
    "application-x-subrip": ("file-sub", "vid"), "text-x-ssa": ("file-sub", "vid"), "unknown": ("file-unknown", "text"),
    "application-octet-stream": ("file-unknown", "text"), "application-x-zerosize": ("file", "text"), "inode-symlink": ("link", "text"),
    "application-x-trash": ("trash", "trash"), "application-x-kgetlist": ("file-torrent", "net"),
}

MIMES.update({
    "application-sql": ("file-database", "code"), "text-x-sql": ("file-database", "code"), "application-x-sqlite3": ("file-database", "code"),
    "application-vnd.sqlite3": ("file-database", "code"), "application-x-sqlite2": ("file-database", "code"), "application-vnd.oasis.opendocument.database": ("file-database", "code"),
    "application-x-php": ("file-source", "code"), "text-x-php": ("file-source", "code"), "text-x-lua": ("file-source", "code"), "text-x-ruby": ("file-source", "code"),
    "application-x-ruby": ("file-source", "code"), "text-x-csharp": ("file-source", "code"), "application-x-perl": ("file-source", "code"), "text-x-kotlin": ("file-source", "code"),
    "text-x-qml": ("file-source", "code"), "text-x-scala": ("file-source", "code"), "text-x-haskell": ("file-source", "code"), "text-x-objcsrc": ("file-source", "code"),
    "text-x-dart": ("file-source", "code"), "text-x-swift": ("file-source", "code"), "text-x-vue": ("file-source", "code"), "text-jsx": ("file-source", "code"),
    "text-tsx": ("file-source", "code"), "application-typescript": ("file-source", "code"), "application-wasm": ("file-exe", "exe"), "text-x-tex": ("file-text", "text"),
    "text-x-dockerfile": ("file-script", "code"), "text-x-systemd-unit": ("file-config", "text"), "application-x-ipynb+json": ("file-notebook", "code"),
    "application-x-java-archive": ("file-package", "pkg"), "application-vnd.android.package-archive": ("file-package", "pkg"), "application-x-java": ("file-exe", "exe"),
    "application-x-msi": ("file-package", "pkg"), "application-x-apple-diskimage": ("file-disk-image", "disk"), "application-x-virtualbox-vdi": ("file-disk-image", "disk"),
    "application-x-virtualbox-vmdk": ("file-disk-image", "disk"), "application-x-qemu-disk": ("file-disk-image", "disk"),
    "image-vnd.adobe.photoshop": ("file-image", "img"), "image-x-kra": ("file-image", "img"), "application-x-krita": ("file-image", "img"), "image-x-icon": ("file-image", "img"),
    "image-vnd.microsoft.icon": ("file-image", "img"), "image-jxl": ("file-image", "img"), "image-x-dcraw": ("file-image", "img"), "image-x-eps": ("file-vector", "img"),
    "application-illustrator": ("file-vector", "img"), "application-x-blender": ("file-package", "img"), "model-stl": ("file-package", "img"), "model-obj": ("file-package", "img"),
    "video-x-flv": ("file-video", "vid"), "video-x-ms-wmv": ("file-video", "vid"), "video-3gpp": ("file-video", "vid"), "video-mp2t": ("file-video", "vid"), "video-ogg": ("file-video", "vid"),
    "audio-midi": ("file-audio", "aud"), "audio-x-ms-wma": ("file-audio", "aud"), "audio-x-m4a": ("file-audio", "aud"), "audio-x-aiff": ("file-audio", "aud"), "audio-x-mpegurl": ("file-audio", "aud"),
    "audio-webm": ("file-audio", "aud"), "audio-x-flac": ("file-audio", "aud"), "audio-x-mp3": ("file-audio", "aud"),
    "application-x-x509-ca-cert": ("file-key", "key"), "application-pgp-keys": ("file-key", "key"), "application-x-pem-key": ("file-key", "key"), "application-pkcs12": ("file-key", "key"),
    "application-pgp-encrypted": ("file-key", "key"), "application-pgp-signature": ("file-key", "key"), "application-x-kdbx": ("file-key", "key"), "application-x-keepass2": ("file-key", "key"),
    "application-vnd.ms-outlook": ("file-mail", "mail"), "application-mbox": ("file-mail", "mail"), "application-x-mswinurl": ("link", "web"), "application-x-mobipocket-ebook": ("file-ebook", "book"),
    "image-vnd.djvu": ("file-ebook", "book"), "application-vnd.comicbook+zip": ("file-ebook", "book"), "application-x-cbr": ("file-ebook", "book"),
    "application-vnd.ms-excel.sheet.macroenabled.12": ("file-sheet", "sheet"), "application-vnd.oasis.opendocument.graphics": ("file-vector", "img"),
    "application-vnd.visio": ("file-vector", "img"), "application-x-gzip": ("file-archive", "arc"), "application-x-bzip2": ("file-archive", "arc"), "application-x-lz4": ("file-archive", "arc"),
    "application-x-zstd": ("file-archive", "arc"), "application-x-compress": ("file-archive", "arc"), "application-x-lzip": ("file-archive", "arc"), "application-vnd.ms-cab-compressed": ("file-archive", "arc"),
    "application-x-ace": ("file-archive", "arc"), "application-x-arj": ("file-archive", "arc"), "text-x-nfo": ("file-text", "text"), "text-rtf": ("file-text", "doc"), "text-x-changelog": ("file-log", "text"),
    "text-x-copying": ("file-text", "text"), "text-x-authors": ("file-text", "text"), "text-x-install": ("file-text", "text"), "text-x-po": ("file-text", "text"), "text-x-bibtex": ("file-text", "text"),
    "text-x-hex": ("file-code", "code"), "application-x-core": ("file-unknown", "text"), "application-x-partial-download": ("download", "net"), "text-x-diff": ("file-source", "code"),
    "application-x-m4": ("file-script", "code"), "text-x-meson": ("file-script", "code"), "application-x-awk": ("file-script", "code"), "application-x-fictionbook+xml": ("file-ebook", "book"),
    "text-x-opml+xml": ("file-code", "code"), "application-rss+xml": ("file-code", "code"), "application-atom+xml": ("file-code", "code"), "text-xsl": ("file-code", "code"),
    "application-xslt+xml": ("file-code", "code"), "text-x-scss": ("file-code", "code"), "text-x-sass": ("file-code", "code"), "text-x-less": ("file-code", "code"), "text-vtt": ("file-sub", "vid"),
    "application-x-tgif": ("file-vector", "img"), "application-x-theme": ("file-config", "text"), "text-x-credits": ("file-text", "text"), "application-vnd.efi.iso": ("file-disk-image", "disk"),
})
# ---- applications: one plain glyph each, in a colour that recalls the program
APP_P = {
    "firefox": ["M6.6 6.8C5.6 5.4 5.6 4 6.2 3c.9 1.3 2 2 3.3 2.2C10.8 4.5 12.2 4 13.8 4c-.600.6-.9 1.3-.9 2 2.300.3 4.3 1.7 5.4 3.700.3-.900.2-1.8-.3-2.7 1.7 1.5 2.6 3.6 2.6 5.9 0 4.5-3.8 8.1-8.4 8.1S3.8 17.4 3.8 12.9c0-2.3 1-4.5 2.8-6.1z", "M12.4 9.2c2.2 0 4 1.7 4 3.9s-1.8 3.9-4 3.9-4-1.7-4-3.9c0-.700.2-1.400.5-2 .500.6 1.200.9 2 .9-.3-1 .3-2.2 1.5-2.8z"],
    "brave": ["M12 3.3 9.3 3.9 7.8 3.3 5.3 5.8 5.9 7.3 5.2 9.3l1.3 5.5c.3 1.3 1 2.2 2 3L12 20.7l3.5-2.9c1-.8 1.7-1.7 2-3l1.3-5.5-.7-2 .6-1.5-2.5-2.5-1.500.6z", "M12 7.8v3.4M8.3 8.3l3.7 2.9 3.7-2.9M9.2 14.3 12 12.6l2.8 1.7M10.3 16.6 12 17.8l1.7-1.2"],
    "chrome": ["M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 1 0 0-17", "M12 8.5a3.5 3.5 0 1 0 0 7a3.5 3.5 0 1 0 0-7", "M12 8.5h7.7M9 13.8 5 7.3M15 13.8l-3.8 6.6"],
    "files": ["M3 6.5A1.5 1.5 0 0 1 4.5 5h4l2 2h9A1.5 1.5 0 0 1 21 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z", "M7 13.5c1.7-2 3.3-2 5 0s3.3 2 5 0"],
    "terminal": ["M4.5 5h15A1.5 1.5 0 0 1 21 6.5v11a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5v-11A1.5 1.5 0 0 1 4.5 5z", "m7 9.5 3 2.5-3 2.5", "M12.5 15h4"],
    "editor": ["M4.5 5.5h11M4.5 10h8M4.5 14.5h5", "m12.5 19.500.9-3.4 5.3-5.3 2.5 2.5-5.3 5.3z"],
    "vscode": ["M16.5 3.5 8 11.5 4.5 9 3 10l3.5 2L3 14l1.5 1L8 12.5l8.5 8 4-2v-13z", "M16.5 8.5v7L11.5 12z"],
    "telegram": ["M21 4.5 3 11.5l5.5 2L10 19.5l3-3.5 4.5 3.5z", "M8.5 13.5 17 8l-7 7.5"],
    "slack": ["M9.5 4.5v15M14.5 4.5v15M4.5 9.5h15M4.5 14.5h15"],
    "teams": ["M3.5 7.5h10v10h-10z", "M6 10.5h5M8.5 10.5v5", "M17.5 8.5m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0", "M15.5 12.5h5v3.5a2.5 2.5 0 0 1-5 0"],
    "discord": ["M7 6.5c3.3-1 6.7-1 10 0l2.5 9.5c-1.5 1.2-3 1.9-4.5 2.2l-1-1.8h-4l-1 1.8c-1.5-.3-3-1-4.5-2.2z", "M9.5 12.5h.010M14.5 12.5h.010"],
    "mail": ["M3.5 6h17v12h-17z", "m4 7 8 6 8-6"],
    "settings": ["M4 7h7.3M15.7 7H20M4 12h2.3M10.7 12H20M4 17h9.3M17.7 17H20", "M13.5 7m-2.2 0a2.2 2.2 0 1 0 4.4 0a2.2 2.2 0 1 0-4.4 0", "M8.5 12m-2.2 0a2.2 2.2 0 1 0 4.4 0a2.2 2.2 0 1 0-4.4 0", "M15.5 17m-2.2 0a2.2 2.2 0 1 0 4.4 0a2.2 2.2 0 1 0-4.4 0"],
    "store": ["M5 8.5h14l-1 11.5H6z", "M9 8.5V7a3 3 0 0 1 6 0v1.5"],
    "calculator": ["M6 3.5h12v17H6z", "M8.5 6.5h7v3h-7z", "M9 13.5h.010M12 13.5h.010M15 13.5h.010M9 17h.010M12 17h.010M15 17h.010"],
    "screenshot": ["M4 8.5V5h3.5M16.5 5H20v3.5M20 15.5V19h-3.5M7.5 19H4v-3.5", "M12 12m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0"],
    "viewer": ["M6 3.5h8l4 4v13H6z", "M11.5 12.5m-2.5 0a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0", "m13.4 14.4 2.1 2.1"],
    "images": ["M3.5 4.5h17v15h-17z", "M9 9.5m-1.6 0a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0-3.2 0", "m4 17 5-5 4 4 3-3 4 4"],
    "vlc": ["M10.5 4h3l3.5 11.5h-10z", "M9.3 8.5h5.4M8.2 12h7.6", "M5 19.5h14l-1.2-4H6.2z"],
    "music": ["M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 1 0 0-17", "M10.3 15.3V8.8l4.7-1v6.2", "M8.8 15.3m-1.5 0a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0", "M13.5 14m-1.5 0a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0-3 0"],
    "video": ["M4.5 5h15A1.5 1.5 0 0 1 21 6.5v11a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5v-11A1.5 1.5 0 0 1 4.5 5z", "M10 8.8v6.4l5.5-3.2z"],
    "spotify": ["M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 1 0 0-17", "M7.5 9.8c3-1 6.5-.7 9 .8", "M8 12.7c2.5-.8 5.3-.5 7.500.7", "M8.7 15.4c2-.6 4-.4 5.600.5"],
    "steam": ["M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 1 0 0-17", "M3.8 13.3 8.3 15", "M15 9.5m-2.5 0a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0", "M9.8 16m-1.8 0a1.8 1.8 0 1 0 3.6 0a1.8 1.8 0 1 0-3.6 0", "m11.2 14.8 2-3.3"],
    "palette": ["M4.2 9.8C3.3 8.6 3 7 3.5 5.5c1.300.2 2.500.9 3.3 1.9 1.3-.8 2.9-1.2 4.7-1.2 2 0 3.800.5 5.2 1.500.9-.9 2-1.5 3.3-1.600.4 1.500.1 3-.8 4.200.300.800.5 1.600.5 2.5 0 3.6-3.7 6.2-8.2 6.2S3.3 16.4 3.3 12.8c0-1.100.3-2.100.9-3z", "M8.8 11.4m-1.7 0a1.7 1.7 0 1 0 3.4 0a1.7 1.7 0 1 0-3.4 0", "M14.3 11.4m-1.7 0a1.7 1.7 0 1 0 3.4 0a1.7 1.7 0 1 0-3.4 0", "M10.6 14.6h2l-1 1.2z", "M13.5 17.3 20.5 21"],
    "nib": ["M12 3.5 7 13l5 7.5 5-7.5z", "M12 3.5V12", "M12 13.2m-1.2 0a1.2 1.2 0 1 0 2.4 0a1.2 1.2 0 1 0-2.4 0"],
    "brush": ["M19.5 4.5 10.5 13.5", "M10.5 13.5c-2 0-3.7 1.6-3.7 3.6 0 1-1 1.7-2.3 1.7 3.2 1.7 8 .5 8-3.3z"],
    "record": ["M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 1 0 0-17", "M12 12m-3.2 0a3.2 3.2 0 1 0 6.4 0a3.2 3.2 0 1 0-6.4 0"],
    "vm": ["M3.5 5h17v11h-17z", "M9 20h6M12 16v4", "M8 8h8v5H8z"],
    "vmware": ["M4 9.5h9v9H4z", "M11 5.5h9v9h-9z"],
    "mirror": ["M12 3.5a6.3 6.3 0 1 0 0 12.6a6.3 6.3 0 1 0 0-12.6", "M12 16.1v3.4M8 20.5h8", "M8.7 9.3c.3-1.5 1.4-2.6 2.9-2.9"],
    "monitor": ["M3.5 5h17v14h-17z", "M5.5 12h3l1.5-3.5 3 7 1.5-3.5h4"],
    "bubble": ["M12 4a8 8 0 0 0-6.9 12L4 20l4.2-1A8 8 0 1 0 12 4z"],
    "bubble-phone": ["M12 4a8 8 0 0 0-6.9 12L4 20l4.2-1A8 8 0 1 0 12 4z", "M9.3 9.5c0 3 2.2 5.2 5.2 5.2"],
    "bubble-lines": ["M12 4a8 8 0 0 0-6.9 12L4 20l4.2-1A8 8 0 1 0 12 4z", "M8.5 10.5h7M8.5 13.5h4.5"],
    "download": ["M12 3.5a8.5 8.5 0 1 0 0 17a8.5 8.5 0 1 0 0-17", "M12 7.5v8M8.5 12.5 12 16l3.5-3.5"],
    "key": ["M8.5 12m-3.5 0a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0-7 0", "M12 12h8.5M17.5 12v3M20.5 12v2"],
    "office": ["M6 3.5h8l4 4v13H6z", "M14 3.5v4h4"],
    "draw": ["M4.5 4.5h9v9h-9z", "M15.5 15.5m-4.5 0a4.5 4.5 0 1 0 9 0a4.5 4.5 0 1 0-9 0"],
    "database": ["M5 6.5c0-1.7 3.1-3 7-3s7 1.3 7 3-3.1 3-7 3-7-1.3-7-3z", "M5 6.5v11c0 1.7 3.1 3 7 3s7-1.3 7-3v-11", "M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"],
    "launcher": ["M4.5 4.5h6v6h-6zM13.5 4.5h6v6h-6zM4.5 13.5h6v6h-6zM13.5 13.5h6v6h-6z"],
    "claude": ["M12 3.5v17M3.5 12h17M6 6l12 12M18 6 6 18"],
}
P.update({"app-" + k: v for k, v in APP_P.items()})
APPS = {
    "firefox": ("firefox", "#f0803a"), "org.mozilla.firefox": ("firefox", "#f0803a"), "firefox-esr": ("firefox", "#f0803a"), "librewolf": ("firefox", "#4aa3e0"),
    "brave-browser": ("brave", "#f0623a"), "brave": ("brave", "#f0623a"), "brave-desktop": ("brave", "#f0623a"), "com.brave.Browser": ("brave", "#f0623a"),
    "google-chrome": ("chrome", "#e8b53a"), "com.google.Chrome": ("chrome", "#e8b53a"), "chromium": ("chrome", "#4a8fe0"), "chromium-browser": ("chrome", "#4a8fe0"),
    "org.chromium.Chromium": ("chrome", "#4a8fe0"), "vivaldi": ("chrome", "#e0524a"), "microsoft-edge": ("chrome", "#3fb0c9"), "internet-web-browser": ("chrome", "#4a8fe0"),
    "system-file-manager": ("files", "#4f93d9"), "org.kde.dolphin": ("files", "#4f93d9"), "dolphin": ("files", "#4f93d9"), "dolphin-ng": ("files", "#4f93d9"), "dolphinng": ("files", "#4f93d9"), "org.kde.dolphin-ng": ("files", "#4f93d9"), "org.gnome.Nautilus": ("files", "#4f93d9"),
    "utilities-terminal": ("terminal", "#9aa3ad"), "org.kde.konsole": ("terminal", "#9aa3ad"), "konsole": ("terminal", "#9aa3ad"), "org.kde.yakuake": ("terminal", "#9aa3ad"),
    "yakuake": ("terminal", "#9aa3ad"), "Alacritty": ("terminal", "#e0803a"), "kitty": ("terminal", "#b08a5a"),
    "kate": ("editor", "#4a8fe0"), "org.kde.kate": ("editor", "#4a8fe0"), "kwrite": ("editor", "#5aa8d9"), "org.kde.kwrite": ("editor", "#5aa8d9"),
    "accessories-text-editor": ("editor", "#5aa8d9"), "org.gnome.TextEditor": ("editor", "#5aa8d9"),
    "vscode": ("vscode", "#3a9be8"), "code": ("vscode", "#3a9be8"), "visual-studio-code": ("vscode", "#3a9be8"), "com.visualstudio.code": ("vscode", "#3a9be8"),
    "com.microsoft.VSCode": ("vscode", "#3a9be8"), "vscodium": ("vscode", "#4ab3c9"), "com.vscodium.codium": ("vscode", "#4ab3c9"), "code-oss": ("vscode", "#3a9be8"),
    "org.telegram.desktop": ("telegram", "#3aa8e8"), "telegram": ("telegram", "#3aa8e8"), "telegram-desktop": ("telegram", "#3aa8e8"),
    "slack": ("slack", "#b673c9"), "com.slack.Slack": ("slack", "#b673c9"),
    "com.github.IsmaelMartinez.teams_for_linux": ("teams", "#7b83eb"), "teams-for-linux": ("teams", "#7b83eb"), "teams": ("teams", "#7b83eb"),
    "discord": ("discord", "#7289da"), "com.discordapp.Discord": ("discord", "#7289da"),
    "thunderbird": ("mail", "#3a8fd6"), "org.mozilla.Thunderbird": ("mail", "#3a8fd6"), "kmail": ("mail", "#4a8fe0"), "org.kde.kmail2": ("mail", "#4a8fe0"),
    "internet-mail": ("mail", "#4a8fe0"), "evolution": ("mail", "#4a8fe0"), "emblem-mail": ("mail", "#4a8fe0"),
    "preferences-system": ("settings", "#8fa0b3"), "systemsettings": ("settings", "#8fa0b3"), "org.kde.systemsettings": ("settings", "#8fa0b3"),
    "plasmadiscover": ("store", "#3fa6d9"), "org.kde.discover": ("store", "#3fa6d9"), "system-software-install": ("store", "#3fa6d9"), "org.gnome.Software": ("store", "#3fa6d9"),
    "accessories-calculator": ("calculator", "#c9a24d"), "kcalc": ("calculator", "#c9a24d"), "org.kde.kcalc": ("calculator", "#c9a24d"),
    "spectacle": ("screenshot", "#a66b9c"), "org.kde.spectacle": ("screenshot", "#a66b9c"), "applets-screenshooter": ("screenshot", "#a66b9c"),
    "okular": ("viewer", "#e0524a"), "org.kde.okular": ("viewer", "#e0524a"), "graphics-viewer-document": ("viewer", "#e0524a"), "org.gnome.Evince": ("viewer", "#e0524a"),
    "gwenview": ("images", "#5b7bb0"), "org.kde.gwenview": ("images", "#5b7bb0"), "org.gnome.eog": ("images", "#5b7bb0"),
    "vlc": ("vlc", "#f08a2a"), "org.videolan.VLC": ("vlc", "#f08a2a"),
    "elisa": ("music", "#c98a4b"), "org.kde.elisa": ("music", "#c98a4b"), "audacious": ("music", "#c98a4b"), "rhythmbox": ("music", "#c98a4b"), "strawberry": ("music", "#d06060"),
    "mpv": ("video", "#a66b9c"), "io.mpv.Mpv": ("video", "#a66b9c"), "haruna": ("video", "#a66b9c"), "org.kde.haruna": ("video", "#a66b9c"),
    "celluloid": ("video", "#a66b9c"), "org.kde.dragonplayer": ("video", "#a66b9c"), "kdenlive": ("video", "#5a8fd0"), "org.kde.kdenlive": ("video", "#5a8fd0"),
    "spotify": ("spotify", "#3fbf6a"), "spotify-client": ("spotify", "#3fbf6a"), "com.spotify.Client": ("spotify", "#3fbf6a"),
    "steam": ("steam", "#6a8fb8"), "com.valvesoftware.Steam": ("steam", "#6a8fb8"),
    "gimp": ("palette", "#b08a5a"), "org.gimp.GIMP": ("palette", "#b08a5a"),
    "inkscape": ("nib", "#8fa0b3"), "org.inkscape.Inkscape": ("nib", "#8fa0b3"),
    "krita": ("brush", "#e06aa0"), "org.kde.krita": ("brush", "#e06aa0"),
    "com.obsproject.Studio": ("record", "#8f99a6"), "obs": ("record", "#8f99a6"),
    "virt-manager": ("vm", "#4f93d9"), "virtualbox": ("vm", "#4a7fd0"), "org.gnome.Boxes": ("vm", "#4f93d9"),
    "vmware-workstation": ("vmware", "#e09a3a"), "vmware-player": ("vmware", "#e09a3a"),
    "looking-glass": ("mirror", "#8fd0c0"), "looking-glass-client": ("mirror", "#8fd0c0"),
    "utilities-system-monitor": ("monitor", "#4caf6a"), "org.kde.plasma-systemmonitor": ("monitor", "#4caf6a"), "ksysguard": ("monitor", "#4caf6a"), "htop": ("monitor", "#4caf6a"),
    "whatsapp": ("bubble-phone", "#3fbf6a"), "com.whatsapp.WhatsApp": ("bubble-phone", "#3fbf6a"), "signal-desktop": ("bubble", "#4a7fe0"), "org.signal.Signal": ("bubble", "#4a7fe0"),
    "element": ("bubble-lines", "#3fb89a"), "im.riot.Riot": ("bubble-lines", "#3fb89a"), "neochat": ("bubble-lines", "#4a8fe0"), "org.kde.neochat": ("bubble-lines", "#4a8fe0"),
    "qbittorrent": ("download", "#4a8fe0"), "org.qbittorrent.qBittorrent": ("download", "#4a8fe0"), "ktorrent": ("download", "#4a8fe0"), "transmission": ("download", "#d06060"),
    "keepassxc": ("key", "#5aa860"), "org.keepassxc.KeePassXC": ("key", "#5aa860"), "kwalletmanager": ("key", "#d9b44a"), "bitwarden": ("key", "#4a7fe0"),
    "libreoffice-startcenter": ("office", "#8f99a6"), "libreoffice-main": ("office", "#8f99a6"),
    "libreoffice-writer": ("file-text", "#4a8fe0"), "libreoffice-calc": ("file-sheet", "#4caf6a"), "libreoffice-impress": ("file-pres", "#e07a45"),
    "libreoffice-draw": ("draw", "#d9b44a"), "libreoffice-base": ("database", "#a66b9c"), "libreoffice-math": ("calculator", "#8f99a6"),
    "ark": ("file-archive", "#c0894b"), "org.kde.ark": ("file-archive", "#c0894b"), "file-roller": ("file-archive", "#c0894b"),
    "start-here-kde": ("launcher", "#4f93d9"), "start-here-kde-plasma": ("launcher", "#4f93d9"), "start-here": ("launcher", "#4f93d9"),
    "claude": ("claude", "#d97757"), "claude-desktop": ("claude", "#d97757"),
}

# ---- the system tray: monochrome, like the rest of the panel; "dot" adds the unread mark in the accent colour
PLANE = ["M21 4.5 3 11.5l5.5 2L10 19.5l3-3.5 4.5 3.5z", "M8.5 13.5 17 8l-7 7.5"]
STATUS = {}

# ---- the pages of System Settings (and a few system tools its sidebar shows): Breeze draws them in colour, which
# stood apart from the rest of an outline or one-colour theme. Most are drawings the theme already has, under the
# names System Settings asks for; the others are drawn here. (name: drawing, kind)
P.update({
    "pref-palette": ["M12 3.5a8.5 8.5 0 0 0 0 17c1.500 0 2.200-1 2.200-2.100 0-1.400-1-1.900-1-3 0-1 .8-1.700 1.900-1.700h1.900c2.100 0 3.500-1.500 3.500-3.500C20.500 6.300 16.700 3.500 12 3.500z",
                     "M7.600 12.300h.01", "M9.400 8.200h.01", "M14.300 7.700h.01"],
    "pref-look": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 3.5v17", "M12 8h6.900M12 12h8.500M12 16h6.900"],
    "pref-keyboard": symbolic.KEYBOARD, "pref-mouse": symbolic.MOUSE, "pref-touchpad": ["M4.5 5.5h15v13h-15z", "M4.5 14h15M12 14v4.5"],
    "pref-bluetooth": symbolic.BLUETOOTH, "pref-wifi": symbolic.WIFI_DOT + [a for arcs in symbolic.WIFI_ARCS for a in arcs],
    "pref-bell": symbolic.BELL, "pref-printer": symbolic.PRINTER, "pref-person": symbolic.PERSON, "pref-people": symbolic.PEOPLE,
    "pref-lock": symbolic.LOCK, "pref-logout": symbolic.LOGOUT, "pref-session": symbolic.POWER, "pref-camera": symbolic.CAMERA,
    "pref-accessibility": ["M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17z", "M12 7.5h.01", "M7.5 10.5h9M12 10.5v4l-2.5 4M12 14.5l2.5 4"],
    "pref-cursor": ["M6 4l12 7-5 1.5 3 5.5-2 1-3-5.5-4 3.5z"],
    "pref-motion": ["M4 17c4 0 4-10 8-10s4 10 8 10", "M4 17h.01M20 17h.01"],
    "pref-effects": ["M12 4l1.8 5.2L19 11l-5.2 1.8L12 18l-1.8-5.2L5 11l5.2-1.8z", "M18.5 16.5v3M17 18h3"],
    "pref-gamepad": ["M7 8h10a4 4 0 0 1 4 4v2.5a2.5 2.5 0 0 1-4.6 1.4L15.5 14h-7l-.9 1.9A2.5 2.5 0 0 1 3 14.5V12a4 4 0 0 1 4-4z", "M7 11.5h3M8.5 10v3M15.5 11.5h.01M17.5 11.5h.01"],
    "pref-shield": ["M12 3.5l7 2.5v5.5c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z", "M9 12l2.2 2.2L15.5 10"],
    "pref-energy": ["M13 3.5 6 13.5h5l-1 7 7-10h-5z"],
    "pref-windows": ["M3.5 4.5h12v9h-12z", "M8.5 10.5h12v9h-12z"],
    "pref-shortcut": ["M3.5 7h17v10h-17z", "M7 10.5h.01M10.5 10.5h.01M14 10.5h.01M17 10.5h.01", "M9 13.5h6"],
    "pref-tablet": ["M5.5 3.5h13v17h-13z", "M11 17.5h2"],
    "pref-update": ["M12 4v10", "m8 10 4 4 4-4", "M5 19.5h14"],
    "pref-spelling": ["M4 15l4-10 4 10M5.5 11.5h5", "m13 16 3 3 5-6"],
    # (2026-12-18: names KDE's settings dialogs use that came from Breeze, in its colours: Konsole's "Memory" and
    # "Tab bar" pages)
    "pref-memory": ["M3.5 7.5h17v9h-17z", "M6.5 10.5h3v3h-3zM10.5 10.5h3v3h-3zM14.5 10.5h3v3h-3z", "M7 16.5v2M11 16.5v2M15 16.5v2M18 16.5v2"],
    "pref-tabs": ["M3.5 9.5h17v10h-17z", "M3.5 9.5v-4h7v4", "M10.5 6.5h5v3"],
})
PREFS = {
    "preferences-desktop-keyboard": ("pref-keyboard", "disk"), "input-keyboard": ("pref-keyboard", "disk"), "input-keyboard-virtual": ("pref-keyboard", "disk"),
    "preferences-desktop-keyboard-shortcut": ("pref-shortcut", "disk"), "preferences-web-browser-shortcuts": ("pref-shortcut", "disk"),
    "preferences-desktop-mouse": ("pref-mouse", "disk"), "preferences-desktop-touchpad": ("pref-touchpad", "disk"),
    "preferences-desktop-tablet": ("pref-tablet", "disk"), "preferences-desktop-touchscreen": ("pref-tablet", "disk"),
    "preferences-desktop-gaming": ("pref-gamepad", "disk"), "preferences-desktop-peripherals": ("removable", "disk"),
    "preferences-desktop-thunderbolt": ("pref-energy", "disk"), "preferences-system-disks": ("drive", "disk"), "preferences-smart-status": ("drive", "disk"),
    "preferences-devices-printer": ("pref-printer", "disk"), "camera-photo": ("pref-camera", "disk"), "media-optical-audio": ("optical", "disk"),
    "preferences-desktop-sound": ("audio-speakers", "aud"), "preferences-desktop-multimedia": ("music", "aud"),
    "preferences-desktop-display": ("desktop", "disk"), "preferences-desktop-display-randr": ("desktop", "disk"), "xorg": ("desktop", "disk"),
    "preferences-desktop-accessibility": ("pref-accessibility", "web"),
    "preferences-system-bluetooth": ("pref-bluetooth", "net"), "preferences-system-network": ("pref-wifi", "net"),
    "preferences-system-network-connection": ("pref-wifi", "net"), "network-connect": ("pref-wifi", "net"), "network-wireless-hotspot": ("pref-wifi", "net"),
    "preferences-system-network-proxy": ("server", "net"), "preferences-system-network-remote": ("network", "net"),
    "preferences-online-accounts": ("public", "net"), "preferences-system-session-services": ("mail-send", "net"),
    "preferences-desktop-wallpaper": ("pictures", "img"), "preferences-desktop-color": ("pref-palette", "font"), "preferences-desktop-theme-global": ("pref-look", "font"),
    "preferences-desktop-plasma-theme": ("app-brush", "font"), "preferences-desktop-theme-applications": ("app-brush", "font"),
    "preferences-desktop-theme-windowdecorations": ("window-new", "font"), "preferences-desktop-font": ("file-font", "font"),
    "preferences-desktop-font-installer": ("file-font", "font"), "preferences-desktop-icons": ("view-list-icons", "font"),
    "preferences-desktop-cursors": ("pref-cursor", "font"), "preferences-desktop-animations": ("pref-motion", "font"),
    "preferences-desktop-effects": ("pref-effects", "font"), "preferences-system-splash": ("pref-effects", "font"),
    "preferences-desktop-default-applications": ("rating", "key"), "preferences-desktop-filetype-association": ("file", "dir"),
    "preferences-desktop-notification-bell": ("pref-bell", "key"), "preferences-system-windows": ("pref-windows", "dir"),
    "preferences-system-windows-actions": ("pref-windows", "dir"), "preferences-system-tabbox": ("view-split-left-right", "dir"),
    "preferences-desktop-activities": ("view-grid", "dir"), "preferences-desktop-virtual": ("view-grid", "dir"),
    "preferences-desktop": ("app-settings", "text"), "preferences-system": ("preferences-system", "text"), "preferences-desktop-feedback": ("app-bubble-lines", "text"),
    "preferences-desktop-search": ("search", "text"), "preferences-desktop-baloo": ("search", "text"), "plasma-search": ("search", "text"), "krunner": ("search", "text"),
    "preferences-desktop-locale": ("public", "web"), "preferences-system-time": ("recent", "text"), "tools-check-spelling": ("pref-spelling", "text"),
    "preferences-desktop-user": ("pref-person", "dir"), "preferences-system-users": ("pref-people", "dir"), "preferences-desktop-user-password": ("pref-lock", "key"),
    "preferences-security": ("pref-shield", "key"), "preferences-system-login": ("pref-logout", "text"), "system-log-out": ("pref-logout", "text"),
    "preferences-system-power-management": ("pref-energy", "key"), "redshift-status-on": ("pref-energy", "key"),
    "memory": ("pref-memory", "disk"), "preferences-tabs": ("pref-tabs", "dir"),
    "system-software-update": ("pref-update", "sheet"), "applications-all": ("view-grid", "dir"), "lighttable": ("pictures", "img"), "ktip": ("help-about", "key"),
}
for prefix in ("org.telegram.desktop", "telegram", "snap.telegram.desktop."):
    for state, extra in (("", None), ("attention", "dot"), ("mute", "slash")):
        if prefix == "telegram":
            for tail in ("-panel", "-panel-symbolic"):
                STATUS[prefix + ("-" + state if state else "") + tail] = (PLANE, extra)
        else:
            STATUS[prefix + ("-" + state if state else "") + "-symbolic"] = (PLANE, extra)
STATUS["flameshot-tray"] = (APP_P["screenshot"], None)
APPS.update({"flameshot": ("screenshot", "#b673c9"), "org.flameshot.Flameshot": ("screenshot", "#b673c9")})


def status_svg(paths, extra):
    body = svg(paths)
    more = ""
    if extra == "dot":
        # the unread mark: a red dot at the bottom right, with a dark ring so that it stands out on the plane
        more = '<circle cx="18.5" cy="18" r="4.6" fill="#1b1d20" fill-opacity="0.85"/><circle cx="18.5" cy="18" r="3.7" fill="#e5484d"/>'
    elif extra == "slash":
        more = '<path d="M4 4l16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" class="ColorScheme-Text"/>'
    return body.replace("</svg>", more + "</svg>")


ACTIONS = [k for k in P if k not in APPS and k.startswith(("view-", "go-", "search", "folder-copy", "edit-", "folder-new", "document-", "list-", "dialog-", "window-", "tab-", "application-menu",
                                          "configure", "zoom-", "bookmarks", "help-", "media-", "audio-", "mail-", "link", "emblem-", "show-menu", "overflow-menu",
                                          "process-stop", "kt-", "system-run", "preferences-", "tag", "flag", "rating", "image-x-generic-symbolic"))]

HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
STYLE_MONO = ('<defs><style type="text/css" id="current-color-scheme">.ColorScheme-Text { color:#dfdfdf; }</style></defs>')


def soften(d, radius=1.5):
    """Rounds the corners of the straight-edged parts of a path, for the soft look of the theme.

    Only sub-paths made of straight segments (M L H V Z, either case) are touched; one with a curve or an arc in
    it is returned as it is. Every corner between two segments long enough gets a small quadratic curve."""
    import math
    import re
    out = []
    curved = False
    for sub in re.findall(r"[Mm][^Mm]*", d):
        if curved and sub[0] == "m":
            return d  # a relative move after a curve: its start depends on where the curve ends, leave the path alone
        curved = curved or bool(re.search(r"[AaCcSsQqTt]", sub))
    for sub in re.findall(r"[Mm][^Mm]*", d):
        tokens = re.findall(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?", sub)
        if any(t.isalpha() and t not in "MmLlHhVvZz" for t in tokens):
            out.append((sub, None))
            continue
        out.append((sub, tokens))
    result, cur = [], (0.0, 0.0)
    for sub, tokens in out:
        if tokens is None:
            # keep the current point right for a relative "m" that follows: re-read only the start of this sub-path
            nums = re.findall(r"-?\d*\.?\d+", sub)
            start = (float(nums[0]), float(nums[1])) if sub[0] == "M" else (cur[0] + float(nums[0]), cur[1] + float(nums[1]))
            result.append(("M%g %g" % start) + sub[re.match(r"[Mm]\s*-?\d*\.?\d+[\s,]*-?\d*\.?\d+", sub).end():] if sub[0] == "m" else sub)
            cur = start  # an approximation: good enough, such sub-paths are closed shapes or come last
            continue
        pts, closed, cmd, i = [], False, None, 0
        while i < len(tokens):
            t = tokens[i]
            if t.isalpha():
                cmd = t
                i += 1
                if cmd in "Zz":
                    closed = True
                continue
            if cmd in "Mm":
                x, y = float(tokens[i]), float(tokens[i + 1])
                i += 2
                cur = (x, y) if cmd == "M" else (cur[0] + x, cur[1] + y)
                cmd = "L" if cmd == "M" else "l"
            elif cmd in "Ll":
                x, y = float(tokens[i]), float(tokens[i + 1])
                i += 2
                cur = (x, y) if cmd == "L" else (cur[0] + x, cur[1] + y)
            elif cmd in "Hh":
                x = float(tokens[i])
                i += 1
                cur = (x, cur[1]) if cmd == "H" else (cur[0] + x, cur[1])
            elif cmd in "Vv":
                y = float(tokens[i])
                i += 1
                cur = (cur[0], y) if cmd == "V" else (cur[0], cur[1] + y)
            else:
                i += 1
                continue
            pts.append(cur)
        if closed and len(pts) > 1 and math.dist(pts[0], pts[-1]) < 1e-6:
            pts.pop()
        if closed:
            cur = pts[0]
        n = len(pts)
        if n < 3:
            result.append("M" + "L".join("%g %g" % p for p in pts) + ("z" if closed else ""))
            continue

        def corner(a, b, c):
            la, lc = math.dist(a, b), math.dist(b, c)
            r = min(radius, la / 2.2, lc / 2.2)
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if r < 0.35 or abs(cross) < 1e-6 * la * lc + 1e-9:
                return None
            p = (b[0] + (a[0] - b[0]) * r / la, b[1] + (a[1] - b[1]) * r / la)
            q = (b[0] + (c[0] - b[0]) * r / lc, b[1] + (c[1] - b[1]) * r / lc)
            return p, q

        parts = []
        if closed:
            first = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
            parts.append("M%g %g" % first)
            order = [(pts[(k) % n], pts[(k + 1) % n], pts[(k + 2) % n]) for k in range(n)]
            for a, b, c in order:
                rounded = corner(a, b, c)
                parts.append("L%g %g" % b if rounded is None else "L%g %gQ%g %g %g %g" % (*rounded[0], *b, *rounded[1]))
            parts.append("z")
        else:
            parts.append("M%g %g" % pts[0])
            for k in range(1, n - 1):
                rounded = corner(pts[k - 1], pts[k], pts[k + 1])
                parts.append("L%g %g" % pts[k] if rounded is None else "L%g %gQ%g %g %g %g" % (*rounded[0], *pts[k], *rounded[1]))
            parts.append("L%g %g" % pts[-1])
        result.append("".join(parts))
    return "".join(result)


def svg(paths, colour=None):
    """A stroke drawing; colour None = monochrome, follows the colour scheme."""
    stroke = "currentColor" if colour is None else colour
    cls = ' class="ColorScheme-Text"' if colour is None else ""
    fill = "none" if colour is None else colour
    fill_opacity = "" if colour is None else ' fill-opacity="0.16"'
    paths = [soften(d) for d in paths]
    body = "".join(f'<path d="{d}" fill="{fill}"{fill_opacity} stroke="{stroke}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"{cls}/>' for d in paths)
    # small circles written as "h.01" need a visible dot: the round cap does it
    return HEAD + (STYLE_MONO if colour is None else "") + body + "</svg>\n"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


# the variants: the name of the theme and one colour for every place and device (None = the colour of its kind)
VARIANTS = {"NeoLine": None, "NeoLine-White": "#e8e8e8", "NeoLine-Yellow": "#e8c14e"}


KINDS = dict(C)


SYMBOLIC = symbolic.build_set(P, ACTIONS, PLACES)


def main():
    global OUT, INSTALL, C
    if "--symbolic" in sys.argv:
        print(symbolic.convert(SYMBOLIC, soften), "symbolic drawings converted with inkscape")
    kinds = dict(C)
    for theme, single in VARIANTS.items():
        OUT = os.path.join(HERE, theme)
        INSTALL = os.path.expanduser("~/.local/share/icons/" + theme)
        C = {k: (single or v) for k, v in kinds.items()}
        build(theme)


# what NeoLine falls back to for the icons it does not draw: Breeze on KDE, Adwaita on GNOME-like desktops (niri, Sway...)
PORTABLE_INHERITS = ["breeze-dark", "breeze", "Adwaita", "hicolor"]


def inherits():
    """For the copy installed here: the local variants of Breeze Dark that are installed first (they keep their own
    drawings as fallback), then the portable list. The copy in the repository gets the portable list only."""
    found = []
    for name in ("breeze-dark-mod-outline-places", "breeze-dark-mod"):
        if any(os.path.isdir(os.path.join(base, name)) for base in (os.path.expanduser("~/.local/share/icons"), "/usr/share/icons")):
            found.append(name)
    return found + PORTABLE_INHERITS


def build(theme):
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    sheet = []
    for name in ACTIONS:
        write(os.path.join(OUT, "scalable", "actions", name + ".svg"), svg(P[name]))
        sheet.append(("actions", name, svg(P[name]).replace("currentColor", "#dfdfdf")))
    for name, (drawing, kind) in PLACES.items():
        write(os.path.join(OUT, "scalable", "places", name + ".svg"), svg(P[drawing], C[kind]))
        sheet.append(("places", name, svg(P[drawing], C[kind])))
    for name, (drawing, kind) in MIMES.items():
        # file types keep the colour of their kind in every variant: only places and devices change
        write(os.path.join(OUT, "scalable", "mimetypes", name + ".svg"), svg(P[drawing], KINDS[kind]))
        sheet.append(("mimetypes", name, svg(P[drawing], KINDS[kind])))
    for name, (drawing, colour) in APPS.items():
        # applications keep their own colour in every variant, like file types
        glyph = P.get("app-" + drawing) or P[drawing]
        write(os.path.join(OUT, "scalable", "apps", name + ".svg"), svg(glyph, colour))
        sheet.append(("apps", name, svg(glyph, colour)))
    for name, (drawing, kind) in PREFS.items():
        write(os.path.join(OUT, "scalable", "preferences", name + ".svg"), svg(P[drawing], C[kind]))
        sheet.append(("preferences", name, svg(P[drawing], C[kind])))
    for name, (paths, extra) in STATUS.items():
        write(os.path.join(OUT, "scalable", "status", name + ".svg"), status_svg(paths, extra))
        sheet.append(("status", name, status_svg(paths, extra).replace("currentColor", "#dfdfdf", 2)))
    for name in ("drive-harddisk", "drive-removable-media", "media-optical", "smartphone", "computer", "network-server"):
        drawing, kind = PLACES[name]
        write(os.path.join(OUT, "scalable", "devices", name + ".svg"), svg(P[drawing], C[kind]))
    # the symbolic twins: filled outlines of the same drawings (see symbolic.py), the same in every variant
    cache = symbolic.load_cache()
    missing = 0
    for name, (context, layers) in SYMBOLIC.items():
        text = symbolic.svg(layers, soften, cache, STYLE_MONO)
        if text is None:
            missing += 1
            continue
        write(os.path.join(OUT, "symbolic", context, name + "-symbolic.svg"), text)
        sheet.append(("symbolic", name + "-symbolic", text.replace("currentColor", "#dfdfdf")))
    if missing:
        print(f"{missing} symbolic icons not written: run ./make-icons.py --symbolic (needs inkscape)")
    # the icons that tell a level (volume, microphone, battery, Wi-Fi): one for each level, under every name the
    # desktops ask for, with and without "-symbolic" (see levels.py). After the symbolic twins: these take their place
    for name, text in levels.build(False, 1.7).items():
        write(os.path.join(OUT, "scalable", "status", name + ".svg"), text)
        write(os.path.join(OUT, "symbolic", "status", name + "-symbolic.svg"), text)
        sheet.append(("status", name, text.replace("currentColor", "#dfdfdf")))
    dirs = ["scalable/actions", "scalable/places", "scalable/mimetypes", "scalable/devices", "scalable/apps", "scalable/preferences", "scalable/status",
            "symbolic/actions", "symbolic/places", "symbolic/devices", "symbolic/status"]
    index = ["[Icon Theme]", "Name=" + theme.replace("-", " "), "Comment=Outline icons in the style of the Dolphin NG cards",
             "Inherits=" + ",".join(PORTABLE_INHERITS), "Example=folder", "FollowsColorScheme=true",
             "Directories=" + ",".join(dirs), ""]
    for d in dirs:
        index += [f"[{d}]", "Size=16" if d.startswith("symbolic/") else "Size=24", "Type=Scalable", "MinSize=8", "MaxSize=512", "Context=" + {"mimetypes": "MimeTypes", "apps": "Applications", "preferences": "Applications"}.get(d.split("/")[1], d.split("/")[1].capitalize()), ""]
    write(os.path.join(OUT, "index.theme"), "\n".join(index))
    # the shapes for rounder corners (make-smooth.py), in each theme: Breeze NG's settings look for them beside the icons
    shutil.copyfile(smooth.TABLE, os.path.join(OUT, "round.json"))

    corners = smooth.step_of(INSTALL)  # (the corners chosen in Breeze NG's settings stay when the theme is installed again)
    if os.path.islink(INSTALL) or os.path.isdir(INSTALL):
        if os.path.islink(INSTALL):
            os.unlink(INSTALL)
        else:
            shutil.rmtree(INSTALL)
    os.makedirs(os.path.dirname(INSTALL), exist_ok=True)
    shutil.copytree(OUT, INSTALL)
    local = os.path.join(INSTALL, "index.theme")
    with open(local) as f:
        text = f.read().replace("Inherits=" + ",".join(PORTABLE_INHERITS), "Inherits=" + ",".join(inherits()))
    with open(local, "w") as f:
        f.write(text)
    if corners:
        smooth.round_theme(INSTALL, corners)
    print(f"{len(sheet)} icons -> {OUT} and {INSTALL}")

    if "--sheet" in sys.argv and theme == "NeoLine":
        cells = "".join(f'<figure title="{n}"><div class="ic">{s}</div><figcaption>{n}</figcaption></figure>' for _, n, s in sheet)
        html = ("<title>NeoLine Icons</title><style>:root{color-scheme:dark}body{margin:0;background:#1b1d20;color:#9ea2a8;font:12px/1.3 'Noto Sans',sans-serif;"
                "padding:24px max(16px,env(safe-area-inset-right,0px)) 48px max(16px,env(safe-area-inset-left,0px))}h1{color:#dfdfdf;font-size:20px;font-weight:600;margin:0 0 4px}"
                "p{max-width:70ch}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:8px;margin-top:18px}"
                "figure{margin:0;background:rgba(255,255,255,.05);border-radius:10px;padding:10px 6px 8px;display:flex;flex-direction:column;align-items:center;gap:6px;min-width:0}"
                "figure:hover{background:rgba(255,255,255,.1)}.ic svg{width:40px;height:40px}figcaption{font-size:10px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}"
                "</style><h1>NeoLine · icone</h1><p>Contorni 1,7 px su griglia 24, come nei mockup delle card. Le azioni seguono il colore del tema, luoghi e tipi di file hanno il colore della loro categoria. "
                "Il tema eredita Breeze dark per tutto il resto.</p><div class=\"grid\">" + cells + "</div>")
        with open(os.path.join(HERE, "preview.html"), "w") as f:
            f.write(html)
        print("preview.html written")


if __name__ == "__main__":
    main()
