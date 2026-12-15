# Lumen OS

A simple, family-friendly Catholic desktop for homes, schools and parishes, built on **Debian 13 "trixie"** with the light, fast **XFCE** desktop. It is designed for people switching from **Windows or Mac**.

## What's inside

**Lumen Faith**: one app with everything in it. It is also pinned to the menu and desktop.

| Page | What it does |
|---|---|
| ☀ Today | Greeting, liturgical season and color, today's feast, Verse of the Day, today's Rosary mysteries, quick prayers |
| 📅 Calendar | Any date shows its season, color, feast or memorial, and whether it is a holy day of obligation. Also shows upcoming feasts. Works offline for any year, with US (USCCB) or Universal calendar |
| 🙏 Prayers | 18 traditional prayers: the basics, daily prayers, and Marian prayers including the Angelus, Memorare and Hail Holy Queen |
| 📿 Rosary | Bead-by-bead guided Rosary. Uses today's mysteries automatically and shows a bead progress bar. Space bar or arrow keys move forward |
| 📖 Bible Verses | 46 Douay-Rheims verses, each with a one-line, kid-friendly thought. Verse of the Day, topics, search, and "Surprise me" |
| ✏ Journal | Prayer intentions (mark them "answered"), thanksgivings and reflections. Saved only on this computer |

The Faith menu also has separate shortcuts that open straight to the Rosary, Prayers, Calendar, Bible Verses and Journal.

**Desktop widgets**: translucent navy-and-gold panels on the desktop. **Verse of the Day** has an "Another verse" button. **Today in the Church** shows the season and color, today's feast, holy days of obligation, and a countdown to the next big feast. **Today's Rosary** shows today's mysteries and a Pray button. Drag a widget to move it (it remembers the spot), right-click it to hide it, or open **Desktop Widgets** in the menu to choose which to show.

**Learning Games**: kid-friendly games on the desktop and in the menu. Pick **Little Ones (4–6)**, **Kids (7–9)** or **Big Kids (10–13)**:

| Game | What kids practice |
|---|---|
| 📖 Bible & Saints Quiz | 42 questions about Jesus, Mary, the Bible, the sacraments and the saints, each with a "did you know?" note |
| 🃏 Memory Match | Memory and focus, using Catholic symbols (dove, lamb, candle, rosary…) |
| 🌷 Math Garden | Adding and subtracting up to multiplying and dividing. Each right answer grows a flower |
| 🔤 Word Builder | Spelling faith words (ARK, ANGEL, EUCHARIST…) from scrambled letters |
| 🔢 Put It in Order | Sequencing the Christmas story, Holy Week, the Sign of the Cross, the Church year, the Gospels, the mysteries of the Rosary, and the days of Creation |
| 🎒 More Learning Apps | Tux Paint and TuxMath built in. GCompris, Tux Typing, Potato Guy, KHangMan, KGeography, KTurtle and Stellarium install with one click and a parent's password |

Kids earn ⭐ stars, and **🔊 Read to me** reads questions aloud for children who can't read yet. Parents can only install apps on the approved list in `/etc/lumen/installable-apps`.

**Welcome to Lumen**: runs at first login (and is always in the menu).
1. **Choose your layout and colors.** Everything uses Lumen's own **stained-glass look**: deep navy title bars with a thin gold line, warm ivory windows, gold main buttons, and ruby, sapphire and emerald accents. The wallpaper is a glowing stained-glass window with rays of colored light.
   - **Taskbar (like Windows)**, the default: a navy taskbar along the bottom with a gold **Start** menu, and window buttons on the top right.
   - **Menu bar & dock (like a Mac)**: a navy menu bar on top, a navy-glass dock with a gold edge at the bottom, and window buttons on the top left.
   - **☀ Light or 🌙 Dark** for either layout.
   - **Effects**: Automatic, ✨ Full, or ⚡ Fast for older computers.
   Each look also sets matching keyboard shortcuts. Switch any time from the menu (Welcome to Lumen) or a terminal (`lumen-layout windows` or `lumen-layout mac`).
