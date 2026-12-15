"""Welcome to Lumen — first-login guide for people coming from Windows or Mac."""
import os
import subprocess
import sys

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk  # noqa: E402

from .app import button, card, css_for, label, page_box, scrolled  # noqa: E402

STATE_DIR = os.path.join(GLib.get_user_config_dir(), "lumen")
DONE_FLAG = os.path.join(STATE_DIR, "welcome-done")
LAYOUT_FILE = os.path.join(STATE_DIR, "layout")

EXTRA_CSS = b"""
.choice { background-color: #ffffff; padding: 16px; border: 3px solid #d0d0d0; }
.choice.selected { border-color: #2a6bd4; background-color: #eef4ff; }
.step-dot { color: #6f6f6f; font-size: 14px; }
.step-dot.on { color: #000000; font-weight: bold; }
.table-head { font-weight: bold; color: #8a6d1e; font-size: 13px; }
.table-cell { font-size: 15px; }
"""

WHERE_IS = [
    # (what you want, Windows name, Mac name, Lumen name)
    ("Open apps", "Start menu", "Launchpad / Spotlight", "Start menu  (press the ⊞ / ⌘ key)"),
    ("Your files", "File Explorer", "Finder", "Files  (⊞ / ⌘ + E)"),
    ("Browse the web", "Edge or Chrome", "Safari or Chrome", "Firefox (family-safe)"),
    ("Write documents", "Microsoft Word", "Pages / Word", "LibreOffice Writer — opens & saves .docx"),
    ("Spreadsheets", "Microsoft Excel", "Numbers / Excel", "LibreOffice Calc — opens & saves .xlsx"),
    ("Presentations", "PowerPoint", "Keynote / PowerPoint", "LibreOffice Impress — opens & saves .pptx"),
    ("Change settings", "Settings / Control Panel", "System Settings", "Settings  (in the Start menu)"),
    ("Install apps", "Microsoft Store", "App Store", "Software  (in the Start menu)"),
    ("Close a frozen app", "Ctrl + Shift + Esc", "⌘ + Option + Esc", "Ctrl + Shift + Esc  (Task Manager)"),
    ("Take a screenshot", "Win + Shift + S", "⌘ + Shift + 4", "Win/⌘ + Shift + S, or the PrtSc key"),
    ("Copy & paste", "Ctrl + C / Ctrl + V", "⌘ + C / ⌘ + V", "Ctrl + C / Ctrl + V  (Mac users: Ctrl, not ⌘)"),
    ("Photos & PDFs", "Photos / Edge", "Preview", "Image Viewer and Document Viewer"),
    ("Music & videos", "Media Player", "QuickTime / Music", "VLC Media Player"),
    ("Deleted files", "Recycle Bin", "Trash", "Trash  (on the desktop)"),
    ("Lock the screen", "Win + L", "Ctrl + ⌘ + Q", "Win/⌘ + L"),
    ("Show the desktop", "Win + D", "F11 / Mission Control", "Win/⌘ + D"),
    ("Pray & read Scripture", "—", "—", "Lumen Faith  (pinned to your menu)"),
]


