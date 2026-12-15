"""Lumen Faith — Catholic companion app for Lumen OS (GTK 3)."""
import json
import os
import random
import sys
from datetime import date, datetime, timedelta

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

from . import liturgy, rosary, verses  # noqa: E402
from .prayers import PRAYERS  # noqa: E402

APP_TITLE = "Lumen Faith"
DATA_DIR = os.path.join(GLib.get_user_data_dir(), "lumen-faith")
JOURNAL_FILE = os.path.join(DATA_DIR, "journal.json")
CONFIG_FILE = os.path.join(GLib.get_user_config_dir(), "lumen", "faith.json")

# ------------------------------------------------------------------ looks
# Layout/sizing shared by every look; colors and shapes come from LOOKS.
BASE_CSS = """
.sidebar-list row { padding: 12px 16px; font-size: 15px; }
.title { font-size: 24px; font-weight: bold; }
.subtitle { font-size: 14px; }
.card { padding: 16px; }
.card-title { font-size: 12px; font-weight: bold; letter-spacing: 1px; }
.big { font-size: 18px; }
.verse { font-size: 19px; font-family: serif; }
.thought { font-size: 15px; font-style: italic; }
.prayer-text { font-size: 18px; font-family: serif; }
.season-banner { padding: 16px; }
.season-banner label { color: #ffffff; }
.season-name { font-size: 14px; font-weight: bold; letter-spacing: 1px; }
.day-title { font-size: 21px; font-weight: bold; }
button.big-button { font-size: 15px; padding: 8px 20px; }
.pill { padding: 4px 12px; font-weight: bold; }
"""

LOOKS = {
    # Original Lumen look: cream, navy and gold
    "lumen": """
window, .page { background-color: #fbf8f1; }
.sidebar-list { background-color: #1f2d4d; }
.sidebar-list row { color: #f3ead2; }
.sidebar-list row:selected { background-color: #c9a24a; color: #1f2d4d; }
.title { color: #1f2d4d; }  .subtitle { color: #5b5b5b; }
.card { background-color: #ffffff; border-radius: 14px; border: 1px solid #e6dfcc; }
.card-title { color: #8a6d1e; }  .big { color: #1f2d4d; }  .thought { color: #2e5d34; }
.season-banner { border-radius: 14px; }
button.big-button { border-radius: 10px; }
button.suggested-action { background-image: none; background-color: #1f2d4d;
                          color: #ffffff; border-color: #1f2d4d; }
.pill { background-color: #efe6cc; border-radius: 999px; color: #6b5413; }
""",
    # Classic Windows 98: silver 3-D bevels, navy highlights (buttons come from Chicago95)
    "classic": """
window, .page { background-color: #c0c0c0; font-family: "Liberation Sans", sans-serif; }
.sidebar-list { background-color: #ffffff; border-right: 2px solid #808080; }
.sidebar-list row { color: #000000; padding: 8px 14px; }
.sidebar-list row:selected { background-color: #000080; color: #ffffff; }
.title { color: #000000; font-size: 22px; }  .subtitle { color: #000000; }
.card { background-color: #c0c0c0; border-radius: 0; border-style: solid; border-width: 2px;
        border-color: #ffffff #808080 #808080 #ffffff;
        box-shadow: inset -1px -1px #000000; }
.card-title { color: #000080; letter-spacing: 0; }
.big { color: #000000; }  .thought { color: #000080; }
.season-banner { border-radius: 0; border: 2px solid; border-color: #808080 #ffffff #ffffff #808080; }
.pill { background-color: #c0c0c0; border-radius: 0; color: #000000; border-style: solid;
        border-width: 1px; border-color: #808080 #ffffff #ffffff #808080; }
""",
    # Mac OS X "Aqua": pinstripes, source-list sidebar, blue gel selection (buttons from Cheetah)
    "aqua": """
window, .page { background-color: #f0f0f0;
  background-image: repeating-linear-gradient(180deg, #ececec 0px, #ececec 2px, #f7f7f7 2px, #f7f7f7 4px); }
.sidebar-list { background-color: #d8dfe8; border-right: 1px solid #a5adb8; }
.sidebar-list row { color: #1a1a1a; padding: 9px 16px; }
.sidebar-list row:selected { color: #ffffff;
  background-image: linear-gradient(180deg, #7fb0ef, #3f7fe0 50%, #2a6bd4 51%, #4a8ee8); }
.title { color: #111111; }  .subtitle { color: #444444; }
.card { background-color: rgba(255,255,255,0.92); border-radius: 8px; border: 1px solid #b4b4b4;
        box-shadow: 0 1px 3px rgba(0,0,0,0.18); }
.card-title { color: #555555; }  .big { color: #111111; }  .thought { color: #1d5fbf; }
.season-banner { border-radius: 8px; }
.pill { border-radius: 999px; color: #ffffff; border: 1px solid #2a5fb0;
  background-image: linear-gradient(180deg, #a9cdf7, #4f8fe6 50%, #3a7be0 51%, #7fb5f2); }
""",
}
LOOK_NAMES = [("auto", "Match my desktop"), ("classic", "Classic (Windows 98 style)"),
              ("aqua", "Aqua (Mac OS X style)"), ("lumen", "Lumen (cream & gold)")]


