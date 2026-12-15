"""Lumen desktop widgets: Verse of the Day, Today in the Church, Today's Rosary.

Small translucent panels that live on the desktop. Drag to move (positions
are remembered), right-click for options. `lumen-widgets --settings` opens
the chooser.
"""
import json
import os
import random
import subprocess
import sys
from datetime import date, datetime, timedelta

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

from . import liturgy, rosary, verses  # noqa: E402

CONF_DIR = os.path.join(GLib.get_user_config_dir(), "lumen")
CONF = os.path.join(CONF_DIR, "widgets.json")
WIDTH = 360
MARGIN = 18

WIDGET_CSS = b"""
.lw-frame { background-color: rgba(16, 23, 46, 0.80); border: 1px solid rgba(217, 166, 62, 0.85);
            border-radius: 16px; padding: 14px 18px; }
.lw-frame label { color: #f3ead2; }
.lw-head { font-size: 11px; font-weight: bold; letter-spacing: 2px; }
.lw-head.gold, .lw-gold { color: #e3b453; }
.lw-verse { font-family: serif; font-size: 16px; }
.lw-ref { font-size: 12px; color: #c9c0aa; }
.lw-thought { font-size: 13px; font-style: italic; color: #a9dcbc; }
.lw-big { font-size: 26px; font-weight: bold; }
.lw-title { font-size: 16px; font-weight: bold; }
.lw-small { font-size: 12px; color: #c9c0aa; }
.lw-item { font-size: 13px; }
.lw-frame button { background-image: none; background-color: rgba(217, 166, 62, 0.92); color: #2a1c00;
                   border: none; border-radius: 8px; padding: 4px 12px; box-shadow: none; text-shadow: none; }
.lw-frame button label { color: #2a1c00; font-weight: bold; font-size: 12px; }
.lw-frame button.lw-quiet { background-color: rgba(255, 255, 255, 0.10); }
.lw-frame button.lw-quiet label { color: #f3ead2; }
.lw-dot { font-size: 14px; }
"""

COLOR_DOT = {"violet": "🟣", "white": "⚪", "green": "🟢", "red": "🔴", "rose": "🌸"}

ALL = [("verse", "📖  Verse of the Day"), ("today", "⛪  Today in the Church"), ("rosary", "📿  Today's Rosary")]


def load_conf():
    try:
        with open(CONF) as f:
            c = json.load(f)
    except (OSError, ValueError):
        c = {}
    c.setdefault("enabled", ["verse", "today", "rosary"])
    c.setdefault("pos", {})
    return c


def save_conf(c):
    os.makedirs(CONF_DIR, exist_ok=True)
    tmp = CONF + ".tmp"
    with open(tmp, "w") as f:
        json.dump(c, f, indent=1)
    os.replace(tmp, CONF)


def region():
    try:
        with open(os.path.join(CONF_DIR, "faith.json")) as f:
            return json.load(f).get("region", "US")
    except (OSError, ValueError):
        return "US"


def top_offset():
    try:
        with open(os.path.join(CONF_DIR, "layout")) as f:
            return 40 if f.read().strip() == "mac" else MARGIN
    except OSError:
        return MARGIN


def lbl(text, *classes, wrap=True, xalign=0.0):
    w = Gtk.Label(label=text, xalign=xalign)
    w.set_line_wrap(wrap)
    w.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    w.set_max_width_chars(36)
    for c in classes:
        w.get_style_context().add_class(c)
    return w


def open_faith(page):
    try:
        subprocess.Popen(["lumen-faith", f"--page={page}"])
    except OSError:
        pass


def next_big_feast(today, reg):
    """(name, days) for the next solemnity-or-higher with its own name, within 120 days."""
    d = today + timedelta(days=1)
    for n in range(1, 121):
        info = liturgy.day_info(d, reg)
        if info.celebration and info.rank <= liturgy.SOLEMNITY:
            return info.title, n
        d += timedelta(days=1)
    return None, None