class LayoutPreview(Gtk.DrawingArea):
    def __init__(self, mode):
        super().__init__()
        self.mode = mode
        self.set_size_request(300, 180)
        self.connect("draw", self.draw)

    def draw(self, w, cr):
        W, H = w.get_allocated_width(), w.get_allocated_height()
        if self.mode == "windows":
            self.draw_classic(cr, W, H)
        else:
            self.draw_aqua(cr, W, H)

    @staticmethod
    def bevel(cr, x, y, w, h, raised=True):
        light, dark = ((1, 1, 1), (0.5, 0.5, 0.5)) if raised else ((0.5, 0.5, 0.5), (1, 1, 1))
        cr.set_source_rgb(0.75, 0.75, 0.75); cr.rectangle(x, y, w, h); cr.fill()
        cr.set_source_rgb(*light); cr.rectangle(x, y, w, 1); cr.rectangle(x, y, 1, h); cr.fill()
        cr.set_source_rgb(*dark); cr.rectangle(x, y + h - 1, w, 1); cr.rectangle(x + w - 1, y, 1, h); cr.fill()

    def draw_classic(self, cr, W, H):
        cr.set_source_rgb(0, 0.5, 0.5); cr.rectangle(0, 0, W, H); cr.fill()          # teal desktop
        for i, yy in enumerate((14, 52)):                                               # desktop icons
            cr.set_source_rgb(0.9, 0.9, 0.9); cr.rectangle(14, yy, 18, 14); cr.fill()
            cr.set_source_rgb(1, 1, 1); cr.rectangle(10, yy + 18, 26, 4); cr.fill()
        x, y, ww, hh = W * 0.22, H * 0.12, W * 0.62, H * 0.6                          # window
        self.bevel(cr, x, y, ww, hh)
        g = __import__("cairo").LinearGradient(x, 0, x + ww, 0)
        g.add_color_stop_rgb(0, 0, 0, 0.5); g.add_color_stop_rgb(1, 0.06, 0.52, 0.82)
        cr.set_source(g); cr.rectangle(x + 3, y + 3, ww - 6, 14); cr.fill()            # navy title bar
        for i in range(3):
            self.bevel(cr, x + ww - 18 - i * 14, y + 5, 12, 10)
        cr.set_source_rgb(1, 1, 1); cr.rectangle(x + 6, y + 22, ww - 12, hh - 28); cr.fill()
        self.bevel(cr, 0, H - 24, W, 24)                                                # taskbar
        self.bevel(cr, 3, H - 21, 54, 18)                                               # Start button
        cr.set_source_rgb(0.79, 0.64, 0.29); cr.rectangle(8, H - 18, 3, 12); cr.rectangle(5, H - 15, 9, 3); cr.fill()
        cr.set_source_rgb(0, 0, 0); cr.select_font_face("Sans", 0, 1); cr.set_font_size(11)
        cr.move_to(19, H - 8); cr.show_text("Start")
        self.bevel(cr, 62, H - 21, 80, 18, raised=False)
        self.bevel(cr, W - 58, H - 21, 54, 18, raised=False)

    def draw_aqua(self, cr, W, H):
        import cairo
        g = cairo.LinearGradient(0, 0, W * 0.3, H)
        g.add_color_stop_rgb(0, 0.36, 0.64, 0.94); g.add_color_stop_rgb(1, 0.05, 0.2, 0.55)
        cr.set_source(g); cr.rectangle(0, 0, W, H); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.95); cr.rectangle(0, 0, W, 14); cr.fill()      # menu bar
        cr.set_source_rgb(0.79, 0.64, 0.29); cr.rectangle(11, 3, 2, 8); cr.rectangle(9, 5, 6, 2); cr.fill()
        x, y, ww, hh = W * 0.2, H * 0.16, W * 0.6, H * 0.56                          # window
        cr.set_source_rgba(0, 0, 0, 0.25); cr.rectangle(x + 2, y + 4, ww, hh); cr.fill()
        cr.set_source_rgb(0.93, 0.93, 0.93); cr.rectangle(x, y, ww, hh); cr.fill()
        for yy in range(int(y), int(y + 16), 2):                                        # pinstripes
            cr.set_source_rgb(0.85, 0.85, 0.85); cr.rectangle(x, yy, ww, 1); cr.fill()
        for i, col in enumerate([(0.88, 0.22, 0.2), (0.96, 0.72, 0.12), (0.3, 0.72, 0.22)]):
            cr.set_source_rgb(*col); cr.arc(x + 10 + i * 12, y + 8, 4.5, 0, 6.283); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.7); cr.arc(x + 10 + i * 12, y + 6.5, 2, 0, 6.283); cr.fill()
        cr.set_source_rgb(1, 1, 1); cr.rectangle(x + 4, y + 18, ww - 8, hh - 22); cr.fill()
        dw = W * 0.58; dx = (W - dw) / 2                                                # glass dock
        cr.set_source_rgba(1, 1, 1, 0.45); cr.rectangle(dx, H - 26, dw, 22); cr.fill()
        cols = [(0.2, 0.5, 0.9), (0.79, 0.64, 0.29), (0.9, 0.45, 0.1), (0.2, 0.6, 0.3),
                (0.3, 0.55, 0.85), (0.75, 0.2, 0.25), (0.5, 0.5, 0.55)]
        for i, col in enumerate(cols):
            r = 9 if i == 3 else 7                                                      # magnified icon
            cr.set_source_rgb(*col); cr.arc(dx + 14 + i * (dw - 28) / 6, H - 17 - (3 if i == 3 else 0), r, 0, 6.283); cr.fill()