def desktop_layout():
    try:
        with open(os.path.join(GLib.get_user_config_dir(), "lumen", "layout")) as f:
            return f.read().strip()
    except OSError:
        return ""


def resolve_look(look):
    if look in LOOKS:
        return look
    return {"windows": "classic", "mac": "aqua"}.get(desktop_layout(), "lumen")


def css_for(look, extra=""):
    return (BASE_CSS + LOOKS[resolve_look(look)] + extra).encode()


CSS = css_for("lumen")  # kept for compatibility


def label(text="", css=None, wrap=True, xalign=0.0, selectable=False):
    lbl = Gtk.Label(label=text, xalign=xalign)
    lbl.set_line_wrap(wrap)
    lbl.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    lbl.set_selectable(selectable)
    if css:
        for c in css.split():
            lbl.get_style_context().add_class(c)
    return lbl


def card(title=None):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    box.get_style_context().add_class("card")
    if title:
        box.pack_start(label(title.upper(), "card-title"), False, False, 0)
    return box


def button(text, cb, primary=False):
    b = Gtk.Button(label=text)
    b.get_style_context().add_class("big-button")
    if primary:
        b.get_style_context().add_class("suggested-action")
    b.connect("clicked", lambda *_: cb())
    return b


def scrolled(child):
    sw = Gtk.ScrolledWindow()
    sw.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    sw.add(child)
    return sw


def page_box():
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
    box.get_style_context().add_class("page")
    box.set_border_width(28)
    return box


def load_config():
    try:
        with open(CONFIG_FILE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"region": "US", "look": "auto"}


def season_banner(info):
    ev = Gtk.EventBox()
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
    box.get_style_context().add_class("season-banner")
    rgba = Gdk.RGBA()
    rgba.parse(info.color_hex)
    ev.override_background_color(Gtk.StateFlags.NORMAL, rgba)
    box.pack_start(label(f"{info.season.upper()}  ·  {info.color.upper()}", "season-name"), False, False, 0)
    box.pack_start(label(info.title, "day-title"), False, False, 0)
    extra = []
    if info.rank_name:
        extra.append(info.rank_name)
    if info.commemoration:
        extra.append(f"Also remembered today: {info.commemoration}")
    if info.holy_day_of_obligation:
        extra.append("Holy Day of Obligation — go to Mass")
    if extra:
        box.pack_start(label("   ·   ".join(extra)), False, False, 0)
    ev.add(box)
    return ev


