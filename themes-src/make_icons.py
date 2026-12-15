"""Generate the Lumen icon theme (original artwork, CC0).

Apps are stained-glass "jewel" tiles with an ivory symbol and a gold rim;
folders are navy with a gold tab. Anything not drawn here falls back to
Papirus (Inherits=...). Run:  python3 themes-src/make_icons.py [out_dir]
"""
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "config/includes.chroot/usr/share/icons"

JEWEL = {
    "sapphire": ("#4a74cc", "#1d356b"), "emerald": ("#35b273", "#12573a"),
    "ruby": ("#d2485a", "#741424"), "gold": ("#f0c463", "#a8740f"),
    "amethyst": ("#9a5fc8", "#4a2170"), "navy": ("#33477e", "#10172e"),
    "teal": ("#33a9bb", "#13525e"), "amber": ("#ee9a3a", "#9a4d0c"),
}
IV = "#fff8e8"     # ivory glyph
GOLD = "#e3b453"
NAVY = "#121a33"


def tile(color, glyph):
    top, bot = JEWEL[color]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>
    <linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  </defs>
  <rect x="8" y="10" width="112" height="112" rx="28" fill="#000" opacity=".22"/>
  <rect x="8" y="6" width="112" height="112" rx="28" fill="url(#g)"/>
  <path d="M8 40 Q8 6 36 6 H92 Q120 6 120 40 Q64 58 8 40Z" fill="url(#h)"/>
  <rect x="9.5" y="7.5" width="109" height="109" rx="26.5" fill="none" stroke="{GOLD}" stroke-width="3" opacity=".9"/>
  <g fill="none" stroke="{IV}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
</svg>
'''


def folder(emblem="", color=("#3a5fb0", "#1b2f61")):
    top, bot = color
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <defs>
    <linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>
  </defs>
  <path d="M10 30 Q10 22 18 22 H50 L60 32 H110 Q118 32 118 40 V100 Q118 108 110 108 H18 Q10 108 10 100Z" fill="{GOLD}"/>
  <rect x="10" y="40" width="108" height="72" rx="9" fill="#000" opacity=".2"/>
  <rect x="10" y="38" width="108" height="70" rx="9" fill="url(#f)"/>
  <rect x="10" y="38" width="108" height="3" fill="{GOLD}" opacity=".9"/>
  <g fill="none" stroke="{IV}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity=".95">{emblem}</g>
</svg>
'''


