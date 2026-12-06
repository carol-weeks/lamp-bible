#!/usr/bin/env python3
"""Time For Gold Bible App: the whole Bible plus Bible games, for blind and sighted people.

GTK3 app for NixOS. Read the King James Version or the World English Bible,
listen to it read aloud, search, bookmark, and play nine Bible games.
Every control works from the keyboard and is labelled for the Orca screen reader.
"""
import datetime
import gzip
import json
import math
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import wave
from collections import Counter

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk  # noqa: E402

import app_voices  # noqa: E402

try:
    gi.require_version("Atk", "1.0")
    from gi.repository import Atk  # noqa: E402
except (ValueError, ImportError):
    Atk = None
try:
    gi.require_version("Gst", "1.0")
    from gi.repository import Gst  # noqa: E402
    Gst.init(None)
except (ValueError, ImportError):
    Gst = None

APP_NAME = "Time For Gold Bible App"
HERE = os.path.dirname(os.path.realpath(__file__))
DATA = HERE
for _cand in (os.path.join(HERE, "..", "share", "lamp-bible"), HERE):
    if os.path.exists(os.path.join(_cand, "data", "kjv.tsv.gz")):
        DATA = os.path.realpath(_cand)
        break
sys.path.insert(0, DATA)
import lamp_data  # noqa: E402

# --------------------------------------------------------------------------
# Books and references
# --------------------------------------------------------------------------
BOOKS = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth",
    "1 Samuel", "2 Samuel", "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra",
    "Nehemiah", "Esther", "Job", "Psalms", "Proverbs", "Ecclesiastes", "Song of Solomon",
    "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
    "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah",
    "Malachi",
    "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians", "2 Corinthians",
    "Galatians", "Ephesians", "Philippians", "Colossians", "1 Thessalonians",
    "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus", "Philemon", "Hebrews", "James",
    "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation",
]
OT_COUNT = 39
PSALMS = 18
KEYS = [b.lower().replace(" ", "") for b in BOOKS]
ALIASES = {
    "psalm": 18, "ps": 18, "psa": 18, "song": 21, "songofsongs": 21, "canticles": 21,
    "revelations": 65, "rev": 65, "jn": 42, "jhn": 42, "mt": 39, "mk": 40, "lk": 41,
    "phil": 49, "php": 49, "phm": 56, "philem": 56, "jas": 58, "jude": 64, "judg": 6,
    "jdg": 6, "ezek": 25, "eze": 25,
}
TRANSLATIONS = {
    "kjv": ("King James Version", "kjv.tsv.gz"),
    "web": ("World English Bible", "web.tsv.gz"),
    "rv1909": ("Spanish: Reina-Valera 1909", "rv1909.tsv.gz"),
    "lsg": ("French: Louis Segond 1910", "lsg.tsv.gz"),
    "luther": ("German: Luther 1912", "luther.tsv.gz"),
    "almeida": ("Portuguese: Almeida", "almeida.tsv.gz"),
}
# The voice language for reading each translation aloud
VOICES = {"kjv": "en-us", "web": "en-us", "rv1909": "es", "lsg": "fr", "luther": "de", "almeida": "pt"}


def book_number(key):
    key = key.lower().replace(" ", "").replace(".", "")
    if not key:
        return None
    if key in ALIASES:
        return ALIASES[key]
    if key in KEYS:
        return KEYS.index(key)
    for i, k in enumerate(KEYS):
        if k.startswith(key):
            return i
    return None


def parse_ref(text):
    """'John 3:16', 'jn 3 16', 'Psalm 23', '1 cor 13:4' -> (book, chapter, verse or None)."""
    t = " " + text.strip().lower() + " "
    for words, n in ((("first", "1st", "i"), "1"), (("second", "2nd", "ii"), "2"),
                     (("third", "3rd", "iii"), "3")):
        for w in words:
            t = re.sub(r"^ " + w + r" (?=[a-z])", " " + n + " ", t)
    m = re.match(r"^\s*(\d?)\s*([a-z][a-z .]*?)\.?\s*(?:(\d+)(?:\s*[:. v]\s*(\d+))?)?\s*$", t)
    if not m:
        return None
    b = book_number(m.group(1) + m.group(2))
    if b is None:
        return None
    ch = int(m.group(3)) if m.group(3) else 1
    v = int(m.group(4)) if m.group(4) else None
    return b, ch, v


def book_title(b, chapter=None):
    if b == PSALMS and chapter is not None:
        return "Psalm"
    return BOOKS[b]


def ref_text(b, c, v=None):
    name = book_title(b, c)
    return f"{name} {c}" + (f":{v}" if v else "")


def daily_devotional(day):
    """The devotional for a date. The 31 devotionals are shuffled into a new order each month, and
    every day also gets its own companion verse and question, so each day of the year is different."""
    order = list(range(len(lamp_data.DEVOTIONALS)))
    random.Random(day.year * 100 + day.month).shuffle(order)
    dev = lamp_data.DEVOTIONALS[order[(day.day - 1) % len(order)]]
    n = day.toordinal()
    companion = lamp_data.FAMOUS[n % len(lamp_data.FAMOUS)]
    question = lamp_data.VERSE_REFLECTIONS[(n // 3) % len(lamp_data.VERSE_REFLECTIONS)]
    return dev, companion, question


def spoken(text):
    """Make text friendlier for the built-in voice."""
    text = text.replace("LORD", "Lord").replace("GOD", "God").replace("_____", "blank")
    text = re.sub(r"(\d+):(\d+)-(\d+)", r"\1 verses \2 to \3", text)
    text = re.sub(r"(\d+):(\d+)", r"\1 verse \2", text)
    return text


# --------------------------------------------------------------------------
# Bible text
# --------------------------------------------------------------------------
class Bible:
    def __init__(self, code):
        self.code = code
        self.name, fname = TRANSLATIONS[code]
        self.books = [[] for _ in BOOKS]
        self._vocab = None
        with gzip.open(os.path.join(DATA, "data", fname), "rt", encoding="utf-8") as f:
            for line in f:
                b, c, v, t = line.rstrip("\n").split("\t", 3)
                b, c, v = int(b) - 1, int(c), int(v)
                chs = self.books[b]
                while len(chs) < c:
                    chs.append([])
                vs = chs[c - 1]
                while len(vs) < v:
                    vs.append("")
                vs[v - 1] = t

    def chapters(self, b):
        return len(self.books[b])

    def verses(self, b, c):
        if 0 <= b < len(self.books) and 1 <= c <= len(self.books[b]):
            return self.books[b][c - 1]
        return []

    def verse(self, b, c, v):
        vs = self.verses(b, c)
        return vs[v - 1] if 1 <= v <= len(vs) else None

    def all_verses(self):
        for b, chs in enumerate(self.books):
            for c, vs in enumerate(chs, 1):
                for v, t in enumerate(vs, 1):
                    yield b, c, v, t

    def vocab(self):
        """Every word that appears at least twice in this translation."""
        if self._vocab is None:
            cnt = Counter()
            for _b, _c, _v, t in self.all_verses():
                cnt.update(re.findall(r"[a-z]+", t.lower()))
            self._vocab = {w for w, n in cnt.items() if n >= 2 and len(w) >= 3}
        return self._vocab


MISSING = "This verse is not included in this translation."


class Dictionary:
    """Easton's Bible Dictionary (1897, public domain)."""

    def __init__(self):
        self.terms, self.text = [], {}
        with gzip.open(os.path.join(DATA, "data", "easton.tsv.gz"), "rt", encoding="utf-8") as f:
            for line in f:
                term, body = line.rstrip("\n").split("\t", 1)
                self.terms.append(term)
                self.text[term] = body.replace("\\n", "\n\n")
        self.lower = [t.lower() for t in self.terms]

    def find(self, query, limit=300):
        q = query.strip().lower()
        if not q:
            return self.terms[:limit]
        exact = [t for t, low in zip(self.terms, self.lower) if low == q]
        starts = [t for t, low in zip(self.terms, self.lower) if low.startswith(q) and low != q]
        inside = [t for t, low in zip(self.terms, self.lower) if q in low and not low.startswith(q)]
        return (exact + starts + inside)[:limit]

# --------------------------------------------------------------------------
# Speech and sound
# --------------------------------------------------------------------------
class Speaker:
    """The voice chosen in app_voices. Messages queue; each may have a callback for when it finishes."""

    def __init__(self):
        self.exe = shutil.which("espeak-ng") or shutil.which("espeak")
        self.proc = None
        self.cb = None
        self.queue = []
        self.rate = 170
        self.voice = "en-us"
        self.poll_id = None

    def say(self, text, urgent=False, done=None, voice=None):
        if urgent:
            self.stop()
        if not text or not self.exe:
            return
        self.queue.append((spoken(text), done, voice or "en-us"))
        if self.poll_id is None:
            self.poll_id = GLib.timeout_add(60, self._tick)

    def _tick(self):
        if self.proc is not None:
            if self.proc.poll() is None:
                return True
            self.proc = None
            cb, self.cb = self.cb, None
            if cb:
                cb()
        if self.proc is None and self.queue:
            text, self.cb, voice = self.queue.pop(0)
            try:
                self.proc = app_voices.start(text, self.rate, voice)
            except OSError:
                self.proc, self.cb = None, None
        if self.proc is not None or self.queue:
            return True
        self.poll_id = None
        return False

    def stop(self):
        self.queue.clear()
        self.cb = None
        if self.proc is not None and self.proc.poll() is None:
            self.proc.terminate()
        self.proc = None


class Sounds:
    """Small sound effects, made once into WAV files and played with GStreamer."""
    RATE = 22050

    def __init__(self):
        self.enabled = True
        self.playing = []
        self.dir = os.path.join(GLib.get_user_cache_dir(), "lamp-bible", "sounds-1")
        self.ok = Gst is not None and Gst.ElementFactory.find("playbin") is not None
        if self.ok:
            try:
                self.make_all()
            except OSError:
                self.ok = False

    def tone(self, freq, dur, vol=0.35, decay=5.0, f_end=None, bell=False):
        n = int(self.RATE * dur)
        out, ph = [], 0.0
        for i in range(n):
            t = i / self.RATE
            f = freq if f_end is None else freq + (f_end - freq) * i / n
            ph += 2 * math.pi * f / self.RATE
            s = math.sin(ph) + 0.3 * math.sin(2 * ph) + (0.2 * math.sin(3.01 * ph) if bell else 0)
            env = min(1.0, t / 0.008) * math.exp(-t * decay) * min(1.0, (dur - t) * 40)
            out.append(s * env * vol)
        return out

    def mix(self, parts):
        end = max(int(off * self.RATE) + len(s) for off, s in parts)
        buf = [0.0] * end
        for off, s in parts:
            o = int(off * self.RATE)
            for i, v in enumerate(s):
                buf[o + i] += v
        return buf

    def write(self, name, samples):
        path = os.path.join(self.dir, name + ".wav")
        if os.path.exists(path):
            return
        with wave.open(path + ".tmp", "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(self.RATE)
            w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 30000)) for v in samples))
        os.replace(path + ".tmp", path)

    def make_all(self):
        os.makedirs(self.dir, exist_ok=True)
        t, m = self.tone, self.mix
        notes = {
            "click": lambda: t(880, 0.06, 0.25, 40),
            "page": lambda: m([(0, t(520, 0.12, 0.25, 20, 700)), (0.06, t(780, 0.12, 0.2, 20, 900))]),
            "correct": lambda: m([(0, t(659, 0.25, 0.3, 8, bell=True)), (0.12, t(988, 0.45, 0.3, 6, bell=True))]),
            "wrong": lambda: m([(0, t(311, 0.3, 0.3, 6)), (0.2, t(233, 0.5, 0.3, 5))]),
            "win": lambda: m([(i * 0.14, t(f, 0.6, 0.28, 4, bell=True))
                              for i, f in enumerate([523, 659, 784, 1047])] +
                             [(0.6, t(784, 1.0, 0.2, 2, bell=True)), (0.6, t(1319, 1.0, 0.2, 2, bell=True))]),
            "done": lambda: m([(0, t(523, 0.4, 0.3, 5, bell=True)), (0.2, t(659, 0.6, 0.3, 4, bell=True))]),
            "hint": lambda: m([(0, t(1200, 0.1, 0.18, 25)), (0.08, t(1500, 0.15, 0.18, 20))]),
            "start": lambda: m([(0, t(392, 0.3, 0.25, 6, bell=True)), (0.1, t(523, 0.3, 0.25, 6, bell=True)),
                                (0.2, t(659, 0.5, 0.25, 5, bell=True))]),
            "bookmark": lambda: m([(0, t(1047, 0.2, 0.25, 10, bell=True)), (0.07, t(1319, 0.35, 0.22, 8, bell=True))]),
            "letter": lambda: t(700, 0.08, 0.22, 30),
        }
        for name, fn in notes.items():
            if not os.path.exists(os.path.join(self.dir, name + ".wav")):
                self.write(name, fn())

    def play(self, name):
        if not (self.ok and self.enabled):
            return
        pb = Gst.ElementFactory.make("playbin", None)
        if pb is None:
            return
        pb.set_property("uri", GLib.filename_to_uri(os.path.join(self.dir, name + ".wav"), None))
        bus = pb.get_bus()
        bus.add_signal_watch()
        bus.connect("message", self._on_message, pb)
        self.playing.append(pb)
        pb.set_state(Gst.State.PLAYING)

    def _on_message(self, bus, msg, pb):
        if msg.type in (Gst.MessageType.EOS, Gst.MessageType.ERROR):
            pb.set_state(Gst.State.NULL)
            bus.remove_signal_watch()
            if pb in self.playing:
                self.playing.remove(pb)


def screen_reader_running():
    try:
        return subprocess.run(["pgrep", "-x", "orca"], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL).returncode == 0
    except OSError:
        return False


# --------------------------------------------------------------------------
# Settings
# --------------------------------------------------------------------------
CONFIG_DIR = os.path.join(GLib.get_user_config_dir(), "lamp-bible")
PROFILE_DIR = os.path.join(CONFIG_DIR, "profiles")
OLD_CONFIG = os.path.join(CONFIG_DIR, "settings.json")


def profile_file(profile):
    safe = re.sub(r"[^A-Za-z0-9 _-]", "", profile).strip() or "Me"
    return os.path.join(PROFILE_DIR, safe + ".json")


def list_profiles():
    try:
        names = sorted(f[:-5] for f in os.listdir(PROFILE_DIR) if f.endswith(".json"))
    except OSError:
        names = []
    return names or ["Me"]


def current_profile():
    try:
        with open(os.path.join(CONFIG_DIR, "current.txt")) as f:
            name_ = f.read().strip()
            if name_:
                return name_
    except OSError:
        pass
    return "Me"


def set_current_profile(profile):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    with open(os.path.join(CONFIG_DIR, "current.txt"), "w") as f:
        f.write(profile)


DEFAULTS = {"translation": "kjv", "book": 42, "chapter": 3, "verse": 16, "bookmarks": [],
            "rate": 170, "numbers": True, "auto_next": True, "game_voice": None,
            "sounds": True, "size": "Normal", "look": "System", "best": {},
            "read_with": "voice", "highlights": {}, "hl_color": "Yellow",
            "streak": 0, "best_streak": 0, "last_day": None, "diamonds": 0, "unlocked": [],
            "read_log": {"date": None, "chapters": []}, "plan": {"key": "year", "day": 0},
            "devo": 0, "topic": 0, "house": {"rooms": ["living"], "items": []},
            "avatar": {"name": "", "skin": "#c68e68", "hair": "short", "haircolor": "#1d1a17",
                       "shirt": "#3a6fd8", "extra": "none", "friend": "none"}}
HL_COLORS = {"Yellow": "#fff3a0", "Green": "#c8f0c0", "Blue": "#c4ddff", "Pink": "#ffd0e4"}
HL_DARK = {"Yellow": "#6b5b00", "Green": "#245c24", "Blue": "#1f3f73", "Pink": "#702848"}
P_TODAY, P_READ, P_SEARCH, P_DICT, P_SAVED, P_GAMES, P_KIDS, P_MUSIC, P_HOUSE, P_SETTINGS = range(10)
TAB_TITLES = ["Today", "Read", "Search", "Dictionary", "Saved Verses", "Games", "Kids", "Music", "My House",
              "Settings"]
DIAMONDS_PER_DAY = 4
SIZES = {"Normal": None, "Large": 15, "Extra large": 19, "Huge": 25}
LOOKS = ["System", "Dark", "High contrast"]
DEVO_TYPES = ["Daily devotional", "Verse of the day reflection", "Devotional by topic",
              "Psalm and Proverb of the day", "Reading plan"]


def load_settings(profile=None):
    """Load one person's progress. Each person (profile) has their own file."""
    profile = profile or current_profile()
    # Move progress saved before profiles existed into the first profile.
    if os.path.exists(OLD_CONFIG) and not os.path.isdir(PROFILE_DIR):
        os.makedirs(PROFILE_DIR, exist_ok=True)
        os.replace(OLD_CONFIG, profile_file("Me"))
    s = json.loads(json.dumps(DEFAULTS))
    try:
        with open(profile_file(profile)) as f:
            s.update(json.load(f))
    except (OSError, ValueError):
        pass
    s["_profile"] = profile
    if s["game_voice"] is None:
        s["game_voice"] = not screen_reader_running()
    if s["translation"] not in TRANSLATIONS:
        s["translation"] = "kjv"
    for key in ("house", "avatar", "read_log", "plan"):
        merged = json.loads(json.dumps(DEFAULTS[key]))
        if isinstance(s.get(key), dict):
            merged.update(s[key])
        s[key] = merged
    return s