# ---------------------------------------------------------------- pages
class TodayPage(Gtk.Box):
    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.app = app
        self.inner = page_box()
        self.pack_start(scrolled(self.inner), True, True, 0)
        self.refresh()

    def refresh(self):
        for c in self.inner.get_children():
            self.inner.remove(c)
        today = date.today()
        hour = datetime.now().hour
        greet = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
        self.inner.pack_start(label(f"{greet}! God bless you.", "title"), False, False, 0)
        self.inner.pack_start(label(today.strftime("%A, %B %-d, %Y"), "subtitle"), False, False, 0)
        info = liturgy.day_info(today, self.app.region)
        self.inner.pack_start(season_banner(info), False, False, 0)

        grid = Gtk.Grid(column_spacing=16, row_spacing=16, column_homogeneous=True)
        ref, cat, text, thought = verses.VERSES[verses.verse_of_the_day(today)]
        v = card("Verse of the Day")
        v.pack_start(label(f"“{text}”", "verse", selectable=True), False, False, 0)
        v.pack_start(label(f"— {ref}", "subtitle"), False, False, 0)
        v.pack_start(label(thought, "thought"), False, False, 4)
        grid.attach(v, 0, 0, 2, 1)

        mset = rosary.mysteries_for(today)
        r = card("Today's Rosary")
        r.pack_start(label(f"The {mset} Mysteries", "big"), False, False, 0)
        for t, _f, _r in rosary.MYSTERIES[mset]:
            r.pack_start(label(f"•  {t}"), False, False, 0)
        r.pack_start(button("Pray the Rosary", lambda: self.app.show("rosary"), True), False, False, 8)
        grid.attach(r, 0, 1, 1, 1)

        q = card("Quick Prayers")
        for name in ["Morning Offering", "Grace Before Meals", "Guardian Angel Prayer", "Act of Contrition"]:
            q.pack_start(button(name, lambda n=name: self.app.open_prayer(n)), False, False, 0)
        grid.attach(q, 1, 1, 1, 1)
        self.inner.pack_start(grid, False, False, 0)
        self.inner.show_all()


class CalendarPage(Gtk.Box):
    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        self.app = app
        self.set_border_width(28)
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        left.pack_start(label("Liturgical Calendar", "title"), False, False, 0)
        left.pack_start(label("Pick any day to see the season, color and feast.", "subtitle"), False, False, 0)
        self.cal = Gtk.Calendar()
        self.cal.connect("day-selected", lambda *_: self.update())
        self.cal.connect("month-changed", lambda *_: self.mark_month())
        left.pack_start(self.cal, False, False, 0)
        left.pack_start(button("Go to Today", self.go_today), False, False, 0)
        self.pack_start(left, False, False, 0)
        self.detail = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.pack_start(scrolled(self.detail), True, True, 0)
        self.go_today()

    def go_today(self):
        t = date.today()
        self.cal.select_month(t.month - 1, t.year)
        self.cal.select_day(t.day)

    def selected(self):
        y, m, d = self.cal.get_date()
        return date(y, m + 1, d)

    def mark_month(self):
        self.cal.clear_marks()
        y, m, _ = self.cal.get_date()
        d = date(y, m + 1, 1)
        while d.month == m + 1:
            if liturgy.day_info(d, self.app.region).rank <= liturgy.FEAST:
                self.cal.mark_day(d.day)
            d += timedelta(days=1)

    def update(self):
        self.mark_month()
        for c in self.detail.get_children():
            self.detail.remove(c)
        d = self.selected()
        info = liturgy.day_info(d, self.app.region)
        self.detail.pack_start(label(d.strftime("%A, %B %-d, %Y"), "subtitle"), False, False, 0)
        self.detail.pack_start(season_banner(info), False, False, 0)
        up = card("Coming up")
        n = 0
        x = d + timedelta(days=1)
        while n < 8 and x < d + timedelta(days=120):
            i = liturgy.day_info(x, self.app.region)
            if i.rank <= liturgy.FEAST and i.celebration:
                up.pack_start(label(f"{x.strftime('%a %b %-d')}  —  {i.title}"), False, False, 0)
                n += 1
            x += timedelta(days=1)
        self.detail.pack_start(up, False, False, 0)
        key = card("Liturgical colors")
        for c, meaning in [("Violet", "Advent and Lent: waiting and turning back to God"),
                           ("White / Gold", "Christmas, Easter, and feasts of Jesus, Mary and the saints"),
                           ("Green", "Ordinary Time: growing in faith"),
                           ("Red", "Palm Sunday, Good Friday, Pentecost, apostles and martyrs"),
                           ("Rose", "Gaudete and Laetare Sundays: joy along the way")]:
            key.pack_start(label(f"{c}: {meaning}"), False, False, 0)
        self.detail.pack_start(key, False, False, 0)
        self.detail.pack_start(label("Bold days are Sundays, solemnities and feasts. "
                                     f"Region: {self.app.region} (change it in Settings).", "subtitle"), False, False, 0)
        self.detail.show_all()