# ---- glyphs (128x128 tile; keep inside ~30..98)
G = {
    "globe": '<circle cx="64" cy="62" r="30"/><path d="M34 62 H94"/><path d="M64 32 Q48 62 64 92 Q80 62 64 32"/><path d="M40 46 H88 M40 78 H88" stroke-width="5"/>',
    "writer": '<path d="M42 30 H74 L88 44 V94 H42Z" stroke-width="6"/><path d="M52 56 H78 M52 68 H78 M52 80 H70" stroke-width="5"/>',
    "calc": '<rect x="36" y="34" width="56" height="56" rx="6" stroke-width="6"/><path d="M36 52 H92 M36 70 H92 M56 34 V90 M74 34 V90" stroke-width="5"/>',
    "impress": '<rect x="32" y="34" width="64" height="44" rx="6" stroke-width="6"/><path d="M64 78 V92 M50 94 H78"/><path d="M48 64 L58 54 L66 60 L80 46" stroke-width="5"/>',
    "office": '<path d="M42 30 H74 L88 44 V94 H42Z" stroke-width="6"/><path d="M74 30 V44 H88" stroke-width="5"/>',
    "files": '<path d="M30 44 Q30 38 36 38 H54 L60 44 H92 Q98 44 98 50 V86 Q98 92 92 92 H36 Q30 92 30 86Z"/>',
    "terminal": '<path d="M40 48 L56 62 L40 76"/><path d="M62 80 H88"/>',
    "settings": '<circle cx="64" cy="62" r="11"/><path d="M64 32 V40 M64 84 V92 M34 62 H42 M86 62 H94 M43 41 L49 47 M79 77 L85 83 M43 83 L49 77 M79 47 L85 41"/><circle cx="64" cy="62" r="22" stroke-width="5"/>',
    "software": '<path d="M38 50 H90 L84 92 H44Z"/><path d="M52 50 Q52 34 64 34 Q76 34 76 50"/><path d="M64 60 V80 M55 72 L64 81 L73 72" stroke-width="5"/>',
    "editor": '<path d="M38 88 L42 74 L78 38 L90 50 L54 86Z"/><path d="M72 44 L84 56" stroke-width="5"/><path d="M36 94 H92" stroke-width="5"/>',
    "image": '<rect x="32" y="38" width="64" height="50" rx="7"/><path d="M38 82 L56 64 L68 76 L76 68 L90 82" stroke-width="5"/><circle cx="78" cy="52" r="5" stroke-width="5"/>',
    "document": '<path d="M42 30 H74 L88 44 V94 H42Z" stroke-width="6"/><path d="M52 58 H78 M52 70 H78" stroke-width="5"/><path d="M50 82 H62" stroke-width="5"/>',
    "media": '<path d="M52 40 L88 62 L52 84Z" stroke-width="7"/>',
    "calculator": '<rect x="40" y="30" width="48" height="64" rx="7"/><path d="M48 42 H80" stroke-width="6"/><path d="M50 60 H52 M63 60 H65 M76 60 H78 M50 74 H52 M63 74 H65 M76 74 H78 M50 86 H52 M63 86 H65 M76 86 H78" stroke-width="7"/>',
    "scanner": '<path d="M32 66 H96 V86 H32Z"/><path d="M40 58 L86 40" stroke-width="5"/><path d="M42 76 H64" stroke-width="5"/>',
    "monitor": '<path d="M30 66 H48 L56 48 L68 84 L76 62 H98"/>',
    "camera": '<rect x="32" y="44" width="64" height="44" rx="8"/><path d="M50 44 L56 36 H72 L78 44" stroke-width="5"/><circle cx="64" cy="66" r="12"/>',
    "install": '<path d="M64 32 V70 M50 58 L64 72 L78 58"/><path d="M36 76 V90 H92 V76" stroke-width="6"/>',
    "volume": '<path d="M36 54 H48 L62 42 V86 L48 74 H36Z" stroke-width="6"/><path d="M74 52 Q82 64 74 76 M82 44 Q96 64 82 84" stroke-width="5"/>',
    "printer": '<path d="M44 52 V34 H84 V52"/><rect x="32" y="52" width="64" height="30" rx="6"/><path d="M44 72 H84 V94 H44Z" stroke-width="5"/>',
    "computer": '<rect x="30" y="34" width="68" height="46" rx="6"/><path d="M56 80 L52 94 H76 L72 80" stroke-width="5"/>',
    "harddisk": '<rect x="30" y="44" width="68" height="40" rx="8"/><path d="M42 70 H70" stroke-width="5"/><circle cx="84" cy="70" r="3" stroke-width="5"/>',
    "usb": '<rect x="46" y="44" width="36" height="52" rx="6"/><path d="M52 44 V30 H76 V44" stroke-width="5"/><path d="M58 36 H60 M68 36 H70" stroke-width="5"/>',
    "disc": '<circle cx="64" cy="64" r="30"/><circle cx="64" cy="64" r="8" stroke-width="5"/>',
    "network": '<circle cx="64" cy="38" r="8" stroke-width="5"/><circle cx="40" cy="88" r="8" stroke-width="5"/><circle cx="88" cy="88" r="8" stroke-width="5"/><path d="M64 46 V64 M64 64 L44 82 M64 64 L84 82" stroke-width="5"/>',
    "trash": '<path d="M40 44 H88"/><path d="M56 44 V36 H72 V44" stroke-width="5"/><path d="M46 44 L50 94 H78 L82 44" stroke-width="6"/><path d="M58 56 V82 M70 56 V82" stroke-width="5"/>',
    "trash-full": '<path d="M40 44 H88"/><path d="M56 44 V36 H72 V44" stroke-width="5"/><path d="M46 44 L50 94 H78 L82 44" stroke-width="6"/><path d="M54 60 L74 58 M56 72 L72 74" stroke-width="5"/>',
    "power": '<path d="M64 32 V62"/><path d="M48 42 Q34 56 40 74 Q48 92 64 92 Q80 92 88 74 Q94 56 80 42"/>',
}

