#!/bin/bash
# Writes the build number, update source and file manifest into the image.
#   LUMEN_BUILD  build number (GitHub run number; 0 for local builds)
#   LUMEN_REPO   GitHub owner/repo that publishes updates
set -euo pipefail
cd "$(dirname "$0")/.."
INC=config/includes.chroot
BUILD="${LUMEN_BUILD:-0}"
mkdir -p "$INC/etc/lumen" "$INC/var/lib/lumen-update"
cat > "$INC/etc/lumen/version" <<VER
NAME="Lumen OS"
VERSION=1.0
BUILD=$BUILD
VER
if [ -n "${LUMEN_REPO:-}" ]; then
  sed -i "s#^REPO=.*#REPO=$LUMEN_REPO#" "$INC/etc/lumen/update.conf"
fi
# Manifest of every file Lumen installs (the updater compares against it)
( cd "$INC" && find . -type f ! -path './etc/lumen/version' ! -path './var/lib/lumen-update/*' \
    ! -name '*.pyc' -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum ) \
  > "$INC/var/lib/lumen-update/installed.manifest"
echo "Stamped build $BUILD ($(wc -l < "$INC/var/lib/lumen-update/installed.manifest") files)"