class PrayersPage(Gtk.Paned):
    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL)
        self.listbox = Gtk.ListBox()
        self.rows = {}
        last_cat = None
        for name, cat, _t in PRAYERS:
            if cat != last_cat:
                hdr = Gtk.ListBoxRow(selectable=False, activatable=False)
                h = label(cat.upper(), "card-title")
                h.set_margin_top(14)
                h.set_margin_start(14)
                hdr.add(h)
                self.listbox.add(hdr)
                last_cat = cat
            row = Gtk.ListBoxRow()
            lbl = label(name, "big")
            lbl.set_margin_start(14)
            lbl.set_margin_top(6)
            lbl.set_margin_bottom(6)
            row.add(lbl)
            row.prayer = name
            self.rows[name] = row
            self.listbox.add(row)
        self.listbox.connect("row-selected", self.on_select)
        sw = scrolled(self.listbox)
        sw.set_size_request(270, -1)
        self.pack1(sw, False, False)
        right = page_box()
        self.title = label("", "title")
        self.text = label("", "prayer-text", selectable=True)
        right.pack_start(self.title, False, False, 0)
        right.pack_start(self.text, False, False, 0)
        self.pack2(scrolled(right), True, False)
        self.select("Our Father")

    def select(self, name):
        self.listbox.select_row(self.rows[name])

    def on_select(self, _lb, row):
        if row is None or not hasattr(row, "prayer"):
            return
        text = dict((n, t) for n, _c, t in PRAYERS)[row.prayer]
        self.title.set_text(row.prayer)
        self.text.set_text(text)


class RosaryPage(Gtk.Box):
    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.set_border_width(28)
        top = Gtk.Box(spacing=12)
        top.pack_start(label("The Holy Rosary", "title"), False, False, 0)
        self.combo = Gtk.ComboBoxText()
        for s in rosary.MYSTERIES:
            self.combo.append(s, f"{s} Mysteries")
        self.combo.set_active_id(rosary.mysteries_for(date.today()))
        self.combo.connect("changed", lambda *_: self.restart())
        top.pack_end(self.combo, False, False, 0)
        self.pack_start(top, False, False, 0)
        self.pack_start(label("Today is " + date.today().strftime("%A") + ", so we pray the "
                              f"{rosary.mysteries_for(date.today())} Mysteries. "
                              "Tap Next (or press the Space bar) to move bead by bead.", "subtitle"), False, False, 0)
        self.beads = Gtk.DrawingArea()
        self.beads.set_size_request(-1, 60)
        self.beads.connect("draw", self.draw_beads)
        self.pack_start(self.beads, False, False, 0)
        c = card()
        self.heading = label("", "big")
        self.body = label("", "prayer-text", selectable=True)
        c.pack_start(self.heading, False, False, 0)
        c.pack_start(self.body, False, False, 0)
        self.pack_start(scrolled(c), True, True, 0)
        nav = Gtk.Box(spacing=12)
        nav.pack_start(button("◀  Back", self.back), False, False, 0)
        nav.pack_start(button("Start Over", self.restart), False, False, 0)
        self.progress = label("", "pill", wrap=False)
        nav.set_center_widget(self.progress)
        nav.pack_end(button("Next  ▶", self.next, True), False, False, 0)
        self.pack_start(nav, False, False, 0)
        self.restart()

    def restart(self):
        self.steps = rosary.steps(self.combo.get_active_id())
        self.i = 0
        self.render()

    def next(self):
        if self.i < len(self.steps) - 1:
            self.i += 1
            self.render()

    def back(self):
        if self.i > 0:
            self.i -= 1
            self.render()

    def render(self):
        kind, head, text = self.steps[self.i]
        self.heading.set_text(head)
        self.body.set_text(text)
        self.progress.set_text(f"Step {self.i + 1} of {len(self.steps)}")
        self.beads.queue_draw()

    def draw_beads(self, widget, cr):
        w = widget.get_allocated_width()
        beads = [(k, n) for n, (k, _h, _t) in enumerate(self.steps) if k in ("large", "small", "cross")]
        if not beads:
            return
        gap = w / (len(beads) + 1)
        for idx, (kind, n) in enumerate(beads):
            x, y = gap * (idx + 1), 30
            done = n <= self.i
            cur = n == self.i
            r = 3.0 + (gap * 0.30 if kind == "small" else gap * 0.42)
            r = min(r, 9 if kind == "small" else 12)
            if kind == "cross":
                cr.set_source_rgb(0.79, 0.64, 0.29) if done else cr.set_source_rgb(0.75, 0.72, 0.65)
                cr.rectangle(x - 2, y - 10, 4, 20)
                cr.rectangle(x - 7, y - 5, 14, 4)
                cr.fill()
                continue
            cr.arc(x, y, r, 0, 6.2832)
            if cur:
                cr.set_source_rgb(0.79, 0.64, 0.29)
            elif done:
                cr.set_source_rgb(0.12, 0.18, 0.30)
            else:
                cr.set_source_rgb(0.86, 0.83, 0.76)
            cr.fill()


