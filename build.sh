#!/bin/bash
# Build the Lumen OS live/installer ISO.
# Run on Debian 13 (or a Debian 13 VM / container with --privileged), as root:
#   sudo ./build.sh
set -euo pipefail
cd "$(dirname "$0")"

if [ "$(id -u)" -ne 0 ]; then
  echo "Please run as root:  sudo ./build.sh" >&2
  exit 1
fi
if ! grep -q 'VERSION_CODENAME=trixie' /etc/os-release 2>/dev/null; then
  echo "Warning: this is tested on Debian 13 (trixie). Other hosts may fail." >&2
fi

apt-get update
apt-get install -y live-build debootstrap squashfs-tools xorriso \
                   isolinux syslinux-common grub-efi-amd64-bin grub-pc-bin mtools

# Executable bits can be lost when the project is copied around
chmod +x auto/* tools/*.sh config/hooks/normal/*.hook.chroot \
         config/includes.chroot/usr/bin/* config/includes.chroot/usr/sbin/*

# Build number, update source and file manifest (used by the in-OS updater)
apt-get install -y cpio
./tools/stamp-version.sh

lb clean --purge || true
lb config
lb build

ISO=$(ls -1t *.iso 2>/dev/null | head -1 || true)
if [ -n "$ISO" ]; then
  mv "$ISO" lumen-os-1.0-amd64.iso
  echo
  echo "Done!  ->  $(pwd)/lumen-os-1.0-amd64.iso"
  echo "Write it to a USB stick with balenaEtcher, Rufus, or:"
  echo "  sudo dd if=lumen-os-1.0-amd64.iso of=/dev/sdX bs=4M status=progress oflag=sync"
else
  echo "Build finished but no ISO was found — check build.log" >&2
  exit 1
fi
