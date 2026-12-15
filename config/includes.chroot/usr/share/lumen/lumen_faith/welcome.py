"""Welcome to Lumen — first-login guide for people coming from Windows or Mac."""
import math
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
.choice { padding: 16px; border: 3px solid rgba(128,128,128,0.35); border-radius: 14px; }
.choice.selected { border-color: #d9a63e; background-color: rgba(217,166,62,0.12); }
.step-dot { opacity: 0.55; font-size: 14px; }
.step-dot.on { opacity: 1; font-weight: bold; }
.table-head { font-weight: bold; color: #b8861f; font-size: 13px; }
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
    """Small picture of a layout in Lumen's stained-glass style."""

    def __init__(self, mode, shade_ref):
        super().__init__()
        self.mode = mode
        self.shade_ref = shade_ref          # callable returning "light" / "dark"
        self.set_size_request(300, 180)
        self.connect("draw", self.draw)

    def draw(self, w, cr):
        import cairo
        W, H = w.get_allocated_width(), w.get_allocated_height()
        dark = self.shade_ref() == "dark"
        navy, gold = (0.07, 0.10, 0.20), (0.85, 0.65, 0.24)
        g = cairo.LinearGradient(0, 0, 0, H)
        if dark:
            g.add_color_stop_rgb(0, 0.09, 0.11, 0.21); g.add_color_stop_rgb(1, 0.03, 0.04, 0.08)
        else:
            g.add_color_stop_rgb(0, 0.98, 0.95, 0.88); g.add_color_stop_rgb(1, 0.92, 0.87, 0.78)
        cr.set_source(g); cr.rectangle(0, 0, W, H); cr.fill()
        # little stained-glass fan at the top
        top = 16 if self.mode == "mac" else 0
        cols = [(0.66, 0.12, 0.18), (0.15, 0.30, 0.68), (0.11, 0.50, 0.33), (0.88, 0.66, 0.20), (0.45, 0.20, 0.58)]
        for i in range(10):
            a0 = math.radians(40 + i * 10); a1 = a0 + math.radians(10)
            cr.move_to(W / 2, top)
            cr.arc(W / 2, top, 46, a0, a1); cr.close_path()
            cr.set_source_rgba(*cols[i % 5], 0.9); cr.fill_preserve()
            cr.set_source_rgb(*navy); cr.set_line_width(1.2); cr.stroke()
        # a window with a navy title bar and gold line
        x, y, ww, hh = W * 0.2, H * 0.32, W * 0.6, H * 0.42
        cr.set_source_rgba(0, 0, 0, 0.25); cr.rectangle(x + 2, y + 3, ww, hh); cr.fill()
        cr.set_source_rgb(*(0.14, 0.16, 0.24) if dark else (1, 0.99, 0.97)); cr.rectangle(x, y, ww, hh); cr.fill()
        cr.set_source_rgb(*navy); cr.rectangle(x, y, ww, 13); cr.fill()
        cr.set_source_rgb(*gold); cr.rectangle(x, y + 12, ww, 2); cr.fill()
        bx = [x + 8, x + 17, x + 26] if self.mode == "mac" else [x + ww - 26, x + ww - 17, x + ww - 8]
        for i, xx in enumerate(bx):
            cr.set_source_rgb(*((0.64, 0.13, 0.18) if (i == 0) == (self.mode == "mac") else (0.95, 0.92, 0.82)))
            cr.arc(xx, y + 6.5, 3, 0, 6.283); cr.fill()
        if self.mode == "windows":
            cr.set_source_rgb(*navy); cr.rectangle(0, H - 22, W, 22); cr.fill()
            cr.set_source_rgb(*gold); cr.arc(14, H - 11, 7, 0, 6.283); cr.fill()
            cr.set_source_rgb(*navy); cr.rectangle(13, H - 16, 2, 10); cr.rectangle(10, H - 13, 8, 2); cr.fill()
            cr.set_source_rgb(0.95, 0.92, 0.82); cr.select_font_face("Sans", 0, 1); cr.set_font_size(10)
            cr.move_to(25, H - 7); cr.show_text("Start")
            cr.set_source_rgba(0.95, 0.92, 0.82, 0.3)
            for i in range(3):
                cr.rectangle(64 + i * 38, H - 17, 32, 12); cr.fill()
            cr.set_source_rgb(*gold); cr.rectangle(64, H - 5, 32, 2); cr.fill()
        else:
            cr.set_source_rgb(*navy); cr.rectangle(0, 0, W, 14); cr.fill()
            cr.set_source_rgb(*gold); cr.arc(10, 7, 4.5, 0, 6.283); cr.fill()
            dw = W * 0.55; dx = (W - dw) / 2
            cr.set_source_rgba(*navy, 0.92); cr.rectangle(dx, H - 26, dw, 22); cr.fill()
            cr.set_source_rgb(*gold); cr.rectangle(dx, H - 26, dw, 1.5); cr.fill()
            for i, col in enumerate(cols + [(0.2, 0.5, 0.72), (0.86, 0.66, 0.24)]):
                cr.set_source_rgb(*col); cr.arc(dx + 13 + i * (dw - 26) / 6, H - 15, 6.5, 0, 6.283); cr.fill()


class WelcomeWindow(Gtk.ApplicationWindow):
    STEPS = ["Choose your layout", "Where's my…?", "Family safety", "All set"]

    def __init__(self, app):
        super().__init__(application=app, title="Welcome to Lumen")
        self.set_default_size(1000, 720)
        self.set_icon_name("lumen-welcome")
        self.mode = self.current_layout()
        self.shade = self.current_shade()
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        outer.get_style_context().add_class("page")
        self.dots = Gtk.Box(spacing=24, halign=Gtk.Align.CENTER)
        self.dots.set_margin_top(16)
        self.dot_labels = []
        for i, s in enumerate(self.STEPS):
            lbl = label(f"{i + 1}. {s}", "step-dot", wrap=False)
            self.dot_labels.append(lbl)
            self.dots.pack_start(lbl, False, False, 0)
        outer.pack_start(self.dots, False, False, 0)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE)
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

    @staticmethod
    def current_shade():
        try:
            with open(os.path.join(STATE_DIR, "shade")) as f:
                return f.read().strip() or "light"
        except OSError:
            return "light"

    # ---------------- pages
    def page_layout(self):
        box = page_box()
        box.pack_start(label("Welcome to Lumen! Let's make it feel like home.", "title"), False, False, 0)
        box.pack_start(label("Which computer are you used to? Pick a layout and Lumen will arrange the "
                             "desktop, window buttons and keyboard shortcuts to match. You can change this "
                             "anytime from the menu → Welcome to Lumen.", "subtitle"), False, False, 0)
        row = Gtk.Box(spacing=20, homogeneous=True)
        self.choices = {}
        for mode, title, desc in [
            ("windows", "Taskbar  (like Windows)",
             "A Start menu and taskbar along the bottom, with window buttons on the top right."),
            ("mac", "Menu bar & dock  (like a Mac)",
             "A menu bar along the top, an app dock at the bottom, and window buttons on the top left."),
        ]:
            ev = Gtk.EventBox()
            c = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            c.get_style_context().add_class("choice")
            prev = LayoutPreview(mode, lambda: self.shade)
            self.previews = getattr(self, "previews", []) + [prev]
            c.pack_start(prev, False, False, 0)
            c.pack_start(label(title, "big"), False, False, 0)
            c.pack_start(label(desc), False, False, 0)
            ev.add(c)
            ev.connect("button-press-event", lambda *_a, m=mode: self.choose(m))
            self.choices[mode] = c
            row.pack_start(ev, True, True, 0)
        box.pack_start(row, False, False, 0)
        shade_row = Gtk.Box(spacing=12)
        shade_row.pack_start(label("Colors:", "big", wrap=False), False, False, 0)
        self.shade_btns = {}
        for key, text in (("light", "☀  Light"), ("dark", "🌙  Dark")):
            b = button(text, lambda k=key: self.choose_shade(k))
            self.shade_btns[key] = b
            shade_row.pack_start(b, False, False, 0)
        box.pack_start(shade_row, False, False, 0)
        fx_row = Gtk.Box(spacing=12)
        fx_row.pack_start(label("Effects:", "big", wrap=False), False, False, 0)
        self.fx_btns = {}
        for key, text in (("auto", "Automatic"), ("full", "✨  Full"), ("fast", "⚡  Fast")):
            b = button(text, lambda k=key: self.choose_effects(k))
            self.fx_btns[key] = b
            fx_row.pack_start(b, False, False, 0)
        fx_row.pack_start(label("Full adds animations, rounded corners and frosted glass. "
                                "Fast is best for older computers.", "subtitle"), False, False, 6)
        box.pack_start(fx_row, False, False, 0)
        self.layout_status = label("", "thought")
        box.pack_start(self.layout_status, False, False, 0)
        self.choose(self.mode, apply=False)
        self.mark_shade()
        self.mark_effects(self.current_effects())
        return scrolled(box)

    def current_effects(self):
        try:
            with open(os.path.join(STATE_DIR, "effects")) as f:
                return f.read().strip() or "auto"
        except OSError:
            return "auto"

    def mark_effects(self, choice):
        for k, b in self.fx_btns.items():
            ctx = b.get_style_context()
            (ctx.add_class if k == choice else ctx.remove_class)("suggested-action")

    def choose_effects(self, choice):
        self.mark_effects(choice)
        try:
            subprocess.Popen(["lumen-effects", choice])
            names = {"auto": "chosen automatically for this computer", "full": "full", "fast": "fast"}
            self.layout_status.set_text(f"✔ Effects are now {names[choice]}.")
        except OSError:
            self.layout_status.set_text("Effects tool not found (only works inside Lumen OS).")

    def mark_shade(self):
        for k, b in self.shade_btns.items():
            ctx = b.get_style_context()
            (ctx.add_class if k == self.shade else ctx.remove_class)("suggested-action")

    def choose_shade(self, shade):
        self.shade = shade
        self.mark_shade()
        for p in self.previews:
            p.queue_draw()
        self.choose(self.mode)

    def choose(self, mode, apply=True):
        self.mode = mode
        for m, c in self.choices.items():
            ctx = c.get_style_context()
            (ctx.add_class if m == mode else ctx.remove_class)("selected")
        if apply:
            try:
                subprocess.Popen(["lumen-layout", mode, self.shade])
                where = "taskbar" if mode == "windows" else "menu bar and dock"
                self.layout_status.set_text(f"✔ Done! Your desktop now uses the {where} layout, in {self.shade} colors.")
                app = self.get_application()
                look = "lumen-dark" if self.shade == "dark" else "lumen"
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