class VersesPage(Gtk.Box):
    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.set_border_width(28)
        self.pack_start(label("Bible Verses", "title"), False, False, 0)
        bar = Gtk.Box(spacing=10)
        self.combo = Gtk.ComboBoxText()
        self.combo.append("All", "All topics")
        for c in verses.CATEGORIES:
            self.combo.append(c, c)
        self.combo.set_active_id("All")
        self.combo.connect("changed", lambda *_: self.filter())
        self.search = Gtk.SearchEntry(placeholder_text="Search words like “light” or “peace”…")
        self.search.connect("search-changed", lambda *_: self.filter())
        bar.pack_start(self.combo, False, False, 0)
        bar.pack_start(self.search, True, True, 0)
        self.pack_start(bar, False, False, 0)
        c = card()
        self.ref = label("", "card-title")
        self.text = label("", "verse", selectable=True)
        self.thought = label("", "thought")
        c.pack_start(self.ref, False, False, 0)
        c.pack_start(self.text, False, False, 6)
        c.pack_start(self.thought, False, False, 0)
        self.pack_start(scrolled(c), True, True, 0)
        nav = Gtk.Box(spacing=12)
        nav.pack_start(button("◀  Previous", lambda: self.move(-1)), False, False, 0)
        nav.pack_start(button("Verse of the Day", self.today), False, False, 0)
        self.count = label("", "pill", wrap=False)
        nav.set_center_widget(self.count)
        nav.pack_end(button("Next  ▶", lambda: self.move(1), True), False, False, 0)
        nav.pack_end(button("🎲  Surprise me", self.surprise), False, False, 0)
        self.pack_start(nav, False, False, 0)
        self.pack_start(label("Translation: Douay-Rheims (Challoner). Psalm numbers in [brackets] "
                              "match most modern Bibles.", "subtitle"), False, False, 0)
        self.items = list(verses.VERSES)
        self.i = 0
        self.today()

    def filter(self):
        cat = self.combo.get_active_id()
        q = self.search.get_text().lower().strip()
        self.items = [v for v in verses.VERSES
                      if (cat == "All" or v[1] == cat)
                      and (not q or q in v[2].lower() or q in v[0].lower() or q in v[3].lower())]
        self.i = 0
        self.render()

    def today(self):
        self.combo.set_active_id("All")
        self.search.set_text("")
        self.items = list(verses.VERSES)
        self.i = verses.verse_of_the_day(date.today())
        self.render()

    def move(self, step):
        if self.items:
            self.i = (self.i + step) % len(self.items)
            self.render()

    def surprise(self):
        if self.items:
            self.i = random.randrange(len(self.items))
            self.render()

    def render(self):
        if not self.items:
            self.ref.set_text("")
            self.text.set_text("No verses found. Try another word.")
            self.thought.set_text("")
            self.count.set_text("0 verses")
            return
        ref, cat, text, thought = self.items[self.i]
        self.ref.set_text(f"{ref.upper()}   ·   {cat.upper()}")
        self.text.set_text(f"“{text}”")
        self.thought.set_text(thought)
        self.count.set_text(f"{self.i + 1} of {len(self.items)}")