2. **Where's my…?:** a side-by-side table (Windows → Mac → Lumen) for File Explorer/Finder, Word/Pages, Task Manager, screenshots, and more.
3. **Family safety** overview.

## The Lumen look

| Part | What it is | Where it lives |
|---|---|---|
| Controls (buttons, menus, lists) | **Lumen** and **Lumen-Dark** GTK themes, made from GNOME's Adwaita sources (LGPL-2.1+) recolored in the stained-glass palette | `themes-src/lumen-gtk` (edit `_colors.scss` / `_lumen.scss`, then run `tools/build-theme.sh`) |
| Window frames | Navy title bar, gold line, ruby close button (original) | `themes-src/make_xfwm.py` |
| Wallpaper | **Stained-glass window** with rays of colored light (default, light and dark) | `usr/share/backgrounds/lumen/lumen-stained-glass.jpg` |
| Extra wallpapers | Lighter and darker drawn variants, selectable in Desktop settings | `themes-src/make_wallpaper.py` |
| Dock | Navy glass with a gold edge (original) | `usr/share/plank/themes/Lumen` |
| Visual effects | **Full**: smooth open/close animations, rounded window corners, frosted-glass blur behind widgets and notifications, soft shadows (picom 12). **Fast**: lighter effects from Xfce's own window manager. **Automatic** picks Fast on computers or VMs without real graphics acceleration. If picom ever fails to start, Lumen falls back to Fast. | `usr/share/lumen/picom.conf`, `usr/bin/lumen-effects` (`lumen-effects full|fast|auto`) |
| Boot screen | Gold medallion with the cross on deep navy, with a spinner | `usr/share/plymouth/themes/lumen` (set up by `usr/share/lumen/post-update.sh`) |
| Icons | **Lumen** / **Lumen-Dark** icon themes: 32 designed stained-glass icons (Bible document viewer, globe browser, crossed-keys settings, church Home folder, ichthys hard drive…), plus drawn icons for the rest, falling back to Papirus | `themes-src/icons/lumen-icon-sheet.jpg` (sliced by `slice_icon_sheet.py`) and `make_icons.py` |
| Desktop widgets | Verse of the Day, Today in the Church (season, feast, holy days, countdown to the next big feast), and Today's Rosary | `usr/share/lumen/lumen_faith/widgets.py` |

Computers that had the old Windows 98 or Mac OS X look switch to the new look automatically after updating (at their next login).

## Made for switchers
- **Windows-style by default.** The ⊞/⌘ key opens the Start menu. Win+E opens Files, Win+L locks, Win+D shows the desktop, Ctrl+Shift+Esc opens Task Manager, Win+Shift+S takes a screenshot, and Win+arrows snap windows.
- **Mac mode adds** ⌘+Space (search), ⌘+Shift+3 and ⌘+Shift+4 (screenshots), ⌘+Q (quit window) and ⌘+M (minimize). *Copy and paste still use Ctrl rather than ⌘.* The Welcome guide explains this.
- **Office files just work.** LibreOffice saves as .docx, .xlsx and .pptx by default with no "keep format?" nagging. Carlito and Caladea fonts make Calibri and Cambria documents lay out the same.
- **USB drives from Windows and Mac** work (exFAT, NTFS, FAT, HFS+). ZIP, 7z and RAR files open.
- Familiar apps: Firefox, LibreOffice, VLC, a calculator, a scanner app, printers (`printer-driver-all`), and a "Software" app store with Flathub.

## Family & school safety
- **Every app on the computer** uses the **CleanBrowsing Family Filter** (`/etc/NetworkManager/conf.d/90-lumen-family-dns.conf`). It blocks adult and harmful sites, blocks VPN/proxy bypass sites, and forces Safe Search on Google, Bing and YouTube.
- **Firefox** has the same filter locked in through DNS-over-HTTPS, so it can't be bypassed there. It also uses DuckDuckGo with Safe Search, opens to the USCCB daily readings, has Catholic bookmarks on the toolbar, and has telemetry off.
- **Automatic security updates** (unattended-upgrades).
- **Education apps:** GCompris, Tux Paint, TuxMath, KTurtle.