# ---- folder emblems (inside the 10..118 x 38..108 body)
E = {
    "": "",
    "home": '<path d="M48 80 V68 L64 56 L80 68 V80 Z" stroke-width="5"/>',
    "desktop": '<rect x="46" y="56" width="36" height="24" rx="3" stroke-width="5"/><path d="M58 88 H70" stroke-width="5"/>',
    "documents": '<path d="M52 54 H70 L78 62 V90 H52Z" stroke-width="5"/>',
    "download": '<path d="M64 52 V80 M53 70 L64 81 L75 70" stroke-width="6"/>',
    "music": '<path d="M58 84 V58 L78 54 V78" stroke-width="5"/><circle cx="53" cy="84" r="5" stroke-width="5"/><circle cx="73" cy="80" r="5" stroke-width="5"/>',
    "pictures": '<rect x="46" y="56" width="36" height="28" rx="3" stroke-width="5"/><path d="M50 80 L60 70 L68 78 L78 68" stroke-width="4"/>',
    "videos": '<path d="M56 56 L78 70 L56 84Z" stroke-width="5"/>',
    "templates": '<path d="M52 54 H76 V90 H52Z" stroke-width="5" stroke-dasharray="6 5"/>',
    "public": '<circle cx="64" cy="64" r="6" stroke-width="5"/><circle cx="50" cy="82" r="5" stroke-width="4"/><circle cx="78" cy="82" r="5" stroke-width="4"/><path d="M60 70 L53 78 M68 70 L75 78" stroke-width="4"/>',
    "remote": '<circle cx="64" cy="70" r="16" stroke-width="5"/><path d="M48 70 H80 M64 54 Q56 70 64 86 Q72 70 64 54" stroke-width="4"/>',
    "faith": '<path d="M64 52 V90 M52 64 H76" stroke="#e3b453" stroke-width="6"/>',
}

