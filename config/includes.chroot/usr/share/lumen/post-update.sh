#!/bin/sh
# Lumen OS system tweaks. Safe to run again and again: it runs while the
# ISO is built and after every Lumen update (lumen-update runs it as root).
set -u

# --- Boot screen: Lumen medallion on navy, based on Debian's spinner theme
T=/usr/share/plymouth/themes
if [ -f "$T/spinner/spinner.plymouth" ] && [ -f "$T/lumen/watermark.png" ]; then
  for f in "$T"/spinner/*.png; do
    b=$(basename "$f"); [ "$b" = watermark.png ] || cp -f "$f" "$T/lumen/$b"
  done
  sed -e '/^Name\[/d' -e 's/^Name=.*/Name=Lumen/' \
      -e 's/^Description=.*/Description=Lumen OS boot screen/' \
      -e "s#^ImageDir=.*#ImageDir=$T/lumen#" \
      -e 's/^BackgroundStartColor=.*/BackgroundStartColor=0x18234a/' \
      -e 's/^BackgroundEndColor=.*/BackgroundEndColor=0x070b18/' \
      -e 's/^WatermarkVerticalAlignment=.*/WatermarkVerticalAlignment=.40/' \
      -e 's/^VerticalAlignment=.*/VerticalAlignment=.74/' \
      -e 's/^ProgressBarForegroundColor=.*/ProgressBarForegroundColor=0xe3b453/' \
      "$T/spinner/spinner.plymouth" > "$T/lumen/lumen.plymouth"
  if [ "$(plymouth-set-default-theme 2>/dev/null)" != lumen ]; then
    plymouth-set-default-theme lumen 2>/dev/null && update-initramfs -u >/dev/null 2>&1
  fi
fi

# --- The installer shortcut says "Install Lumen OS" instead of "Install Debian"
for f in /usr/share/applications/install-debian.desktop /usr/share/applications/calamares-install-debian.desktop; do
  if [ -f "$f" ]; then
    sed -i -e 's/^Name=.*/Name=Install Lumen OS/' -e '/^Name\[/d' \
           -e 's/^Comment=.*/Comment=Install Lumen OS on this computer/' -e '/^Comment\[/d' "$f"
  fi
done

# --- Icon caches for Lumen's icon themes
for t in hicolor Lumen Lumen-Dark; do
  [ -d "/usr/share/icons/$t" ] && gtk-update-icon-cache -q -f "/usr/share/icons/$t" 2>/dev/null
done
exit 0
