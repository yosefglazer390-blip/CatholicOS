"""Lumen Learning Games — gentle, Catholic-themed learning games for kids."""
import json
import os
import random
import shutil
import subprocess
import sys

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk  # noqa: E402

from . import games_data as D  # noqa: E402
from .app import card, css_for, label, pad  # noqa: E402

DATA_DIR = os.path.join(GLib.get_user_data_dir(), "lumen-games")
STATE = os.path.join(DATA_DIR, "progress.json")

GAMES_CSS = """
.games-title { font-size: 30px; font-weight: bold; }
.stars { font-size: 22px; font-weight: bold; }
.game-card { padding: 18px; }
.game-emoji { font-size: 54px; }
.game-name { font-size: 20px; font-weight: bold; }
.game-question { font-size: 26px; font-weight: bold; }
.hint { font-size: 20px; }
button.choice { padding: 14px 18px; min-height: 40px; }
button.choice label { font-size: 21px; }
button.level { padding: 8px 14px; }
button.level label { font-size: 16px; }
button.level.on { font-weight: bold; }
button.correct, button.correct:hover, button.correct:disabled { background-image: none; background-color: #3fa34d; }
button.correct label, button.correct:disabled label { color: #ffffff; }
button.wrong, button.wrong:hover, button.wrong:disabled { background-image: none; background-color: #d9534f; }
button.wrong label, button.wrong:disabled label { color: #ffffff; }
button.memory { min-width: 96px; min-height: 96px; }
button.memory label { font-size: 44px; }
button.letter { min-width: 56px; min-height: 56px; }
button.letter label { font-size: 28px; font-weight: bold; }
.answer-word { font-size: 40px; font-weight: bold; letter-spacing: 8px; }
.garden { font-size: 40px; }
.feedback { font-size: 20px; font-weight: bold; }
.celebrate { font-size: 64px; }
"""


def load_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"stars": 0, "level": 1}


def save_state(state):
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f)
    os.replace(tmp, STATE)


def big_button(text, cb, *classes):
    b = Gtk.Button(label=text)
    for c in classes:
        b.get_style_context().add_class(c)
    b.connect("clicked", lambda *_: cb())
    return b


def speak(text):
    """Read text aloud (speech-dispatcher, installed with the Orca screen reader)."""
    for cmd in (["spd-say", "-w", "-r", "-20", text], ["espeak-ng", "-s", "140", text]):
        if shutil.which(cmd[0]):
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
    return False


def speak_button(get_text):
    b = big_button("🔊 Read to me", lambda: speak(get_text()), "level")
    b.set_halign(Gtk.Align.CENTER)
    return b


def set_class(widget, cls, on=True):
    ctx = widget.get_style_context()
    (ctx.add_class if on else ctx.remove_class)(cls)


class GamePage(Gtk.Box):
    """Common frame: back button, title, star counter, body, feedback line."""
    title = ""

    def __init__(self, win):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        self.win = win
        pad(self, 24)
        top = Gtk.Box(spacing=12)
        top.pack_start(big_button("◀  All games", win.go_home, "level"), False, False, 0)
        self.title_lbl = label(self.title, "games-title", wrap=False)
        top.set_center_widget(self.title_lbl)
        self.star_lbl = label("", "stars", wrap=False)
        top.pack_end(self.star_lbl, False, False, 0)
        self.pack_start(top, False, False, 0)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self.pack_start(self.body, True, True, 0)
        self.feedback = label("", "feedback", xalign=0.5)
        self.pack_start(self.feedback, False, False, 0)

    def refresh_stars(self):
        self.star_lbl.set_text(f"⭐ {self.win.state['stars']}")

    def clear(self):
        for c in self.body.get_children():
            self.body.remove(c)
        self.feedback.set_text("")

    def start(self):
        self.refresh_stars()

    def celebrate(self, stars, message):
        self.win.add_stars(stars)
        self.refresh_stars()
        self.clear()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, valign=Gtk.Align.CENTER)
        box.pack_start(label(" ".join(random.sample(D.STICKERS, 3)), "celebrate", xalign=0.5), False, False, 0)
        box.pack_start(label(message, "game-question", xalign=0.5), False, False, 0)
        box.pack_start(label(f"You earned {stars} ⭐!", "hint", xalign=0.5), False, False, 0)
        row = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER)
        row.pack_start(big_button("Play again", self.start, "choice", "suggested-action"), False, False, 0)
        row.pack_start(big_button("Pick another game", self.win.go_home, "choice"), False, False, 0)
        box.pack_start(row, False, False, 0)
        self.body.pack_start(box, True, True, 0)
        self.body.show_all()