APPS = {
    "globe:sapphire": ["firefox-esr", "firefox", "web-browser", "internet-web-browser", "org.mozilla.firefox"],
    "writer:sapphire": ["libreoffice-writer", "libreoffice24.8-writer", "x-office-document"],
    "calc:emerald": ["libreoffice-calc", "libreoffice24.8-calc", "x-office-spreadsheet"],
    "impress:amber": ["libreoffice-impress", "libreoffice24.8-impress", "x-office-presentation"],
    "office:navy": ["libreoffice-startcenter", "libreoffice-main", "libreoffice24.8-startcenter"],
    "files:gold": ["org.xfce.thunar", "Thunar", "thunar", "system-file-manager", "file-manager"],
    "terminal:navy": ["org.xfce.terminal", "utilities-terminal", "xfce4-terminal", "terminal"],
    "settings:teal": ["org.xfce.settings.manager", "preferences-desktop", "preferences-system", "xfce4-settings-manager", "gnome-control-center"],
    "software:ruby": ["org.gnome.Software", "gnome-software", "system-software-install", "software-store"],
    "editor:amethyst": ["org.xfce.mousepad", "accessories-text-editor", "mousepad", "text-editor"],
    "image:emerald": ["org.xfce.ristretto", "ristretto", "image-viewer", "eog"],
    "document:ruby": ["atril", "org.gnome.Atril", "document-viewer", "evince", "org.gnome.Evince"],
    "media:amber": ["vlc", "multimedia-video-player", "applications-multimedia", "org.videolan.VLC"],
    "calculator:navy": ["org.gnome.Calculator", "accessories-calculator", "gnome-calculator", "calc"],
    "scanner:teal": ["simple-scan", "org.gnome.SimpleScan", "scanner"],
    "monitor:emerald": ["org.xfce.taskmanager", "xfce4-taskmanager", "utilities-system-monitor", "gnome-system-monitor"],
    "camera:amethyst": ["org.xfce.screenshooter", "applets-screenshooter", "xfce4-screenshooter", "accessories-screenshot"],
    "install:gold": ["install-debian", "calamares", "system-installer", "debian-installer"],
    "volume:sapphire": ["multimedia-volume-control", "pavucontrol", "org.pulseaudio.pavucontrol", "audio-volume-control"],
    "printer:teal": ["system-config-printer", "printer-settings", "org.xfce.printers"],
    "power:ruby": ["system-shutdown", "system-log-out-panel"],
}
DEVICES = {
    "computer:navy": ["computer", "user-desktop-computer"],
    "harddisk:navy": ["drive-harddisk", "drive-harddisk-system", "drive-harddisk-root"],
    "usb:teal": ["drive-removable-media", "drive-removable-media-usb", "media-removable", "media-flash"],
    "disc:amethyst": ["media-optical", "drive-optical"],
    "printer:teal": ["printer", "printer-network"],
    "network:sapphire": ["network-workgroup", "network-server"],
}
PLACES = {
    "": ["folder", "inode-directory", "folder-open"],
    "home": ["user-home", "folder-home"],
    "desktop": ["user-desktop", "folder-desktop"],
    "documents": ["folder-documents"],
    "download": ["folder-download", "folder-downloads"],
    "music": ["folder-music"],
    "pictures": ["folder-pictures", "folder-images"],
    "videos": ["folder-videos", "folder-video"],
    "templates": ["folder-templates"],
    "public": ["folder-publicshare", "folder-public"],
    "remote": ["folder-remote", "folder-network"],
}
TRASH = {"trash": ["user-trash", "trash-empty"], "trash-full": ["user-trash-full", "trash-full"]}


def write(theme_dir, sub, names, svg):
    d = os.path.join(theme_dir, "scalable", sub)
    os.makedirs(d, exist_ok=True)
    for n in names:
        with open(os.path.join(d, n + ".svg"), "w") as f:
            f.write(svg)


def build(name, inherits):
    root = os.path.join(OUT, name)
    count = 0
    for spec, names in APPS.items():
        g, c = spec.split(":")
        write(root, "apps", names, tile(c, G[g])); count += len(names)
    for spec, names in DEVICES.items():
        g, c = spec.split(":")
        write(root, "devices", names, tile(c, G[g])); count += len(names)
    for emb, names in PLACES.items():
        write(root, "places", names, folder(E[emb])); count += len(names)
    write(root, "places", ["start-here"], tile("navy", '<path d="M64 32 V96 M44 52 H84" stroke="#e3b453" stroke-width="9"/>'))
    for g, names in TRASH.items():
        write(root, "places", names, tile("navy", G[g])); count += len(names)
    write(root, "mimetypes", ["inode-directory"], folder(""))
    with open(os.path.join(root, "index.theme"), "w") as f:
        f.write(f"""[Icon Theme]
Name={name}
Comment=Lumen OS stained-glass icons (falls back to {inherits.split(',')[0]})
Inherits={inherits}
Example=folder
Directories=scalable/apps,scalable/devices,scalable/places,scalable/mimetypes

[scalable/apps]
Size=64
MinSize=8
MaxSize=512
Type=Scalable
Context=Applications

[scalable/devices]
Size=64
MinSize=8
MaxSize=512
Type=Scalable
Context=Devices

[scalable/places]
Size=64
MinSize=8
MaxSize=512
Type=Scalable
Context=Places

[scalable/mimetypes]
Size=64
MinSize=8
MaxSize=512
Type=Scalable
Context=MimeTypes
""")
    print(f"{name}: {count} icons")


build("Lumen", "Papirus,Adwaita,hicolor")
build("Lumen-Dark", "Papirus-Dark,Adwaita,hicolor")
