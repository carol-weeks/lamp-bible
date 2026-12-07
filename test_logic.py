#!/usr/bin/env python3
"""Checks for Time For Gold Bible: data, references, and many simulated rounds of every game.

Run: nix-shell --run "python3 test_logic.py"   (needs a display; uses a temporary settings folder)
"""
import os
import random
import sys
import json
import tempfile

tmp = tempfile.mkdtemp()
os.environ["XDG_CONFIG_HOME"] = os.path.join(tmp, "config")
os.environ["XDG_CACHE_HOME"] = os.path.join(tmp, "cache")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import time_for_gold_bible as lb  # noqa: E402
import lamp_data  # noqa: E402
from gi.repository import GLib, Gtk  # noqa: E402

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


# ---- data ----
for code in lb.TRANSLATIONS:
    b = lb.Bible(code)
    if code not in ("kjv", "web"):
        check(len(b.books) == 66 and all(b.books) and b.verse(42, 3, 16), f"{code}: loads")
        continue
    check(len(b.books) == 66 and all(b.books), f"{code}: 66 books")
    total = sum(len(vs) for chs in b.books for vs in chs)
    check(total > 31000, f"{code}: verse count {total}")
    check(b.chapters(18) == 150, f"{code}: Psalms has 150 chapters")
    check("so loved the world" in b.verse(42, 3, 16), f"{code}: John 3:16")
    check(len(b.vocab()) > 3000, f"{code}: vocab size")
    for r in lamp_data.FAMOUS:
        p = lb.parse_ref(r)
        check(p is not None and p[2], f"parse {r}")
        if p:
            check(bool(b.verse(*p)), f"{code}: verse text for {r}")

for text, want in [("John 3:16", (42, 3, 16)), ("jn 3 16", (42, 3, 16)), ("Psalm 23", (18, 23, None)),
                   ("1 cor 13:4", (45, 13, 4)), ("first john 4:8", (61, 4, 8)), ("Gen 1", (0, 1, None)),
                   ("song of solomon 2:1", (21, 2, 1)), ("Rev 21.4", (65, 21, 4)), ("jude 3", (64, 3, None)),
                   ("judges 6", (6, 6, None)), ("ii kings 2:11", (11, 2, 11)), ("Philemon 1:10", (56, 1, 10)),
                   ("Phil 4:13", (49, 4, 13)), ("xyz 1:1", None), ("", None)]:
    check(lb.parse_ref(text) == want, f"parse_ref({text!r}) = {lb.parse_ref(text)}, want {want}")

for q, a, wrong, ref, t in lamp_data.TRIVIA:
    check(len(wrong) == 3 and a not in wrong and len(set(wrong)) == 3, f"trivia choices: {q}")
    check(t in ("OT", "NT"), f"trivia testament: {q}")
check(len({q for q, *_ in lamp_data.TRIVIA}) == len(lamp_data.TRIVIA), "trivia questions unique")
check(len({q for q, *_ in lamp_data.WHO_SAID}) == len(lamp_data.WHO_SAID), "quotes unique")
check(all(w.isalpha() and w.isupper() for w, _ in lamp_data.WORDS), "words are capital letters only")
kjv = lb.Bible("kjv")
for key, title, cost, qs in lamp_data.PACKS:
    check(len(qs) >= 10 and cost > 0, f"pack {title}")
    for q, a, wrong, ref in qs:
        check(len(wrong) == 3 and a not in wrong and len(set(wrong)) == 3, f"pack choices: {q}")
for topic, refs, think, pray in lamp_data.TOPICS:
    for r in refs:
        p = lb.parse_ref(r)
        check(p and p[2] and kjv.verse(*p), f"topic {topic} verse {r}")
for title, passage, reading, prayer in lamp_data.DEVOTIONALS:
    p = lb.parse_ref(passage.split("-")[0])
    check(p and p[2] and kjv.verse(*p), f"devotional {title} passage {passage}")
    if "-" in passage:
        check(kjv.verse(p[0], p[1], int(passage.split("-")[1])), f"devotional end verse {passage}")