# ------------------------------------------------------------------ Quiz
class QuizPage(GamePage):
    title = "Bible & Saints Quiz"

    def start(self):
        super().start()
        pool = [q for q in D.QUIZ if q[0] == self.win.level]
        self.questions = random.sample(pool, min(8, len(pool)))
        self.i = 0
        self.score = 0
        self.show()

    def show(self):
        self.clear()
        lvl, q, right, wrong, note = self.questions[self.i]
        self.body.pack_start(label(f"Question {self.i + 1} of {len(self.questions)}", "subtitle", xalign=0.5), False, False, 0)
        self.body.pack_start(label(q, "game-question", xalign=0.5), False, False, 8)
        grid = Gtk.Grid(column_spacing=14, row_spacing=14, column_homogeneous=True)
        opts = [right] + wrong
        random.shuffle(opts)
        self.body.pack_start(speak_button(lambda: q + " Is it: " + ", or ".join(opts) + "?"), False, False, 0)
        self.buttons = []
        for n, o in enumerate(opts):
            b = big_button(o, lambda o=o: self.answer(o), "choice")
            b.answer = o
            self.buttons.append(b)
            grid.attach(b, n % 2, n // 2, 1, 1)
        self.body.pack_start(grid, False, False, 0)
        self.note = label("", "hint", xalign=0.5)
        self.body.pack_start(self.note, False, False, 0)
        self.next_btn = big_button("Next  ▶", self.next, "choice", "suggested-action")
        self.next_btn.set_halign(Gtk.Align.CENTER)
        self.next_btn.set_no_show_all(True)
        self.body.pack_start(self.next_btn, False, False, 0)
        self.body.show_all()

    def answer(self, choice):
        _l, _q, right, _w, note = self.questions[self.i]
        for b in self.buttons:
            b.set_sensitive(False)
            if b.answer == right:
                set_class(b, "correct")
            elif b.answer == choice:
                set_class(b, "wrong")
        if choice == right:
            self.score += 1
            self.feedback.set_text(random.choice(["✔ Great job!", "✔ You got it!", "✔ Wonderful!", "✔ That's right!"]))
        else:
            self.feedback.set_text(f"Good try! The answer is: {right}")
        self.note.set_text("💡 " + note)
        self.next_btn.show()
        if self.win.level == 0:
            speak(self.feedback.get_text().replace("✔", "") + " " + note)

    def next(self):
        self.i += 1
        if self.i >= len(self.questions):
            self.celebrate(max(1, self.score), f"You got {self.score} out of {len(self.questions)}!")
        else:
            self.show()


# ------------------------------------------------------------------ Memory
class MemoryPage(GamePage):
    title = "Memory Match"

    def start(self):
        super().start()
        self.clear()
        pairs = [6, 8, 10][self.win.level]
        symbols = random.sample(D.MEMORY_SYMBOLS, pairs) * 2
        random.shuffle(symbols)
        cols = 4 if pairs == 6 else 5 if pairs == 10 else 4
        self.body.pack_start(label("Find the matching pairs!", "hint", xalign=0.5), False, False, 0)
        grid = Gtk.Grid(column_spacing=10, row_spacing=10, halign=Gtk.Align.CENTER)
        self.cards, self.open, self.found, self.moves, self.busy = [], [], 0, 0, False
        for n, sym in enumerate(symbols):
            b = Gtk.Button(label="❓")
            set_class(b, "memory")
            b.sym = sym
            b.connect("clicked", self.flip)
            self.cards.append(b)
            grid.attach(b, n % cols, n // cols, 1, 1)
        self.pairs = pairs
        self.body.pack_start(grid, False, False, 0)
        self.body.show_all()

    def flip(self, b):
        if self.busy or b in self.open or not b.get_sensitive():
            return
        b.set_label(b.sym)
        self.open.append(b)
        if len(self.open) == 2:
            self.moves += 1
            a, c = self.open
            if a.sym == c.sym:
                for x in (a, c):
                    x.set_sensitive(False)
                    set_class(x, "correct")
                self.open = []
                self.found += 1
                self.feedback.set_text("✔ A match!")
                if self.found == self.pairs:
                    stars = 3 if self.moves <= self.pairs * 2 else 2
                    GLib.timeout_add(700, lambda: self.celebrate(stars, f"All matched in {self.moves} tries!") and False)
            else:
                self.busy = True
                self.feedback.set_text("Not a match. Try again!")
                GLib.timeout_add(900, self.hide_open)

    def hide_open(self):
        for x in self.open:
            x.set_label("❓")
        self.open = []
        self.busy = False
        return False


# ------------------------------------------------------------------ Math
class MathPage(GamePage):
    title = "Math Garden"

    def make_problem(self):
        lvl = self.win.level
        if lvl == 0:
            if random.random() < 0.6:
                a, b = random.randint(0, 5), random.randint(0, 5)
                return f"{a} + {b}", a + b
            a = random.randint(1, 10)
            b = random.randint(0, a)
            return f"{a} − {b}", a - b
        if lvl == 1:
            r = random.random()
            if r < 0.35:
                a, b = random.randint(2, 12), random.randint(2, 9)
                return f"{a} + {b}", a + b
            if r < 0.7:
                a = random.randint(8, 20)
                b = random.randint(1, a)
                return f"{a} − {b}", a - b
            a, b = random.randint(1, 5), random.randint(1, 10)
            return f"{a} × {b}", a * b
        if random.random() < 0.6:
            a, b = random.randint(2, 12), random.randint(2, 12)
            return f"{a} × {b}", a * b
        b, ans = random.randint(2, 12), random.randint(2, 12)
        return f"{b * ans} ÷ {b}", ans

    def start(self):
        super().start()
        self.i, self.score = 0, 0
        self.show()

    def show(self):
        self.clear()
        self.body.pack_start(label("Every right answer grows a flower!", "hint", xalign=0.5), False, False, 0)
        self.garden = label(("🌷" * self.score + "🌱" * (10 - self.score)), "garden", xalign=0.5, wrap=False)
        self.body.pack_start(self.garden, False, False, 0)
        text, ans = self.make_problem()
        self.ans = ans
        self.body.pack_start(label(f"{text} = ?", "answer-word", xalign=0.5), False, False, 8)
        spoken = text.replace("+", "plus").replace("−", "minus").replace("×", "times").replace("÷", "divided by")
        self.body.pack_start(speak_button(lambda: f"What is {spoken}?"), False, False, 0)
        opts = {ans}
        while len(opts) < 4:
            opts.add(max(0, ans + random.choice([-3, -2, -1, 1, 2, 3, 10, -10])))
        row = Gtk.Box(spacing=14, homogeneous=True)
        self.buttons = []
        for o in sorted(opts):
            b = big_button(str(o), lambda o=o: self.answer(o), "choice")
            b.value = o
            self.buttons.append(b)
            row.pack_start(b, True, True, 0)
        self.body.pack_start(row, False, False, 0)
        self.body.pack_start(label(f"Problem {self.i + 1} of 10", "subtitle", xalign=0.5), False, False, 0)
        self.body.show_all()

    def answer(self, o):
        for b in self.buttons:
            b.set_sensitive(False)
            if b.value == self.ans:
                set_class(b, "correct")
            elif b.value == o:
                set_class(b, "wrong")
        if o == self.ans:
            self.score += 1
            self.feedback.set_text("✔ Correct! A flower bloomed. 🌷")
        else:
            self.feedback.set_text(f"Almost! The answer is {self.ans}.")
        self.garden.set_text("🌷" * self.score + "🌱" * (10 - self.score))
        GLib.timeout_add(1300, self.next)

    def next(self):
        self.i += 1
        if self.i >= 10:
            self.celebrate(max(1, self.score // 2), f"Your garden has {self.score} flowers!")
        else:
            self.show()
        return False


# ------------------------------------------------------------------ Words
class WordsPage(GamePage):
    title = "Word Builder"

    def start(self):
        super().start()
        pool = [w for w in D.WORDS if w[0] == self.win.level]
        self.words = random.sample(pool, min(5, len(pool)))
        self.i, self.score = 0, 0
        self.show()

    def show(self):
        self.clear()
        _l, self.word, hint = self.words[self.i]
        self.typed = []
        self.body.pack_start(label(f"Word {self.i + 1} of {len(self.words)}", "subtitle", xalign=0.5), False, False, 0)
        self.body.pack_start(label("💡 " + hint, "game-question", xalign=0.5), False, False, 0)
        self.body.pack_start(speak_button(lambda: hint), False, False, 0)
        self.answer_lbl = label("", "answer-word", xalign=0.5, wrap=False)
        self.body.pack_start(self.answer_lbl, False, False, 0)
        letters = list(self.word)
        while True:
            random.shuffle(letters)
            if "".join(letters) != self.word or len(set(letters)) == 1:
                break
        row = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER)
        self.letter_btns = []
        for ch in letters:
            b = Gtk.Button(label=ch)
            set_class(b, "letter")
            b.connect("clicked", self.tap)
            self.letter_btns.append(b)
            row.pack_start(b, False, False, 0)
        self.body.pack_start(row, False, False, 0)
        ctl = Gtk.Box(spacing=12, halign=Gtk.Align.CENTER)
        ctl.pack_start(big_button("↩ Undo", self.undo, "level"), False, False, 0)
        ctl.pack_start(big_button("Skip word", self.skip, "level"), False, False, 0)
        self.body.pack_start(ctl, False, False, 0)
        self.update()
        self.body.show_all()

    def update(self):
        shown = "".join(b.get_label() for b in self.typed)
        self.answer_lbl.set_text(shown + "_" * (len(self.word) - len(shown)))

    def tap(self, b):
        self.typed.append(b)
        b.set_sensitive(False)
        self.update()
        if len(self.typed) == len(self.word):
            if "".join(x.get_label() for x in self.typed) == self.word:
                self.score += 1
                self.feedback.set_text("✔ You spelled it!")
                GLib.timeout_add(1100, self.next)
            else:
                self.feedback.set_text("Not quite. Try again!")
                GLib.timeout_add(900, self.reset_word)

    def undo(self):
        if self.typed:
            self.typed.pop().set_sensitive(True)
            self.update()

    def reset_word(self):
        for b in self.typed:
            b.set_sensitive(True)
        self.typed = []
        self.feedback.set_text("")
        self.update()
        return False

    def skip(self):
        self.feedback.set_text(f"The word was {self.word}.")
        GLib.timeout_add(1100, self.next)

    def next(self):
        self.i += 1
        if self.i >= len(self.words):
            self.celebrate(max(1, self.score), f"You built {self.score} words!")
        else:
            self.show()
        return False


# ------------------------------------------------------------------ Order
class OrderPage(GamePage):
    title = "Put It in Order"

    def start(self):
        super().start()
        pool = [p for p in D.ORDER if p[0] == self.win.level]
        self.puzzles = random.sample(pool, len(pool))
        self.i, self.mistakes = 0, 0
        self.show()

    def show(self):
        self.clear()
        _l, name, how, items = self.puzzles[self.i]
        self.items = items
        self.next_idx = 0
        self.body.pack_start(label(name, "game-question", xalign=0.5), False, False, 0)
        self.body.pack_start(label(how, "hint", xalign=0.5), False, False, 0)
        self.body.pack_start(speak_button(lambda: name + ". " + how), False, False, 0)
        self.placed = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.body.pack_start(self.placed, False, False, 0)
        shuffled = items[:]
        while shuffled == items:
            random.shuffle(shuffled)
        grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        for n, it in enumerate(shuffled):
            b = big_button(it, lambda it=it: None, "choice")
            b.item = it
            b.connect("clicked", self.tap)
            grid.attach(b, n % 2, n // 2, 1, 1)
        self.body.pack_start(grid, False, False, 0)
        self.body.show_all()

    def tap(self, b):
        if b.item == self.items[self.next_idx]:
            b.set_sensitive(False)
            set_class(b, "correct")
            self.placed.pack_start(label(f"{self.next_idx + 1}.  {b.item}", "hint"), False, False, 0)
            self.placed.show_all()
            self.next_idx += 1
            self.feedback.set_text("✔ Yes!")
            if self.next_idx == len(self.items):
                self.feedback.set_text("✔ Perfect order!")
                GLib.timeout_add(1200, self.next)
        else:
            self.mistakes += 1
            self.feedback.set_text("Hmm, not yet. What comes next?")

    def next(self):
        self.i += 1
        if self.i >= min(3, len(self.puzzles)):
            stars = 3 if self.mistakes <= 2 else 2
            self.celebrate(stars, "You put everything in order!")
        else:
            self.show()
        return False


# ------------------------------------------------------------------ More games
# (package, name, description, command). Only these can be installed from here.
INSTALLED_APPS = [
    ("tuxpaint", "Tux Paint", "Draw and paint with fun stamps and sounds.", "tuxpaint"),
    ("tuxmath", "TuxMath", "Save the igloos by solving math problems!", "tuxmath"),
]
OPTIONAL_APPS = [
    ("gcompris-qt", "GCompris", "Over 100 activities: reading, counting, clocks, science, puzzles. Ages 2–10.", "gcompris-qt"),
    ("tuxtype", "Tux Typing", "Learn to type by catching fish with Tux the penguin.", "tuxtype"),
    ("ktuberling", "Potato Guy", "Build funny faces and scenes. Great for little ones.", "ktuberling"),
    ("khangman", "KHangMan", "Guess the word, letter by letter.", "khangman"),
    ("kgeography", "KGeography", "Learn countries, capitals and flags of the world.", "kgeography"),
    ("kturtle", "KTurtle", "First steps in programming: steer a turtle with code.", "kturtle"),
    ("stellarium", "Stellarium", "A planetarium: see the stars and planets God made.", "stellarium"),
]


class MorePage(GamePage):
    title = "More Learning Apps"

    def start(self):
        super().start()
        self.clear()
        self.body.pack_start(label("Apps marked “Install” need a grown-up's password the first time.",
                                   "hint", xalign=0.5), False, False, 0)
        lb = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        for pkg, name, desc, cmd in INSTALLED_APPS + OPTIONAL_APPS:
            row = Gtk.Box(spacing=14)
            row.set_border_width(10)
            text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            text.pack_start(label(name, "game-name"), False, False, 0)
            text.pack_start(label(desc), False, False, 0)
            row.pack_start(text, True, True, 0)
            if shutil.which(cmd):
                row.pack_end(big_button("▶ Play", lambda c=cmd: self.launch(c), "choice", "suggested-action"), False, False, 0)
            else:
                b = big_button("Install", lambda p=pkg: None, "choice")
                b.connect("clicked", lambda btn, p=pkg: self.install(p, btn))
                row.pack_end(b, False, False, 0)
            lb.add(row)
        sw = Gtk.ScrolledWindow()
        sw.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sw.add(lb)
        self.body.pack_start(sw, True, True, 0)
        self.body.show_all()

    def launch(self, cmd):
        try:
            subprocess.Popen([cmd])
        except OSError:
            self.feedback.set_text("That app couldn't start.")

    def install(self, pkg, btn):
        btn.set_sensitive(False)
        btn.set_label("Installing…")
        self.feedback.set_text("Installing… this can take a few minutes.")
        try:
            proc = Gio.Subprocess.new(["pkexec", "/usr/sbin/lumen-install-app", pkg],
                                      Gio.SubprocessFlags.STDOUT_SILENCE | Gio.SubprocessFlags.STDERR_SILENCE)
        except GLib.Error:
            self.feedback.set_text("Installing apps only works inside Lumen OS.")
            btn.set_sensitive(True)
            btn.set_label("Install")
            return
        proc.wait_async(None, self.installed, btn)

    def installed(self, proc, res, btn):
        proc.wait_finish(res)
        if proc.get_exit_status() == 0:
            self.feedback.set_text("✔ Installed! Have fun.")
            self.start()
        else:
            self.feedback.set_text("It didn't install. Check the internet connection, or ask a grown-up.")
            btn.set_sensitive(True)
            btn.set_label("Install")


# ------------------------------------------------------------------ Home
GAMES = [
    ("quiz", "📖", "Bible & Saints Quiz", "Questions about Jesus, Mary, the Bible and the saints."),
    ("memory", "🃏", "Memory Match", "Flip the cards and find the pairs."),
    ("math", "🌷", "Math Garden", "Solve problems to grow a garden."),
    ("words", "🔤", "Word Builder", "Unscramble faith words letter by letter."),
    ("order", "🔢", "Put It in Order", "Bible stories, the Rosary and the Church year."),
    ("more", "🎒", "More Learning Apps", "Tux Paint, TuxMath, GCompris and more."),
]


class GamesWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Learning Games")
        self.set_default_size(1000, 720)
        self.set_icon_name("lumen-games")
        self.state = load_state()
        self.level = self.state.get("level", 1)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE)
        self.pages = {"quiz": QuizPage(self), "memory": MemoryPage(self), "math": MathPage(self),
                      "words": WordsPage(self), "order": OrderPage(self), "more": MorePage(self)}
        self.stack.add_named(self.build_home(), "home")
        for k, p in self.pages.items():
            self.stack.add_named(p, k)
        self.stack.get_style_context().add_class("page")
        self.add(self.stack)
        self.show_all()

    def build_home(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        pad(box, 26)
        top = Gtk.Box(spacing=12)
        top.pack_start(label("🎮  Learning Games", "games-title", wrap=False), False, False, 0)
        self.home_stars = label("", "stars", wrap=False)
        top.pack_end(self.home_stars, False, False, 0)
        box.pack_start(top, False, False, 0)
        lv = Gtk.Box(spacing=10)
        lv.pack_start(label("Who's playing?", "hint", wrap=False), False, False, 0)
        self.level_btns = []
        for i, name in enumerate(D.LEVELS):
            b = big_button(name, lambda i=i: self.set_level(i), "level")
            self.level_btns.append(b)
            lv.pack_start(b, False, False, 0)
        box.pack_start(lv, False, False, 0)
        grid = Gtk.Grid(column_spacing=16, row_spacing=16, column_homogeneous=True, row_homogeneous=True)
        for n, (key, emoji, name, desc) in enumerate(GAMES):
            c = card()
            set_class(c, "game-card")
            c.pack_start(label(emoji, "game-emoji", xalign=0.5, wrap=False), False, False, 0)
            c.pack_start(label(name, "game-name", xalign=0.5), False, False, 0)
            c.pack_start(label(desc, xalign=0.5), False, False, 0)
            btn = Gtk.Button()
            btn.set_relief(Gtk.ReliefStyle.NONE)
            btn.add(c)
            btn.connect("clicked", lambda *_a, k=key: self.open_game(k))
            grid.attach(btn, n % 3, n // 3, 1, 1)
        box.pack_start(grid, True, True, 0)
        self.set_level(self.level, save=False)
        return box

    def set_level(self, i, save=True):
        self.level = i
        for n, b in enumerate(self.level_btns):
            set_class(b, "on", n == i)
            set_class(b, "suggested-action", n == i)
        if save:
            self.state["level"] = i
            save_state(self.state)
        self.refresh_home()

    def refresh_home(self):
        self.home_stars.set_text(f"⭐ {self.state.get('stars', 0)} stars")

    def add_stars(self, n):
        self.state["stars"] = self.state.get("stars", 0) + n
        save_state(self.state)
        self.refresh_home()

    def open_game(self, key):
        self.pages[key].start()
        self.stack.set_visible_child_name(key)

    def go_home(self):
        self.refresh_home()
        self.stack.set_visible_child_name("home")


class GamesApp(Gtk.Application):
    def __init__(self, start=None, level=None):
        super().__init__(application_id="org.lumenos.Games")
        self.start_page, self.start_level = start, level

    def do_activate(self):
        win = self.get_active_window()
        if win:
            win.present()
            return
        self.provider = Gtk.CssProvider()
        self.provider.load_from_data(css_for("auto", GAMES_CSS))
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.provider,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        win = GamesWindow(self)
        if self.start_level is not None:
            win.set_level(self.start_level, save=False)
        if self.start_page in win.pages:
            win.open_game(self.start_page)


def main(argv=None):
    argv = argv or sys.argv
    page = level = None
    for a in argv[1:]:
        if a.startswith("--game="):
            page = a.split("=", 1)[1]
        elif a.startswith("--level="):
            level = int(a.split("=", 1)[1])
    return GamesApp(page, level).run([argv[0]])
