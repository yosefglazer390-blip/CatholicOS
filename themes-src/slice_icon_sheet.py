"""Cut the designed icons out of themes-src/icons/lumen-icon-sheet.jpg
(an 8x4 grid of tiles on a solid navy background) into PNG icons at
several sizes, for both Lumen and Lumen-Dark. Same-named SVG icons drawn
by make_icons.py are removed so the designed versions win.

Run after make_icons.py:  python3 themes-src/slice_icon_sheet.py [icons_dir]
Needs: python3-pil, python3-numpy
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(HERE, "icons", "lumen-icon-sheet.jpg")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "config/includes.chroot/usr/share/icons")
SIZES = [16, 24, 32, 48, 64, 96, 128]

DOC_VIEWER = ["atril", "org.gnome.Atril", "document-viewer", "evince", "org.gnome.Evince"]
BROWSER = ["firefox-esr", "firefox", "web-browser", "internet-web-browser", "org.mozilla.firefox"]
INSTALL = ["install-debian", "calamares", "system-installer", "debian-installer"]
CALC = ["libreoffice-calc", "libreoffice24.8-calc", "x-office-spreadsheet"]
IMPRESS = ["libreoffice-impress", "libreoffice24.8-impress", "x-office-presentation"]
WRITER = ["libreoffice-writer", "libreoffice24.8-writer", "x-office-document"]
CALCULATOR = ["org.gnome.Calculator", "accessories-calculator", "gnome-calculator"]
SOFTWARE = ["org.gnome.Software", "gnome-software", "system-software-install", "software-store"]
EDITOR = ["org.xfce.mousepad", "accessories-text-editor", "mousepad", "text-editor"]
IMAGES = ["org.xfce.ristretto", "ristretto", "image-viewer", "eog"]
SCREENSHOT = ["org.xfce.screenshooter", "applets-screenshooter", "xfce4-screenshooter", "accessories-screenshot"]
SETTINGS = ["org.xfce.settings.manager", "preferences-desktop", "preferences-system", "xfce4-settings-manager", "gnome-control-center"]
MONITOR = ["org.xfce.taskmanager", "xfce4-taskmanager", "utilities-system-monitor", "gnome-system-monitor"]
TERMINAL = ["org.xfce.terminal", "utilities-terminal", "xfce4-terminal", "terminal"]
FILES = ["org.xfce.thunar", "Thunar", "thunar", "system-file-manager", "file-manager"]
SOUND = ["multimedia-volume-control", "pavucontrol", "org.pulseaudio.pavucontrol", "audio-volume-control"]
SCANNER = ["simple-scan", "org.gnome.SimpleScan", "scanner"]
MEDIA = ["vlc", "multimedia-video-player", "applications-multimedia", "org.videolan.VLC"]

# Grid position (row-major) -> (context, icon names)
MAP = [
    ("apps", DOC_VIEWER), ("apps", BROWSER), ("apps", INSTALL), ("apps", CALC),
    ("apps", IMPRESS), ("apps", WRITER), ("apps", CALCULATOR), ("apps", SOFTWARE),
    ("apps", EDITOR), ("apps", IMAGES), ("apps", SCREENSHOT), ("apps", SETTINGS),
    ("apps", MONITOR), ("apps", TERMINAL), ("apps", FILES), ("apps", SOUND),
    ("apps", SCANNER), ("apps", MEDIA), ("devices", ["computer", "user-desktop-computer"]),
    ("devices", ["drive-harddisk", "drive-harddisk-system", "drive-harddisk-root"]),
    ("devices", ["drive-removable-media", "drive-removable-media-usb", "media-removable", "media-flash"]),
    ("devices", ["printer", "printer-network", "system-config-printer", "printer-settings"]),
    ("places", ["folder-publicshare", "folder-public", "folder-mail"]),
    ("apps", ["preferences-system-time", "org.xfce.clock", "clock", "time-admin", "org.gnome.clocks"]),
    ("places", ["folder-documents"]), ("places", ["folder-music"]), ("places", ["folder-pictures", "folder-images"]),
    ("places", ["folder-videos", "folder-video"]), ("places", ["user-home", "folder-home"]),
    ("places", ["folder-download", "folder-downloads"]),
    ("places", ["user-trash", "trash-empty"]), ("places", ["user-trash-full", "trash-full"]),
]


def runs(v):
    out, s = [], None
    for i, x in enumerate(v):
        if x and s is None:
            s = i
        if not x and s is not None:
            out.append((s, i - 1)); s = None
    if s is not None:
        out.append((s, len(v) - 1))
    return out


def cut():
    img = np.asarray(Image.open(SHEET).convert("RGB")).astype(np.float32)
    bg = np.median(np.concatenate([img[:6, :].reshape(-1, 3), img[-6:, :].reshape(-1, 3)]), axis=0)
    dist = np.abs(img - bg).sum(axis=2)
    mask = dist > 40
    cols = [r for r in runs(mask.any(axis=0)) if r[1] - r[0] > 60]
    rows = [r for r in runs(mask.any(axis=1)) if r[1] - r[0] > 60]
    assert len(cols) == 8 and len(rows) == 4, (len(cols), len(rows))
    side = max(max(c[1] - c[0] for c in cols), max(r[1] - r[0] for r in rows)) + 10
    icons = []
    for (y0, y1) in rows:
        for (x0, x1) in cols:
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            box = img[cy - side // 2: cy - side // 2 + side, cx - side // 2: cx - side // 2 + side]
            d = np.abs(box - bg).sum(axis=2)
            soft = np.clip((d - 14.0) / 46.0, 0, 1)
            # Only background that is connected to the edge of the cell is
            # see-through, so navy areas *inside* an icon stay solid.
            near = Image.fromarray(((d <= 40) * 255).astype(np.uint8), "L").copy()
            for corner in ((0, 0), (side - 1, 0), (0, side - 1), (side - 1, side - 1)):
                ImageDraw.floodfill(near, corner, 128)
            outside = (np.asarray(near) == 128)
            edge = np.asarray(Image.fromarray((outside * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
            alpha = np.where(edge, soft, 1.0)
            alpha = np.where(outside, np.minimum(soft, 0.35), alpha)
            a3 = alpha[..., None]
            # remove the navy background's contribution from soft edges
            rgb = np.where(a3 > 0.02, (box - (1 - a3) * bg) / np.maximum(a3, 0.02), 0)
            rgba = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
            icons.append(Image.fromarray(rgba, "RGBA"))
    return icons


def main():
    icons = cut()
    for theme in ("Lumen", "Lumen-Dark"):
        root = os.path.join(OUT, theme)
        for (ctx, names), icon in zip(MAP, icons):
            for size in SIZES:
                d = os.path.join(root, f"{size}x{size}", ctx)
                os.makedirs(d, exist_ok=True)
                small = icon.resize((size, size), Image.LANCZOS)
                for n in names:
                    small.save(os.path.join(d, n + ".png"), optimize=False)
            for n in names:   # designed PNG replaces the drawn SVG
                svg = os.path.join(root, "scalable", ctx, n + ".svg")
                if os.path.exists(svg):
                    os.remove(svg)
        # register the sized directories in index.theme
        idx = os.path.join(root, "index.theme")
        text = open(idx).read()
        dirs = [f"{s}x{s}/{c}" for s in SIZES for c in ("apps", "devices", "places")]
        first, rest = text.split("Directories=", 1)
        line, after = rest.split("\n", 1)
        existing = [x for x in line.split(",") if x and not x.split("/")[0][0].isdigit()]
        text = first + "Directories=" + ",".join(dirs + existing) + "\n" + after
        for s in SIZES:
            for c, ctxname in (("apps", "Applications"), ("devices", "Devices"), ("places", "Places")):
                sec = f"[{s}x{s}/{c}]"
                if sec not in text:
                    text += f"\n{sec}\nSize={s}\nType=Fixed\nContext={ctxname}\n"
        open(idx, "w").write(text)
    print(f"Sliced {len(icons)} icons into {len(SIZES)} sizes")


main()