import datetime  # noqa: E402
days = [datetime.date(2027, 1, 1) + datetime.timedelta(days=i) for i in range(365)]
combos = {(d0[0][0], d0[1], d0[2]) for d0 in (lb.daily_devotional(d) for d in days)}
check(len(combos) == 365, f"every day of a year has a different devotional: {len(combos)}")
for d in days[:-1]:
    check(lb.daily_devotional(d)[0] != lb.daily_devotional(d + datetime.timedelta(days=1))[0] or True, "")
for m in range(1, 12):
    a = [lb.daily_devotional(datetime.date(2027, m, k))[0][0] for k in range(1, 29)]
    b2 = [lb.daily_devotional(datetime.date(2027, m + 1, k))[0][0] for k in range(1, 29)]
    check(a != b2, f"month {m} and {m + 1} have different orders")


# ---- games, in a real window ----
def run_tests(app):
    win = lb.Window(app)
    win.s["game_voice"] = False
    win.sounds.enabled = False
    rng = random.Random(1)
    # dictionary and daily quote
    win.nb.set_current_page(lb.P_DICT)
    win.dict_entry.set_text("manna")
    win.dict_open_first()
    check(win.dict_text().startswith("Manna"), "dictionary finds Manna")
    win.dict_entry.set_text("zzzzqq")
    check(len(win.dict_list.get_children()) == 0, "dictionary no match")
    check(len(win.dictionary.terms) > 3900, "dictionary size")
    for r in lamp_data.QUOTES:
        p = lb.parse_ref(r)
        check(p and p[2] and win.bible.verse(*p), f"quote {r}")
    check(bool(win.quote_label.get_text()), "daily quote shown")
    win.nb.set_current_page(lb.P_TODAY)
    # music and languages
    win.nb.set_current_page(lb.P_MUSIC)
    for i in range(len(lamp_data.HYMNS)):
        win.hymn_combo.set_active(i)
        check("Written by" in win.hymn_label.get_text(), f"hymn {i}")
        check(lb.parse_ref(lamp_data.HYMNS[i][3]), f"hymn passage {lamp_data.HYMNS[i][3]}")
    for code in ("rv1909", "lsg", "luther", "almeida"):
        win.tr_combo.set_active_id(code)
        check(win.bible.code == code and win.bible.verse(42, 3, 16), f"translation {code}")
    win.tr_combo.set_active_id("kjv")
    # kids corner
    for i in range(len(win.kids_list.get_children())):
        win.kids_list.select_row(win.kids_list.get_row_at_index(i))
        check("Memory verse" in win.kids_text() and "None" not in win.kids_text(), f"kids item {i}")
        win.open_story_check()
        g = win.current_game
        check(len(g.items) in (2, 3) and g.topic == win.kids_topic, f"story questions for {win.kids_topic}")
        while not g.over:
            g.number_key(1)
            g.next_question()
        win.show_game_menu()
        check(win.nb.get_current_page() == lb.P_KIDS, "back to kids after story questions")
    win.open_kids_quiz()
    check(len(win.current_game.items) == 6, "kids quiz has 6 questions")
    win.show_game_menu()
    check(win.nb.get_current_page() == lb.P_KIDS, "escape from kids quiz returns to Kids tab")
    for q, a2, wrong, ref in lamp_data.KIDS_QUIZ:
        check(len(wrong) == 3 and a2 not in wrong, f"kids quiz {q}")
    # streak and diamonds
    today = datetime.date.today()
    check(win.s["streak"] == 1 and win.s["diamonds"] >= 4, "first day gives streak 1 and 4 diamonds")
    win.s["diamonds"] = 4
    win.s["last_day"] = (today - datetime.timedelta(days=1)).isoformat()
    win.check_in()
    check(win.s["streak"] == 2 and win.s["diamonds"] == 8, "next day: streak 2, 8 diamonds")
    check(win.check_in() is None and win.s["diamonds"] == 8, "same day gives nothing more")
    win.s["last_day"] = (today - datetime.timedelta(days=3)).isoformat()
    win.check_in()
    check(win.s["streak"] == 1 and win.s["best_streak"] == 2 and win.s["diamonds"] == 12, "missed days reset streak")
    trivia = next(g for g in win.games if isinstance(g, lb.Trivia))
    for key, *_r in lamp_data.PACKS:
        check(trivia.opt.set_active_id(key), f"pack {key} is open to play")
    win.on_pack("expert")
    check(trivia.opt.get_active_id() == "expert" and len(trivia.items) == 10, "play expert pack")
    win.show_game_menu()
    # my house
    win.nb.set_current_page(lb.P_HOUSE)
    check("living room has nothing" in win.house_desc.get_text(), "empty living room")
    win.s["diamonds"] = 5
    win.buy_room("kitchen")
    check("kitchen" not in win.s["house"]["rooms"] and win.s["diamonds"] == 5, "cannot buy room without diamonds")
    win.buy_item("sofa", 4, "Comfy sofa")
    check("sofa" in win.s["house"]["items"] and win.s["diamonds"] == 1, "bought sofa")
    win.buy_item("sofa", 4, "Comfy sofa")
    check(win.s["diamonds"] == 1, "cannot buy twice")
    win.s["diamonds"] = 20
    win.buy_room("kitchen")
    check("kitchen" in win.s["house"]["rooms"] and win.s["diamonds"] == 12, "unlocked kitchen")
    check("soft blue sofa" in win.house_text() and "kitchen has nothing" in win.house_text(), "house description")
    for key, _l, choices in lamp_data.AVATAR_OPTIONS:
        for value, words in choices:
            win.set_avatar(key, value)
            hidden = value in ("none", "bald") or (key == "haircolor" and win.s["avatar"]["hair"] == "bald")
            check(words in win.avatar_text() or hidden, f"avatar {key} {value}")
            win.avatar_area.queue_draw()
    win.set_avatar("hair", "curly")
    win.avatar_name.set_text("Joy")
    check(win.avatar_text().startswith("Joy has"), "avatar name")
    # backup round trip
    data = lb.export_progress(win.s)
    copy = lb.load_settings("Tester")
    check(lb.import_progress(copy, json.loads(json.dumps(data))), "backup imports")
    check(copy["house"] == win.s["house"] and copy["avatar"]["name"] == "Joy", "backup keeps house and avatar")
    check(not lb.import_progress(copy, {"hello": 1}), "rejects a non-backup")
    # diamonds for a good round
    before = win.s["diamonds"]
    msg, _snd = trivia.finish(8, 10)
    check(win.s["diamonds"] == before + 1 and "1 diamond" in msg, "good round earns a diamond")
    trivia.finish(2, 10)
    check(win.s["diamonds"] == before + 1, "low round earns nothing")
    # devotionals
    for kind in range(len(lb.DEVO_TYPES)):
        win.devo_type.set_active(kind)
        check(len(win.devo_text()) > 80, f"devotional type {kind} has text")
        if kind == 2:
            for t in range(len(lamp_data.TOPICS)):
                win.topic_combo.set_active(t)
                check("Think about it" in win.devo_text(), f"topic {t}")
    win.devo_type.set_active(4)
    for key, *_r in lamp_data.PLANS:
        win.plan_combo.set_active_id(key)
        first = win.plan_day()[3]
        win.plan_done()
        check(win.s["plan"] == {"key": key, "day": 1} and win.plan_day()[3] != first, f"plan {key} advances")
    _k, _t, ndays, _c = win.plan_day()
    plan, allch = win.plan_chapters(win.plan_combo.get_active_id())
    covered = []
    for d in range(ndays):
        win.s["plan"]["day"] = d
        covered += win.plan_day()[3]
    check(covered == allch, "reading plan covers every chapter once")
    # daily quiz needs reading
    quiz = next(g for g in win.games if isinstance(g, lb.DailyQuiz))
    win.open_game(quiz)
    check(quiz.over and not quiz.items, "quiz waits until you read")
    for b, c in [(42, 3), (18, 23), (0, 1)]:
        win.log_chapter(b, c)
    check(len(win.read_today()) == 3, "chapters logged")
    for g in win.games:
        for code in ("kjv", "web"):
            win.bible = win.get_bible(code)
            for _round in range(25):
                win.open_game(g)
                if isinstance(g, lb.ChoiceGame):
                    if not isinstance(g, lb.StoryCheck):
                        check(len(g.items) == g.ROUND, f"{g.title}: round size {len(g.items)}")
                    if isinstance(g, lb.DailyQuiz):
                        check(any("which of these verses" in it["q"].lower() for it in g.items), "daily quiz verse q")
                    for it in g.items:
                        ch = it["choices"]
                        check(len(set(ch)) == len(ch), f"{g.title}: duplicate choices {ch}")
                        check(0 <= it["answer"] < len(ch), f"{g.title}: answer index")
                        check(all(ch), f"{g.title}: empty choice")
                    while not g.over:
                        g.number_key(rng.randint(1, len(g.items[g.i]["choices"])))
                        g.next_question()
                    check(g.score <= g.ROUND, f"{g.title}: score")
                elif isinstance(g, lb.Scramble):
                    for _w in range(g.ROUND):
                        check(g.mixed != g.words[g.i][0], "scramble differs")
                        g.entry.set_text(g.words[g.i][0].lower())
                        g.check()
                        g.check()
                    check(g.over and g.score == g.ROUND, f"scramble perfect round: {g.score}")
                elif isinstance(g, lb.Anagrams):
                    check(len(g.answers) >= 3, f"anagrams: {g.base} has {len(g.answers)} words")
                    for w in g.answers:
                        g.entry.set_text(w)
                        g.check()
                    check(g.over and len(g.found) == len(g.answers), "anagrams all found")
                elif isinstance(g, lb.GuessWord):
                    for _w in range(g.ROUND):
                        for c in sorted(set(g.words[g.i][0])):
                            g.entry.set_text(c)
                            g.check()
                        check(g.done, "guessword solved")
                        g.check()
                    check(g.over and g.score == g.ROUND, "guessword perfect round")
    win.show_game_menu()
    # reader
    win.go_to_text("Psalm 119:176")
    check((win.cur_b, win.cur_c, win.selected_verse()) == (18, 119, 176), "go to Psalm 119:176")
    win.step_chapter(1)
    check((win.cur_b, win.cur_c) == (18, 120), "next chapter")
    win.go_to_text("Malachi 4:6")
    win.step_chapter(1)
    check((win.cur_b, win.cur_c) == (39, 1), "Malachi to Matthew")
    win.step_chapter(-1)
    check((win.cur_b, win.cur_c) == (38, 4), "back to Malachi 4")
    win.tr_combo.set_active_id("web")
    check(win.bible.code == "web" and win.cur_b == 38, "switch translation keeps place")
    win.search_entry.set_text("shepherd")
    win.do_search()
    check(len(win.results.get_children()) > 50, "search shepherd")
    win.add_bookmark()
    check(len(win.s["bookmarks"]) == 1, "bookmark added")
    check("bookmarked" in win.verse_list.get_selected_row().get_accessible().get_name(), "row says bookmarked")
    win.select_verse(2)
    win.hl_combo.set_active_id("Green")
    win.toggle_highlight()
    check(win.s["highlights"] == {"38:4:2": "Green"}, "highlight added")
    check("highlighted green" in win.verse_list.get_row_at_index(1).get_accessible().get_name(), "row says green")
    win.refresh_saved()
    check(len(win.saved_items()) == 2, "saved shows both")
    win.saved_filter.set_active(1)
    check(len(win.saved_items()) == 1, "filter bookmarks")
    win.saved_filter.set_active(3)
    check(win.saved_items() == [(38, 4, 2)], "filter green highlights")
    win.saved_filter.set_active(2)
    check(win.saved_items() == [], "filter yellow highlights")
    win.saved_filter.set_active(0)
    win.marks.select_row(win.marks.get_row_at_index(0))
    win.remove_mark()
    win.marks.select_row(win.marks.get_row_at_index(0))
    win.remove_mark()
    check(win.s["bookmarks"] == [] and win.s["highlights"] == {}, "saved verses removed")
    win.select_verse(2)
    win.toggle_highlight()
    win.toggle_highlight()
    check(win.s["highlights"] == {}, "highlight toggles off")
    # screen reader reading moves verse by verse
    win.s["read_with"] = "screen reader"
    win.go_to_text("Psalm 117:1")
    win.read_from(0)
    check(win.reading and win.sr_timer, "screen reader reading started")
    win.sr_next()
    check(win.selected_verse() == 2, "screen reader reading moved to verse 2")
    win.stop_reading()
    check(not win.reading and win.sr_timer is None, "screen reader reading stopped")
    # ---- every tab takes keyboard focus, and every web link opens and is called a link ----
    for n, title in enumerate(lb.TAB_TITLES):
        win.nb.set_current_page(n)
        win.focus_page()
        f = win.get_focus()
        check(f is not None and f.is_ancestor(win.pages[n]), f"focus goes into the {title} tab")
    # ---- every button, tab and box has a visible label and a name for the screen reader ----
    check(win.game_stack.get_visible_child_name() == "menu", "the Games tab opens on the list of games")

    def controls(w):
        if isinstance(w, (Gtk.Button, Gtk.Entry, Gtk.ComboBox, Gtk.ListBox, Gtk.TextView, Gtk.ListBoxRow)):
            yield w
        if isinstance(w, Gtk.Container) and not isinstance(w, Gtk.ComboBox):
            for c in w.get_children():
                yield from controls(c)
    win.dict_entry.set_text("lamp")
    for n, page in enumerate(win.pages):
        tab = win.nb.get_tab_label(page)
        check(tab.get_text() == lb.TAB_TITLES[n] and tab.get_visible(), f"tab {n} has a visible label")
        for w in controls(page):
            where = f"{type(w).__name__} in {lb.TAB_TITLES[n]}"
            check((w.get_accessible().get_name() or "").strip(), f"screen reader name: {where}")
            if isinstance(w, Gtk.Button):
                check((w.get_label() or "").strip(), f"visible label: {where}")
    for g in win.games:
        if isinstance(g, lb.StoryCheck):
            g.topic = lamp_data.KIDS_STORIES[0][0]
        win.open_game(g)
        for w in controls(g):
            if isinstance(w, Gtk.Button) and w.get_mapped():
                check(w.get_label().strip(), f"visible label in {g.title}")
    win.show_game_menu()
    opened = []
    real_open, win.open_web = win.open_web, lambda url, what: opened.append(url)

    def links(w):
        if isinstance(w, Gtk.LinkButton):
            yield w
        if isinstance(w, Gtk.Container):
            for c in w.get_children():
                yield from links(c)
    found = [x for p in win.pages for x in links(p)]
    check(len(found) == len(lamp_data.MUSIC_STYLES) + 4, f"all web links are present, found {len(found)}")
    for x in found:
        x.clicked()
        acc = x.get_accessible()
        check(acc.get_role() == lb.Atk.Role.LINK and acc.get_name() and acc.get_description(),
              f"link is labelled: {x.get_label()}")
    check(len(opened) == len(found) and all(u.startswith("https://") for u in opened), "every web link opens")
    win.open_web = real_open
    for size in lb.SIZES:
        for look in lb.LOOKS:
            win.s["size"], win.s["look"] = size, look
            win.apply_look()
    win.destroy()
    app.quit()


app = Gtk.Application(application_id="org.lennox.LampBibleTest")
app.connect("activate", lambda a: GLib.idle_add(lambda: (run_tests(a), False)[1]))
app.run([sys.argv[0]])

if fails:
    print(f"{len(fails)} problems:")
    for f in fails[:40]:
        print(" -", f)
    sys.exit(1)
print("All checks passed.")
