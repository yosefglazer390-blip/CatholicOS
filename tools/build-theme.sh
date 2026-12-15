#!/bin/bash
# Compile the Lumen GTK 3 theme (light + dark) from themes-src/lumen-gtk.
# Needs: sassc   (sudo apt install sassc)
set -euo pipefail
cd "$(dirname "$0")/.."
SRC=themes-src/lumen-gtk
OUT=config/includes.chroot/usr/share/themes
for v in light dark; do
  name=Lumen; scss=gtk-contained.scss
  [ $v = dark ] && name=Lumen-Dark && scss=gtk-contained-dark.scss
  mkdir -p "$OUT/$name/gtk-3.0"
  sassc -M -t compact "$SRC/$scss" "$OUT/$name/gtk-3.0/gtk.css"
  rm -rf "$OUT/$name/gtk-3.0/assets"; cp -r "$SRC/assets" "$OUT/$name/gtk-3.0/assets"
  cat > "$OUT/$name/index.theme" <<IDX
[Desktop Entry]
Type=X-GNOME-Metatheme
Name=$name
Comment=Lumen OS stained-glass theme ($v)

[X-GNOME-Metatheme]
GtkTheme=$name
MetacityTheme=$name
IconTheme=$( [ $v = dark ] && echo Lumen-Dark || echo Lumen )
IDX
  mkdir -p "$OUT/$name/xfce-notify-4.0"
  cat > "$OUT/$name/xfce-notify-4.0/gtk.css" <<'NOTE'
#XfceNotifyWindow { background-color: #121a33; border: 1px solid #c9962c; border-radius: 10px; }
#XfceNotifyWindow label { color: #f3ead2; }
#XfceNotifyWindow label#summary { font-weight: bold; }
#XfceNotifyWindow button { color: #2a1c00; background-image: none; background-color: #d9a63e; border: none; border-radius: 6px; }
#XfceNotifyWindow progressbar progress { background-color: #d9a63e; }
NOTE
  # same window frame for both shades
  if [ $v = dark ]; then rm -rf "$OUT/$name/xfwm4"; fi
  echo "Built $name"
done

# Window frames and wallpapers are drawn by scripts (need python3-cairo)
python3 themes-src/make_xfwm.py config/includes.chroot/usr/share/themes/Lumen/xfwm4
python3 themes-src/make_wallpaper.py config/includes.chroot/usr/share/backgrounds/lumen
python3 themes-src/make_icons.py config/includes.chroot/usr/share/icons
python3 themes-src/slice_icon_sheet.py config/includes.chroot/usr/share/icons