> **Schools with their own filter or internal servers:** delete `90-lumen-family-dns.conf` and remove the `DNSOverHTTPS` block from `config/includes.chroot/usr/lib/firefox-esr/distribution/policies.json` before building. Otherwise the global DNS setting will override your network's DNS.

## Download

The ready-to-use ISO is on this repository's **[Releases](../../releases/latest)** page. GitHub builds it automatically every time the project changes. Write it to a USB stick (8 GB or larger) with [balenaEtcher](https://etcher.balena.io/) or [Rufus](https://rufus.ie/), then boot from it.

## Keeping the download small

The ISO is trimmed to fit GitHub's 2 GB-per-file limit:
- **Compressed system image** (xz).
- **Hardware drivers are installed once** inside the system (Wi-Fi, graphics, sound) rather than also stored as a second copy on the disc.
- **Only the core Noto fonts**, not the 500 MB of Chinese, Japanese and Korean fonts. Install `fonts-noto-cjk` from Software if needed.
- **Driverless printing** plus HP and Gutenprint drivers, instead of every printer driver.
- **No manuals or extra documentation, and only English and Spanish translations.** This also applies to programs installed later (see `/etc/dpkg/dpkg.cfg.d/01-lumen-slim`).
- **GCompris and KTurtle** are a click away in Software, not built in. Add them back to `config/package-lists/lumen.list.chroot` if size isn't a concern.

If a build still comes out over 2 GB, the release splits it into parts with joining instructions. GitHub keeps the newest 3 releases and deletes older ones automatically.

## Updates

Updates and the ISO are **separate**. You don't need to build an ISO to ship an update.

| | What it is | When GitHub makes it |
|---|---|---|
| **Update** | A small file (~7 MB) with the newest Lumen apps, prayers, themes, settings and package list, published to the rolling [**updates**](../../releases/tag/updates) release | **Automatically, within about a minute of every change** to `config/includes.chroot`, `config/package-lists`, `tools` or `CHANGES.md` |
| **ISO** | The full installer download | **Only when you ask** (Actions → **Build Lumen OS ISO** → **Run workflow**), plus a weekly rebuild for fresh security fixes (delete the `schedule` lines in `.github/workflows/build-iso.yml` to stop that) |

The update number is the project's commit count, so every new commit means a higher number. A freshly installed ISO already knows which update it contains and won't download it again.

**Writing "What's new":** add a `CHANGES.md` whose top section describes the latest changes, for example:
```markdown
# Lumen OS changes
## Update 12
- New: Divine Mercy Chaplet in Prayers
- Fixed: the Rosary counter skipped a bead
```
Without it, the notes are the recent commit titles.

**On a computer running Lumen OS:** **Lumen Updater** (in the menu) installs the newest update, and Debian security/program updates if ticked. A notification appears shortly after login when an update is waiting. Debian security updates also install automatically every day.

Updating needs an administrator password, so children's accounts can't change the system. If an administrator has edited one of Lumen's settings files in `/etc` (for example, turning off the family filter), the updater keeps their version and saves the new one as `*.lumen-new`.

Computers check `update.json` with an ordinary download rather than the GitHub API, so a whole school behind one internet connection won't hit GitHub's API limits. Settings are in `/etc/lumen/update.conf` (`REPO=`, or `URL=` for a local mirror). From a terminal, run `lumen-update check` or `sudo lumen-update apply --system`.

## Building the ISO yourself

You need a **Debian 13** machine or VM (Ubuntu hosts usually fail with live-build). Plan for about 15 GB of free disk space and a good internet connection.

```bash
sudo ./build.sh
```