class Widget(Gtk.Window):
    key = ""

    def __init__(self, mgr):
        super().__init__(title=f"Lumen widget {self.key}")
        self.mgr = mgr
        self.placed = False      # ignore the window manager's first placement
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_below(True)
        self.set_accept_focus(False)
        self.set_resizable(False)
        self.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        self.stick()
        self.set_app_paintable(True)
        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual and screen.is_composited():
            self.set_visual(visual)
        self.connect("draw", self.on_draw)
        self.set_default_size(WIDTH, -1)
        self.frame = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.frame.get_style_context().add_class("lw-frame")
        self.frame.set_size_request(WIDTH, -1)
        ev = Gtk.EventBox()
        ev.add(self.frame)
        ev.connect("button-press-event", self.on_press)
        self.add(ev)
        self.connect("configure-event", self.on_moved)
        self.build()

    def on_draw(self, _w, cr):
        cr.set_source_rgba(0, 0, 0, 0)
        cr.set_operator(0)  # CLEAR: transparent background, the frame draws itself
        cr.paint()
        cr.set_operator(2)  # OVER
        return False

    def clear(self):
        for c in self.frame.get_children():
            self.frame.remove(c)

    def build(self):
        pass

    def refresh(self):
        self.clear()
        self.build()
        self.frame.show_all()

    def on_press(self, _w, ev):
        if ev.button == 3:
            menu = Gtk.Menu()
            for text, cb in (("Hide this widget", lambda *_: self.mgr.disable(self.key)),
                             ("Choose widgets…", lambda *_: self.mgr.show_settings()),
                             ("Put widgets back in place", lambda *_: self.mgr.reset_positions())):
                it = Gtk.MenuItem(label=text)
                it.connect("activate", cb)
                menu.append(it)
            menu.show_all()
            menu.popup_at_pointer(ev)
            return True
        if ev.button == 1 and ev.type == Gdk.EventType.BUTTON_PRESS:
            self.begin_move_drag(1, int(ev.x_root), int(ev.y_root), ev.time)
            return True
        return False

    def on_moved(self, _w, ev):
        if self.placed:
            self.mgr.remember(self.key, ev.x, ev.y)
        return False

    def natural_height(self):
        self.frame.show_all()
        return self.get_preferred_height()[1]


class VerseWidget(Widget):
    key = "verse"

    def build(self):
        if not hasattr(self, "idx"):
            self.idx = verses.verse_of_the_day(date.today())
        ref, _cat, text, thought = verses.VERSES[self.idx]
        self.frame.pack_start(lbl("VERSE OF THE DAY", "lw-head", "gold"), False, False, 0)
        self.frame.pack_start(lbl(f"“{text}”", "lw-verse"), False, False, 0)
        self.frame.pack_start(lbl(f"— {ref}", "lw-ref"), False, False, 0)
        self.frame.pack_start(lbl(thought, "lw-thought"), False, False, 2)
        row = Gtk.Box(spacing=8)
        b1 = Gtk.Button(label="Another verse")
        b1.get_style_context().add_class("lw-quiet")
        b1.connect("clicked", lambda *_: self.another())
        b2 = Gtk.Button(label="Open")
        b2.connect("clicked", lambda *_: open_faith("verses"))
        row.pack_start(b1, False, False, 0)
        row.pack_end(b2, False, False, 0)
        self.frame.pack_start(row, False, False, 4)

    def another(self):
        self.idx = random.randrange(len(verses.VERSES))
        self.refresh()

    def new_day(self):
        self.idx = verses.verse_of_the_day(date.today())
        self.refresh()


class TodayWidget(Widget):
    key = "today"

    def build(self):
        today = date.today()
        reg = region()
        info = liturgy.day_info(today, reg)
        self.frame.pack_start(lbl("TODAY IN THE CHURCH", "lw-head", "gold"), False, False, 0)
        self.frame.pack_start(lbl(today.strftime("%A, %B %-d"), "lw-big"), False, False, 0)
        season = Gtk.Box(spacing=6)
        season.pack_start(lbl(COLOR_DOT.get(info.color, "•"), "lw-dot", wrap=False), False, False, 0)
        season.pack_start(lbl(f"{info.season}  ·  {info.color.title()}", "lw-small", wrap=False), False, False, 0)
        self.frame.pack_start(season, False, False, 0)
        self.frame.pack_start(lbl(info.title, "lw-title"), False, False, 0)
        if info.commemoration:
            self.frame.pack_start(lbl(f"Also: {info.commemoration}", "lw-small"), False, False, 0)
        if info.holy_day_of_obligation and today.weekday() != 6:
            self.frame.pack_start(lbl("✝ Holy Day of Obligation: go to Mass", "lw-gold"), False, False, 0)
        name, days = next_big_feast(today, reg)
        if name:
            when = "tomorrow" if days == 1 else f"in {days} days"
            self.frame.pack_start(lbl(f"Coming up: {name}, {when}", "lw-small"), False, False, 2)
        row = Gtk.Box()
        b = Gtk.Button(label="Calendar")
        b.connect("clicked", lambda *_: open_faith("calendar"))
        row.pack_end(b, False, False, 0)
        self.frame.pack_start(row, False, False, 4)

    def new_day(self):
        self.refresh()


class RosaryWidget(Widget):
    key = "rosary"

    def build(self):
        mset = rosary.mysteries_for(date.today())
        self.frame.pack_start(lbl("TODAY'S ROSARY", "lw-head", "gold"), False, False, 0)
        self.frame.pack_start(lbl(f"The {mset} Mysteries", "lw-title"), False, False, 0)
        for i, (title, _fruit, _ref) in enumerate(rosary.MYSTERIES[mset], 1):
            self.frame.pack_start(lbl(f"{i}.  {title}", "lw-item"), False, False, 0)
        row = Gtk.Box()
        b = Gtk.Button(label="📿  Pray")
        b.connect("clicked", lambda *_: open_faith("rosary"))
        row.pack_end(b, False, False, 0)
        self.frame.pack_start(row, False, False, 4)

    def new_day(self):
        self.refresh()