class JournalPage(Gtk.Box):
    KINDS = ["Prayer intention", "Thank you, God", "Reflection"]

    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.set_border_width(28)
        self.pack_start(label("My Prayer Journal", "title"), False, False, 0)
        self.pack_start(label("Write down who you're praying for, what you're thankful for, "
                              "or what's on your heart. Your journal stays on this computer.",
                              "subtitle"), False, False, 0)
        c = card("New entry")
        row = Gtk.Box(spacing=10)
        self.kind = Gtk.ComboBoxText()
        for k in self.KINDS:
            self.kind.append(k, k)
        self.kind.set_active(0)
        row.pack_start(self.kind, False, False, 0)
        c.pack_start(row, False, False, 0)
        self.entry = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR)
        self.entry.set_size_request(-1, 90)
        self.entry.set_left_margin(8)
        self.entry.set_top_margin(8)
        frame = Gtk.Frame()
        frame.add(self.entry)
        c.pack_start(frame, False, False, 0)
        c.pack_start(button("Save entry", self.add, True), False, False, 0)
        self.pack_start(c, False, False, 0)
        self.listbox = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.pack_start(scrolled(self.listbox), True, True, 0)
        self.entries = self.load()
        self.render()

    def load(self):
        try:
            with open(JOURNAL_FILE) as f:
                return json.load(f)
        except (OSError, ValueError):
            return []

    def save(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        tmp = JOURNAL_FILE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.entries, f, indent=2, ensure_ascii=False)
        os.replace(tmp, JOURNAL_FILE)

    def add(self):
        buf = self.entry.get_buffer()
        text = buf.get_text(buf.get_start_iter(), buf.get_end_iter(), False).strip()
        if not text:
            return
        self.entries.insert(0, {"date": datetime.now().isoformat(timespec="minutes"),
                                "kind": self.kind.get_active_id(), "text": text,
                                "answered": False})
        buf.set_text("")
        self.save()
        self.render()

    def toggle(self, i):
        self.entries[i]["answered"] = not self.entries[i].get("answered")
        self.save()
        self.render()

    def delete(self, i):
        dlg = Gtk.MessageDialog(transient_for=self.get_toplevel(), modal=True,
                                message_type=Gtk.MessageType.QUESTION,
                                buttons=Gtk.ButtonsType.YES_NO,
                                text="Delete this journal entry?")
        if dlg.run() == Gtk.ResponseType.YES:
            del self.entries[i]
            self.save()
            self.render()
        dlg.destroy()

    def render(self):
        for r in self.listbox.get_children():
            self.listbox.remove(r)
        if not self.entries:
            self.listbox.add(label("No entries yet. Your first one will appear here.", "subtitle"))
        for i, e in enumerate(self.entries):
            c = card(f"{e['kind']}  ·  {datetime.fromisoformat(e['date']).strftime('%b %-d, %Y %-I:%M %p')}")
            c.set_margin_bottom(10)
            c.pack_start(label(e["text"], "big", selectable=True), False, False, 0)
            row = Gtk.Box(spacing=8)
            if e["kind"] == "Prayer intention":
                txt = "✔ Prayer answered!" if e.get("answered") else "Mark as answered"
                row.pack_start(button(txt, lambda i=i: self.toggle(i)), False, False, 0)
            row.pack_end(button("Delete", lambda i=i: self.delete(i)), False, False, 0)
            c.pack_start(row, False, False, 0)
            self.listbox.add(c)
        self.listbox.show_all()


