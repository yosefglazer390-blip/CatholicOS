#!/bin/bash
# Builds release/lumen-update.tar.gz (+ .sha256) for in-OS updates.
# Run after tools/stamp-version.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
INC=config/includes.chroot
OUT=${1:-release}
STAGE=$(mktemp -d)
mkdir -p "$STAGE/files" "$OUT"
( cd "$INC" && find . -type f ! -path './etc/lumen/version' ! -path './var/lib/lumen-update/*' \
    ! -name '*.pyc' -print0 | cpio -0 -pdm --quiet "$STAGE/files" )
cp "$INC/var/lib/lumen-update/installed.manifest" "$STAGE/MANIFEST"
cp "$INC/etc/lumen/version" "$STAGE/VERSION"
cp config/package-lists/lumen.list.chroot "$STAGE/packages.list"
tar -C "$STAGE" -czf "$OUT/lumen-update.tar.gz" --owner=0 --group=0 files MANIFEST VERSION packages.list
( cd "$OUT" && sha256sum lumen-update.tar.gz > lumen-update.tar.gz.sha256 )
rm -r "${STAGE:?}"
ls -la "$OUT"/lumen-update.tar.gz*