CLASSES = {"verse": VerseWidget, "today": TodayWidget, "rosary": RosaryWidget}


class Manager(Gtk.Application):
    def __init__(self, settings_only=False):
        super().__init__(application_id="org.lumenos.Widgets")
        self.settings_only = settings_only
        self.windows = {}
        self.day = date.today()
        self.save_id = 0

    def do_activate(self):
        if not hasattr(self, "conf"):
            self.conf = load_conf()
            prov = Gtk.CssProvider()
            prov.load_from_data(WIDGET_CSS)
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov,
                                                     Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
            self.hold()
            GLib.timeout_add_seconds(60, self.tick)
            self.sync()
        if self.settings_only:
            self.settings_only = False
            self.show_settings()

    def do_command_line(self, cmd):
        self.settings_only = "--settings" in cmd.get_arguments()
        self.activate()
        return 0

    # --- placement
    def default_positions(self):
        """Stack the enabled widgets down the right side of the screen."""
        geo = Gdk.Display.get_default().get_monitor(0).get_workarea()
        x = geo.x + geo.width - WIDTH - 36 - MARGIN
        y = geo.y + max(top_offset() - geo.y, MARGIN)
        out = {}
        for k, _n in ALL:
            w = self.windows.get(k)
            if w:
                out[k] = (x, y)
                y += w.natural_height() + MARGIN
        return out

    def place_all(self):
        defaults = self.default_positions()
        for k, w in self.windows.items():
            pos = self.conf["pos"].get(k) or defaults.get(k)
            if pos:
                w.move(int(pos[0]), int(pos[1]))
        return False

    def mark_placed(self):
        for w in self.windows.values():
            w.placed = True
        return False

    def remember(self, key, x, y):
        if self.conf["pos"].get(key) == [x, y]:
            return
        self.conf["pos"][key] = [x, y]
        if self.save_id:
            GLib.source_remove(self.save_id)
        self.save_id = GLib.timeout_add(800, self._save)

    def _save(self):
        self.save_id = 0
        save_conf(self.conf)
        return False

    def reset_positions(self):
        self.conf["pos"] = {}
        save_conf(self.conf)
        for w in self.windows.values():
            w.placed = False
        self.place_all()
        GLib.timeout_add(600, self.mark_placed)

    # --- which widgets are shown
    def sync(self):
        new = []
        for key, _name in ALL:
            want = key in self.conf["enabled"]
            win = self.windows.get(key)
            if want and not win:
                win = CLASSES[key](self)
                self.add_window(win)
                self.windows[key] = win
                new.append(win)
            elif not want and win:
                win.destroy()
                del self.windows[key]
        # position before mapping so the window manager uses our spot,
        # then once more after mapping in case it moved them anyway
        self.place_all()
        for w in new:
            w.show_all()
        GLib.timeout_add(300, self.place_all)
        GLib.timeout_add(900, self.mark_placed)

    def disable(self, key):
        if key in self.conf["enabled"]:
            self.conf["enabled"].remove(key)
        save_conf(self.conf)
        self.sync()

    def set_enabled(self, key, on):
        en = [k for k, _n in ALL if (k in self.conf["enabled"] and k != key) or (k == key and on)]
        self.conf["enabled"] = en
        save_conf(self.conf)
        self.sync()

    def tick(self):
        if date.today() != self.day:
            self.day = date.today()
            for w in self.windows.values():
                w.new_day()
        return True

    def show_settings(self):
        dlg = Gtk.Dialog(title="Desktop Widgets", modal=False)
        dlg.set_icon_name("lumen-widgets")
        dlg.add_button("Done", Gtk.ResponseType.CLOSE)
        box = dlg.get_content_area()
        box.set_spacing(10)
        box.set_border_width(18)
        head = Gtk.Label(label="Choose what to show on your desktop:", xalign=0)
        box.pack_start(head, False, False, 0)
        for key, name in ALL:
            cb = Gtk.CheckButton(label=name)
            cb.set_active(key in self.conf["enabled"])
            cb.connect("toggled", lambda b, k=key: self.set_enabled(k, b.get_active()))
            box.pack_start(cb, False, False, 0)
        tip = Gtk.Label(label="Tip: drag a widget to move it. Right-click it for more options.", xalign=0)
        tip.get_style_context().add_class("dim-label")
        box.pack_start(tip, False, False, 6)
        reset = Gtk.Button(label="Put widgets back in place")
        reset.connect("clicked", lambda *_: self.reset_positions())
        box.pack_start(reset, False, False, 0)
        dlg.connect("response", lambda d, _r: d.destroy())
        self.add_window(dlg)
        dlg.show_all()
        dlg.present()


def main(argv=None):
    argv = argv or sys.argv
    from gi.repository import Gio
    app = Manager("--settings" in argv)
    app.set_flags(Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    return app.run(argv)