class SettingsPage(Gtk.Box):
    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.app = app
        self.set_border_width(28)
        self.pack_start(label("Settings", "title"), False, False, 0)
        c = card("Calendar region")
        c.pack_start(label("Some feasts move to Sunday in the United States (Epiphany, "
                           "Ascension, Corpus Christi)."), False, False, 0)
        combo = Gtk.ComboBoxText()
        combo.append("US", "United States (USCCB)")
        combo.append("UNIVERSAL", "Universal Roman Calendar")
        combo.set_active_id(app.region)
        combo.connect("changed", lambda cb: app.set_region(cb.get_active_id()))
        c.pack_start(combo, False, False, 0)
        self.pack_start(c, False, False, 0)
        lk = card("App look")
        lk.pack_start(label("Choose how Lumen Faith looks. “Match my desktop” follows the "
                            "Windows 98 or Mac OS X style you picked in Welcome to Lumen."), False, False, 0)
        lcombo = Gtk.ComboBoxText()
        for key, name in LOOK_NAMES:
            lcombo.append(key, name)
        lcombo.set_active_id(app.look)
        lcombo.connect("changed", lambda cb: app.set_look(cb.get_active_id()))
        lk.pack_start(lcombo, False, False, 0)
        self.pack_start(lk, False, False, 0)
        about = card("About")
        about.pack_start(label("Lumen Faith is free software made for families, schools and parishes. "
                               "Prayers are traditional public-domain texts. Bible verses are from the "
                               "Douay-Rheims (Challoner) translation. The calendar is a family guide; "
                               "your parish or diocese has the final word on local feasts."), False, False, 0)
        self.pack_start(about, False, False, 0)


PAGES = [
    ("today", "☀  Today", TodayPage),
    ("calendar", "📅  Calendar", CalendarPage),
    ("prayers", "🙏  Prayers", PrayersPage),
    ("rosary", "📿  Rosary", RosaryPage),
    ("verses", "📖  Bible Verses", VersesPage),
    ("journal", "✏  Journal", JournalPage),
    ("settings", "⚙  Settings", SettingsPage),
]


class FaithWindow(Gtk.ApplicationWindow):
    def __init__(self, application, start_page="today"):
        super().__init__(application=application, title=APP_TITLE)
        self.set_default_size(1120, 760)
        self.set_icon_name("lumen-faith")
        self.cfg = load_config()
        self.region = self.cfg.get("region", "US")
        self.look = self.cfg.get("look", "auto")
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE)
        self.pages = {}
        side = Gtk.ListBox()
        side.get_style_context().add_class("sidebar-list")
        self.side_rows = {}
        for key, title, cls in PAGES:
            page = cls(self)
            self.pages[key] = page
            self.stack.add_named(page, key)
            row = Gtk.ListBoxRow()
            row.add(label(title, wrap=False))
            row.key = key
            self.side_rows[key] = row
            side.add(row)
        side.connect("row-selected", lambda _lb, r: r and self.stack.set_visible_child_name(r.key))
        side.set_size_request(220, -1)
        box = Gtk.Box()
        box.pack_start(side, False, False, 0)
        box.pack_start(self.stack, True, True, 0)
        self.add(box)
        self.side = side
        self.connect("key-press-event", self.on_key)
        self.show_all()
        self.show(start_page)

    def show(self, key, *_):
        if key in self.side_rows:
            self.side.select_row(self.side_rows[key])

    def open_prayer(self, name):
        self.show("prayers")
        self.pages["prayers"].select(name)

    def save_config(self):
        self.cfg.update({"region": self.region, "look": self.look})
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            json.dump(self.cfg, f)

    def set_region(self, region):
        self.region = region
        self.save_config()
        self.pages["today"].refresh()
        self.pages["calendar"].update()

    def set_look(self, look):
        self.look = look
        self.save_config()
        self.get_application().provider.load_from_data(css_for(look))

    def on_key(self, _w, ev):
        if self.stack.get_visible_child_name() == "rosary" and not isinstance(self.get_focus(), Gtk.Entry):
            if ev.keyval in (Gdk.KEY_space, Gdk.KEY_Right):
                self.pages["rosary"].next()
                return True
            if ev.keyval == Gdk.KEY_Left:
                self.pages["rosary"].back()
                return True
        return False


class FaithApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.lumenos.Faith",
                         flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.start_page = "today"

    def do_command_line(self, cmdline):
        self.start_page = "today"
        for a in cmdline.get_arguments()[1:]:
            if a.startswith("--page="):
                self.start_page = a.split("=", 1)[1]
        self.activate()
        return 0

    def do_activate(self):
        win = self.get_active_window()
        if win:
            win.show(self.start_page)
            win.present()
            return
        self.provider = Gtk.CssProvider()
        self.provider.load_from_data(css_for(load_config().get("look", "auto")))
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.provider,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        FaithWindow(self, self.start_page)


def main(argv=None):
    return FaithApp().run(argv or sys.argv)
