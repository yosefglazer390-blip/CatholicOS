"""Lumen Updater — friendly front end for /usr/sbin/lumen-update."""
import json
import os
import shutil
import subprocess
import sys
import threading

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk  # noqa: E402

from .app import button, card, css_for, label, page_box, scrolled  # noqa: E402

TOOL = os.environ.get("LUMEN_UPDATE_TOOL", "/usr/sbin/lumen-update")


def run_check():
    try:
        out = subprocess.run([TOOL, "check", "--json"], capture_output=True, text=True, timeout=60)
        return json.loads(out.stdout.strip().splitlines()[-1])
    except Exception as e:  # tool missing, offline, bad JSON…
        return {"ok": False, "error": str(e), "current": 0}


def clean_notes(md):
    """Plain-text release notes: drop download/USB sections and Markdown marks."""
    out = []
    for i, line in enumerate(md.replace("\r", "").splitlines()):
        if line.startswith("### ") and i > 0:
            break                      # later sections are about downloading the ISO
        line = line.lstrip("#").strip().replace("**", "").replace("`", "")
        if line.startswith(("- ", "* ")):
            line = "•  " + line[2:]
        out.append(line)
    return "\n".join(out).strip()


class UpdaterWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Lumen Updater")
        self.set_default_size(760, 600)
        self.set_icon_name("lumen-updater")
        box = page_box()
        box.pack_start(label("Lumen Updater", "title"), False, False, 0)
        self.status = label("Checking for updates…", "big")
        box.pack_start(self.status, False, False, 0)
        self.detail = label("", "subtitle")
        box.pack_start(self.detail, False, False, 0)

        notes = card("What's new")
        self.notes = label("", selectable=True)
        notes.pack_start(self.notes, False, False, 0)
        box.pack_start(scrolled(notes), True, True, 0)

        self.system_check = Gtk.CheckButton(label="Also install Debian security and program updates (recommended)")
        self.system_check.set_active(True)
        box.pack_start(self.system_check, False, False, 0)

        self.bar = Gtk.ProgressBar(show_text=True)
        self.bar.set_no_show_all(True)
        box.pack_start(self.bar, False, False, 0)
        self.log_lbl = label("", "subtitle", selectable=True)
        box.pack_start(self.log_lbl, False, False, 0)

        row = Gtk.Box(spacing=12)
        self.check_btn = button("Check again", self.check)
        self.update_btn = button("Update now", self.update, True)
        self.update_btn.set_sensitive(False)
        row.pack_start(self.check_btn, False, False, 0)
        row.pack_end(self.update_btn, False, False, 0)
        box.pack_start(row, False, False, 0)
        self.add(box)
        self.show_all()
        self.info = {}
        self.check()

    # ---------------------------------------------------------- checking
    def check(self):
        self.status.set_text("Checking for updates…")
        self.update_btn.set_sensitive(False)
        threading.Thread(target=lambda: GLib.idle_add(self.show_check, run_check()), daemon=True).start()

    def show_check(self, info):
        self.info = info
        cur = info.get("current", 0)
        if not info.get("ok"):
            self.status.set_text("Couldn't reach the update server.")
            self.detail.set_text("Check that you're connected to the internet, then press Check again.\n"
                                 f"(Installed: build {cur})")
            self.notes.set_text("")
            self.update_btn.set_label("Install Debian updates")
            self.update_btn.set_sensitive(True)
            return False
        if info.get("available"):
            self.status.set_text(f"✨ A new version of Lumen OS is ready: build {info['latest']}")
            self.update_btn.set_label("Update now")
        else:
            self.status.set_text("✔ Lumen OS is up to date.")
            self.update_btn.set_label("Install Debian updates")
        self.detail.set_text(f"Installed: build {cur}     Newest on GitHub: build {info.get('latest', '?')}")
        self.notes.set_text(clean_notes(info.get("notes", "")) or "No release notes.")
        self.update_btn.set_sensitive(True)
        return False

    # ---------------------------------------------------------- updating
    def update(self):
        args = ["pkexec", TOOL, "apply"]
        if self.system_check.get_active():
            args.append("--system")
        if not shutil.which("pkexec") or os.environ.get("LUMEN_UPDATE_TOOL"):
            args = args[1:]  # testing without pkexec
        self.update_btn.set_sensitive(False)
        self.check_btn.set_sensitive(False)
        self.bar.show()
        self.bar.set_fraction(0)
        self.bar.set_text("Starting… (you may be asked for your password)")
        self.lines = []
        proc = Gio.Subprocess.new(args, Gio.SubprocessFlags.STDOUT_PIPE | Gio.SubprocessFlags.STDERR_MERGE)
        stream = Gio.DataInputStream.new(proc.get_stdout_pipe())
        self.read_line(stream, proc)

    def read_line(self, stream, proc):
        stream.read_line_async(GLib.PRIORITY_DEFAULT, None, self.on_line, proc)

    def on_line(self, stream, res, proc):
        line, _len = stream.read_line_finish_utf8(res)
        if line is None:
            proc.wait_async(None, self.on_done)
            return
        if line.startswith("PROGRESS "):
            parts = line.split(" ", 2)
            self.bar.set_fraction(int(parts[1]) / 100)
            self.bar.set_text(parts[2] if len(parts) > 2 else "")
        elif line.strip():
            self.lines.append(line)
            self.log_lbl.set_text("\n".join(self.lines[-4:]))
        self.read_line(stream, proc)

    def on_done(self, proc, res):
        proc.wait_finish(res)
        code = proc.get_exit_status()
        self.check_btn.set_sensitive(True)
        if code == 0:
            self.bar.set_fraction(1)
            self.bar.set_text("Done!")
            self.status.set_text("✔ Update installed. Log out and back in to see every change.")
        elif code in (126, 127):
            self.bar.set_text("Cancelled")
            self.status.set_text("The update was cancelled (an administrator password is needed).")
            self.update_btn.set_sensitive(True)
        else:
            self.bar.set_text("Something went wrong")
            self.status.set_text("The update didn't finish. Nothing important was changed; please try again later.")
            self.update_btn.set_sensitive(True)


class UpdaterApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.lumenos.Updater")

    def do_activate(self):
        win = self.get_active_window()
        if win:
            win.present()
            return
        self.provider = Gtk.CssProvider()
        self.provider.load_from_data(css_for("auto"))
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.provider,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        UpdaterWindow(self)


def notify():
    """Run at login: show a notification if a newer Lumen build exists."""
    info = run_check()
    if not (info.get("ok") and info.get("available")):
        return 0
    if not shutil.which("notify-send"):
        return 0
    r = subprocess.run(["notify-send", "--app-name=Lumen Updater", "--icon=lumen-updater",
                        "--action=open=Update now", "--wait",
                        f"Lumen OS build {info['latest']} is available",
                        "New prayers, fixes and improvements are ready to install."],
                       capture_output=True, text=True)
    if r.stdout.strip() == "open":
        subprocess.Popen(["lumen-updater"])
    return 0


def main(argv=None):
    argv = argv or sys.argv
    if "--notify" in argv:
        return notify()
    return UpdaterApp().run([argv[0]])