This produces `lumen-os-1.0-amd64.iso` (aimed at under 2 GB so GitHub can host it as one file). The first build takes roughly 30–60 minutes. Write the ISO to a USB stick with **balenaEtcher** or **Rufus**, boot from it, try it live, then click **Install Debian** (Calamares) on the desktop. The installer can set up Lumen alongside Windows.

**Try it in a VM first:** GNOME Boxes, VirtualBox or UTM (on Intel Macs) with 4 GB RAM and a 25 GB disk.

### VirtualBox
1. **New** → name it *Lumen*, choose the ISO, and **tick "Skip Unattended Installation"**. Unattended install only works with Debian's text installer and breaks this live disc. ISOs from 2026-12-15 onward no longer trigger it, but ticking the box is harmless.
2. Type **Linux**, version **Debian (64-bit)**.
3. **4096 MB** memory, **2** processors, and a 25 GB disk.
4. In **Settings → Display**, set Graphics Controller to **VMSVGA** and Video Memory to **128 MB**.
5. Start it, and pick **Live system** in the boot menu. The first boot can take a minute. To install, double-click **Install Debian** on the desktop.

### Hardware notes
- Works on most PCs from about 2012 onward (64-bit, 4 GB RAM recommended, 2 GB minimum).
- **Intel Macs** can boot it (hold ⌥ Option at startup). **Apple Silicon Macs (M1 and newer) can't run this ISO**, because it is built for x86-64 PCs.

## Project layout
```
build.sh                                  one-command build
auto/config                               live-build settings (trixie, amd64, ISO name, live user "lumen")
config/package-lists/lumen.list.chroot    every package in the image
config/hooks/normal/9000-lumen-setup...   branding, wallpaper, Firefox policies, Flathub
config/includes.chroot/                   files copied into the OS as-is
  usr/share/lumen/lumen_faith/            the Python/GTK apps (app.py, welcome.py, liturgy.py, …)
  usr/bin/lumen-faith | lumen-welcome     app launchers
  usr/bin/lumen-layout                    switches layout and colors (run: lumen-layout mac dark)
  usr/share/themes                        Lumen and Lumen-Dark (built from themes-src/)
  usr/share/plank/themes/Lumen            dock style
themes-src/                               theme sources and artwork generators
  etc/xdg/xfce4/...                       default theme, panel, shortcuts
  etc/NetworkManager/conf.d/...           family DNS filter
  usr/lib/firefox-esr/distribution/...    Firefox policies
  usr/lib/libreoffice/share/registry/...  Office-format defaults
```

## Customizing
- **Run the Faith app without building the OS** on any Linux with GTK 3: `cd config/includes.chroot/usr/share/lumen && python3 -c "from lumen_faith.app import main; main()"`
- **Add verses:** edit `verses.py` (reference, topic, text, kid-friendly thought).
- **Add prayers:** edit `prayers.py`.
- **Add local feasts** (your parish patron, for example): add them to `FIXED` in `liturgy.py`.
- **Change the default layout or colors:** put `mac` in `etc/skel/.config/lumen/layout` and/or `dark` in `etc/skel/.config/lumen/shade`.
- **Change the colors:** edit `themes-src/lumen-gtk/_colors.scss` and `_lumen.scss`, then run `tools/build-theme.sh` (needs `sassc` and `python3-cairo`).
- **Faith app look:** follows the desktop's light/dark choice by default. Settings → App look can force Light or Dark.

## Notes
- Prayers are traditional public-domain English texts. Bible verses are from the public-domain Douay-Rheims (Challoner) translation; Psalm numbers in [brackets] match modern Bibles.
- The liturgical calendar covers the seasons, Sundays, the moveable feasts, the main solemnities and feasts, a family-friendly set of memorials, and common transfers. It is a family guide, not an official Ordo, so check your diocese for local celebrations.
- The installer (Calamares) still shows Debian branding. Rebranding it is a good next step.