def save_settings(s):
    try:
        path = profile_file(s.get("_profile", "Me"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".tmp", "w") as f:
            json.dump({k: v for k, v in s.items() if k != "_profile"}, f, indent=1)
        os.replace(path + ".tmp", path)
    except OSError:
        pass


# Progress that can move between the computer and the phone: (desktop key, phone key)
PORTABLE = [("streak", "streak"), ("best_streak", "bestStreak"), ("last_day", "lastDay"), ("diamonds", "diamonds"),
            ("bookmarks", "bookmarks"), ("highlights", "highlights"), ("best", "best"), ("house", "house"),
            ("avatar", "avatar"), ("read_log", "readLog"), ("plan", "plan"), ("translation", "translation")]


def export_progress(s):
    return {"lampBibleBackup": 1, "profile": s.get("_profile", "Me"),
            "data": {phone: s[desk] for desk, phone in PORTABLE}}


def import_progress(s, backup):
    """Copy progress from a backup made on the computer or the phone. Returns True if it worked."""
    if not isinstance(backup, dict) or backup.get("lampBibleBackup") != 1 or not isinstance(backup.get("data"), dict):
        return False
    for desk, phone in PORTABLE:
        if phone in backup["data"] and type(backup["data"][phone]) is type(DEFAULTS[desk]) or \
                (phone in backup["data"] and DEFAULTS[desk] is None):
            s[desk] = backup["data"][phone]
    return True


# --------------------------------------------------------------------------
# Small widget helpers
# --------------------------------------------------------------------------
def name(widget, text, desc=None):
    acc = widget.get_accessible()
    if acc is not None:
        acc.set_name(text)
        if desc:
            acc.set_description(desc)
    # Pop-up tips would cover the text in lists and reading areas, so only small controls get them.
    if desc and not isinstance(widget, (Gtk.ListBox, Gtk.TextView)):
        widget.set_tooltip_text(desc)
    return widget


def heading(text):
    lab = Gtk.Label(xalign=0, wrap=True)
    lab.set_markup("<big><b>" + GLib.markup_escape_text(text) + "</b></big>")
    if Atk is not None:
        acc = lab.get_accessible()
        if acc is not None:
            acc.set_role(Atk.Role.HEADING)
    return lab


def labelled(text, widget, expand=True):
    box = Gtk.Box(spacing=6)
    lab = Gtk.Label(label=text, use_underline=True, xalign=0)
    lab.set_mnemonic_widget(widget)
    if isinstance(widget, Gtk.Entry):  # text and number boxes: give the screen reader the visible label
        acc = widget.get_accessible()
        if not acc.get_name():
            acc.set_name(text.replace("_", ""))
    box.pack_start(lab, False, False, 0)
    box.pack_start(widget, expand, expand, 0)
    return box


def wrap_label(b):
    """Let a button's words wrap, so they are never cut off when the text is large."""
    lab = b.get_child()
    if isinstance(lab, Gtk.Label):
        lab.set_line_wrap(True)
    return b


def button(text, cb, desc=None):
    """Every button has words on it. desc says what it does: a tip on screen, and a screen reader description."""
    b = Gtk.Button(label=text, use_underline=True)
    b.connect("clicked", lambda *_: cb())
    if desc:
        b.set_tooltip_text(desc)
        b.get_accessible().set_description(desc)
    return b


def link(text, cb, desc):
    """A real, underlined web link. Screen readers call it a link; desc says where it goes."""
    b = Gtk.LinkButton.new_with_label("https://www.youtube.com/", text)
    b.set_use_underline(True)
    b.set_halign(Gtk.Align.START)
    b.get_style_context().add_class("weblink")
    lab = b.get_child()
    if isinstance(lab, Gtk.Label):
        lab.set_line_wrap(True)
        lab.set_xalign(0)
    b.connect("activate-link", lambda *_: (cb(), True)[1])
    acc = b.get_accessible()
    if acc is not None:
        acc.set_description(desc)
        if Atk is not None:
            acc.set_role(Atk.Role.LINK)
    b.set_tooltip_text(desc)
    return b


def mnemonic_safe(text):
    return text.replace("_", "__")


def text_label():
    """A wrapped, selectable label that can take keyboard focus, so a screen reader can read it."""
    lab = Gtk.Label(xalign=0, wrap=True, selectable=True)
    lab.set_can_focus(True)
    lab.connect("focus-in-event", lambda w, _e: GLib.idle_add(lambda: (w.select_region(0, 0), False)[1]))
    return lab


def scrolled(child, height=120):
    sc = Gtk.ScrolledWindow()
    sc.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    sc.set_min_content_height(height)
    sc.add(child)
    return sc


# --------------------------------------------------------------------------
# Games
# --------------------------------------------------------------------------
STOP = set("""that with unto them they their this have shall which from were said will there when
were what then thee thou thine thy your yours ye been into also upon about every these those
hath doth more than some such even because before after should would could being over among
whom whose where while hast shalt wilt unto him his her hers our ours you are was had did
not and the for all but one two let may yet nor any let come came went make made know""".split())


class Game(Gtk.Box):
    title = ""
    about = ""
    key = ""

    def __init__(self, win):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.win = win
        self.set_border_width(4)
        self.pack_start(heading(self.title), False, False, 0)

    def bible(self):
        return self.win.bible

    def say(self, text, sound=None, announce=True, voice=True):
        self.win.announce(text, sound=sound, atk=announce, voice=voice)

    def finish(self, score, total, unit="points"):
        best = self.win.record(self.key, score, total)
        ratio = score / total if total else 0
        msg = f"Round over. You scored {score} out of {total} {unit}."
        if best["new"]:
            msg += " That is your best score yet!"
        else:
            msg += f" Your best is {best['score']} out of {best['total']}."
        msg += " " + ("Wonderful!" if ratio >= 0.9 else "Well done!" if ratio >= 0.6 else "Keep practicing!")
        if ratio >= 0.6:
            self.win.s["diamonds"] += 1
            save_settings(self.win.s)
            msg += f" You earned 1 diamond. You have {self.win.s['diamonds']}."
        return msg, ("win" if ratio >= 0.6 else "done")

    def start(self):
        pass

    def focus_first(self):
        pass

    def number_key(self, n):
        return False


class ChoiceGame(Game):
    """Multiple choice game: a question and up to four answers."""
    ROUND = 10
    options_label = None
    options = None

    def __init__(self, win):
        super().__init__(win)
        if self.options:
            self.opt = Gtk.ComboBoxText()
            for o in self.options:
                self.opt.append_text(o)
            self.opt.set_active(0)
            self.pack_start(labelled(self.options_label, self.opt, False), False, False, 0)
        self.progress = Gtk.Label(xalign=0)
        self.pack_start(self.progress, False, False, 0)
        self.qlab = text_label()
        self.qlab.get_style_context().add_class("question")
        self.pack_start(self.qlab, False, False, 4)
        self.buttons = []
        for i in range(4):
            b = Gtk.Button(label=f"Answer {i + 1}")
            b.set_no_show_all(True)  # hidden until there is an answer to put on it
            b.connect("clicked", self.on_choice, i)
            self.buttons.append(b)
            self.pack_start(b, False, False, 0)
        self.feedback = text_label()
        self.pack_start(self.feedback, False, False, 4)
        row = Gtk.Box(spacing=6)
        self.next_btn = button("_Next question", self.next_question,
                               "Go on to the next question. Enter on an answer does this too.")
        row.pack_start(self.next_btn, False, False, 0)
        row.pack_start(button("_Repeat question", self.repeat, "Hear the question and answers again"), False, False, 0)
        row.pack_start(button("New _round", self.start, "Start a new round of questions"), False, False, 0)
        self.pack_start(row, False, False, 0)
        self.items, self.i, self.score, self.answered, self.over = [], 0, 0, False, True

    # Subclasses return a list of dicts: q, choices, answer (index), explain, show (optional)
    def make_round(self):
        return []

    def start(self):
        self.items = self.make_round()
        self.i, self.score = 0, 0
        self.win.sounds.play("start")
        self.show_question()

    def focus_first(self):
        self.qlab.grab_focus()

    def show_question(self):
        self.answered, self.over = False, False
        it = self.items[self.i]
        self.progress.set_text(f"Question {self.i + 1} of {len(self.items)}. Score {self.score}.")
        self.qlab.set_text(f"Question {self.i + 1}. {it['q']}")
        for k, b in enumerate(self.buttons):
            if k < len(it["choices"]):
                b.set_label(f"_{k + 1}. " + mnemonic_safe(it["choices"][k]))
                b.set_use_underline(True)
                b.get_child().set_line_wrap(True)
                b.get_child().set_xalign(0)
                b.show()
                b.set_sensitive(True)
            else:
                b.hide()
        self.feedback.set_text("Choose an answer with the number keys 1 to "
                               f"{len(it['choices'])}, or Tab to an answer and press Enter.")
        self.next_btn.set_sensitive(False)
        self.qlab.grab_focus()
        self.say(self.question_speech(), announce=False)

    def question_speech(self):
        it = self.items[self.i]
        opts = ". ".join(f"{k + 1}, {c}" for k, c in enumerate(it["choices"]))
        return f"Question {self.i + 1}. {it['q']} {opts}."

    def repeat(self):
        if self.over:
            self.say(self.qlab.get_text())
        elif self.items:
            self.say(self.question_speech(), announce=True)

    def number_key(self, n):
        if not self.items or self.over:
            return False
        if n <= len(self.items[self.i]["choices"]):
            self.on_choice(None, n - 1)
            return True
        return False

    def on_choice(self, _b, k):
        if self.over:
            return
        if self.answered:
            self.next_question()
            return
        it = self.items[self.i]
        self.answered = True
        right = k == it["answer"]
        correct = it["choices"][it["answer"]]
        if right:
            self.score += 1
            msg = f"Correct! {correct}."
        else:
            msg = f"Not quite. The answer is {correct}."
        if it.get("explain"):
            msg += " " + it["explain"]
        last = self.i + 1 >= len(self.items)
        msg += " Press Enter to " + ("see your score." if last else "go on.")
        for j, b in enumerate(self.buttons[:len(it["choices"])]):
            mark = "Right answer: " if j == it["answer"] else ("Your answer: " if j == k else "")
            b.set_label(f"_{j + 1}. " + mark + mnemonic_safe(it["choices"][j]))
            wrap_label(b).get_child().set_xalign(0)
        self.progress.set_text(f"Question {self.i + 1} of {len(self.items)}. Score {self.score}.")
        self.feedback.set_text(msg)
        self.next_btn.set_sensitive(True)
        self.say(msg, sound="correct" if right else "wrong")

    def next_question(self):
        if self.over:
            self.start()
            return
        if not self.answered:
            return
        self.i += 1
        if self.i < len(self.items):
            self.show_question()
            return
        self.over = True
        msg, snd = self.finish(self.score, len(self.items))
        msg += " Press Enter or choose New round to play again."
        self.qlab.set_text(msg)
        self.feedback.set_text("")
        for b in self.buttons:
            b.hide()
        self.progress.set_text(f"Final score {self.score} out of {len(self.items)}.")
        self.next_btn.set_sensitive(False)
        self.qlab.grab_focus()
        self.say(msg, sound=snd, announce=False)

    def on_enter_when_over(self):
        self.start()


def shuffled_choices(correct, wrong):
    choices = [correct] + list(wrong)
    random.shuffle(choices)
    return choices, choices.index(correct)


class Trivia(ChoiceGame):
    key = "trivia"
    title = "Bible Trivia"
    about = "Ten questions about people and events in the Bible, with four answers each."
    options_label = "Questions _from"
    options = ["The whole Bible", "The Old Testament", "The New Testament"]

    def __init__(self, win):
        super().__init__(win)
        self.refresh_options()

    def refresh_options(self):
        """List the basic question sets plus any advanced packs unlocked with diamonds."""
        keep = self.opt.get_active_id()
        self.opt.remove_all()
        for i, o in enumerate(self.options):
            self.opt.append(f"basic{i}", o)
        for key, title, cost, _qs in lamp_data.PACKS:
            self.opt.append(key, f"{title} (advanced)")
        if not (keep and self.opt.set_active_id(keep)):
            self.opt.set_active(0)

    def select_pack(self, key):
        self.refresh_options()
        self.opt.set_active_id(key)

    def make_round(self):
        pick = self.opt.get_active_id() or "basic0"
        pack = next((p for p in lamp_data.PACKS if p[0] == pick), None)
        if pack:
            pool = [(q, a, w, r, "") for q, a, w, r in pack[3]]
        else:
            n = int(pick[5:])
            pool = [t for t in lamp_data.TRIVIA if n == 0 or t[4] == ("OT" if n == 1 else "NT")]
        out = []
        for q, a, wrong, ref, _t in random.sample(pool, min(self.ROUND, len(pool))):
            choices, ans = shuffled_choices(a, wrong)
            out.append({"q": q, "choices": choices, "answer": ans, "explain": f"See {ref}."})
        return out


class WhoSaid(ChoiceGame):
    key = "whosaid"
    title = "Who Said It?"
    about = "Hear a famous saying from the Bible and pick who said it."

    def make_round(self):
        speakers = sorted({s for _q, s, _r in lamp_data.WHO_SAID})
        out = []
        for q, s, ref in random.sample(lamp_data.WHO_SAID, self.ROUND):
            wrong = random.sample([x for x in speakers if x != s], 3)
            choices, ans = shuffled_choices(s, wrong)
            out.append({"q": f"Who said: “{q}”", "choices": choices, "answer": ans,
                        "explain": f"{ref}."})
        return out


class TrueFalse(ChoiceGame):
    key = "truefalse"
    title = "True or False"
    about = "Decide whether each statement about the Bible is true or false."

    def make_round(self):
        out = []
        for st, truth, why in random.sample(lamp_data.TRUE_FALSE, self.ROUND):
            out.append({"q": f"True or false: {st}", "choices": ["True", "False"],
                        "answer": 0 if truth else 1, "explain": why})
        return out


def famous_refs():
    refs = []
    for r in lamp_data.FAMOUS:
        p = parse_ref(r)
        if p and p[2]:
            refs.append(p)
    return refs


class FillVerse(ChoiceGame):
    key = "fillverse"
    title = "Fill in the Verse"
    about = "A well-known verse has one word missing. Choose the missing word."

    def keywords(self, text):
        return [m for m in re.finditer(r"[A-Za-z]+", text)
                if len(m.group()) >= 4 and m.group().lower() not in STOP]

    def make_round(self):
        bible = self.bible()
        refs = famous_refs()
        pool_words = set()
        for b, c, v in refs:
            t = bible.verse(b, c, v) or ""
            pool_words.update(m.group().lower() for m in self.keywords(t))
        out = []
        for b, c, v in random.sample(refs, self.ROUND):
            text = bible.verse(b, c, v) or ""
            kws = self.keywords(text)
            if not kws:
                continue
            kws.sort(key=lambda m: -len(m.group()))
            m = random.choice(kws[:4])
            word = m.group()
            low = word.lower()
            near = [w for w in pool_words if w != low and abs(len(w) - len(low)) <= 2
                    and not re.search(r"\b" + w + r"\b", text.lower())]
            if len(near) < 3:
                near = [w for w in pool_words if w != low]
            wrong = random.sample(near, 3)
            if word[0].isupper():
                wrong = [w.capitalize() for w in wrong]
            choices, ans = shuffled_choices(word, wrong)
            blanked = text[:m.start()] + "_____" + text[m.end():]
            out.append({"q": f"{ref_text(b, c, v)}. {blanked}", "choices": choices, "answer": ans,
                        "explain": f"The verse reads: {text}"})
        return out


class WhichBook(ChoiceGame):
    key = "whichbook"
    title = "Which Book?"
    about = "Hear a well-known verse and choose which book of the Bible it comes from."

    def make_round(self):
        bible = self.bible()
        out = []
        for b, c, v in random.sample(famous_refs(), self.ROUND):
            text = bible.verse(b, c, v)
            same = [i for i in range(len(BOOKS)) if i != b and (i < OT_COUNT) == (b < OT_COUNT)]
            wrong = [BOOKS[i] for i in random.sample(same, 3)]
            choices, ans = shuffled_choices(BOOKS[b], wrong)
            out.append({"q": f"Which book is this verse from? “{text}”", "choices": choices,
                        "answer": ans, "explain": f"It is {ref_text(b, c, v)}."})
        return out


class BookOrder(ChoiceGame):
    key = "bookorder"
    title = "Books of the Bible"
    about = "Learn the 66 books: which comes next, which comes before, and which testament."

    def make_round(self):
        out = []
        n = len(BOOKS)
        for _ in range(self.ROUND):
            kind = random.choice(["after", "before", "first", "testament"])
            if kind == "after":
                b = random.randrange(n - 1)
                correct = BOOKS[b + 1]
                wrong = random.sample([BOOKS[i] for i in range(max(0, b - 4), min(n, b + 6))
                                       if i not in (b, b + 1)], 3)
                q = f"Which book comes right after {BOOKS[b]}?"
                why = f"{BOOKS[b]} is followed by {correct}."
            elif kind == "before":
                b = random.randrange(1, n)
                correct = BOOKS[b - 1]
                wrong = random.sample([BOOKS[i] for i in range(max(0, b - 5), min(n, b + 5))
                                       if i not in (b, b - 1)], 3)
                q = f"Which book comes right before {BOOKS[b]}?"
                why = f"{correct} comes just before {BOOKS[b]}."
            elif kind == "first":
                start = random.randrange(n - 8)
                picks = sorted(random.sample(range(start, start + 8), 4))
                correct = BOOKS[picks[0]]
                wrong = [BOOKS[i] for i in picks[1:]]
                q = "Which of these books comes first in the Bible?"
                why = "In order they are " + ", ".join(BOOKS[i] for i in picks) + "."
            else:
                b = random.randrange(n)
                ot = b < OT_COUNT
                out.append({"q": f"Is {BOOKS[b]} in the Old Testament or the New Testament?",
                            "choices": ["Old Testament", "New Testament"], "answer": 0 if ot else 1,
                            "explain": f"{BOOKS[b]} is book {b + 1 if ot else b + 1 - OT_COUNT} of the "
                                       f"{'Old' if ot else 'New'} Testament."})
                continue
            choices, ans = shuffled_choices(correct, wrong)
            out.append({"q": q, "choices": choices, "answer": ans, "explain": why})
        return out


def spell(word):
    return ", ".join(word)


def word_pool(min_len=4):
    pool = [(w, h) for w, h in lamp_data.WORDS if len(w) >= min_len]
    pool += [(b.upper(), "A book of the Bible") for b in BOOKS
             if b.isalpha() and len(b) >= min_len and b.upper() not in {w for w, _ in pool}]
    return pool


class TypingGame(Game):
    """Shared layout: a puzzle text, an answer box, buttons and a feedback line."""

    def __init__(self, win, entry_label, check_label):
        super().__init__(win)
        self.progress = Gtk.Label(xalign=0)
        self.pack_start(self.progress, False, False, 0)
        self.puzzle = text_label()
        self.puzzle.get_style_context().add_class("question")
        self.pack_start(self.puzzle, False, False, 4)
        self.entry = Gtk.Entry()
        self.entry.connect("activate", lambda *_: self.check())
        row = Gtk.Box(spacing=6)
        row.pack_start(labelled(entry_label, self.entry), True, True, 0)
        row.pack_start(button(check_label, self.check, "Enter does this too"), False, False, 0)
        self.pack_start(row, False, False, 0)
        self.feedback = text_label()
        self.pack_start(self.feedback, False, False, 4)
        self.tools = Gtk.Box(spacing=6)
        self.pack_start(self.tools, False, False, 0)

    def tool(self, text, cb, desc):
        self.tools.pack_start(button(text, cb, desc), False, False, 0)

    def focus_first(self):
        self.entry.grab_focus()

    def tell(self, msg, sound=None):
        self.feedback.set_text(msg)
        self.say(msg, sound=sound)

    def check(self):
        pass


class Scramble(TypingGame):
    key = "scramble"
    title = "Word Scramble"
    about = "Unscramble the letters to make a Bible name, place or word."
    ROUND = 10

    def __init__(self, win):
        super().__init__(win, "Your _answer", "_Check answer")
        self.tool("_Hint", self.hint, "Show the next letter of the answer")
        self.tool("_Spell letters", self.spell_letters, "Read out the scrambled letters one by one")
        self.tool("S_kip word", self.skip, "Skip this word and see the answer")
        self.tool("New _round", self.start, "Start a new round of words")
        self.words = []

    def start(self):
        self.words = random.sample(word_pool(4), self.ROUND)
        self.i, self.score, self.over = 0, 0, False
        self.win.sounds.play("start")
        self.show_word()

    def show_word(self):
        word, hint = self.words[self.i]
        letters = list(word)
        while True:
            random.shuffle(letters)
            if "".join(letters) != word:
                break
        self.mixed = "".join(letters)
        self.hints = 0
        self.solved = False
        self.progress.set_text(f"Word {self.i + 1} of {len(self.words)}. Score {self.score}.")
        self.puzzle.set_text(f"Word {self.i + 1}. Clue: {hint}. {len(word)} letters. "
                             f"Scrambled: {' '.join(self.mixed)}")
        self.feedback.set_text("Type the word and press Enter.")
        self.entry.set_text("")
        self.entry.grab_focus()
        self.say(f"Word {self.i + 1}. {hint}. {len(word)} letters: {spell(self.mixed)}.", announce=True)

    def spell_letters(self):
        if self.words and not self.over:
            self.say("Letters: " + spell(self.mixed) + ".", sound="letter")
            self.entry.grab_focus()

    def hint(self):
        if self.over or self.solved:
            return
        word = self.words[self.i][0]
        self.hints = min(self.hints + 1, len(word) - 1)
        self.tell(f"Hint: the word starts with {spell(word[:self.hints])}.", "hint")
        self.entry.grab_focus()

    def skip(self):
        if self.over or self.solved:
            return
        self.solved = True
        self.tell(f"The word was {self.words[self.i][0].capitalize()}. Press Enter to go on.", "wrong")
        self.entry.grab_focus()

    def check(self):
        if self.over:
            self.start()
            return
        if self.solved:
            self.advance()
            return
        guess = re.sub(r"[^A-Za-z]", "", self.entry.get_text()).upper()
        word = self.words[self.i][0]
        if not guess:
            self.spell_letters()
        elif guess == word:
            self.solved = True
            self.score += 1
            self.progress.set_text(f"Word {self.i + 1} of {len(self.words)}. Score {self.score}.")
            self.tell(f"Correct! {word.capitalize()}. Press Enter for the next word.", "correct")
        else:
            self.tell(f"{guess.capitalize()} is not it. Try again, or press Alt+H for a hint.", "wrong")
            self.entry.select_region(0, -1)

    def advance(self):
        self.i += 1
        if self.i < len(self.words):
            self.show_word()
            return
        self.over = True
        msg, snd = self.finish(self.score, len(self.words), "words")
        msg += " Press Enter to play again."
        self.puzzle.set_text(msg)
        self.feedback.set_text("")
        self.entry.set_text("")
        self.say(msg, sound=snd)


class Anagrams(TypingGame):
    key = "anagrams"
    title = "Anagrams"
    about = "Make as many Bible words as you can from the letters of one long Bible word."

    def __init__(self, win):
        super().__init__(win, "Your _word", "_Add word")
        self.tool("_Spell letters", self.spell_letters, "Read out the letters")
        self.tool("Sh_uffle letters", self.shuffle, "Mix up the letters in a new order")
        self.tool("_Hint", self.hint, "Get a clue for a word you have not found")
        self.tool("_Give up and see words", self.give_up, "End this puzzle and show every word")
        self.tool("New _puzzle", self.start, "Start a new set of letters")
        self.found_view = Gtk.TextView(editable=False, cursor_visible=False, wrap_mode=Gtk.WrapMode.WORD)
        name(self.found_view, "Words found")
        lab = Gtk.Label(label="Words _found:", use_underline=True, xalign=0)
        lab.set_mnemonic_widget(self.found_view)
        self.pack_start(lab, False, False, 0)
        self.pack_start(scrolled(self.found_view, 120), True, True, 0)
        self.answers = []

    def start(self):
        vocab = self.bible().vocab()
        pool = [w for w, _ in word_pool(7) if len(w) <= 12]
        best = None
        for _ in range(40):
            base = random.choice(pool)
            have = Counter(base.lower())
            ans = sorted(w for w in vocab if w != base.lower() and len(w) <= len(base)
                         and not (Counter(w) - have))
            if len(ans) >= 8:
                best = (base, ans)
                break
            if best is None or len(ans) > len(best[1]):
                best = (base, ans)
        self.base, self.answers = best[0], best[1][:80]
        self.found, self.over = [], False
        self.letters = list(self.base)
        random.shuffle(self.letters)
        self.found_view.get_buffer().set_text("")
        self.win.sounds.play("start")
        self.update()
        self.feedback.set_text("Type a word and press Enter.")
        self.entry.set_text("")
        self.entry.grab_focus()
        self.say(f"New puzzle. Make words of 3 or more letters from: {spell(self.letters)}. "
                 f"There are {len(self.answers)} Bible words to find.", announce=True)

    def update(self):
        self.progress.set_text(f"Found {len(self.found)} of {len(self.answers)} words.")
        self.puzzle.set_text(f"Letters: {' '.join(self.letters)}. Make words of 3 or more letters. "
                             f"Each letter can be used once. Found {len(self.found)} of {len(self.answers)}.")

    def spell_letters(self):
        self.say("Letters: " + spell(self.letters) + ".", sound="letter")
        self.entry.grab_focus()

    def shuffle(self):
        random.shuffle(self.letters)
        self.update()
        self.spell_letters()

    def hint(self):
        left = [w for w in self.answers if w not in self.found]
        if self.over or not left:
            return
        w = random.choice(left)
        self.tell(f"Hint: try a {len(w)} letter word starting with {w[0].upper()}.", "hint")
        self.entry.grab_focus()

    def show_found(self):
        self.found_view.get_buffer().set_text(", ".join(sorted(self.found)))

    def give_up(self):
        if self.over:
            return
        self.over = True
        left = [w for w in self.answers if w not in self.found]
        msg, snd = self.finish(len(self.found), len(self.answers), "words")
        self.found_view.get_buffer().set_text(
            "You found: " + (", ".join(sorted(self.found)) or "none") +
            ".\n\nWords you missed: " + (", ".join(left) or "none") + ".")
        self.tell(msg + " The missing words are in the Words found box. Press Enter for a new puzzle.", snd)
        self.entry.grab_focus()

    def check(self):
        if self.over:
            self.start()
            return
        w = re.sub(r"[^a-z]", "", self.entry.get_text().lower())
        self.entry.set_text("")
        if not w:
            self.spell_letters()
            return
        if len(w) < 3:
            self.tell(f"{w} is too short. Words need 3 or more letters.", "wrong")
        elif Counter(w) - Counter(self.base.lower()):
            self.tell(f"{w} cannot be made from these letters.", "wrong")
        elif w in self.found:
            self.tell(f"You already found {w}.", "click")
        elif w not in self.answers:
            self.tell(f"{w} is not one of the Bible words in this puzzle.", "wrong")
        else:
            self.found.append(w)
            self.show_found()
            self.update()
            if len(self.found) == len(self.answers):
                self.over = True
                msg, _snd = self.finish(len(self.found), len(self.answers), "words")
                self.tell(f"{w}! You found every word! " + msg + " Press Enter for a new puzzle.", "win")
            else:
                self.tell(f"Yes, {w}! {len(self.found)} of {len(self.answers)}.", "correct")


class GuessWord(TypingGame):
    key = "guessword"
    title = "Guess the Word"
    about = "Guess a hidden Bible word one letter at a time before you run out of tries."
    ROUND = 5
    LIVES = 6

    def __init__(self, win):
        super().__init__(win, "Guess a _letter or the whole word", "_Guess")
        self.tool("_Repeat", self.repeat, "Hear the word so far again")
        self.tool("New _round", self.start, "Start a new round of words")

    def start(self):
        self.words = random.sample(word_pool(4), self.ROUND)
        self.i, self.score, self.over = 0, 0, False
        self.win.sounds.play("start")
        self.new_word()

    def new_word(self):
        self.word, self.hint_text = self.words[self.i]
        self.tried, self.lives, self.done = [], self.LIVES, False
        self.entry.set_text("")
        self.update()
        self.feedback.set_text("Type a letter and press Enter.")
        self.entry.grab_focus()
        self.say(f"Word {self.i + 1}. {self.hint_text}. {len(self.word)} letters. {self.LIVES} wrong guesses allowed.",
                 announce=True)

    def pattern(self, sep=" "):
        return sep.join(c if c in self.tried else "_" for c in self.word)

    def spoken_pattern(self):
        return ", ".join(c if c in self.tried else "blank" for c in self.word)

    def update(self):
        wrong = [c for c in self.tried if c not in self.word]
        self.progress.set_text(f"Word {self.i + 1} of {len(self.words)}. Score {self.score}. "
                               f"Wrong guesses left: {self.lives}.")
        self.puzzle.set_text(f"Clue: {self.hint_text}. Word: {self.pattern()}   ({len(self.word)} letters). "
                             f"Wrong letters: {', '.join(wrong) or 'none'}.")

    def repeat(self):
        if self.over:
            return
        self.say(f"{self.hint_text}. {self.spoken_pattern()}. {self.lives} wrong guesses left.", announce=True)
        self.entry.grab_focus()

    def check(self):
        if self.over:
            self.start()
            return
        if self.done:
            self.i += 1
            if self.i < len(self.words):
                self.new_word()
            else:
                self.over = True
                msg, snd = self.finish(self.score, len(self.words), "words")
                msg += " Press Enter to play again."
                self.puzzle.set_text(msg)
                self.tell(msg, snd)
            return
        g = re.sub(r"[^A-Za-z]", "", self.entry.get_text()).upper()
        self.entry.set_text("")
        if not g:
            self.repeat()
            return
        if len(g) > 1:
            if g == self.word:
                self.tried.extend(set(self.word))
                self.win_word()
            else:
                self.lives -= 1
                self.after_miss(f"{g.capitalize()} is not the word.")
            return
        if g in self.tried:
            self.tell(f"You already tried {g}.", "click")
            return
        self.tried.append(g)
        if g in self.word:
            n = self.word.count(g)
            if all(c in self.tried for c in self.word):
                self.win_word()
            else:
                self.update()
                self.tell(f"Yes, {g} is in the word {'once' if n == 1 else f'{n} times'}. "
                          f"{self.spoken_pattern()}.", "correct")
        else:
            self.lives -= 1
            self.after_miss(f"No {g}.")

    def after_miss(self, start):
        self.update()
        if self.lives <= 0:
            self.done = True
            self.tell(f"{start} Out of guesses. The word was {self.word.capitalize()}. "
                      "Press Enter for the next word.", "wrong")
        else:
            self.tell(f"{start} {self.lives} wrong guesses left. {self.spoken_pattern()}.", "wrong")

    def win_word(self):
        self.done = True
        self.score += 1
        self.update()
        self.tell(f"You got it! {self.word.capitalize()}. Press Enter for the next word.", "correct")


class DailyQuiz(ChoiceGame):
    key = "daily"
    title = "Today's Reading Quiz"
    about = "Four questions about the chapters you read today."
    ROUND = 4

    def make_round(self):
        chs = self.win.read_today()
        if not chs:
            return []
        bible = self.bible()
        read = [(b, c, v, t) for b, c in chs for v, t in enumerate(bible.verses(b, c), 1) if t]
        read_set = {(b, c, v) for b, c, v, _t in read}
        out = []
        # 1 and 2: fill in a missing word from a verse you read
        fv = FillVerse.keywords
        words = sorted({m.group().lower() for _b, _c, _v, t in read for m in fv(None, t)})
        for b, c, v, t in random.sample(read, min(len(read), 12)):
            if len(out) == 2:
                break
            kws = sorted(fv(None, t), key=lambda m: -len(m.group()))[:4]
            if not kws:
                continue
            m = random.choice(kws)
            low = m.group().lower()
            others = [w for w in words if w != low and not re.search(r"\b" + w + r"\b", t.lower())]
            if len(others) < 3:
                others = [w for w in bible.vocab() if len(w) >= 4 and w != low]
            wrong = random.sample(others, 3)
            if m.group()[0].isupper():
                wrong = [w.capitalize() for w in wrong]
            choices, ans = shuffled_choices(m.group(), wrong)
            out.append({"q": f"Fill in the blank from {ref_text(b, c, v)}: {t[:m.start()]}_____{t[m.end():]}",
                        "choices": choices, "answer": ans, "explain": f"The verse reads: {t}"})
        # 3: which name or word appears in what you read
        caps = Counter(m.group() for _b, _c, _v, t in read
                       for m in re.finditer(r"(?<=[a-z,;:] )[A-Z][a-z]{2,}", t))
        names = [n for n, _k in caps.most_common(30) if n not in ("God", "LORD", "Lord", "And", "The")]
        if names:
            right = random.choice(names[:10])
            text_all = " ".join(t for *_x, t in read)
            pool = [w.capitalize() for w, h in lamp_data.WORDS if h != "A Bible word or thing"
                    and w.capitalize() not in text_all]
            if len(pool) >= 3:
                choices, ans = shuffled_choices(right, random.sample(pool, 3))
                out.append({"q": "Which of these names appears in what you read today?", "choices": choices,
                            "answer": ans, "explain": f"{right} appears in your reading."})
        # 4: which verse was in your reading
        while len(out) < self.ROUND:
            b, c, v, t = random.choice(read)
            wrong = []
            while len(wrong) < 3:
                ob = random.randrange(len(BOOKS))
                oc = random.randint(1, bible.chapters(ob))
                ovs = bible.verses(ob, oc)
                ov = random.randint(1, len(ovs))
                if (ob, oc, ov) not in read_set and ovs[ov - 1] and ovs[ov - 1] != t and ovs[ov - 1] not in wrong:
                    wrong.append(ovs[ov - 1])
            short = [x if len(x) < 160 else x[:157] + "..." for x in [t] + wrong]
            choices, ans = shuffled_choices(short[0], short[1:])
            out.append({"q": "Which of these verses was in what you read today?", "choices": choices,
                        "answer": ans, "explain": f"That verse is {ref_text(b, c, v)}."})
        return out[:self.ROUND]

    def start(self):
        self.items = self.make_round()
        if not self.items:
            self.over = True
            msg = ("You have not read a chapter yet today. Go to the Read tab and read a chapter, by "
                   "listening or reading for at least 20 seconds, then come back for your quiz.")
            self.qlab.set_text(msg)
            self.progress.set_text("")
            self.feedback.set_text("")
            for b in self.buttons:
                b.hide()
            self.next_btn.set_sensitive(False)
            self.say(msg, announce=False)
            return
        self.i, self.score = 0, 0
        self.win.sounds.play("start")
        self.show_question()


class KidsQuiz(ChoiceGame):
    key = "kids"
    title = "Kids Bible Quiz"
    about = "Six easy questions about favorite Bible stories."
    ROUND = 6

    def make_round(self):
        out = []
        for q, a, wrong, ref in random.sample(lamp_data.KIDS_QUIZ, self.ROUND):
            choices, ans = shuffled_choices(a, wrong)
            out.append({"q": q, "choices": choices, "answer": ans, "explain": f"You can read it in {ref}."})
        return out


class StoryCheck(ChoiceGame):
    """A short multiple choice questionnaire about the kids story or lesson just read."""
    key = "storycheck"
    title = "What Did You Learn?"
    about = "Answer a few questions about the story you just read."
    topic = None

    def make_round(self):
        out = []
        for q, a, wrong in lamp_data.KIDS_CHECK.get(self.topic, []):
            choices, ans = shuffled_choices(a, wrong)
            out.append({"q": q, "choices": choices, "answer": ans, "explain": ""})
        return out

    def start(self):
        self.progress.set_text(f"About: {self.topic}")
        super().start()


GAMES = [Trivia, WhoSaid, TrueFalse, FillVerse, WhichBook, BookOrder, Scramble, Anagrams, GuessWord, DailyQuiz]


# --------------------------------------------------------------------------
# Main window
# --------------------------------------------------------------------------
class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=APP_NAME, default_width=900, default_height=700)
        self.s = load_settings()
        self.speaker = Speaker()
        self.speaker.rate = self.s["rate"]
        self.sounds = Sounds()
        self.sounds.enabled = self.s["sounds"]
        self.bibles = {}
        self.bible = self.get_bible(self.s["translation"])
        self.css = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.css,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.reading = False
        self.loading = False
        self.stacked_rows = set()

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        root.set_border_width(8)
        self.add(root)
        self.nb = Gtk.Notebook()
        # Tabs go down the left side, so all ten can be seen at once.
        self.nb.set_tab_pos(Gtk.PositionType.LEFT)
        self.nb.set_scrollable(True)
        self.nb.get_style_context().add_class("maintabs")
        name(self.nb, f"{APP_NAME} sections")
        root.pack_start(self.nb, True, True, 0)
        self.status = Gtk.Label(xalign=0, wrap=True, selectable=True)
        name(self.status, "Status")
        root.pack_start(self.status, False, False, 0)

        self.pages = []
        self.read_timer = None
        self.checkin_msg = self.check_in()
        for title, builder in zip(TAB_TITLES, (self.build_today, self.build_reader, self.build_search,
                                               self.build_dictionary, self.build_saved, self.build_games,
                                               self.build_kids, self.build_music, self.build_house,
                                               self.build_settings)):
            page = builder()
            page.set_border_width(6)
            n = len(self.pages) + 1
            tab = Gtk.Label(label=title, xalign=0)
            tab.set_tooltip_text(f"Control+{n % 10}")
            name(tab, f"{title}, tab {n} of {len(TAB_TITLES)}, Control+{n % 10}")
            self.nb.append_page(page, tab)
            self.pages.append(page)
        self.nb.connect("switch-page", self.on_switch_page)
        self.connect("key-press-event", self.on_key)
        self.connect("delete-event", self.on_close)
        self.apply_look()
        self.show_all()
        # A Gtk.Stack ignores a choice made before its pages are shown, so choose the list of games now.
        # Without this the Games tab opened on an unstarted game with blank buttons.
        self.game_stack.set_visible_child_name("menu")
        self.load_chapter(self.s["book"], self.s["chapter"], self.s["verse"], focus=False)
        self.refresh_today()
        self.nb.set_current_page(P_TODAY)
        self.pages_ready = True
        GLib.timeout_add_seconds(60, self.minute_tick)
        GLib.idle_add(self.welcome)

    # ---- shared services -------------------------------------------------
    def get_bible(self, code):
        if code not in self.bibles:
            self.bibles[code] = Bible(code)
        return self.bibles[code]

    def announce(self, text, sound=None, atk=True, voice=True):
        self.status.set_text(text)
        if sound:
            self.sounds.play(sound)
        if atk:
            acc = self.status.get_accessible()
            try:
                acc.emit("announcement", text)
            except (TypeError, AttributeError):
                pass
        if voice and self.s["game_voice"]:
            self.speaker.say(text, urgent=True)

    def record(self, key, score, total):
        best = self.s["best"].get(key)
        new = best is None or score / max(total, 1) > best["score"] / max(best["total"], 1)
        if new:
            self.s["best"][key] = {"score": score, "total": total}
            save_settings(self.s)
            self.refresh_game_menu()
        return dict(self.s["best"][key], new=new)

    def welcome(self):
        b, c, v = self.votd()
        text = self.bible.verse(b, c, v)
        msg = f"Welcome to {APP_NAME}. " + (self.checkin_msg or self.streak_text()) + \
            f" Verse of the day, {ref_text(b, c, v)}: {text} Press F1 for help."
        self.announce(msg, sound="start", atk=False)
        self.today_summary.grab_focus()
        return False

    def daily_quote(self, day=None):
        day = day or datetime.date.today()
        refs = [parse_ref(r) for r in lamp_data.QUOTES]
        order = list(range(len(refs)))
        random.Random(day.year).shuffle(order)
        return refs[order[day.timetuple().tm_yday % len(refs)]]

    def votd(self):
        refs = famous_refs()
        return refs[datetime.date.today().toordinal() % len(refs)]

    # ---- today: streak, diamonds, devotionals, daily quiz, rewards --------
    def check_in(self):
        """Count today toward the daily streak and give the day's diamonds. Returns a message or None."""
        today = datetime.date.today()
        if self.s["last_day"] == today.isoformat():
            return None
        yesterday = (today - datetime.timedelta(days=1)).isoformat()
        self.s["streak"] = self.s["streak"] + 1 if self.s["last_day"] == yesterday else 1
        self.s["best_streak"] = max(self.s["best_streak"], self.s["streak"])
        self.s["diamonds"] += DIAMONDS_PER_DAY
        self.s["last_day"] = today.isoformat()
        save_settings(self.s)
        days = self.s["streak"]
        return (f"Daily streak: {days} day{'s' if days != 1 else ''}! You earned {DIAMONDS_PER_DAY} diamonds. "
                f"You have {self.s['diamonds']} diamonds.")

    def streak_text(self):
        days = self.s["streak"]
        return (f"Daily streak: {days} day{'s' if days != 1 else ''}. Best streak: {self.s['best_streak']}. "
                f"Diamonds: {self.s['diamonds']}.")

    def minute_tick(self):
        msg = self.check_in()
        if msg:
            self.refresh_today()
            self.announce("A new day! " + msg, sound="win", voice=False)
        return True

    def build_today(self):
        outer = Gtk.ScrolledWindow()
        outer.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_border_width(4)
        outer.add(box)
        box.pack_start(heading("Today"), False, False, 0)
        self.today_summary = text_label()
        name(self.today_summary, "Streak and diamonds")
        box.pack_start(self.today_summary, False, False, 0)

        box.pack_start(heading("Verse of the Day"), False, False, 4)
        self.votd_label = text_label()
        name(self.votd_label, "Verse of the day")
        box.pack_start(self.votd_label, False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("_Listen to the verse", lambda: self.speak_text(self.votd_label.get_text()),
                              "Hear the verse of the day read aloud"),
                       False, False, 0)
        row.pack_start(button("Open the verse in the _reader", self.go_votd, "Go to the verse of the day in the Read tab"), False, False, 0)
        box.pack_start(row, False, False, 0)

        box.pack_start(heading("Daily Biblical Quote"), False, False, 4)
        self.quote_label = text_label()
        name(self.quote_label, "Daily Biblical quote")
        box.pack_start(self.quote_label, False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("Listen to the q_uote", lambda: self.speak_text(self.quote_label.get_text()),
                              "Hear the daily Biblical quote read aloud"),
                       False, False, 0)
        box.pack_start(row, False, False, 0)

        box.pack_start(heading("Devotional"), False, False, 4)
        self.devo_type = Gtk.ComboBoxText()
        for t in DEVO_TYPES:
            self.devo_type.append_text(t)
        self.devo_type.set_active(self.s["devo"] if 0 <= self.s["devo"] < len(DEVO_TYPES) else 0)
        box.pack_start(labelled("Devotional _type", self.devo_type, False), False, False, 0)
        self.topic_combo = Gtk.ComboBoxText()
        for t in lamp_data.TOPICS:
            self.topic_combo.append_text(t[0])
        self.topic_combo.set_active(self.s["topic"] if 0 <= self.s["topic"] < len(lamp_data.TOPICS) else 0)
        self.topic_row = labelled("T_opic", self.topic_combo, False)
        box.pack_start(self.topic_row, False, False, 0)
        self.plan_combo = Gtk.ComboBoxText()
        for key, title, days, _books in lamp_data.PLANS:
            self.plan_combo.append(key, f"{title}")
        self.plan_combo.set_active_id(self.s["plan"].get("key", "year"))
        if self.plan_combo.get_active() < 0:
            self.plan_combo.set_active(0)
        self.plan_row = labelled("Reading _plan", self.plan_combo, False)
        box.pack_start(self.plan_row, False, False, 0)
        self.devo_view = Gtk.TextView(editable=False, cursor_visible=True, wrap_mode=Gtk.WrapMode.WORD)
        self.devo_view.set_left_margin(6)
        self.devo_view.set_right_margin(6)
        name(self.devo_view, "Devotional text", "Use the arrow keys to read it line by line.")
        box.pack_start(scrolled(self.devo_view, 220), False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("Listen to the de_votional", lambda: self.speak_text(self.devo_text()),
                              "Hear the devotional read aloud"),
                       False, False, 0)
        row.pack_start(button("Open the devotional's passa_ge", self.open_devo_passage,
                              "Go to the devotional's Bible passage in the Read tab"), False, False, 0)
        self.plan_done_btn = button("_Mark today's plan reading done", self.plan_done,
                                    "Finish today's reading and move to the next day of the plan")
        row.pack_start(self.plan_done_btn, False, False, 0)
        box.pack_start(row, False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(link("Our Daily _Bread website (opens your web browser)", self.open_odb,
                              "Opens today's Our Daily Bread devotional at odb.org in your web browser. "
                              "It is not part of this app."), False, False, 0)
        box.pack_start(row, False, False, 0)
        self.devo_type.connect("changed", lambda *_: self.on_devo_changed())
        self.topic_combo.connect("changed", lambda *_: self.on_devo_changed())
        self.plan_combo.connect("changed", lambda *_: self.on_plan_changed())

        box.pack_start(heading("Daily Quiz"), False, False, 4)
        self.quiz_label = text_label()
        name(self.quiz_label, "Daily quiz")
        box.pack_start(self.quiz_label, False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("Take today's _quiz", self.open_daily_quiz,
                              "Four questions about the chapters you read today"), False, False, 0)
        box.pack_start(row, False, False, 0)

        box.pack_start(heading("Rewards"), False, False, 4)
        self.reward_label = text_label()
        name(self.reward_label, "Rewards")
        box.pack_start(self.reward_label, False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("Go to My _House", lambda: self.nb.set_current_page(P_HOUSE),
                              "Spend your diamonds on your house and avatar"), False, False, 0)
        row.pack_start(button("Play advanced _trivia", lambda: self.on_pack(lamp_data.PACKS[0][0]),
                              "All the advanced trivia packs are open to everyone"), False, False, 0)
        box.pack_start(row, False, False, 0)
        return outer

    def refresh_today(self):
        if not hasattr(self, "today_summary"):
            return
        self.today_summary.set_text(self.streak_text() + f" You earn {DIAMONDS_PER_DAY} diamonds for each day "
                                    "you open Time For Gold Bible App.")
        b, c, v = self.votd()
        self.votd_label.set_text(f"{ref_text(b, c, v)}. {self.bible.verse(b, c, v)}")
        qb, qc, qv = self.daily_quote()
        self.quote_label.set_text(f"\u201c{self.bible.verse(qb, qc, qv)}\u201d {ref_text(qb, qc, qv)}")
        self.on_devo_changed(save=False)
        chs = self.read_today()
        if chs:
            names = ", ".join(ref_text(b, c) for b, c in chs[:8]) + (" and more" if len(chs) > 8 else "")
            self.quiz_label.set_text(f"Today you have read {len(chs)} chapter{'s' if len(chs) != 1 else ''}: "
                                     f"{names}. Take a 4 question quiz on what you read.")
        else:
            self.quiz_label.set_text("Read a chapter today, then come back for a 4 question quiz on it. "
                                     "A chapter counts once it has been open in the Read tab for 20 seconds "
                                     "or read aloud.")
        self.reward_label.set_text(
            f"You have {self.s['diamonds']} diamonds. You earn {DIAMONDS_PER_DAY} each day of your streak, and 1 "
            "for each game round where you get at least 6 out of 10 right. Spend them in My House on rooms, "
            "furniture and more. All the advanced trivia packs are open to play.")

    def on_pack(self, key):
        """Play an advanced trivia pack. They are all open to everyone."""
        trivia = next(g for g in self.games if isinstance(g, Trivia))
        trivia.select_pack(key)
        self.nb.set_current_page(P_GAMES)
        self.open_game(trivia)

    def devo_text(self):
        buf = self.devo_view.get_buffer()
        return buf.get_text(buf.get_start_iter(), buf.get_end_iter(), False)

    def on_devo_changed(self, save=True):
        kind = self.devo_type.get_active()
        self.topic_row.set_visible(kind == 2)
        self.plan_row.set_visible(kind == 4)
        self.plan_done_btn.set_visible(kind == 4)
        today = datetime.date.today()
        lines, self.devo_ref = [], None
        if kind == 0:
            (title, passage, reading, prayer), companion, question = daily_devotional(today)
            p = parse_ref(passage.split("-")[0])
            lines += [f"Daily devotional for {today.strftime('%B')} {today.day}: {title}", "",
                      f"Read: {passage}"]
            if p:
                b, c, v = p
                last = int(passage.split("-")[1]) if "-" in passage else v
                self.devo_ref = (b, c, v)
                lines += [f"{n}. {self.bible.verse(b, c, n) or MISSING}" for n in range(v, last + 1)]
            lines += ["", reading]
            cp = parse_ref(companion)
            if cp and cp[:2] != (p or (0, 0, 0))[:2]:
                lines += ["", f"Companion verse: {ref_text(*cp)}. {self.bible.verse(*cp)}"]
            lines += ["", "Think about it: " + question, "", "Prayer: " + prayer]
        elif kind == 1:
            b, c, v = self.votd()
            self.devo_ref = (b, c, v)
            lines += [f"Verse of the day: {ref_text(b, c, v)}", self.bible.verse(b, c, v), "",
                      "Think about it: " + lamp_data.VERSE_REFLECTIONS[today.toordinal() % len(lamp_data.VERSE_REFLECTIONS)],
                      "", "Pray: Thank God for this word, and ask him to help you live it today."]
        elif kind == 2:
            topic, refs, think, pray = lamp_data.TOPICS[max(0, self.topic_combo.get_active())]
            lines.append(f"Devotional on {topic}")
            for r in refs:
                p = parse_ref(r)
                if p:
                    if self.devo_ref is None:
                        self.devo_ref = p
                    lines += ["", f"{ref_text(*p)}. {self.bible.verse(*p)}"]
            lines += ["", "Think about it: " + think, "", "Pray: " + pray]
        elif kind == 3:
            ps = today.timetuple().tm_yday % 150 + 1
            pr = min(today.day, 31)
            self.devo_ref = (PSALMS, ps, 1)
            lines += [f"Psalm {ps} and Proverbs {pr} for today.", "", f"Psalm {ps}"]
            lines += [f"{i}. {t or MISSING}" for i, t in enumerate(self.bible.verses(PSALMS, ps), 1)]
            lines += ["", f"Proverbs {pr}"]
            lines += [f"{i}. {t or MISSING}" for i, t in enumerate(self.bible.verses(19, pr), 1)]
        else:
            key, title, days, chs = self.plan_day()
            day = self.s["plan"].get("day", 0)
            if day >= days:
                lines += [f"{title}", "", "You finished this plan! Choose another plan, or mark done again "
                          "to start it over."]
            else:
                self.devo_ref = (chs[0][0], chs[0][1], 1)
                lines += [f"{title}. Day {day + 1} of {days}.", "", "Today's reading: " +
                          "; ".join(ref_text(b, c) for b, c in chs), "",
                          "Choose Open the passage to start reading. When you are done, choose Mark today's "
                          "plan reading done."]
        self.devo_view.get_buffer().set_text("\n".join(lines))
        if save:
            self.s["devo"] = kind
            self.s["topic"] = max(0, self.topic_combo.get_active())
            save_settings(self.s)

    def plan_chapters(self, key):
        plan = next(p for p in lamp_data.PLANS if p[0] == key)
        chs = [(b, c) for b in plan[3] for c in range(1, self.bible.chapters(b) + 1)]
        return plan, chs

    def plan_day(self):
        key = self.plan_combo.get_active_id() or "year"
        plan, chs = self.plan_chapters(key)
        days = plan[2]
        day = min(self.s["plan"].get("day", 0), days - 1)
        a, b = day * len(chs) // days, (day + 1) * len(chs) // days
        return key, plan[1], days, chs[a:max(b, a + 1)]

    def on_plan_changed(self):
        key = self.plan_combo.get_active_id()
        if key and key != self.s["plan"].get("key"):
            self.s["plan"] = {"key": key, "day": 0}
            save_settings(self.s)
        self.on_devo_changed()

    def plan_done(self):
        key, title, days, _chs = self.plan_day()
        day = self.s["plan"].get("day", 0) + 1
        if day > days:
            day = 0
        self.s["plan"] = {"key": key, "day": day}
        save_settings(self.s)
        self.on_devo_changed()
        if day >= days:
            self.announce(f"You finished {title}! Wonderful!", sound="win", voice=False)
        else:
            self.announce(f"Well done! Day {day} is done. Next is day {day + 1} of {days}.", sound="done",
                          voice=False)

    def open_devo_passage(self):
        if self.devo_ref:
            self.go_to(*self.devo_ref)

    def open_odb(self):
        self.open_web("https://www.odb.org/", "Our Daily Bread at odb.org")

    def open_web(self, url, what):
        """Open a web link, and always say what happened."""
        try:
            Gtk.show_uri_on_window(self, url, Gtk.get_current_event_time())
            self.announce(f"Opening {what} in your web browser.", voice=False)
        except GLib.Error:
            self.announce(f"Could not open {what}. No web browser was found.", sound="wrong", voice=False)

    def speak_text(self, text):
        """Read some text aloud with the chosen audio: the built-in voice or the screen reader."""
        if self.s["read_with"] == "screen reader" or not self.speaker.exe:
            acc = self.status.get_accessible()
            self.status.set_text(text)
            try:
                acc.emit("announcement", text)
            except (TypeError, AttributeError):
                pass
        else:
            self.speaker.say(text, urgent=True)

    # what you read today, for the daily quiz
    def read_today(self):
        log = self.s["read_log"]
        if log.get("date") != datetime.date.today().isoformat():
            return []
        return [tuple(x) for x in log.get("chapters", [])]

    def log_chapter(self, b, c):
        today = datetime.date.today().isoformat()
        log = self.s["read_log"]
        if log.get("date") != today:
            log.clear()
            log.update({"date": today, "chapters": []})
        if [b, c] not in log["chapters"]:
            log["chapters"].append([b, c])
            save_settings(self.s)
            self.refresh_today()

    def open_daily_quiz(self):
        quiz = next(g for g in self.games if isinstance(g, DailyQuiz))
        self.nb.set_current_page(P_GAMES)
        self.open_game(quiz)

    # ---- reader ---------------------------------------------------------
    def build_reader(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        row1 = Gtk.Box(spacing=8)
        self.tr_combo = Gtk.ComboBoxText()
        for code, (nm, _f) in TRANSLATIONS.items():
            self.tr_combo.append(code, nm)
        self.tr_combo.set_active_id(self.s["translation"])
        self.tr_combo.connect("changed", self.on_translation)
        row1.pack_start(labelled("_Translation", self.tr_combo, False), False, False, 0)
        self.book_combo = Gtk.ComboBoxText()
        for b in BOOKS:
            self.book_combo.append_text(b)
        self.book_combo.connect("changed", self.on_book)
        row1.pack_start(labelled("_Book", self.book_combo, False), False, False, 0)
        self.ch_spin = Gtk.SpinButton.new_with_range(1, 50, 1)
        self.ch_spin.connect("value-changed", self.on_chapter)
        row1.pack_start(labelled("C_hapter", self.ch_spin, False), False, False, 0)
        self.goto = Gtk.Entry(placeholder_text="John 3:16")
        name(self.goto, "Go to verse", "Type a book, chapter and verse, like John 3:16, then press Enter. Control+L")
        self.goto.connect("activate", lambda *_: self.go_to_text(self.goto.get_text()))
        row1.pack_start(labelled("_Go to verse", self.goto), True, True, 0)
        box.pack_start(row1, False, False, 0)

        row2 = Gtk.Box(spacing=6)
        row2.pack_start(button("_Previous chapter", lambda: self.step_chapter(-1), "Go back one chapter. Alt+P"), False, False, 0)
        row2.pack_start(button("_Next chapter", lambda: self.step_chapter(1), "Go on to the next chapter. Alt+N"), False, False, 0)
        self.read_btn = button("Read _aloud", self.toggle_reading,
                               "Read aloud from the selected verse. F5 starts or pauses.")
        row2.pack_start(self.read_btn, False, False, 0)
        row2.pack_start(button("_Stop reading", self.stop_reading, "Stop reading. Escape does this too."), False, False, 0)
        row2.pack_start(button("Book_mark verse", self.add_bookmark, "Bookmark the selected verse. Control+D"),
                        False, False, 0)
        box.pack_start(row2, False, False, 0)
        row3 = Gtk.Box(spacing=6)
        self.hl_combo = Gtk.ComboBoxText()
        for col in HL_COLORS:
            self.hl_combo.append(col, col)
        self.hl_combo.set_active_id(self.s["hl_color"] if self.s["hl_color"] in HL_COLORS else "Yellow")
        self.hl_combo.connect("changed", lambda w: (self.s.__setitem__("hl_color", w.get_active_id()),
                                                    save_settings(self.s)))
        row3.pack_start(labelled("Highlight c_olor", self.hl_combo, False), False, False, 0)
        row3.pack_start(button("Highlight _verse", self.toggle_highlight,
                               "Highlight the selected verse, or remove its highlight. Control+H"), False, False, 0)
        row3.pack_start(button("Go to the verse of the _day", self.go_votd, "Go to today's verse"), False, False, 0)
        box.pack_start(row3, False, False, 0)

        self.chapter_head = heading("")
        box.pack_start(self.chapter_head, False, False, 4)
        self.verse_list = Gtk.ListBox()
        self.verse_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.verse_list.get_style_context().add_class("verses")
        name(self.verse_list, "Verses", "Arrow keys move between verses. Enter reads aloud from that verse.")
        self.verse_list.connect("row-activated", lambda _l, r: self.read_from(r.get_index()))
        self.verse_scroll = Gtk.ScrolledWindow()
        self.verse_scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.verse_scroll.add(self.verse_list)
        box.pack_start(self.verse_scroll, True, True, 0)
        return box

    def load_chapter(self, b, c, v=None, focus=True):
        self.loading = True
        b = max(0, min(b, len(BOOKS) - 1))
        c = max(1, min(c, self.bible.chapters(b)))
        self.cur_b, self.cur_c = b, c
        self.book_combo.set_active(b)
        self.ch_spin.set_range(1, self.bible.chapters(b))
        self.ch_spin.set_value(c)
        self.loading = False
        for row in self.verse_list.get_children():
            self.verse_list.remove(row)
        verses = self.bible.verses(b, c)
        for i in range(1, len(verses) + 1):
            row = Gtk.ListBoxRow()
            lab = Gtk.Label(xalign=0, wrap=True)
            lab.set_margin_top(3)
            lab.set_margin_bottom(3)
            row.add(lab)
            self.verse_list.add(row)
            self.render_row(row, b, c, i)
        self.verse_list.show_all()
        if self.read_timer:
            GLib.source_remove(self.read_timer)
        self.read_timer = GLib.timeout_add_seconds(20, self.count_chapter, b, c)
        title = f"{ref_text(b, c)}, {self.bible.name}. {len(verses)} verses."
        self.chapter_head.set_markup("<big><b>" + GLib.markup_escape_text(title) + "</b></big>")
        self.set_title(f"{ref_text(b, c)} - {APP_NAME}")
        name(self.verse_list, f"Verses of {ref_text(b, c)}")
        self.s["book"], self.s["chapter"] = b, c
        self.select_verse(v or 1, focus=focus)

    def verse_marks(self, b, c, v):
        """Words a screen reader says after a verse: its highlight and bookmark."""
        extra = []
        col = self.s["highlights"].get(f"{b}:{c}:{v}")
        if col:
            extra.append(f"highlighted {col.lower()}")
        if [b, c, v] in self.s["bookmarks"]:
            extra.append("bookmarked")
        return col, extra

    def render_row(self, row, b, c, v):
        t = self.bible.verse(b, c, v) or MISSING
        col, extra = self.verse_marks(b, c, v)
        body = GLib.markup_escape_text(t)
        if col:
            bg = (HL_DARK if self.s["look"] != "System" else HL_COLORS)[col]
            body = f'<span background="{bg}">{body}</span>'
        mark = "  \u2605" if [b, c, v] in self.s["bookmarks"] else ""
        row.get_child().set_markup(f"<b>{v}</b>  {body}{mark}")
        name(row, f"{v}. {t}" + (". " + ", ".join(extra) if extra else ""))

    def refresh_row(self, v):
        row = self.verse_list.get_row_at_index(v - 1)
        if row:
            self.render_row(row, self.cur_b, self.cur_c, v)

    def toggle_highlight(self):
        v = self.selected_verse()
        key = f"{self.cur_b}:{self.cur_c}:{v}"
        col = self.hl_combo.get_active_id() or "Yellow"
        ref = ref_text(self.cur_b, self.cur_c, v)
        if self.s["highlights"].get(key) == col:
            del self.s["highlights"][key]
            msg, snd = f"Removed the highlight from {ref}.", "click"
        else:
            self.s["highlights"][key] = col
            msg, snd = f"Highlighted {ref} in {col.lower()}.", "bookmark"
        save_settings(self.s)
        self.refresh_row(v)
        self.announce(msg, sound=snd, voice=False)

    def count_chapter(self, b, c):
        self.read_timer = None
        if (b, c) == (self.cur_b, self.cur_c):
            self.log_chapter(b, c)
        return False

    def select_verse(self, v, focus=True):
        row = self.verse_list.get_row_at_index(max(0, v - 1))
        if row is None:
            return
        self.verse_list.select_row(row)
        self.s["verse"] = v
        if focus:
            row.grab_focus()
        GLib.idle_add(self.scroll_to_row, row)

    def scroll_to_row(self, row):
        if row.get_parent() is None or not self.verse_scroll.get_realized():
            return False
        alloc = row.get_allocation()
        adj = self.verse_scroll.get_vadjustment()
        if adj is None:
            return False
        if alloc.y < adj.get_value() or alloc.y + alloc.height > adj.get_value() + adj.get_page_size():
            adj.set_value(max(0, alloc.y - adj.get_page_size() / 3))
        return False

    def selected_verse(self):
        row = self.verse_list.get_selected_row()
        return row.get_index() + 1 if row else 1

    def on_translation(self, combo):
        code = combo.get_active_id()
        if not code or code == self.bible.code:
            return
        self.stop_reading()
        v = self.selected_verse()
        self.bible = self.get_bible(code)
        self.s["translation"] = code
        save_settings(self.s)
        self.load_chapter(self.cur_b, self.cur_c, v, focus=False)
        self.announce(f"Now reading the {self.bible.name}.", sound="page", voice=False)

    def on_book(self, combo):
        if self.loading or combo.get_active() < 0:
            return
        self.stop_reading()
        self.load_chapter(combo.get_active(), 1, focus=False)

    def on_chapter(self, spin):
        if self.loading:
            return
        self.stop_reading()
        self.load_chapter(self.cur_b, spin.get_value_as_int(), focus=False)

    def step_chapter(self, d, focus=True):
        b, c = self.cur_b, self.cur_c + d
        if c < 1:
            if b == 0:
                self.announce("This is the first chapter of the Bible.", sound="wrong", voice=False)
                return False
            b -= 1
            c = self.bible.chapters(b)
        elif c > self.bible.chapters(b):
            if b == len(BOOKS) - 1:
                self.announce("This is the last chapter of the Bible.", sound="wrong", voice=False)
                return False
            b, c = b + 1, 1
        if focus:
            self.stop_reading()
        self.sounds.play("page")
        self.load_chapter(b, c, 1, focus=focus)
        if focus:
            self.announce(self.chapter_head.get_text(), atk=False, voice=False)
        return True

    def go_to_text(self, text):
        p = parse_ref(text)
        if not p:
            self.announce(f"I could not find “{text}”. Try something like John 3:16.", sound="wrong")
            return
        b, c, v = p
        if c > self.bible.chapters(b):
            self.announce(f"{BOOKS[b]} has only {self.bible.chapters(b)} chapters.", sound="wrong")
            return
        n = len(self.bible.verses(b, c))
        if v and v > n:
            self.announce(f"{ref_text(b, c)} has only {n} verses.", sound="wrong")
            return
        self.go_to(b, c, v or 1)

    def go_to(self, b, c, v):
        self.stop_reading()
        self.nb.set_current_page(P_READ)
        self.load_chapter(b, c, v, focus=True)
        self.sounds.play("page")

    def go_votd(self):
        self.go_to(*self.votd())

    # reading aloud
    def toggle_reading(self):
        if self.reading:
            self.pause_reading()
        else:
            self.read_from(self.selected_verse() - 1)

    def read_from(self, index):
        if self.s["read_with"] == "screen reader":
            self.speaker.stop()
            self.reading = True
            self.read_i = index
            self.read_btn.set_label("_Pause reading")
            self.speak_current()
            return
        if not self.speaker.exe:
            self.announce("Reading aloud needs espeak-ng, which was not found.", sound="wrong", voice=False)
            return
        self.speaker.stop()
        self.reading = True
        self.read_i = index
        self.read_btn.set_label("_Pause reading")
        if index == 0:
            self.speaker.say(f"{ref_text(self.cur_b, self.cur_c)}.")
        self.speak_current()

    def speak_current(self):
        if not self.reading:
            return
        verses = self.bible.verses(self.cur_b, self.cur_c)
        if self.read_i >= len(verses):
            if self.s["auto_next"] and self.step_chapter(1, focus=False):
                self.read_i = 0
                if self.s["read_with"] != "screen reader":
                    self.speaker.say(f"{ref_text(self.cur_b, self.cur_c)}.")
                self.speak_current()
            else:
                self.stop_reading()
                self.announce("Finished reading.", sound="done", voice=False)
            return
        self.log_chapter(self.cur_b, self.cur_c)
        t = verses[self.read_i] or MISSING
        if self.s["read_with"] == "screen reader":
            # Move focus verse by verse: the screen reader reads each one as it gets focus.
            self.select_verse(self.read_i + 1, focus=True)
            ms = int(len(t.split()) * 60000 / max(80, self.s["rate"])) + 1200
            self.sr_timer = GLib.timeout_add(ms, self.sr_next)
            return
        self.select_verse(self.read_i + 1, focus=False)
        if self.s["numbers"]:
            t = f"{self.read_i + 1}. {t}"
        self.speaker.say(t, done=self.next_verse, voice=VOICES.get(self.bible.code))

    def sr_next(self):
        self.sr_timer = None
        self.next_verse()
        return False

    def next_verse(self):
        if self.reading:
            self.read_i += 1
            self.speak_current()

    def pause_reading(self):
        self.reading = False
        if getattr(self, "sr_timer", None):
            GLib.source_remove(self.sr_timer)
            self.sr_timer = None
        self.speaker.stop()
        self.read_btn.set_label("Read _aloud")

    def stop_reading(self):
        if self.reading:
            self.pause_reading()

    def add_bookmark(self):
        v = self.selected_verse()
        mark = [self.cur_b, self.cur_c, v]
        if mark in self.s["bookmarks"]:
            self.announce(f"{ref_text(self.cur_b, self.cur_c, v)} is already bookmarked.", sound="click", voice=False)
            return
        self.s["bookmarks"].append(mark)
        save_settings(self.s)
        self.refresh_row(v)
        self.refresh_saved()
        self.announce(f"Bookmarked {ref_text(self.cur_b, self.cur_c, v)}.", sound="bookmark", voice=False)

    # ---- search ---------------------------------------------------------
    def build_search(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        row = Gtk.Box(spacing=8)
        self.search_entry = Gtk.Entry()
        self.search_entry.connect("activate", lambda *_: self.do_search())
        row.pack_start(labelled("Search _for", self.search_entry), True, True, 0)
        self.scope = Gtk.ComboBoxText()
        for s in ("Whole Bible", "Old Testament", "New Testament", "Current book"):
            self.scope.append_text(s)
        self.scope.set_active(0)
        row.pack_start(labelled("Search _in", self.scope, False), False, False, 0)
        self.whole = Gtk.CheckButton(label="_Whole words only", use_underline=True)
        self.whole.set_active(True)
        row.pack_start(self.whole, False, False, 0)
        row.pack_start(button("_Search the Bible", self.do_search, "Find every verse with these words"), False, False, 0)
        box.pack_start(row, False, False, 0)
        self.search_count = Gtk.Label(xalign=0)
        box.pack_start(self.search_count, False, False, 0)
        self.results = Gtk.ListBox()
        name(self.results, "Search results", "Press Enter on a result to open it in the reader.")
        self.results.connect("row-activated", lambda _l, r: self.go_to(*r.ref))
        sc = Gtk.ScrolledWindow()
        sc.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sc.add(self.results)
        box.pack_start(sc, True, True, 0)
        return box

    def do_search(self):
        q = self.search_entry.get_text().strip()
        if not q:
            self.announce("Type a word or phrase to search for.", sound="wrong")
            return
        pat = re.escape(q).replace(r"\ ", r"\s+")
        if self.whole.get_active():
            pat = r"\b" + pat + r"\b"
        rx = re.compile(pat, re.IGNORECASE)
        scope = self.scope.get_active()
        for row in self.results.get_children():
            self.results.remove(row)
        hits, shown, LIMIT = 0, 0, 500
        for b, c, v, t in self.bible.all_verses():
            if scope == 1 and b >= OT_COUNT or scope == 2 and b < OT_COUNT or scope == 3 and b != self.cur_b:
                continue
            if rx.search(t):
                hits += 1
                if shown < LIMIT:
                    shown += 1
                    row = Gtk.ListBoxRow()
                    row.ref = (b, c, v)
                    lab = Gtk.Label(xalign=0, wrap=True)
                    lab.set_markup(f"<b>{GLib.markup_escape_text(ref_text(b, c, v))}</b>  " +
                                   GLib.markup_escape_text(t))
                    row.add(lab)
                    name(row, f"{ref_text(b, c, v)}. {t}")
                    self.results.add(row)
        self.results.show_all()
        msg = f"{hits} verse{'s' if hits != 1 else ''} found for “{q}”."
        if hits > LIMIT:
            msg += f" Showing the first {LIMIT}."
        if hits:
            msg += " Press Tab to reach the results."
        self.search_count.set_text(msg)
        self.announce(msg, sound="done" if hits else "wrong", voice=False)

    # ---- dictionary -----------------------------------------------------
    def build_dictionary(self):
        self.dictionary = Dictionary()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.pack_start(heading("Bible Dictionary"), False, False, 0)
        self.dict_entry = Gtk.Entry()
        self.dict_entry.connect("changed", lambda *_: self.dict_search())
        self.dict_entry.connect("activate", lambda *_: self.dict_open_first())
        box.pack_start(labelled("Look up a _word", self.dict_entry), False, False, 0)
        self.dict_count = Gtk.Label(xalign=0)
        box.pack_start(self.dict_count, False, False, 0)
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        self.dict_list = Gtk.ListBox()
        name(self.dict_list, "Dictionary words", "Arrow keys move between words. The meaning shows on the right.")
        self.dict_list.connect("row-selected", lambda _l, r: r and self.dict_show(r.term, speak=False))
        self.dict_list.connect("row-activated", lambda _l, r: self.dict_show(r.term, focus=True))
        sc = Gtk.ScrolledWindow()
        sc.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sc.set_min_content_width(220)
        sc.add(self.dict_list)
        paned.pack1(sc, False, False)
        self.dict_view = Gtk.TextView(editable=False, cursor_visible=True, wrap_mode=Gtk.WrapMode.WORD)
        self.dict_view.set_left_margin(8)
        self.dict_view.set_right_margin(8)
        name(self.dict_view, "Meaning", "Use the arrow keys to read the meaning.")
        sc2 = Gtk.ScrolledWindow()
        sc2.add(self.dict_view)
        paned.pack2(sc2, True, False)
        box.pack_start(paned, True, True, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("_Listen to the meaning", lambda: self.speak_text(self.dict_text()),
                              "Hear the meaning of the chosen word read aloud"), False, False, 0)
        row.pack_start(button("Read the _meaning", lambda: self.dict_view.grab_focus(),
                              "Move to the meaning text so you can read it with the arrow keys"), False, False, 0)
        box.pack_start(row, False, False, 0)
        box.pack_start(Gtk.Label(label="From Easton's Bible Dictionary, 1897, in the public domain. "
                                       "Its Bible references use the King James Version.", xalign=0, wrap=True),
                       False, False, 0)
        self.dict_search()
        return box

    def dict_text(self):
        buf = self.dict_view.get_buffer()
        return buf.get_text(buf.get_start_iter(), buf.get_end_iter(), False)

    def dict_search(self):
        q = self.dict_entry.get_text()
        found = self.dictionary.find(q)
        for row in self.dict_list.get_children():
            self.dict_list.remove(row)
        for t in found:
            row = Gtk.ListBoxRow()
            row.term = t
            row.add(Gtk.Label(label=t, xalign=0))
            name(row, t)
            self.dict_list.add(row)
        self.dict_list.show_all()
        if q.strip():
            self.dict_count.set_text(f"{len(found)} word{'s' if len(found) != 1 else ''} found. "
                                     "Press Enter to open the first one, or Tab to the list.")
        else:
            self.dict_count.set_text(f"{len(self.dictionary.terms)} words. Type to look one up.")

    def dict_open_first(self):
        row = self.dict_list.get_row_at_index(0)
        if row is None:
            self.announce(f"No dictionary words match \u201c{self.dict_entry.get_text()}\u201d.",
                          sound="wrong", voice=False)
            return
        self.dict_list.select_row(row)
        self.dict_show(row.term, focus=True)

    def dict_show(self, term, focus=False, speak=False):
        self.dict_view.get_buffer().set_text(term + "\n\n" + self.dictionary.text[term])
        self.dict_view.get_buffer().place_cursor(self.dict_view.get_buffer().get_start_iter())
        if focus:
            self.dict_view.grab_focus()

    # ---- saved verses: bookmarks and highlights --------------------------
    def build_saved(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.pack_start(heading("Saved Verses"), False, False, 0)
        self.saved_filter = Gtk.ComboBoxText()
        for f in ["All saved verses", "Bookmarks"] + [f"{c} highlights" for c in HL_COLORS] + ["All highlights"]:
            self.saved_filter.append_text(f)
        self.saved_filter.set_active(0)
        self.saved_filter.connect("changed", lambda *_: self.refresh_saved())
        box.pack_start(labelled("_Show", self.saved_filter, False), False, False, 0)
        self.saved_count = Gtk.Label(xalign=0)
        box.pack_start(self.saved_count, False, False, 0)
        self.marks = Gtk.ListBox()
        name(self.marks, "Saved verses", "Enter opens the verse. Delete removes the bookmark or highlight.")
        self.marks.connect("row-activated", lambda _l, r: r.ref and self.go_to(*r.ref))
        self.marks.connect("key-press-event", self.on_marks_key)
        sc = Gtk.ScrolledWindow()
        sc.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sc.add(self.marks)
        box.pack_start(sc, True, True, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("_Open saved verse", self.open_mark, "Go to the chosen verse in the Read tab. Enter works too"), False, False, 0)
        row.pack_start(button("_Remove saved verse", self.remove_mark, "Removes the bookmark and highlight. Delete key works too"),
                       False, False, 0)
        row.pack_start(button("_Listen to saved verses", self.read_saved, "Hear every verse in this list read aloud"), False, False, 0)
        box.pack_start(row, False, False, 0)
        self.refresh_saved()
        return box

    def saved_items(self):
        refs = {tuple(m) for m in self.s["bookmarks"]}
        for k in self.s["highlights"]:
            refs.add(tuple(int(x) for x in k.split(":")))
        f = self.saved_filter.get_active() if hasattr(self, "saved_filter") else 0
        colors = list(HL_COLORS)
        out = []
        for b, c, v in sorted(refs):
            col = self.s["highlights"].get(f"{b}:{c}:{v}")
            marked = [b, c, v] in self.s["bookmarks"]
            if f == 1 and not marked:
                continue
            if 2 <= f < 2 + len(colors) and col != colors[f - 2]:
                continue
            if f == 2 + len(colors) and not col:
                continue
            out.append((b, c, v))
        return out

    def refresh_saved(self):
        if not hasattr(self, "marks"):
            return
        for row in self.marks.get_children():
            self.marks.remove(row)
        items = self.saved_items()
        for b, c, v in items:
            row = Gtk.ListBoxRow()
            row.ref = (b, c, v)
            t = self.bible.verse(b, c, v) or MISSING
            col, extra = self.verse_marks(b, c, v)
            lab = Gtk.Label(xalign=0, wrap=True)
            body = GLib.markup_escape_text(t)
            if col:
                bg = (HL_DARK if self.s["look"] != "System" else HL_COLORS)[col]
                body = f'<span background="{bg}">{body}</span>'
            lab.set_markup(f"<b>{GLib.markup_escape_text(ref_text(b, c, v))}</b>  {body}  "
                           f"<i>({GLib.markup_escape_text(', '.join(extra))})</i>")
            row.add(lab)
            name(row, f"{ref_text(b, c, v)}. {t}. {', '.join(extra)}")
            self.marks.add(row)
        if not items:
            row = Gtk.ListBoxRow()
            row.ref = None
            row.add(Gtk.Label(label="Nothing saved here yet. In the Read tab, press Control+D to bookmark a verse "
                                    "or Control+H to highlight it.", xalign=0, wrap=True))
            name(row, row.get_child().get_text())
            self.marks.add(row)
        self.saved_count.set_text(f"{len(items)} saved verse{'s' if len(items) != 1 else ''}.")
        self.marks.show_all()

    def open_mark(self):
        row = self.marks.get_selected_row()
        if row and row.ref:
            self.go_to(*row.ref)
        else:
            self.announce("Choose a saved verse first.", sound="wrong", voice=False)

    def remove_mark(self):
        row = self.marks.get_selected_row()
        if not (row and row.ref):
            self.announce("Choose a saved verse first.", sound="wrong", voice=False)
            return
        idx = row.get_index()
        b, c, v = row.ref
        if [b, c, v] in self.s["bookmarks"]:
            self.s["bookmarks"].remove([b, c, v])
        self.s["highlights"].pop(f"{b}:{c}:{v}", None)
        save_settings(self.s)
        self.refresh_saved()
        if (b, c) == (self.cur_b, self.cur_c):
            self.refresh_row(v)
        self.announce(f"Removed {ref_text(b, c, v)} from saved verses.", sound="click", voice=False)
        nxt = self.marks.get_row_at_index(min(idx, len(self.marks.get_children()) - 1))
        if nxt:
            self.marks.select_row(nxt)
            nxt.grab_focus()

    def read_saved(self):
        items = self.saved_items()
        if not items:
            self.announce("There are no saved verses to read.", sound="wrong", voice=False)
            return
        self.speak_text(" ".join(f"{ref_text(b, c, v)}. {self.bible.verse(b, c, v) or MISSING}"
                                 for b, c, v in items))

    def on_marks_key(self, _w, ev):
        if ev.keyval == Gdk.KEY_Delete:
            self.remove_mark()
            return True
        return False

    # ---- games ----------------------------------------------------------
    def build_games(self):
        self.game_stack = Gtk.Stack()
        menu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        menu.pack_start(heading("Bible Games"), False, False, 0)
        menu.pack_start(Gtk.Label(label="Press a number key or choose a game. Escape comes back here.",
                                  xalign=0, wrap=True), False, False, 0)
        self.games, self.game_buttons = [], []
        for n, cls in enumerate(GAMES + [KidsQuiz, StoryCheck], 1):
            g = cls(self)
            self.games.append(g)
            outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            back = button("_Back to Kids" if cls in (KidsQuiz, StoryCheck) else "_Back to games", self.show_game_menu,
                          "Leave this game. Escape does this too.")
            top = Gtk.Box(spacing=6)
            top.pack_start(back, False, False, 0)
            outer.pack_start(top, False, False, 0)
            outer.pack_start(g, True, True, 0)
            self.game_stack.add_named(outer, cls.key)
            if cls in (KidsQuiz, StoryCheck):
                continue
            b = Gtk.Button(label=f"_{n % 10}.  {cls.title}", use_underline=True)
            b.get_child().set_xalign(0)
            b.connect("clicked", lambda _b, g=g: self.open_game(g))
            self.game_buttons.append(b)
            menu.pack_start(b, False, False, 0)
        self.game_stack.add_named(menu, "menu")
        self.game_stack.set_visible_child_name("menu")
        self.current_game = None
        self.refresh_game_menu()
        return self.game_stack

    def refresh_game_menu(self):
        if not hasattr(self, "game_buttons"):
            return
        for g, b in zip(self.games, self.game_buttons):
            best = self.s["best"].get(g.key)
            extra = f" Best score {best['score']} out of {best['total']}." if best else ""
            b.set_tooltip_text(g.about + extra)
            acc = b.get_accessible()
            if acc is not None:
                acc.set_description(g.about + extra)

    def open_game(self, g):
        self.stop_reading()
        self.current_game = g
        self.game_stack.set_visible_child_name(g.key)
        self.set_title(f"{g.title} - {APP_NAME}")
        g.start()
        g.focus_first()

    def show_game_menu(self):
        self.speaker.stop()
        idx = self.games.index(self.current_game) if self.current_game else 0
        if idx >= len(self.game_buttons):
            self.current_game = None
            self.game_stack.set_visible_child_name("menu")
            self.nb.set_current_page(P_KIDS)
            self.kids_list.grab_focus()
            return
        self.current_game = None
        self.game_stack.set_visible_child_name("menu")
        self.set_title(f"Games - {APP_NAME}")
        self.game_buttons[idx].grab_focus()

    # ---- music ----------------------------------------------------------
    def build_music(self):
        outer = Gtk.ScrolledWindow()
        outer.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_border_width(4)
        outer.add(box)
        box.pack_start(heading("Music"), False, False, 0)
        box.pack_start(Gtk.Label(label="Underlined music links open YouTube in your web browser, where you can listen. "
                                       "The music is not part of this app.", xalign=0, wrap=True), False, False, 0)

        box.pack_start(heading("Classic Hymns"), False, False, 4)
        self.hymn_combo = Gtk.ComboBoxText()
        for h in lamp_data.HYMNS:
            self.hymn_combo.append_text(f"{h[0]}, {h[2]}")
        self.hymn_combo.set_active(0)
        self.hymn_combo.connect("changed", lambda *_: self.show_hymn())
        box.pack_start(labelled("_Hymn", self.hymn_combo, False), False, False, 0)
        self.hymn_label = text_label()
        name(self.hymn_label, "About this hymn")
        box.pack_start(self.hymn_label, False, False, 0)
        row = Gtk.Box(spacing=6)
        box.pack_start(link("_Listen to this hymn (opens YouTube)", lambda: self.open_music(
            lamp_data.HYMNS[self.hymn_combo.get_active()][0] + " hymn",
            lamp_data.HYMNS[self.hymn_combo.get_active()][0]),
            "Opens YouTube in your web browser"), False, False, 0)
        row.pack_start(button("Hear the hymn's _story", lambda: self.speak_text(self.hymn_label.get_text()),
                              "Hear who wrote this hymn and why"), False, False, 0)
        row.pack_start(button("Read the _Bible passage", lambda: self.go_to(
            *(parse_ref(lamp_data.HYMNS[self.hymn_combo.get_active()][3]) or (0, 1, 1))),
            "Go to this hymn's Bible passage in the Read tab"), False, False, 0)
        box.pack_start(row, False, False, 0)

        box.pack_start(heading("Gospel Music of All Kinds"), False, False, 4)
        for title, desc, query in lamp_data.MUSIC_STYLES:
            box.pack_start(link(mnemonic_safe(f"{title}. {desc} (opens YouTube)"),
                                lambda q=query, t=title: self.open_music(q, t),
                                "Opens YouTube in your web browser"), False, False, 0)

        box.pack_start(heading("Gospel Music in Other Languages"), False, False, 4)
        self.lang_combo = Gtk.ComboBoxText()
        for lang, _q in lamp_data.MUSIC_LANGUAGES:
            self.lang_combo.append_text(lang)
        self.lang_combo.set_active(0)
        box.pack_start(labelled("L_anguage", self.lang_combo, False), False, False, 0)
        box.pack_start(link("Listen to music in this lan_guage (opens YouTube)", lambda: self.open_music(
            lamp_data.MUSIC_LANGUAGES[self.lang_combo.get_active()][1],
            lamp_data.MUSIC_LANGUAGES[self.lang_combo.get_active()][0] + " music"),
            "Opens YouTube in your web browser"), False, False, 0)
        box.pack_start(Gtk.Label(label="Bibles in other languages: in the Read tab, choose Spanish, French, German "
                                       "or Portuguese under Translation.", xalign=0, wrap=True), False, False, 0)
        self.show_hymn()
        return outer

    def show_hymn(self):
        title, writer, year, passage, about = lamp_data.HYMNS[max(0, self.hymn_combo.get_active())]
        self.hymn_label.set_text(f"{title}. Written by {writer}, {year}. Bible passage: {passage}. {about}")

    def open_music(self, query, what="music"):
        url = "https://www.youtube.com/results?search_query=" + GLib.uri_escape_string(query, None, False)
        self.open_web(url, f"{what} on YouTube")

    # ---- my house: avatar and shop ----------------------------------------
    def build_house(self):
        outer = Gtk.ScrolledWindow()
        outer.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_border_width(4)
        outer.add(box)
        box.pack_start(heading("My House"), False, False, 0)
        self.house_diamonds = text_label()
        name(self.house_diamonds, "Diamonds")
        box.pack_start(self.house_diamonds, False, False, 0)

        box.pack_start(heading("My Avatar"), False, False, 4)
        top = Gtk.Box(spacing=12)
        self.avatar_area = Gtk.DrawingArea()
        self.avatar_area.set_size_request(180, 220)
        self.avatar_area.connect("draw", self.draw_avatar)
        top.pack_start(self.avatar_area, False, False, 0)
        opts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        av = self.s["avatar"]
        self.avatar_name = Gtk.Entry(text=av.get("name", ""))
        self.avatar_name.connect("changed", lambda w: self.set_avatar("name", w.get_text().strip()[:30]))
        opts.pack_start(labelled("Avatar _name", self.avatar_name), False, False, 0)
        letters = {"skin": "_Skin tone", "hair": "Hair st_yle", "haircolor": "Hair _color", "shirt": "S_hirt color",
                   "extra": "_Extra", "friend": "Co_mpanion"}
        for key, label, choices in lamp_data.AVATAR_OPTIONS:
            combo = Gtk.ComboBoxText()
            for value, words in choices:
                combo.append(value, words)
            if not combo.set_active_id(av.get(key, "")):
                combo.set_active(0)
            combo.connect("changed", lambda w, k=key: self.set_avatar(k, w.get_active_id()))
            opts.pack_start(labelled(letters.get(key, label), combo, False), False, False, 0)
        top.pack_start(opts, True, True, 0)
        box.pack_start(top, False, False, 0)
        self.avatar_desc = text_label()
        name(self.avatar_desc, "Avatar description")
        box.pack_start(self.avatar_desc, False, False, 0)

        box.pack_start(heading("My House Today"), False, False, 4)
        self.house_desc = text_label()
        name(self.house_desc, "House description")
        box.pack_start(self.house_desc, False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("_Listen to my house", lambda: self.speak_text(
            self.avatar_desc.get_text() + " " + self.house_desc.get_text()),
            "Hear your avatar and house described"), False, False, 0)
        box.pack_start(row, False, False, 0)

        box.pack_start(heading("Shop"), False, False, 4)
        box.pack_start(Gtk.Label(label="Unlock a room first, then buy things for it. Each button says the price.",
                                 xalign=0, wrap=True), False, False, 0)
        self.shop_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        box.pack_start(self.shop_box, False, False, 0)
        self.refresh_house()
        return outer

    def set_avatar(self, key, value):
        if value is None:
            return
        self.s["avatar"][key] = value
        save_settings(self.s)
        self.avatar_desc.set_text(self.avatar_text())
        name(self.avatar_area, self.avatar_text())
        self.avatar_area.queue_draw()

    def avatar_text(self):
        av = self.s["avatar"]
        words = {}
        for key, _label, choices in lamp_data.AVATAR_OPTIONS:
            d = dict(choices)
            words[key] = d.get(av.get(key), choices[0][1])
        who = av.get("name") or "Your avatar"
        hair = "no hair" if av.get("hair") == "bald" else f"{words['haircolor']} {words['hair']}"
        text = f"{who} has {words['skin']} skin, {hair}, and a {words['shirt']} shirt"
        if av.get("extra", "none") != "none":
            text += f", wearing {words['extra']}"
        if av.get("friend", "none") != "none":
            text += f", with {words['friend']} as a companion"
        return text + "."

    def draw_avatar(self, area, cr):
        av = self.s["avatar"]
        opt = {k: [c[0] for c in ch] for k, _l, ch in lamp_data.AVATAR_OPTIONS}

        def rgb(hexcol):
            hexcol = hexcol.lstrip("#")
            return tuple(int(hexcol[i:i + 2], 16) / 255 for i in (0, 2, 4))
        skin = rgb(av.get("skin") if av.get("skin") in opt["skin"] else opt["skin"][0])
        hairc = rgb(av.get("haircolor") if av.get("haircolor") in opt["haircolor"] else opt["haircolor"][0])
        shirt = rgb(av.get("shirt") if av.get("shirt") in opt["shirt"] else opt["shirt"][0])
        hair, extra, friend = av.get("hair", "short"), av.get("extra", "none"), av.get("friend", "none")
        cr.set_source_rgb(0.93, 0.9, 0.98)
        cr.rectangle(0, 0, 180, 220)
        cr.fill()
        # body
        cr.set_source_rgb(*shirt)
        cr.move_to(45, 210)
        cr.curve_to(45, 140, 135, 140, 135, 210)
        cr.close_path()
        cr.fill()
        # hair behind the head
        cr.set_source_rgb(*hairc)
        if hair in ("long", "braids"):
            cr.rectangle(52, 70, 76, 85 if hair == "long" else 70)
            cr.fill()
        if hair == "ponytail":
            cr.arc(128, 78, 14, 0, 6.3)
            cr.fill()
        # head and neck
        cr.set_source_rgb(*skin)
        cr.rectangle(80, 120, 20, 22)
        cr.fill()
        cr.arc(90, 85, 38, 0, 6.3)
        cr.fill()
        # hair on top
        cr.set_source_rgb(*hairc)
        if hair == "curly":
            for x in range(58, 125, 13):
                cr.arc(x, 56, 10, 0, 6.3)
                cr.fill()
        elif hair != "bald":
            cr.arc(90, 80, 39, 3.3, 6.12)
            cr.fill()
        if hair == "braids":
            for x in (50, 130):
                for y in range(130, 170, 12):
                    cr.arc(x, y, 6, 0, 6.3)
                    cr.fill()
        # face
        cr.set_source_rgb(0.15, 0.1, 0.1)
        for x in (76, 104):
            cr.arc(x, 88, 4, 0, 6.3)
            cr.fill()
        cr.set_line_width(3)
        cr.arc(90, 98, 14, 0.4, 2.7)
        cr.stroke()
        # extras
        if extra in ("glasses", "sunglasses"):
            cr.set_source_rgb(0.1, 0.1, 0.1)
            for x in (76, 104):
                cr.arc(x, 88, 10, 0, 6.3)
                cr.fill() if extra == "sunglasses" else cr.stroke()
            cr.move_to(86, 88)
            cr.line_to(94, 88)
            cr.stroke()
        elif extra == "hat":
            cr.set_source_rgb(0.25, 0.2, 0.55)
            cr.rectangle(48, 50, 84, 8)
            cr.rectangle(62, 22, 56, 30)
            cr.fill()
        elif extra == "bow":
            cr.set_source_rgb(0.9, 0.3, 0.55)
            cr.move_to(110, 50)
            cr.line_to(130, 40)
            cr.line_to(130, 60)
            cr.close_path()
            cr.move_to(110, 50)
            cr.line_to(90, 40)
            cr.line_to(90, 60)
            cr.close_path()
            cr.fill()
        elif extra == "headphones":
            cr.set_source_rgb(0.2, 0.2, 0.2)
            cr.set_line_width(6)
            cr.arc(90, 85, 44, 3.3, 6.12)
            cr.stroke()
            for x in (46, 134):
                cr.rectangle(x - 7, 78, 14, 24)
                cr.fill()
        elif extra == "crown":
            cr.set_source_rgb(0.95, 0.78, 0.2)
            cr.move_to(62, 52)
            for x, y in ((62, 26), (76, 40), (90, 22), (104, 40), (118, 26), (118, 52)):
                cr.line_to(x, y)
            cr.close_path()
            cr.fill()
        # companion
        if friend != "none":
            col = {"guidedog": (0.85, 0.65, 0.3), "cat": (0.35, 0.35, 0.35), "lamb": (0.97, 0.97, 0.97),
                   "dove": (0.97, 0.97, 1.0)}.get(friend, (0.5, 0.5, 0.5))
            cr.set_source_rgb(*col)
            if friend == "dove":
                cr.arc(150, 40, 10, 0, 6.3)
                cr.arc(162, 36, 6, 0, 6.3)
                cr.fill()
            else:
                cr.arc(150, 195, 16, 0, 6.3)
                cr.arc(160, 175, 10, 0, 6.3)
                cr.fill()
                cr.set_source_rgb(0.2, 0.2, 0.2)
                cr.set_line_width(1.5)
                cr.arc(150, 195, 16, 0, 6.3)
                cr.stroke()
            if friend == "guidedog":
                cr.set_source_rgb(0.9, 0.9, 0.9)
                cr.set_line_width(3)
                cr.move_to(140, 185)
                cr.line_to(128, 160)
                cr.stroke()
        return False

    def house_text(self):
        h = self.s["house"]
        parts = []
        for key, room, cost, pic, desc in lamp_data.HOUSE_ROOMS:
            if key not in h["rooms"]:
                continue
            things = [it[4] for it in lamp_data.HOUSE_ITEMS[key] if it[0] in h["items"]]
            parts.append(f"The {room.lower()} has " + (", ".join(things) if things else "nothing in it yet") + ".")
        locked = [r[1].lower() for r in lamp_data.HOUSE_ROOMS if r[0] not in h["rooms"]]
        text = "Your house. " + " ".join(parts)
        if locked:
            text += " Rooms still to unlock: " + ", ".join(locked) + "."
        return text

    def refresh_house(self):
        if not hasattr(self, "shop_box"):
            return
        self.house_diamonds.set_text(f"You have {self.s['diamonds']} diamonds to spend.")
        self.avatar_desc.set_text(self.avatar_text())
        name(self.avatar_area, self.avatar_text())
        self.house_desc.set_text(self.house_text())
        old = self.shop_box.get_children()
        focused = self.get_focus()
        at = old.index(focused) if focused in old else None
        for child in old:
            self.shop_box.remove(child)
        h = self.s["house"]
        for key, room, cost, pic, desc in lamp_data.HOUSE_ROOMS:
            owned = key in h["rooms"]
            lab = Gtk.Label(xalign=0)
            lab.set_markup(f"<b>{GLib.markup_escape_text(pic + ' ' + room)}</b>" +
                           ("" if owned else f"  (locked, {cost} diamonds)"))
            self.shop_box.pack_start(lab, False, False, 6)
            if not owned:
                b = Gtk.Button(label=f"Unlock the {room.lower()} for {cost} diamonds. {desc}")
                b.get_child().set_xalign(0)
                b.get_child().set_line_wrap(True)
                b.connect("clicked", lambda _b, k=key: self.buy_room(k))
                self.shop_box.pack_start(b, False, False, 0)
                continue
            for ikey, iname, icost, ipic, idesc in lamp_data.HOUSE_ITEMS[key]:
                have = ikey in h["items"]
                text = f"{ipic} {iname}: in your house" if have else f"{ipic} Buy {iname} for {icost} diamonds"
                b = Gtk.Button(label=text)
                wrap_label(b).get_child().set_xalign(0)
                b.set_sensitive(not have)
                name(b, f"{iname}, in your house" if have else f"Buy {iname} for {icost} diamonds, {idesc}")
                b.connect("clicked", lambda _b, k=ikey, c=icost, n=iname: self.buy_item(k, c, n))
                self.shop_box.pack_start(b, False, False, 0)
        self.shop_box.show_all()
        if at is not None:  # after buying, stay at the same place in the shop
            for b in self.shop_box.get_children()[at:] + self.shop_box.get_children()[:at]:
                if isinstance(b, Gtk.Button) and b.get_sensitive():
                    b.grab_focus()
                    break

    def spend(self, cost, what):
        if self.s["diamonds"] < cost:
            need = cost - self.s["diamonds"]
            self.announce(f"You need {need} more diamond{'s' if need != 1 else ''} for {what}. Keep your streak "
                          "going and play games to earn more.", sound="wrong", voice=False)
            return False
        self.s["diamonds"] -= cost
        return True

    def buy_room(self, key):
        room = next(r for r in lamp_data.HOUSE_ROOMS if r[0] == key)
        if not self.spend(room[2], f"the {room[1].lower()}"):
            return
        self.s["house"]["rooms"].append(key)
        save_settings(self.s)
        self.refresh_house()
        self.announce(f"You unlocked the {room[1].lower()}! You have {self.s['diamonds']} diamonds left. "
                      "Its items are now in the shop.", sound="win", voice=False)

    def buy_item(self, key, cost, item_name):
        if key in self.s["house"]["items"] or not self.spend(cost, item_name):
            return
        self.s["house"]["items"].append(key)
        save_settings(self.s)
        self.refresh_house()
        self.announce(f"You bought the {item_name.lower()}! You have {self.s['diamonds']} diamonds left.",
                      sound="bookmark", voice=False)

    # ---- kids corner ----------------------------------------------------
    def build_kids(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.pack_start(heading("Kids Corner"), False, False, 0)
        box.pack_start(Gtk.Label(label="Bible stories and lessons about God for kids. Choose one to read or "
                                       "listen to it.", xalign=0, wrap=True), False, False, 0)
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        self.kids_list = Gtk.ListBox()
        name(self.kids_list, "Stories and lessons", "Arrow keys choose a story. It shows on the right.")
        items = [("story", i, f"Story: {st[0]}") for i, st in enumerate(lamp_data.KIDS_STORIES)]
        items += [("lesson", i, f"Learn about God: {le[0]}") for i, le in enumerate(lamp_data.KIDS_LESSONS)]
        for kind, i, label in items:
            row = Gtk.ListBoxRow()
            row.item = (kind, i)
            row.add(Gtk.Label(label=label, xalign=0, wrap=True))
            name(row, label)
            self.kids_list.add(row)
        self.kids_list.connect("row-selected", lambda _l, r: r and self.kids_show(*r.item))
        self.kids_list.connect("row-activated", lambda _l, r: self.kids_view.grab_focus())
        sc = Gtk.ScrolledWindow()
        sc.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        sc.set_min_content_width(260)
        sc.add(self.kids_list)
        paned.pack1(sc, False, False)
        self.kids_view = Gtk.TextView(editable=False, cursor_visible=True, wrap_mode=Gtk.WrapMode.WORD)
        self.kids_view.set_left_margin(8)
        self.kids_view.set_right_margin(8)
        self.kids_view.get_style_context().add_class("question")
        name(self.kids_view, "Story", "Use the arrow keys to read the story.")
        sc2 = Gtk.ScrolledWindow()
        sc2.add(self.kids_view)
        paned.pack2(sc2, True, False)
        box.pack_start(paned, True, True, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("_Listen to the story", lambda: self.speak_text(self.kids_text()),
                              "Hear the chosen story or lesson read aloud"), False, False, 0)
        row.pack_start(button("Read it in the _Bible", lambda: self.kids_ref and self.go_to(*self.kids_ref),
                              "Go to this story in the Read tab"),
                       False, False, 0)
        row.pack_start(button("_Answer questions about it", self.open_story_check,
                              "A few multiple choice questions about this story or lesson"), False, False, 0)
        row.pack_start(button("Kids Bible _quiz", self.open_kids_quiz, "Six easy questions about Bible stories"),
                       False, False, 0)
        box.pack_end(link("_VeggieTales videos (opens YouTube)", self.open_veggietales,
                              "Opens a YouTube search for the official VeggieTales videos in your web browser. "
                              "They are not part of this app."), False, False, 0)
        box.pack_start(row, False, False, 0)
        self.kids_ref = None
        first = self.kids_list.get_row_at_index(0)
        self.kids_list.select_row(first)
        return box

    def kids_text(self):
        buf = self.kids_view.get_buffer()
        return buf.get_text(buf.get_start_iter(), buf.get_end_iter(), False)

    def kids_show(self, kind, i):
        self.kids_topic = (lamp_data.KIDS_STORIES if kind == "story" else lamp_data.KIDS_LESSONS)[i][0]
        if kind == "story":
            title, passage, story, lesson, question, memory = lamp_data.KIDS_STORIES[i]
            self.kids_ref = parse_ref(passage)
            m = parse_ref(memory)
            text = (f"{title}\n\n{story}\n\nWhat this teaches us: {lesson}\n\nTalk about it: {question}\n\n"
                    f"Memory verse, {ref_text(*m)}: {self.bible.verse(*m)}")
        else:
            title, lesson, verse = lamp_data.KIDS_LESSONS[i]
            self.kids_ref = parse_ref(verse)
            text = f"{title}\n\n{lesson}\n\nMemory verse, {ref_text(*self.kids_ref)}: {self.bible.verse(*self.kids_ref)}"
        self.kids_view.get_buffer().set_text(text)

    def open_story_check(self):
        game = next(g for g in self.games if isinstance(g, StoryCheck))
        game.topic = self.kids_topic
        self.nb.set_current_page(P_GAMES)
        self.open_game(game)

    def open_kids_quiz(self):
        quiz = next(g for g in self.games if isinstance(g, KidsQuiz))
        self.nb.set_current_page(P_GAMES)
        self.open_game(quiz)

    def open_veggietales(self):
        self.open_web("https://www.youtube.com/results?search_query=VeggieTales+official",
                      "VeggieTales videos on YouTube")

    # ---- settings -------------------------------------------------------
    def build_settings(self):
        outer = Gtk.ScrolledWindow()
        outer.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_border_width(4)
        outer.add(box)
        box.pack_start(heading("Settings"), False, False, 0)

        box.pack_start(heading("People and progress"), False, False, 4)
        box.pack_start(Gtk.Label(label="Progress saves by itself all the time. Each person can have their own "
                                       "progress: streak, diamonds, house, avatar, bookmarks and scores.",
                                 xalign=0, wrap=True), False, False, 0)
        self.profile_combo = Gtk.ComboBoxText()
        for p in list_profiles():
            self.profile_combo.append(p, p)
        self.profile_combo.set_active_id(self.s["_profile"])
        prow = Gtk.Box(spacing=6)
        prow.pack_start(labelled("_Person using Time For Gold Bible App", self.profile_combo, False), False, False, 0)
        prow.pack_start(button("S_witch to this person", lambda: self.switch_profile(
            self.profile_combo.get_active_id()), "Use the app as the person chosen in the list"), False, False, 0)
        box.pack_start(prow, False, False, 0)
        self.new_profile = Gtk.Entry()
        prow2 = Gtk.Box(spacing=6)
        prow2.pack_start(labelled("New person's _name", self.new_profile), True, True, 0)
        prow2.pack_start(button("A_dd person", self.add_profile, "Make a new person with their own progress"), False, False, 0)
        box.pack_start(prow2, False, False, 0)
        prow3 = Gtk.Box(spacing=6)
        prow3.pack_start(button("Save a _backup of my progress", self.backup_progress,
                                "Saves a file you can keep, or open in Time For Gold Bible App on your phone"), False, False, 0)
        prow3.pack_start(button("_Restore progress from a backup", self.restore_progress,
                                "Choose a backup file and bring that progress back"), False, False, 0)
        box.pack_start(prow3, False, False, 0)
        box.pack_start(heading("Reading and sound"), False, False, 4)

        def check(label, key, after=None):
            c = wrap_label(Gtk.CheckButton(label=label, use_underline=True))
            c.set_active(bool(self.s[key]))

            def toggled(w):
                self.s[key] = w.get_active()
                save_settings(self.s)
                if after:
                    after()
            c.connect("toggled", toggled)
            box.pack_start(c, False, False, 0)

        rate = Gtk.SpinButton.new_with_range(80, 450, 10)
        rate.set_value(self.s["rate"])

        def rate_changed(w):
            self.s["rate"] = self.speaker.rate = w.get_value_as_int()
            save_settings(self.s)
        rate.connect("value-changed", rate_changed)
        audio = Gtk.ComboBoxText()
        audio.append("voice", "Built-in voice")
        audio.append("screen reader", "My screen reader (Orca), verse by verse")
        audio.set_active_id(self.s["read_with"] if self.s["read_with"] in ("voice", "screen reader") else "voice")

        def audio_changed(w):
            self.stop_reading()
            self.s["read_with"] = w.get_active_id()
            save_settings(self.s)
        audio.connect("changed", audio_changed)
        box.pack_start(labelled("Read _aloud with", audio, False), False, False, 0)
        box.pack_start(Gtk.Label(label="With the screen reader choice, Read aloud moves from verse to verse and "
                                       "Orca reads each one. The reading speed sets how long each verse stays.",
                                 xalign=0, wrap=True), False, False, 0)
        box.pack_start(app_voices.voice_row(before=self.speaker.stop, get_rate=lambda: self.speaker.rate),
                       False, False, 0)
        box.pack_start(labelled("Reading _speed, words per minute", rate, False), False, False, 0)
        check("Say verse _numbers when reading aloud", "numbers")
        check("Keep reading into the next _chapter", "auto_next")
        check("Built-in _voice speaks game questions and answers (turn off if Orca reads them already)",
              "game_voice")
        check("Sound _effects", "sounds", lambda: setattr(self.sounds, "enabled", self.s["sounds"]))

        size = Gtk.ComboBoxText()
        for k in SIZES:
            size.append(k, k)
        size.set_active_id(self.s["size"] if self.s["size"] in SIZES else "Normal")
        size.connect("changed", lambda w: (self.s.__setitem__("size", w.get_active_id()), self.apply_look(),
                                           save_settings(self.s)))
        box.pack_start(labelled("Te_xt size", size, False), False, False, 0)
        look = Gtk.ComboBoxText()
        for k in LOOKS:
            look.append(k, k)
        look.set_active_id(self.s["look"] if self.s["look"] in LOOKS else "System")
        look.connect("changed", lambda w: (self.s.__setitem__("look", w.get_active_id()), self.apply_look(),
                                           save_settings(self.s)))
        box.pack_start(labelled("_Colors", look, False), False, False, 0)
        row = Gtk.Box(spacing=6)
        row.pack_start(button("_Test the voice", lambda: self.speaker.say(
            "The LORD is my shepherd; I shall not want.", urgent=True), "Hear a sample of the built-in voice"), False, False, 0)
        row.pack_start(button("Keyboard _help", self.show_help, "List every keyboard shortcut. F1"), False, False, 0)
        box.pack_start(row, False, False, 0)

        about = text_label()
        about.set_text(
            f"About {APP_NAME}. The King James Version and the World English Bible are in the public domain, "
            "from eBible.org. The New King James Version is copyrighted by Thomas Nelson, so it cannot be "
            "included. The World English Bible is a modern English translation, and the King James Version "
            "is the Bible the New King James Version updates.")
        name(about, "About")
        box.pack_start(about, False, False, 8)
        if not self.speaker.exe:
            box.pack_start(Gtk.Label(label="Note: espeak-ng was not found, so reading aloud is off.",
                                     xalign=0), False, False, 0)
        return outer

    def switch_profile(self, profile):
        if not profile or profile == self.s["_profile"]:
            return
        self.stop_reading()
        save_settings(self.s)
        set_current_profile(profile)
        app = self.get_application()
        new = Window(app)
        new.present()
        self.destroy()
        new.announce(f"Switched to {profile}. " + new.streak_text(), sound="start", voice=False)

    def add_profile(self):
        profile = re.sub(r"[^A-Za-z0-9 _-]", "", self.new_profile.get_text()).strip()[:30]
        if not profile:
            self.announce("Type a name for the new person first. Letters and numbers only.", sound="wrong", voice=False)
            return
        if profile in list_profiles() and os.path.exists(profile_file(profile)):
            self.announce(f"{profile} is already here. Choose them and press Switch.", sound="wrong", voice=False)
            return
        fresh = load_settings(profile)
        save_settings(fresh)
        self.switch_profile(profile)

    def backup_progress(self):
        d = Gtk.FileChooserDialog(title="Save a backup", transient_for=self, action=Gtk.FileChooserAction.SAVE)
        d.add_buttons("_Cancel", Gtk.ResponseType.CANCEL, "_Save", Gtk.ResponseType.ACCEPT)
        d.set_do_overwrite_confirmation(True)
        docs = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOCUMENTS) or os.path.expanduser("~")
        d.set_current_folder(docs)
        d.set_current_name(f"Time For Gold Bible App backup, {self.s['_profile']}, {datetime.date.today().isoformat()}.json")
        if d.run() == Gtk.ResponseType.ACCEPT:
            path = d.get_filename()
            try:
                with open(path, "w") as f:
                    json.dump(export_progress(self.s), f, indent=1)
                self.announce(f"Backup saved as {os.path.basename(path)}.", sound="done", voice=False)
            except OSError as e:
                self.announce(f"Could not save the backup: {e.strerror}.", sound="wrong", voice=False)
        d.destroy()

    def restore_progress(self):
        d = Gtk.FileChooserDialog(title="Restore from a backup", transient_for=self, action=Gtk.FileChooserAction.OPEN)
        d.add_buttons("_Cancel", Gtk.ResponseType.CANCEL, "_Open", Gtk.ResponseType.ACCEPT)
        f = Gtk.FileFilter()
        f.set_name("Time For Gold Bible App backups")
        f.add_pattern("*.json")
        d.add_filter(f)
        ok = False
        if d.run() == Gtk.ResponseType.ACCEPT:
            try:
                with open(d.get_filename()) as fh:
                    ok = import_progress(self.s, json.load(fh))
            except (OSError, ValueError):
                ok = False
            if ok:
                save_settings(self.s)
                self.refresh_today()
                self.refresh_house()
                self.refresh_saved()
                self.announce("Progress restored from the backup.", sound="win", voice=False)
            else:
                self.announce("That file is not a Time For Gold Bible App backup.", sound="wrong", voice=False)
        d.destroy()

    def apply_look(self):
        css = ".question { font-size: 125%; font-weight: bold; }\n"
        # The chosen tab, web links and keyboard focus must be easy to see in every look.
        css += (".maintabs > header tab { padding: 8px 12px; border: 1px solid #857a96; margin: 2px; }\n"
                ".maintabs > header tab label, button label { opacity: 1; font-weight: bold; }\n"
                "button { border: 1px solid #857a96; min-height: 28px; }\n"
                ".maintabs > header tab:checked, .maintabs > header tab:checked label "
                "{ background-color: #5b3a8c; background-image: none; color: #ffffff; font-weight: bold; }\n"
                ".weblink label { text-decoration-line: underline; }\n"
                "button:focus, tab:focus, row:focus, notebook:focus > header tab:checked "
                "{ outline-color: #e07b00; outline-style: solid; outline-width: 3px; outline-offset: -3px; }\n")
        pt = SIZES.get(self.s["size"])
        if pt:
            css += f"* {{ font-size: {pt}pt; }}\n.question {{ font-size: {int(pt * 1.25)}pt; }}\n"
        look = self.s["look"]
        Gtk.Settings.get_default().set_property("gtk-application-prefer-dark-theme", look != "System")
        if look == "High contrast":
            css += ("window, window * { background-color: #000000; color: #ffff00; }\n"
                    "button, entry, combobox, spinbutton { background-image: none; border: 2px solid #ffff00; }\n"
                    "row:selected, row:selected *, selection, *:selected { background-color: #ffff00; color: #000000; }\n"
                    ".maintabs > header tab { border: 2px solid #ffff00; }\n"
                    ".maintabs > header tab:checked, .maintabs > header tab:checked label "
                    "{ background-color: #ffff00; color: #000000; }\n"
                    "notebook:focus > header tab:checked { outline-color: #0000ff; }\n"
                    "*:focus { outline-color: #00ffff; outline-style: solid; outline-width: 3px; }\n")
        try:
            self.css.load_from_data(css.encode())
        except GLib.Error:
            pass
        GLib.idle_add(self.fit_rows)

    def fit_rows(self):
        """Stack rows that are too wide for the text size, so every button and link stays on the screen."""
        def walk(w):
            if isinstance(w, (Gtk.Button, Gtk.ComboBox, Gtk.ListBox)) or not isinstance(w, Gtk.Container):
                return
            if type(w) is Gtk.Box:
                if w in self.stacked_rows:
                    w.set_orientation(Gtk.Orientation.HORIZONTAL)
                    self.stacked_rows.discard(w)
                if w.get_orientation() == Gtk.Orientation.HORIZONTAL and w.get_preferred_width()[0] > 760:
                    w.set_orientation(Gtk.Orientation.VERTICAL)
                    self.stacked_rows.add(w)
            for c in w.get_children():
                walk(c)
        for page in self.pages:
            walk(page)
        return False

    def show_help(self):
        d = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.INFO,
                              buttons=Gtk.ButtonsType.CLOSE, text=f"{APP_NAME} keys")
        d.format_secondary_text(
            "Control+1 to 9 and 0: Today, Read, Search, Dictionary, Saved Verses, Games, Kids, Music, "
            "My House, Settings.\n"
            "Control+Page Down and Control+Page Up: next and previous tab.\n"
            "Underlined links open your web browser. Press Enter or Space on a link.\n"
            "Control+K: look up a word in the Bible dictionary.\n"
            "Control+L: go to a verse, like John 3:16.\n"
            "Control+F: search.\n"
            "F5: read aloud or pause. Escape: stop reading.\n"
            "Alt+N and Alt+P: next and previous chapter.\n"
            "Control+D: bookmark the selected verse. Control+H: highlight it.\n"
            "Arrow keys move between verses. Enter on a verse reads from there.\n"
            "Games: number keys pick a game or an answer. Enter goes on after you answer. "
            "Escape goes back to the list of games.\n"
            "F1: this help.")
        d.run()
        d.destroy()

    # ---- keyboard and events --------------------------------------------
    def on_switch_page(self, _nb, _page, num):
        if num == P_GAMES:
            self.stop_reading()
        if num == P_TODAY:
            self.check_in()
            self.refresh_today()
        if num == P_SAVED:
            self.refresh_saved()
        if num == P_HOUSE:
            self.refresh_house()
        if getattr(self, "pages_ready", False):
            self.announce(f"{TAB_TITLES[num]} tab, {num + 1} of {len(TAB_TITLES)}.", atk=True, voice=False)
        self.set_title(f"{ref_text(self.cur_b, self.cur_c)} - {APP_NAME}" if num == P_READ
                       else f"{TAB_TITLES[num]} - {APP_NAME}")

    def on_key(self, _w, ev):
        ctrl = ev.state & Gdk.ModifierType.CONTROL_MASK
        alt = ev.state & Gdk.ModifierType.MOD1_MASK
        k = ev.keyval
        page = self.nb.get_current_page()
        if ctrl and Gdk.KEY_0 <= k <= Gdk.KEY_9:
            self.nb.set_current_page((k - Gdk.KEY_1) % 10)
            GLib.idle_add(self.focus_page)
            return True
        if ctrl and not alt and k in (Gdk.KEY_Page_Down, Gdk.KEY_Page_Up, Gdk.KEY_KP_Page_Down, Gdk.KEY_KP_Page_Up):
            step = 1 if k in (Gdk.KEY_Page_Down, Gdk.KEY_KP_Page_Down) else -1
            self.nb.set_current_page((page + step) % len(TAB_TITLES))
            GLib.idle_add(self.focus_page)
            return True
        if ctrl and k in (Gdk.KEY_l, Gdk.KEY_L):
            self.nb.set_current_page(P_READ)
            self.goto.grab_focus()
            return True
        if ctrl and k in (Gdk.KEY_f, Gdk.KEY_F):
            self.nb.set_current_page(P_SEARCH)
            self.search_entry.grab_focus()
            return True
        if ctrl and k in (Gdk.KEY_k, Gdk.KEY_K):
            self.nb.set_current_page(P_DICT)
            self.dict_entry.grab_focus()
            return True
        if ctrl and k in (Gdk.KEY_d, Gdk.KEY_D) and page == P_READ:
            self.add_bookmark()
            return True
        if ctrl and k in (Gdk.KEY_h, Gdk.KEY_H) and page == P_READ:
            self.toggle_highlight()
            return True
        if k == Gdk.KEY_F1:
            self.show_help()
            return True
        if k == Gdk.KEY_F5 and page == P_READ:
            self.toggle_reading()
            return True
        if k == Gdk.KEY_Escape:
            if page == P_GAMES and self.current_game:
                self.show_game_menu()
                return True
            if self.reading:
                self.stop_reading()
                self.announce("Stopped reading.", voice=False)
                return True
            self.speaker.stop()
            return False
        focus = self.get_focus()
        typing = isinstance(focus, (Gtk.Entry, Gtk.TextView))
        if page == P_GAMES and not ctrl and not alt and not typing and Gdk.KEY_0 <= k <= Gdk.KEY_9:
            n = (k - Gdk.KEY_0) or 10
            if self.current_game is None:
                if n <= len(self.games):
                    self.open_game(self.games[n - 1])
                    return True
            elif self.current_game.number_key(n):
                return True
        if page == P_GAMES and self.current_game is not None and isinstance(self.current_game, ChoiceGame) \
                and k in (Gdk.KEY_Return, Gdk.KEY_KP_Enter) and focus is self.current_game.qlab:
            g = self.current_game
            if g.over:
                g.start()
            elif g.answered:
                g.next_question()
            return True
        return False

    def focus_page(self):
        page = self.nb.get_current_page()
        if page == P_TODAY:
            self.today_summary.grab_focus()
        elif page == P_READ:
            row = self.verse_list.get_selected_row()
            (row or self.verse_list).grab_focus()
        elif page == P_SEARCH:
            self.search_entry.grab_focus()
        elif page == P_DICT:
            self.dict_entry.grab_focus()
        elif page == P_MUSIC:
            self.hymn_combo.grab_focus()
        elif page == P_KIDS:
            row = self.kids_list.get_selected_row()
            (row or self.kids_list).grab_focus()
        elif page == P_SAVED:
            row = self.marks.get_row_at_index(0)
            if row:
                self.marks.select_row(row)
                row.grab_focus()
            else:
                self.pages[page].child_focus(Gtk.DirectionType.TAB_FORWARD)
        elif page == P_HOUSE:
            self.house_diamonds.grab_focus()
        elif page == P_SETTINGS:
            self.profile_combo.grab_focus()
        elif page == P_GAMES:
            if self.current_game:
                self.current_game.focus_first()
            else:
                self.game_buttons[0].grab_focus()
        return False

    def on_close(self, *_):
        self.speaker.stop()
        self.s["verse"] = self.selected_verse()
        save_settings(self.s)
        return False


class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.lennox.LampBible")

    def do_activate(self):
        win = self.props.active_window or Window(self)
        win.present()


def main():
    GLib.set_application_name(APP_NAME)
    return App().run([sys.argv[0]])


if __name__ == "__main__":
    sys.exit(main())