class WelcomeWindow(Gtk.ApplicationWindow):
    STEPS = ["Choose your look", "Where's my…?", "Family safety", "All set"]

    def __init__(self, app):
        super().__init__(application=app, title="Welcome to Lumen")
        self.set_default_size(1000, 720)
        self.set_icon_name("lumen-welcome")
        self.mode = self.current_layout()
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.dots = Gtk.Box(spacing=24, halign=Gtk.Align.CENTER)
        self.dots.set_margin_top(16)
        self.dot_labels = []
        for i, s in enumerate(self.STEPS):
            lbl = label(f"{i + 1}. {s}", "step-dot", wrap=False)
            self.dot_labels.append(lbl)
            self.dots.pack_start(lbl, False, False, 0)
        outer.pack_start(self.dots, False, False, 0)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        for i, builder in enumerate([self.page_layout, self.page_where, self.page_safety, self.page_done]):
            self.stack.add_named(builder(), str(i))
        outer.pack_start(self.stack, True, True, 0)
        nav = Gtk.Box(spacing=12)
        nav.set_border_width(20)
        self.back_btn = button("◀  Back", lambda: self.go(-1))
        self.next_btn = button("Next  ▶", lambda: self.go(1), True)
        nav.pack_start(self.back_btn, False, False, 0)
        nav.pack_end(self.next_btn, False, False, 0)
        outer.pack_start(nav, False, False, 0)
        self.add(outer)
        self.step = 0
        self.show_all()
        self.go(0)

    @staticmethod
    def current_layout():
        try:
            with open(LAYOUT_FILE) as f:
                return f.read().strip() or "windows"
        except OSError:
            return "windows"

    # ---------------- pages
    def page_layout(self):
        box = page_box()
        box.pack_start(label("Welcome to Lumen! Let's make it feel like home.", "title"), False, False, 0)
        box.pack_start(label("Which computer are you used to? Pick a look and Lumen will change the "
                             "colors, windows, desktop, menus and keyboard shortcuts to match. You can change "
                             "this anytime from the Start menu → Welcome to Lumen.", "subtitle"), False, False, 0)
        row = Gtk.Box(spacing=20, homogeneous=True)
        self.choices = {}
        for mode, title, desc in [
            ("windows", "Windows 98 style",
             "The classic look: a teal desktop, gray 3-D windows, a Start button and taskbar along "
             "the bottom, and close buttons on the top right."),
            ("mac", "Mac OS X style",
             "The Aqua look: glossy blue buttons, pinstripes, a menu bar along the top, a magnifying "
             "dock at the bottom, and red-yellow-green buttons on the top left."),
        ]:
            ev = Gtk.EventBox()
            c = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            c.get_style_context().add_class("choice")
            c.pack_start(LayoutPreview(mode), False, False, 0)
            c.pack_start(label(title, "big"), False, False, 0)
            c.pack_start(label(desc), False, False, 0)
            ev.add(c)
            ev.connect("button-press-event", lambda *_a, m=mode: self.choose(m))
            self.choices[mode] = c
            row.pack_start(ev, True, True, 0)
        box.pack_start(row, False, False, 0)
        self.layout_status = label("", "thought")
        box.pack_start(self.layout_status, False, False, 0)
        self.choose(self.mode, apply=False)
        return scrolled(box)

    def choose(self, mode, apply=True):
        self.mode = mode
        for m, c in self.choices.items():
            ctx = c.get_style_context()
            (ctx.add_class if m == mode else ctx.remove_class)("selected")
        if apply:
            try:
                subprocess.Popen(["lumen-layout", mode])
                self.layout_status.set_text("✔ Done! Your desktop now has the "
                                            f"{'Windows 98' if mode == 'windows' else 'Mac OS X'} look.")
                app = self.get_application()
                look = "classic" if mode == "windows" else "aqua"
                app.provider.load_from_data(css_for(look, EXTRA_CSS.decode()))
            except OSError:
                self.layout_status.set_text("Layout tool not found (only works inside Lumen OS).")
        return True

    def page_where(self):
        box = page_box()
        box.pack_start(label("Where's my…?", "title"), False, False, 0)
        box.pack_start(label("Here's where familiar things live in Lumen. The ⊞ Windows key and the "
                             "⌘ Command key do the same thing here.", "subtitle"), False, False, 0)
        grid = Gtk.Grid(column_spacing=24, row_spacing=10)
        for col, head in enumerate(["I want to…", "On Windows", "On a Mac", "On Lumen"]):
            grid.attach(label(head.upper(), "table-head", wrap=False), col, 0, 1, 1)
        for r, row in enumerate(WHERE_IS, 1):
            for col, text in enumerate(row):
                lbl = label(text, "table-cell big" if col == 3 else "table-cell")
                lbl.set_max_width_chars(34 if col == 3 else 22)
                grid.attach(lbl, col, r, 1, 1)
        c = card()
        c.pack_start(grid, False, False, 0)
        box.pack_start(c, False, False, 0)
        return scrolled(box)

    def page_safety(self):
        box = page_box()
        box.pack_start(label("Safe for the whole family", "title"), False, False, 0)
        for title, text in [
            ("Family-safe internet", "Lumen filters adult and harmful websites for every app on this "
             "computer, and web searches use Safe Search automatically."),
            ("Works with your files", "Word, Excel and PowerPoint files open and save normally. USB drives "
             "and memory cards from Windows and Mac computers work too."),
            ("Your journal stays private", "Prayer journal entries are saved only on this computer — "
             "nothing is sent anywhere."),
            ("Updates", "Security updates install automatically in the background."),
        ]:
            c = card(title)
            c.pack_start(label(text, "big"), False, False, 0)
            box.pack_start(c, False, False, 0)
        return scrolled(box)

    def page_done(self):
        box = page_box()
        box.pack_start(label("You're all set. Peace be with you!", "title"), False, False, 0)
        box.pack_start(label("“Thy word is a lamp to my feet, and a light to my paths.” — Psalm 118:105 [119:105]",
                             "verse"), False, False, 0)
        row = Gtk.Box(spacing=12)
        row.pack_start(button("Open Lumen Faith", lambda: self.launch("lumen-faith"), True), False, False, 0)
        row.pack_start(button("Pray the Rosary", lambda: self.launch("lumen-faith", "--page=rosary")), False, False, 0)
        row.pack_start(button("Open Firefox", lambda: self.launch("firefox-esr")), False, False, 0)
        box.pack_start(row, False, False, 0)
        return box

    def launch(self, *cmd):
        try:
            subprocess.Popen(list(cmd))
        except OSError:
            pass

    def go(self, delta):
        new = self.step + delta
        if new >= len(self.STEPS):
            self.finish()
            return
        self.step = max(0, new)
        self.stack.set_visible_child_name(str(self.step))
        for i, lbl in enumerate(self.dot_labels):
            ctx = lbl.get_style_context()
            (ctx.add_class if i == self.step else ctx.remove_class)("on")
        self.back_btn.set_sensitive(self.step > 0)
        self.next_btn.set_label("Finish" if self.step == len(self.STEPS) - 1 else "Next  ▶")

    def finish(self):
        os.makedirs(STATE_DIR, exist_ok=True)
        open(DONE_FLAG, "w").close()
        if not os.path.exists(LAYOUT_FILE):
            self.choose(self.mode)
        self.get_application().quit()


class WelcomeApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.lumenos.Welcome")

    def do_activate(self):
        win = self.get_active_window()
        if win:
            win.present()
            return
        self.provider = Gtk.CssProvider()
        self.provider.load_from_data(css_for("auto", EXTRA_CSS.decode()))
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.provider,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        WelcomeWindow(self)


def main(argv=None):
    argv = argv or sys.argv
    if "--first-run" in argv and os.path.exists(DONE_FLAG):
        return 0
    return WelcomeApp().run([argv[0]])
