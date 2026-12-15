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
1. **Choose your look.** Both looks change the whole desktop, including the Faith app:
   - **Windows 98 style** (the default): teal desktop, gray 3-D beveled windows with navy title bars, a **Start** button and taskbar along the bottom, and the Chicago95 icons and cursor.
   - **Mac OS X style**: Aqua glossy blue buttons, pinstripe windows with red/yellow/green gel buttons on the left, a light menu bar at the top, a glass dock that magnifies icons, and a blue Aqua-style wallpaper.
   Each look also sets matching keyboard shortcuts. Switch any time from the menu (Welcome to Lumen) or a terminal (`lumen-layout windows` or `lumen-layout mac`).
2. **Where's my…?:** a side-by-side table (Windows → Mac → Lumen) for File Explorer/Finder, Word/Pages, Task Manager, screenshots, and more.
3. **Family safety** overview.

## Themes and credits
| Look | Widgets | Window borders | Icons / cursor | License |
|---|---|---|---|---|
| Windows 98 | [Chicago95](https://github.com/grassmunk/Chicago95) | Chicago95 | Chicago95 / Chicago95 Black | GPL-3.0+ / MIT |
| Mac OS X | [Mac OS X Cheetah](https://github.com/B00merang-Project/Mac-OS-X-Cheetah) by B00merang | **Lumen-Aqua** (drawn for Lumen) | elementary-xfce / DMZ Black | GPL-3.0 |

These are retro-inspired looks, not Microsoft or Apple software. All Windows and Apple logos were removed from the bundled themes and replaced with the Lumen cross. The wallpapers, the Lumen-Aqua window borders and the Lumen-Aqua dock style are original artwork. The theme files are in `config/includes.chroot/usr/share/themes` and `.../icons`, with their license files.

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
  usr/bin/lumen-layout                    switches Windows 98 ⇄ Mac OS X look (run: lumen-layout mac)
  usr/share/themes, usr/share/icons       Chicago95, Mac OS X Cheetah, Lumen-Aqua
  usr/share/plank/themes/Lumen-Aqua       glassy dock style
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
- **Change the default look:** Windows 98 is the default. To start everyone in Mac OS X style, put `mac` in `etc/skel/.config/lumen/layout` and the Mac theme names in `etc/xdg/xfce4/xfconf/xfce-perchannel-xml/` (see `lumen-layout` for the values).
- **Faith app look:** the app follows the desktop by default. In Settings → App look you can also pick Classic, Aqua or the original Lumen cream and gold.

## Notes
- Prayers are traditional public-domain English texts. Bible verses are from the public-domain Douay-Rheims (Challoner) translation; Psalm numbers in [brackets] match modern Bibles.
- The liturgical calendar covers the seasons, Sundays, the moveable feasts, the main solemnities and feasts, a family-friendly set of memorials, and common transfers. It is a family guide, not an official Ordo, so check your diocese for local celebrations.
- The installer (Calamares) still shows Debian branding. Rebranding it is a good next step.
