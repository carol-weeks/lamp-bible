/*
 * Time For Gold Bible App for phones. The same features as the desktop app, built for TalkBack and touch.
 * Copyright (C) 2026 carol. GNU AGPL v3 or later.
 */
"use strict";
const L = window.LAMP;
const NATIVE = window.AppNative || null; // set by the Android app

// ---------------------------------------------------------------- books and references
const BOOKS = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth",
  "1 Samuel", "2 Samuel", "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra", "Nehemiah", "Esther",
  "Job", "Psalms", "Proverbs", "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah", "Lamentations",
  "Ezekiel", "Daniel", "Hosea", "Joel", "Amos", "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah",
  "Haggai", "Zechariah", "Malachi", "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians",
  "2 Corinthians", "Galatians", "Ephesians", "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians",
  "1 Timothy", "2 Timothy", "Titus", "Philemon", "Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John",
  "3 John", "Jude", "Revelation"];
const OT = 39, PSALMS = 18;
const KEYS = BOOKS.map(b => b.toLowerCase().replace(/ /g, ""));
const ALIASES = { psalm: 18, ps: 18, psa: 18, song: 21, songofsongs: 21, canticles: 21, revelations: 65, rev: 65,
  jn: 42, jhn: 42, mt: 39, mk: 40, lk: 41, phil: 49, php: 49, phm: 56, philem: 56, jas: 58, jude: 64, judg: 6,
  jdg: 6, ezek: 25, eze: 25 };
const TRANSLATIONS = { kjv: "King James Version", web: "World English Bible", rv1909: "Spanish: Reina-Valera 1909",
  lsg: "French: Louis Segond 1910", luther: "German: Luther 1912", almeida: "Portuguese: Almeida" };
const VOICES = { kjv: "en-US", web: "en-US", rv1909: "es-ES", lsg: "fr-FR", luther: "de-DE", almeida: "pt-BR" };
const MISSING = "This verse is not included in this translation.";
const HL = ["Yellow", "Green", "Blue", "Pink"];
const DIAMONDS_PER_DAY = 4;

function bookNumber(key) {
  key = key.toLowerCase().replace(/[ .]/g, "");
  if (!key) return null;
  if (key in ALIASES) return ALIASES[key];
  const i = KEYS.indexOf(key);
  if (i >= 0) return i;
  const j = KEYS.findIndex(k => k.startsWith(key));
  return j >= 0 ? j : null;
}
function parseRef(text) {
  let t = " " + text.trim().toLowerCase() + " ";
  for (const [words, n] of [[["first", "1st", "i"], "1"], [["second", "2nd", "ii"], "2"], [["third", "3rd", "iii"], "3"]])
    for (const w of words) t = t.replace(new RegExp("^ " + w + " (?=[a-z])"), " " + n + " ");
  const m = t.match(/^\s*(\d?)\s*([a-z][a-z .]*?)\.?\s*(?:(\d+)(?:\s*[:. v]\s*(\d+))?)?\s*$/);
  if (!m) return null;
  const b = bookNumber(m[1] + m[2]);
  if (b === null) return null;
  return [b, m[3] ? +m[3] : 1, m[4] ? +m[4] : null];
}
const bookTitle = (b, c) => (b === PSALMS && c ? "Psalm" : BOOKS[b]);
const refText = (b, c, v) => `${bookTitle(b, c)} ${c}` + (v ? `:${v}` : "");
function spoken(t) {
  return t.replace(/LORD/g, "Lord").replace(/GOD/g, "God").replace(/_____/g, "blank")
    .replace(/(\d+):(\d+)-(\d+)/g, "$1 verses $2 to $3").replace(/(\d+):(\d+)/g, "$1 verse $2");
}

// ---------------------------------------------------------------- small helpers
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid !== null && kid !== undefined && kid !== false)
    el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  return el;
}
const btn = (text, onclick, extra) => h("button", Object.assign({ type: "button", onclick }, extra || {}), text);
/** Choosing from a list can redraw the tab. Put focus back on the same list so a screen reader keeps its place. */
function keepFocus(el, label) {
  if (el.isConnected) return;
  const again = [...document.querySelectorAll("main section:not([hidden]) select")].find(x => x.dataset.label === label);
  if (again) again.focus();
}
function select(label, options, value, onchange) {
  const id = "s" + Math.random().toString(36).slice(2);
  const s = h("select", { id, "data-label": label, onchange: e => { onchange(e.target.value); keepFocus(s, label); } },
    options.map(([v, t]) => h("option", { value: v, selected: String(v) === String(value) }, t)));
  return h("label", { for: id }, label + " ", s);
}
function check(label, value, onchange) {
  return h("label", {}, h("input", { type: "checkbox", checked: !!value, onchange: e => onchange(e.target.checked) }), " " + label);
}
function mulberry(seed) {
  return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
const rint = (n, rnd = Math.random) => Math.floor(rnd() * n);
function shuffle(a, rnd = Math.random) { for (let i = a.length - 1; i > 0; i--) { const j = rint(i + 1, rnd); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const sample = (a, n) => shuffle(a.slice()).slice(0, n);
const choice = a => a[rint(a.length)];
function shuffledChoices(correct, wrong) { const c = shuffle([correct, ...wrong]); return [c, c.indexOf(correct)]; }
const isoDay = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const dayNumber = d => Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
const dayOfYear = d => dayNumber(d) - dayNumber(new Date(d.getFullYear(), 0, 1)) + 1;
const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;

// ---------------------------------------------------------------- settings
const OLD_STORE = "lampBible", CURRENT = "lampBibleCurrent";
const profileKey = name => "lampBible:" + name;
function listProfiles() {
  const out = [];
  for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.startsWith("lampBible:")) out.push(k.slice(10)); }
  return out.length ? out.sort() : ["Me"];
}
try { // move progress saved before profiles existed into the first profile
  if (localStorage.getItem(OLD_STORE) && !listProfiles().some(n => localStorage.getItem(profileKey(n)))) {
    localStorage.setItem(profileKey("Me"), localStorage.getItem(OLD_STORE)); localStorage.removeItem(OLD_STORE);
  }
} catch (e) { /* no storage */ }
let PROFILE = localStorage.getItem(CURRENT) || "Me";
const DEFAULTS = { translation: "kjv", book: 42, chapter: 3, verse: 16, bookmarks: [], highlights: {}, hlColor: "Yellow",
  rate: 170, numbers: true, autoNext: true, gameVoice: null, sounds: true, size: 18, look: "system",
  readWith: "voice", best: {}, streak: 0, bestStreak: 0, lastDay: null, diamonds: 0, unlocked: [],
  readLog: { date: null, chapters: [] }, plan: { key: "year", day: 0 }, devo: 0, topic: 0,
  house: { rooms: ["living"], items: [] },
  avatar: { name: "", skin: "#c68e68", hair: "short", haircolor: "#1d1a17", shirt: "#3a6fd8", extra: "none", friend: "none" } };
function loadProfile(name) {
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(profileKey(name))) || {}; } catch (e) { saved = {}; }
  const s = Object.assign(JSON.parse(JSON.stringify(DEFAULTS)), saved);
  for (const k of ["house", "avatar", "readLog", "plan"]) s[k] = Object.assign(JSON.parse(JSON.stringify(DEFAULTS[k])), saved[k] || {});
  return s;
}
let S = loadProfile(PROFILE);
const save = () => { try { localStorage.setItem(profileKey(PROFILE), JSON.stringify(S)); localStorage.setItem(CURRENT, PROFILE); } catch (e) { /* storage full */ } };
save();
const PORTABLE = ["streak", "bestStreak", "lastDay", "diamonds", "bookmarks", "highlights", "best", "house", "avatar", "readLog", "plan", "translation"];
const exportProgress = () => JSON.stringify({ lampBibleBackup: 1, profile: PROFILE, data: Object.fromEntries(PORTABLE.map(k => [k, S[k]])) });
function importProgress(text) {
  let b; try { b = JSON.parse(text); } catch (e) { return false; }
  if (!b || b.lampBibleBackup !== 1 || typeof b.data !== "object") return false;
  for (const k of PORTABLE) if (k in b.data && (DEFAULTS[k] === null || typeof b.data[k] === typeof DEFAULTS[k])) S[k] = b.data[k];
  save(); return true;
}
const screenReaderOn = () => { try { return !!(NATIVE && NATIVE.isScreenReaderOn()); } catch (e) { return false; } };
if (S.gameVoice === null) { S.gameVoice = !screenReaderOn(); save(); }

// ---------------------------------------------------------------- speech, announcements, sounds
let speechId = 0, speechCbs = {};
function sayNow(text, done, lang) {
  stopSpeech();
  const id = String(++speechId);
  if (done) speechCbs[id] = done;
  const rate = Math.max(0.5, Math.min(2, S.rate / 170));
  if (NATIVE && NATIVE.speakLang) NATIVE.speakLang(spoken(text), rate, id, lang || "");
  else if (NATIVE && NATIVE.speakId) NATIVE.speakId(spoken(text), rate, id);
  else if (window.speechSynthesis) {
    const u = new SpeechSynthesisUtterance(spoken(text));
    if (lang) u.lang = lang;
    u.rate = rate; u.onend = () => window.lampSpeechDone(id);
    speechSynthesis.speak(u);
  } else if (done) setTimeout(() => window.lampSpeechDone(id), 400 + text.split(" ").length * 60000 / S.rate);
}
window.lampSpeechDone = id => { const cb = speechCbs[id]; delete speechCbs[id]; if (cb) cb(); };
function stopSpeech() {
  speechCbs = {};
  if (NATIVE) NATIVE.stop(); else if (window.speechSynthesis) speechSynthesis.cancel();
}
const statusEl = document.getElementById("status");
if (NATIVE) statusEl.setAttribute("aria-live", "off"); // the app announces through TalkBack itself
function announce(text, opts = {}) {
  statusEl.textContent = text;
  if (opts.sound) play(opts.sound);
  if (opts.atk !== false && NATIVE) NATIVE.announce(text);
  if (opts.voice !== false && S.gameVoice) sayNow(text);
}
/** Read text aloud with the chosen audio: the phone's voice, or the screen reader. */
function speakText(text) {
  if (S.readWith === "screen reader") { statusEl.textContent = text; if (NATIVE) NATIVE.announce(text); }
  else sayNow(text);
}
let actx = null;
function play(name) {
  if (!S.sounds) return;
  try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
  const notes = { click: [[880, 0, 0.06]], page: [[520, 0, 0.12], [780, 0.06, 0.12]], correct: [[659, 0, 0.25], [988, 0.12, 0.45]],
    wrong: [[311, 0, 0.3], [233, 0.2, 0.5]], win: [[523, 0, 0.5], [659, 0.14, 0.5], [784, 0.28, 0.5], [1047, 0.42, 0.9]],
    done: [[523, 0, 0.4], [659, 0.2, 0.6]], hint: [[1200, 0, 0.1], [1500, 0.08, 0.15]],
    start: [[392, 0, 0.3], [523, 0.1, 0.3], [659, 0.2, 0.5]], bookmark: [[1047, 0, 0.2], [1319, 0.07, 0.35]],
    letter: [[700, 0, 0.08]] }[name] || [];
  const t0 = actx.currentTime;
  for (const [f, at, dur] of notes) {
    const o = actx.createOscillator(), g = actx.createGain();
    o.frequency.value = f; o.type = "triangle";
    g.gain.setValueAtTime(0.0001, t0 + at); g.gain.exponentialRampToValueAtTime(0.25, t0 + at + 0.01);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + at + dur);
    o.connect(g).connect(actx.destination); o.start(t0 + at); o.stop(t0 + at + dur + 0.05);
  }
}
/** A real web link: underlined to see, and called a link by screen readers. The words say where it goes. */
function link(text, url, what, cls = "") {
  return h("a", { class: ("weblink " + cls).trim(), href: url, target: "_blank", rel: "noopener noreferrer", onclick: e => {
    announce(`Opening ${what} in your web browser.`, { voice: false });
    if (NATIVE && NATIVE.openUrl) { e.preventDefault(); NATIVE.openUrl(e.currentTarget.href); }
  } }, text);
}

// ---------------------------------------------------------------- Bible data
const bibles = {};
let B = null; // the current translation: B[book][chapter-1][verse-1]
async function loadBible(code) {
  if (!bibles[code]) bibles[code] = await (await fetch("data/" + code + ".json")).json();
  return bibles[code];
}
const verse = (b, c, v) => { const ch = B[b] && B[b][c - 1]; return ch ? ch[v - 1] : undefined; };
const chapters = b => B[b].length;
let vocabCache = {};
function vocab() {
  const code = S.translation;
  if (!vocabCache[code]) {
    const cnt = new Map();
    for (const bk of B) for (const ch of bk) for (const t of ch)
      for (const w of t.toLowerCase().match(/[a-z]+/g) || []) cnt.set(w, (cnt.get(w) || 0) + 1);
    vocabCache[code] = [...cnt].filter(([w, n]) => n >= 2 && w.length >= 3).map(([w]) => w);
  }
  return vocabCache[code];
}
const famousRefs = () => L.FAMOUS.map(parseRef);
function votd(d = new Date()) { const r = famousRefs(); return r[dayNumber(d) % r.length]; }
function dailyQuote(d = new Date()) {
  const refs = L.QUOTES.map(parseRef);
  const order = shuffle([...refs.keys()], mulberry(d.getFullYear()));
  return refs[order[dayOfYear(d) % refs.length]];
}
/** The 31 devotionals are reshuffled every month, and each day gets its own companion verse and question. */
function dailyDevotional(d = new Date()) {
  const order = shuffle([...L.DEVOTIONALS.keys()], mulberry(d.getFullYear() * 100 + d.getMonth() + 1));
  const n = dayNumber(d);
  return [L.DEVOTIONALS[order[(d.getDate() - 1) % order.length]], L.FAMOUS[n % L.FAMOUS.length],
    L.VERSE_REFLECTIONS[Math.floor(n / 3) % L.VERSE_REFLECTIONS.length]];
}

// ---------------------------------------------------------------- streak and diamonds
function checkIn() {
  const today = new Date(), t = isoDay(today);
  if (S.lastDay === t) return null;
  const y = new Date(today); y.setDate(y.getDate() - 1);
  S.streak = S.lastDay === isoDay(y) ? S.streak + 1 : 1;
  S.bestStreak = Math.max(S.bestStreak, S.streak);
  S.diamonds += DIAMONDS_PER_DAY;
  S.lastDay = t;
  save();
  return `Daily streak: ${plural(S.streak, "day")}! You earned ${DIAMONDS_PER_DAY} diamonds. You have ${S.diamonds} diamonds.`;
}
const streakText = () => `Daily streak: ${plural(S.streak, "day")}. Best streak: ${S.bestStreak}. Diamonds: ${S.diamonds}.`;
function readToday() { return S.readLog.date === isoDay(new Date()) ? S.readLog.chapters : []; }
function logChapter(b, c) {
  const t = isoDay(new Date());
  if (S.readLog.date !== t) S.readLog = { date: t, chapters: [] };
  if (!S.readLog.chapters.some(([x, y]) => x === b && y === c)) { S.readLog.chapters.push([b, c]); save(); }
}
function record(key, score, total) {
  const best = S.best[key];
  const isNew = !best || score / Math.max(total, 1) > best.score / Math.max(best.total, 1);
  if (isNew) { S.best[key] = { score, total }; save(); }
  return Object.assign({ isNew }, S.best[key]);
}
function finishText(key, score, total, unit = "points") {
  const best = record(key, score, total), ratio = total ? score / total : 0;
  let msg = `Round over. You scored ${score} out of ${total} ${unit}.`;
  msg += best.isNew ? " That is your best score yet!" : ` Your best is ${best.score} out of ${best.total}.`;
  msg += ratio >= 0.9 ? " Wonderful!" : ratio >= 0.6 ? " Well done!" : " Keep practicing!";
  if (ratio >= 0.6) { S.diamonds++; save(); msg += ` You earned 1 diamond. You have ${S.diamonds}.`; }
  return [msg, ratio >= 0.6 ? "win" : "done"];
}

// ---------------------------------------------------------------- tabs
const TAB_NAMES = { today: "Today", read: "Read", search: "Search", dict: "Dictionary", saved: "Saved Verses",
  games: "Games", kids: "Kids", music: "Music", house: "My House", settings: "Settings" };
const TAB_ORDER = Object.keys(TAB_NAMES);
let currentTab = "today";
const renderers = {};
function showTab(name, focus = true) {
  if (name !== "read") stopReading();
  currentTab = name;
  for (const b of document.querySelectorAll("#tabs button")) {
    const on = b.dataset.tab === name;
    b.setAttribute("aria-selected", on ? "true" : "false");
    b.tabIndex = on ? 0 : -1;
  }
  for (const s of document.querySelectorAll(".tab")) s.hidden = s.id !== "tab-" + name;
  renderers[name]();
  document.title = TAB_NAMES[name] + " - Time For Gold Bible App";
  if (focus) { const hd = document.getElementById("h-" + name); if (hd) hd.focus(); }
}
function section(name) { const s = document.getElementById("tab-" + name); s.replaceChildren(); return s; }
const heading = (name, text) => h("h2", { id: "h-" + name, tabindex: "-1" }, text);

// ---------------------------------------------------------------- Today
renderers.today = () => {
  const msg = checkIn();
  if (msg) announce("A new day! " + msg, { sound: "win", voice: false });
  const s = section("today");
  s.append(heading("today", "Today"),
    h("p", { class: "card" }, streakText() + ` You earn ${DIAMONDS_PER_DAY} diamonds each day you open Time For Gold Bible App.`));
  const [vb, vc, vv] = votd();
  const vText = `${refText(vb, vc, vv)}. ${verse(vb, vc, vv)}`;
  s.append(h("h3", {}, "Verse of the Day"), h("p", { class: "card" }, vText),
    h("div", { class: "row" }, btn("Listen to the verse", () => speakText(vText)), btn("Open it in the reader", () => goTo(vb, vc, vv))));
  const [qb, qc, qv] = dailyQuote();
  const qText = `“${verse(qb, qc, qv)}” ${refText(qb, qc, qv)}`;
  s.append(h("h3", {}, "Daily Biblical Quote"), h("p", { class: "card" }, qText),
    h("div", { class: "row" }, btn("Listen to the quote", () => speakText(qText))));

  s.append(h("h3", {}, "Devotional"));
  const types = ["Daily devotional", "Verse of the day reflection", "Devotional by topic", "Psalm and Proverb of the day", "Reading plan"];
  s.append(h("div", { class: "row" }, select("Devotional type", types.map((t, i) => [i, t]), S.devo, v => { S.devo = +v; save(); renderers.today(); })));
  if (S.devo === 2) s.append(h("div", { class: "row" }, select("Topic", L.TOPICS.map((t, i) => [i, t[0]]), S.topic, v => { S.topic = +v; save(); renderers.today(); })));
  if (S.devo === 4) s.append(h("div", { class: "row" }, select("Reading plan", L.PLANS.map(p => [p[0], p[1]]), S.plan.key,
    v => { S.plan = { key: v, day: 0 }; save(); renderers.today(); })));
  const [lines, ref] = devotional();
  const text = lines.join("\n");
  s.append(h("div", { class: "card pre", tabindex: "0", "aria-label": "Devotional text" }, text));
  const row = h("div", { class: "row" }, btn("Listen to the devotional", () => speakText(text)));
  if (ref) row.append(btn("Open the passage", () => goTo(...ref)));
  if (S.devo === 4) row.append(btn("Mark today's plan reading done", planDone));
  row.append(link("Our Daily Bread website (opens your web browser)", "https://www.odb.org/", "Our Daily Bread"));
  s.append(row);

  s.append(h("h3", {}, "Daily Quiz"));
  const chs = readToday();
  s.append(h("p", { class: "card" }, chs.length
    ? `Today you have read ${plural(chs.length, "chapter")}: ${chs.slice(0, 8).map(([b, c]) => refText(b, c)).join(", ")}. Take a 4 question quiz on what you read.`
    : "Read a chapter today, then come back for a 4 question quiz on it. A chapter counts once it has been open for 20 seconds or read aloud."),
    h("div", { class: "row" }, btn("Take today's quiz", () => openGame("daily"), { class: "primary" })));

  s.append(h("h3", {}, "Rewards"),
    h("p", { class: "card" }, `You have ${S.diamonds} diamonds. You earn ${DIAMONDS_PER_DAY} each day of your streak, and 1 for each game round where you get at least 6 out of 10 right. Spend them in My House. All the advanced trivia packs are open to play.`),
    h("div", { class: "row" }, btn("Go to My House", () => showTab("house")), btn("Play advanced trivia", () => onPack(L.PACKS[0][0]))));
};
function devotional() {
  const today = new Date(), lines = [];
  let ref = null;
  if (S.devo === 0) {
    const [[title, passage, reading, prayer], companion, question] = dailyDevotional(today);
    const p = parseRef(passage.split("-")[0]);
    lines.push(`Daily devotional for ${today.toLocaleString("en", { month: "long" })} ${today.getDate()}: ${title}`, "", `Read: ${passage}`);
    if (p) {
      const last = passage.includes("-") ? +passage.split("-")[1] : p[2];
      ref = p;
      for (let n = p[2]; n <= last; n++) lines.push(`${n}. ${verse(p[0], p[1], n) || MISSING}`);
    }
    lines.push("", reading);
    const cp = parseRef(companion);
    if (cp && !(p && cp[0] === p[0] && cp[1] === p[1])) lines.push("", `Companion verse: ${refText(...cp)}. ${verse(...cp)}`);
    lines.push("", "Think about it: " + question, "", "Prayer: " + prayer);
  } else if (S.devo === 1) {
    const [b, c, v] = votd(); ref = [b, c, v];
    lines.push(`Verse of the day: ${refText(b, c, v)}`, verse(b, c, v), "",
      "Think about it: " + L.VERSE_REFLECTIONS[dayNumber(today) % L.VERSE_REFLECTIONS.length], "",
      "Pray: Thank God for this word, and ask him to help you live it today.");
  } else if (S.devo === 2) {
    const [topic, refs, think, pray] = L.TOPICS[S.topic] || L.TOPICS[0];
    lines.push(`Devotional on ${topic}`);
    for (const r of refs) { const p = parseRef(r); ref = ref || p; lines.push("", `${refText(...p)}. ${verse(...p)}`); }
    lines.push("", "Think about it: " + think, "", "Pray: " + pray);
  } else if (S.devo === 3) {
    const ps = dayOfYear(today) % 150 + 1, pr = Math.min(today.getDate(), 31);
    ref = [PSALMS, ps, 1];
    lines.push(`Psalm ${ps} and Proverbs ${pr} for today.`, "", `Psalm ${ps}`);
    B[PSALMS][ps - 1].forEach((t, i) => lines.push(`${i + 1}. ${t || MISSING}`));
    lines.push("", `Proverbs ${pr}`);
    B[19][pr - 1].forEach((t, i) => lines.push(`${i + 1}. ${t || MISSING}`));
  } else {
    const [title, days, chs] = planDay();
    if (S.plan.day >= days) lines.push(title, "", "You finished this plan! Choose another plan, or mark done again to start it over.");
    else {
      ref = [chs[0][0], chs[0][1], 1];
      lines.push(`${title}. Day ${S.plan.day + 1} of ${days}.`, "", "Today's reading: " + chs.map(([b, c]) => refText(b, c)).join("; "));
    }
  }
  return [lines, ref];
}
function planChapters(key) {
  const plan = L.PLANS.find(p => p[0] === key) || L.PLANS[0];
  const chs = [];
  for (const b of plan[3]) for (let c = 1; c <= chapters(b); c++) chs.push([b, c]);
  return [plan, chs];
}
function planDay() {
  const [plan, chs] = planChapters(S.plan.key);
  const days = plan[2], day = Math.min(S.plan.day, days - 1);
  const a = Math.floor(day * chs.length / days), e = Math.floor((day + 1) * chs.length / days);
  return [plan[1], days, chs.slice(a, Math.max(e, a + 1))];
}
function planDone() {
  const [title, days] = planDay();
  let day = S.plan.day + 1;
  if (day > days) day = 0;
  S.plan = { key: S.plan.key, day }; save();
  renderers.today();
  if (day >= days) announce(`You finished ${title}! Wonderful!`, { sound: "win", voice: false });
  else announce(`Well done! Day ${day} is done. Next is day ${day + 1} of ${days}.`, { sound: "done", voice: false });
}
function onPack(key) { triviaSet = key; openGame("trivia"); } // every pack is open to everyone

// ---------------------------------------------------------------- Read
let cur = { b: S.book, c: S.chapter, v: S.verse }, reading = false, readI = 0, readTimer = null, logTimer = null;
renderers.read = () => {
  const s = section("read");
  const b = cur.b, c = cur.c;
  s.append(heading("read", `${refText(b, c)}, ${TRANSLATIONS[S.translation]}`));
  s.append(h("div", { class: "row" },
    select("Translation", Object.entries(TRANSLATIONS), S.translation, async v => {
      stopReading(); S.translation = v; save(); B = await loadBible(v); renderers.read();
      announce(`Now reading the ${TRANSLATIONS[v]}.`, { sound: "page", voice: false });
    }),
    select("Book", BOOKS.map((n, i) => [i, n]), b, v => { stopReading(); loadChapter(+v, 1); }),
    select("Chapter", Array.from({ length: chapters(b) }, (_, i) => [i + 1, String(i + 1)]), c, v => { stopReading(); loadChapter(b, +v); })));
  const go = h("input", { type: "text", id: "goto", placeholder: "John 3:16", "aria-label": "Go to verse, like John 3:16",
    onkeydown: e => { if (e.key === "Enter") goToText(go.value); } });
  s.append(h("div", { class: "row" }, go, btn("Go", () => goToText(go.value))));
  s.append(h("div", { class: "row" },
    btn("Previous chapter", () => stepChapter(-1)), btn("Next chapter", () => stepChapter(1)),
    btn(reading ? "Pause reading" : "Read aloud", toggleReading, { id: "readbtn", class: "primary" }),
    btn("Stop", stopReading)));
  s.append(h("div", { class: "row" },
    btn("Bookmark verse", addBookmark),
    select("Highlight color", HL.map(x => [x, x]), S.hlColor, v => { S.hlColor = v; save(); }),
    btn("Highlight verse", toggleHighlight),
    btn("Verse of the day", () => goTo(...votd()))));
  s.append(h("p", { class: "muted" }, "Tap a verse to choose it. Read aloud starts from the chosen verse."));
  const ol = h("ol", { class: "verses", id: "verses", "aria-label": `Verses of ${refText(b, c)}` });
  B[b][c - 1].forEach((t, i) => ol.append(verseItem(b, c, i + 1, t)));
  s.append(ol);
  clearTimeout(logTimer);
  logTimer = setTimeout(() => { if (cur.b === b && cur.c === c && currentTab === "read") logChapter(b, c); }, 20000);
};
function verseMarks(b, c, v) {
  const col = S.highlights[`${b}:${c}:${v}`], extra = [];
  if (col) extra.push(`highlighted ${col.toLowerCase()}`);
  if (S.bookmarks.some(m => m[0] === b && m[1] === c && m[2] === v)) extra.push("bookmarked");
  return [col, extra];
}
function verseItem(b, c, v, t) {
  const [col, extra] = verseMarks(b, c, v);
  const li = h("li", { tabindex: "0", id: "v" + v, class: (col ? "hl-" + col : "") + (v === cur.v ? " selected" : ""),
    "aria-label": `${v}. ${t || MISSING}${extra.length ? ". " + extra.join(", ") : ""}`,
    onclick: () => selectVerse(v, false, true),
    onkeydown: e => { if (e.key === "Enter") readFrom(v - 1); } },
    h("b", {}, String(v)), t || MISSING, S.bookmarks.some(m => m[0] === b && m[1] === c && m[2] === v) ? " ★" : "");
  return li;
}
function refreshVerse(v) { const old = document.getElementById("v" + v); if (old) old.replaceWith(verseItem(cur.b, cur.c, v, verse(cur.b, cur.c, v))); }
function selectVerse(v, focus, say) {
  const prev = document.getElementById("v" + cur.v);
  if (prev) prev.classList.remove("selected");
  cur.v = v; S.verse = v; save();
  const el = document.getElementById("v" + v);
  if (el) { el.classList.add("selected"); el.scrollIntoView({ block: "center", behavior: "smooth" }); if (focus) el.focus(); }
  if (say) announce(`Verse ${v} chosen.`, { voice: false, sound: "click" });
}
function loadChapter(b, c, v = 1, focus = false) {
  b = Math.max(0, Math.min(65, b)); c = Math.max(1, Math.min(c, chapters(b)));
  cur = { b, c, v }; S.book = b; S.chapter = c; S.verse = v; save();
  if (currentTab !== "read") showTab("read", false); else renderers.read();
  if (focus) selectVerse(v, true); else { const hd = document.getElementById("h-read"); if (hd) hd.focus(); }
}
function goTo(b, c, v) { stopReading(); currentTab = "read"; showTab("read", false); loadChapter(b, c, v || 1, true); play("page"); }
function goToText(text) {
  const p = parseRef(text);
  if (!p) return announce(`I could not find “${text}”. Try something like John 3:16.`, { sound: "wrong" });
  const [b, c, v] = p;
  if (c > chapters(b)) return announce(`${BOOKS[b]} has only ${chapters(b)} chapters.`, { sound: "wrong" });
  if (v && v > B[b][c - 1].length) return announce(`${refText(b, c)} has only ${B[b][c - 1].length} verses.`, { sound: "wrong" });
  goTo(b, c, v || 1);
}
function stepChapter(d, keepReading) {
  let b = cur.b, c = cur.c + d;
  if (c < 1) { if (b === 0) { announce("This is the first chapter of the Bible.", { sound: "wrong", voice: false }); return false; } b--; c = chapters(b); }
  else if (c > chapters(b)) { if (b === 65) { announce("This is the last chapter of the Bible.", { sound: "wrong", voice: false }); return false; } b++; c = 1; }
  if (!keepReading) stopReading();
  play("page");
  loadChapter(b, c, 1, false);
  return true;
}
function toggleReading() { if (reading) pauseReading(); else readFrom(cur.v - 1); }
function setReadBtn() { const r = document.getElementById("readbtn"); if (r) r.textContent = reading ? "Pause reading" : "Read aloud"; }
function readFrom(i) {
  stopSpeech(); reading = true; readI = i; setReadBtn();
  if (i === 0 && S.readWith !== "screen reader") sayNow(refText(cur.b, cur.c) + ".", speakCurrent);
  else speakCurrent();
}
function speakCurrent() {
  if (!reading) return;
  const vs = B[cur.b][cur.c - 1];
  if (readI >= vs.length) {
    if (S.autoNext && stepChapter(1, true)) {
      readI = 0;
      if (S.readWith !== "screen reader") return sayNow(refText(cur.b, cur.c) + ".", speakCurrent);
      return speakCurrent();
    }
    stopReading(); announce("Finished reading.", { sound: "done", voice: false }); return;
  }
  logChapter(cur.b, cur.c);
  const t = vs[readI] || MISSING;
  if (S.readWith === "screen reader") {
    selectVerse(readI + 1, true);
    readTimer = setTimeout(() => { readTimer = null; if (reading) { readI++; speakCurrent(); } },
      t.split(" ").length * 60000 / Math.max(80, S.rate) + 1200);
    return;
  }
  selectVerse(readI + 1, false);
  sayNow((S.numbers ? `${readI + 1}. ` : "") + t, () => { if (reading) { readI++; speakCurrent(); } }, VOICES[S.translation]);
}
function pauseReading() { reading = false; clearTimeout(readTimer); readTimer = null; stopSpeech(); setReadBtn(); }
function stopReading() { if (reading) pauseReading(); }
function addBookmark() {
  const v = cur.v, r = refText(cur.b, cur.c, v);
  if (S.bookmarks.some(m => m[0] === cur.b && m[1] === cur.c && m[2] === v))
    return announce(`${r} is already bookmarked.`, { sound: "click", voice: false });
  S.bookmarks.push([cur.b, cur.c, v]); save(); refreshVerse(v);
  announce(`Bookmarked ${r}.`, { sound: "bookmark", voice: false });
}
function toggleHighlight() {
  const v = cur.v, key = `${cur.b}:${cur.c}:${v}`, r = refText(cur.b, cur.c, v);
  if (S.highlights[key] === S.hlColor) { delete S.highlights[key]; announce(`Removed the highlight from ${r}.`, { sound: "click", voice: false }); }
  else { S.highlights[key] = S.hlColor; announce(`Highlighted ${r} in ${S.hlColor.toLowerCase()}.`, { sound: "bookmark", voice: false }); }
  save(); refreshVerse(v);
}

// ---------------------------------------------------------------- Search
let lastSearch = { q: "", scope: 0, whole: true };
renderers.search = () => {
  const s = section("search");
  s.append(heading("search", "Search the Bible"));
  const q = h("input", { type: "search", id: "q", value: lastSearch.q, "aria-label": "Search for", onkeydown: e => { if (e.key === "Enter") run(); } });
  const scope = select("In", ["Whole Bible", "Old Testament", "New Testament", "Current book"].map((t, i) => [i, t]), lastSearch.scope, v => { lastSearch.scope = +v; });
  const whole = check("Whole words only", lastSearch.whole, v => { lastSearch.whole = v; });
  const count = h("p", { id: "searchcount" }), list = h("ul", { class: "list", "aria-label": "Search results" });
  function run() {
    const text = q.value.trim(); lastSearch.q = text;
    if (!text) return announce("Type a word or phrase to search for.", { sound: "wrong" });
    let pat = text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\s+/g, "\\s+");
    if (lastSearch.whole) pat = "\\b" + pat + "\\b";
    const rx = new RegExp(pat, "i");
    list.replaceChildren();
    let hits = 0; const LIMIT = 300;
    B.forEach((bk, b) => {
      if ((lastSearch.scope === 1 && b >= OT) || (lastSearch.scope === 2 && b < OT) || (lastSearch.scope === 3 && b !== cur.b)) return;
      bk.forEach((ch, ci) => ch.forEach((t, vi) => {
        if (!rx.test(t)) return;
        if (++hits <= LIMIT) list.append(h("li", {}, btn(`${refText(b, ci + 1, vi + 1)}. ${t}`, () => goTo(b, ci + 1, vi + 1), { class: "item" })));
      }));
    });
    let msg = `${plural(hits, "verse")} found for “${text}”.`;
    if (hits > LIMIT) msg += ` Showing the first ${LIMIT}.`;
    count.textContent = msg;
    announce(msg, { sound: hits ? "done" : "wrong", voice: false });
  }
  s.append(h("div", { class: "row" }, q, btn("Search", run, { class: "primary" })), h("div", { class: "row" }, scope, whole), count, list);
  if (lastSearch.q) run();
};

// ---------------------------------------------------------------- Dictionary
let DICT = null, dictQuery = "";
renderers.dict = async () => {
  const s = section("dict");
  s.append(heading("dict", "Bible Dictionary"));
  if (!DICT) { s.append(h("p", {}, "Loading the dictionary…")); DICT = await (await fetch("data/easton.json")).json(); return renderers.dict(); }
  const input = h("input", { type: "search", value: dictQuery, "aria-label": "Look up a word" });
  const count = h("p", {}), list = h("ul", { class: "list", "aria-label": "Dictionary words" });
  const meaning = h("div", { class: "card pre", id: "meaning", tabindex: "-1", "aria-label": "Meaning" }, "Choose a word to see its meaning.");
  function show(term, body) {
    meaning.textContent = term + "\n\n" + body; meaning.focus();
  }
  function find() {
    dictQuery = input.value;
    const q = dictQuery.trim().toLowerCase();
    let found = DICT;
    if (q) {
      const exact = DICT.filter(d => d[0].toLowerCase() === q), starts = DICT.filter(d => d[0].toLowerCase().startsWith(q) && d[0].toLowerCase() !== q),
        inside = DICT.filter(d => d[0].toLowerCase().includes(q) && !d[0].toLowerCase().startsWith(q));
      found = exact.concat(starts, inside);
    }
    list.replaceChildren(...found.slice(0, 150).map(([t, body]) => h("li", {}, btn(t, () => show(t, body), { class: "item" }))));
    count.textContent = q ? `${plural(found.length, "word")} found.` : `${DICT.length} words. Type to look one up.`;
    return found;
  }
  input.addEventListener("input", find);
  input.addEventListener("keydown", e => { if (e.key === "Enter") { const f = find(); if (f.length) show(...f[0]); else announce("No dictionary words match.", { sound: "wrong", voice: false }); } });
  s.append(h("div", { class: "row" }, input, btn("Listen to the meaning", () => speakText(meaning.textContent))), count, meaning, list,
    h("p", { class: "muted" }, "From Easton's Bible Dictionary, 1897, in the public domain."));
  find();
};

// ---------------------------------------------------------------- Saved verses
let savedFilter = 0;
function savedItems() {
  const refs = new Map();
  for (const m of S.bookmarks) refs.set(m.join(":"), m);
  for (const k of Object.keys(S.highlights)) refs.set(k, k.split(":").map(Number));
  const out = [...refs.values()].sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
  return out.filter(([b, c, v]) => {
    const col = S.highlights[`${b}:${c}:${v}`], marked = S.bookmarks.some(m => m[0] === b && m[1] === c && m[2] === v);
    if (savedFilter === 1) return marked;
    if (savedFilter >= 2 && savedFilter < 2 + HL.length) return col === HL[savedFilter - 2];
    if (savedFilter === 2 + HL.length) return !!col;
    return true;
  });
}
renderers.saved = () => {
  const s = section("saved");
  s.append(heading("saved", "Saved Verses"));
  const opts = ["All saved verses", "Bookmarks", ...HL.map(c => c + " highlights"), "All highlights"].map((t, i) => [i, t]);
  s.append(h("div", { class: "row" }, select("Show", opts, savedFilter, v => { savedFilter = +v; renderers.saved(); })));
  const items = savedItems();
  s.append(h("p", {}, plural(items.length, "saved verse") + "."));
  if (items.length) s.append(h("div", { class: "row" }, btn("Listen to this list", () =>
    speakText(items.map(([b, c, v]) => `${refText(b, c, v)}. ${verse(b, c, v) || MISSING}`).join(" ")))));
  const ul = h("ul", { class: "list" });
  for (const [b, c, v] of items) {
    const [col, extra] = verseMarks(b, c, v);
    ul.append(h("li", { class: "card " + (col ? "hl-" + col : "") },
      h("p", {}, h("b", {}, refText(b, c, v) + ". "), verse(b, c, v) || MISSING, h("i", {}, ` (${extra.join(", ")})`)),
      h("div", { class: "row" }, btn("Open " + refText(b, c, v), () => goTo(b, c, v)),
        btn("Remove " + refText(b, c, v), () => {
          S.bookmarks = S.bookmarks.filter(m => !(m[0] === b && m[1] === c && m[2] === v));
          delete S.highlights[`${b}:${c}:${v}`]; save(); renderers.saved();
          announce(`Removed ${refText(b, c, v)} from saved verses.`, { sound: "click", voice: false });
          document.getElementById("h-saved").focus();
        }))));
  }
  if (!items.length) ul.append(h("li", {}, "Nothing saved here yet. In the Read tab, choose a verse, then Bookmark verse or Highlight verse."));
  s.append(ul);
};

// ---------------------------------------------------------------- Games
const STOP = new Set(`that with unto them they their this have shall which from were said will there when what then thee
thou thine thy your yours ye been into also upon about every these those hath doth more than some such even because
before after should would could being over among whom whose where while hast shalt wilt him his her hers our ours you
are was had did not and the for all but one two let may yet nor any come came went make made know`.split(/\s+/));
const keywords = t => [...t.matchAll(/[A-Za-z]+/g)].filter(m => m[0].length >= 4 && !STOP.has(m[0].toLowerCase()));
let triviaSet = "basic0", kidsTopic = null;

function wordPool(min) {
  const pool = L.WORDS.filter(([w]) => w.length >= min), have = new Set(pool.map(p => p[0]));
  for (const b of BOOKS) if (/^[A-Za-z]+$/.test(b) && b.length >= min && !have.has(b.toUpperCase())) pool.push([b.toUpperCase(), "A book of the Bible"]);
  return pool;
}
function fillItem(b, c, v, pool) {
  const text = verse(b, c, v) || "", kws = keywords(text).sort((x, y) => y[0].length - x[0].length).slice(0, 4);
  if (!kws.length) return null;
  const m = choice(kws), word = m[0], low = word.toLowerCase();
  let near = pool.filter(w => w !== low && Math.abs(w.length - low.length) <= 2 && !new RegExp("\\b" + w + "\\b").test(text.toLowerCase()));
  if (near.length < 3) near = pool.filter(w => w !== low);
  let wrong = sample(near, 3);
  if (word[0] === word[0].toUpperCase()) wrong = wrong.map(w => w[0].toUpperCase() + w.slice(1));
  const [choices, answer] = shuffledChoices(word, wrong);
  return { q: `${refText(b, c, v)}. ${text.slice(0, m.index)}_____${text.slice(m.index + word.length)}`, choices, answer, explain: `The verse reads: ${text}` };
}
const CHOICE_GAMES = {
  trivia: { title: "Bible Trivia", about: "Ten questions about people and events in the Bible.", round() {
    const pack = L.PACKS.find(p => p[0] === triviaSet);
    const pool = pack ? pack[3] : L.TRIVIA.filter(t => triviaSet === "basic0" || t[4] === (triviaSet === "basic1" ? "OT" : "NT"));
    return sample(pool, 10).map(([q, a, w, ref]) => { const [choices, answer] = shuffledChoices(a, w); return { q, choices, answer, explain: `See ${ref}.` }; });
  } },
  whosaid: { title: "Who Said It?", about: "Pick who said a famous saying from the Bible.", round() {
    const speakers = [...new Set(L.WHO_SAID.map(x => x[1]))];
    return sample(L.WHO_SAID, 10).map(([q, s, ref]) => { const [choices, answer] = shuffledChoices(s, sample(speakers.filter(x => x !== s), 3));
      return { q: `Who said: “${q}”`, choices, answer, explain: ref + "." }; });
  } },
  truefalse: { title: "True or False", about: "Decide whether each statement is true or false.", round() {
    return sample(L.TRUE_FALSE, 10).map(([st, truth, why]) => ({ q: "True or false: " + st, choices: ["True", "False"], answer: truth ? 0 : 1, explain: why }));
  } },
  fillverse: { title: "Fill in the Verse", about: "Choose the missing word in a well-known verse.", round() {
    const refs = famousRefs(), pool = [...new Set(refs.flatMap(r => keywords(verse(...r) || "").map(m => m[0].toLowerCase())))];
    return sample(refs, 10).map(r => fillItem(...r, pool)).filter(Boolean);
  } },
  whichbook: { title: "Which Book?", about: "Choose which book a well-known verse comes from.", round() {
    return sample(famousRefs(), 10).map(([b, c, v]) => {
      const same = BOOKS.map((_, i) => i).filter(i => i !== b && (i < OT) === (b < OT));
      const [choices, answer] = shuffledChoices(BOOKS[b], sample(same, 3).map(i => BOOKS[i]));
      return { q: `Which book is this verse from? “${verse(b, c, v)}”`, choices, answer, explain: `It is ${refText(b, c, v)}.` };
    });
  } },
  bookorder: { title: "Books of the Bible", about: "Which book comes next, which comes before, and which testament.", round() {
    const out = [], n = BOOKS.length;
    for (let k = 0; k < 10; k++) {
      const kind = choice(["after", "before", "first", "testament"]);
      if (kind === "testament") { const b = rint(n), ot = b < OT;
        out.push({ q: `Is ${BOOKS[b]} in the Old Testament or the New Testament?`, choices: ["Old Testament", "New Testament"], answer: ot ? 0 : 1,
          explain: `${BOOKS[b]} is in the ${ot ? "Old" : "New"} Testament.` }); continue; }
      let q, correct, wrong, why;
      if (kind === "after") { const b = rint(n - 1); correct = BOOKS[b + 1];
        wrong = sample(BOOKS.slice(Math.max(0, b - 4), Math.min(n, b + 6)).filter(x => x !== BOOKS[b] && x !== correct), 3);
        q = `Which book comes right after ${BOOKS[b]}?`; why = `${BOOKS[b]} is followed by ${correct}.`; }
      else if (kind === "before") { const b = 1 + rint(n - 1); correct = BOOKS[b - 1];
        wrong = sample(BOOKS.slice(Math.max(0, b - 5), Math.min(n, b + 5)).filter(x => x !== BOOKS[b] && x !== correct), 3);
        q = `Which book comes right before ${BOOKS[b]}?`; why = `${correct} comes just before ${BOOKS[b]}.`; }
      else { const st = rint(n - 8), picks = sample([...Array(8).keys()].map(i => i + st), 4).sort((a, b) => a - b);
        correct = BOOKS[picks[0]]; wrong = picks.slice(1).map(i => BOOKS[i]);
        q = "Which of these books comes first in the Bible?"; why = "In order they are " + picks.map(i => BOOKS[i]).join(", ") + "."; }
      const [choices, answer] = shuffledChoices(correct, wrong);
      out.push({ q, choices, answer, explain: why });
    }
    return out;
  } },
  daily: { title: "Today's Reading Quiz", about: "Four questions about the chapters you read today.", hidden: true, round: dailyQuizRound },
  kids: { title: "Kids Bible Quiz", about: "Six easy questions about favorite Bible stories.", hidden: true, round() {
    return sample(L.KIDS_QUIZ, 6).map(([q, a, w, ref]) => { const [choices, answer] = shuffledChoices(a, w); return { q, choices, answer, explain: `You can read it in ${ref}.` }; });
  } },
  storycheck: { title: "What Did You Learn?", about: "Questions about the kids story you read.", hidden: true, round() {
    return (L.KIDS_CHECK[kidsTopic] || []).map(([q, a, w]) => { const [choices, answer] = shuffledChoices(a, w); return { q, choices, answer, explain: "" }; });
  } },
};
function dailyQuizRound() {
  const chs = readToday();
  if (!chs.length) return [];
  const read = [];
  for (const [b, c] of chs) B[b][c - 1].forEach((t, i) => { if (t) read.push([b, c, i + 1, t]); });
  const readSet = new Set(read.map(r => r.slice(0, 3).join(":"))), out = [];
  const pool = [...new Set(read.flatMap(r => keywords(r[3]).map(m => m[0].toLowerCase())))];
  for (const r of sample(read, 12)) { if (out.length === 2) break; const it = fillItem(r[0], r[1], r[2], pool.length >= 6 ? pool : vocab()); if (it) { it.q = "Fill in the blank from " + it.q; out.push(it); } }
  const caps = new Map();
  for (const r of read) for (const m of r[3].matchAll(/(?<=[a-z,;:] )[A-Z][a-z]{2,}/g)) caps.set(m[0], (caps.get(m[0]) || 0) + 1);
  const names = [...caps].sort((a, b) => b[1] - a[1]).map(x => x[0]).filter(n => !["God", "Lord", "And", "The"].includes(n));
  if (names.length) {
    const right = choice(names.slice(0, 10)), all = read.map(r => r[3]).join(" ");
    const others = L.WORDS.filter(([w, hint]) => hint !== "A Bible word or thing").map(([w]) => w[0] + w.slice(1).toLowerCase()).filter(w => !all.includes(w));
    if (others.length >= 3) { const [choices, answer] = shuffledChoices(right, sample(others, 3));
      out.push({ q: "Which of these names appears in what you read today?", choices, answer, explain: `${right} appears in your reading.` }); }
  }
  while (out.length < 4) {
    const [b, c, v, t] = choice(read), wrong = [];
    while (wrong.length < 3) { const ob = rint(66), oc = 1 + rint(chapters(ob)), ovs = B[ob][oc - 1], ov = rint(ovs.length);
      if (!readSet.has(`${ob}:${oc}:${ov + 1}`) && ovs[ov] && ovs[ov] !== t && !wrong.includes(ovs[ov])) wrong.push(ovs[ov]); }
    const short = [t, ...wrong].map(x => x.length < 160 ? x : x.slice(0, 157) + "...");
    const [choices, answer] = shuffledChoices(short[0], short.slice(1));
    out.push({ q: "Which of these verses was in what you read today?", choices, answer, explain: `That verse is ${refText(b, c, v)}.` });
  }
  return out.slice(0, 4);
}
const TYPING_GAMES = {
  scramble: { title: "Word Scramble", about: "Unscramble the letters to make a Bible name, place or word." },
  anagrams: { title: "Anagrams", about: "Make Bible words from the letters of one long Bible word." },
  guessword: { title: "Guess the Word", about: "Guess a hidden Bible word one letter at a time." },
};
const MENU = ["trivia", "whosaid", "truefalse", "fillverse", "whichbook", "bookorder", "scramble", "anagrams", "guessword", "daily"];
let game = null; // the running game
renderers.games = () => {
  if (game) return drawGame();
  const s = section("games");
  s.append(heading("games", "Bible Games"));
  const ul = h("ul", { class: "list" });
  for (const key of MENU) {
    const g = CHOICE_GAMES[key] || TYPING_GAMES[key], best = S.best[key];
    ul.append(h("li", {}, btn(`${g.title}. ${g.about}${best ? ` Best score ${best.score} out of ${best.total}.` : ""}`, () => openGame(key), { class: "item" })));
  }
  s.append(ul);
};
function openGame(key) {
  stopReading();
  game = { key, from: currentTab === "kids" ? "kids" : "games" };
  if (CHOICE_GAMES[key]) startChoice(); else if (key === "scramble") startScramble(); else if (key === "anagrams") startAnagrams(); else startGuess();
  if (currentTab !== "games") { currentTab = "games"; showTab("games", false); } else drawGame();
  const hd = document.getElementById("h-games"); if (hd) hd.focus();
}
function closeGame() {
  stopSpeech();
  const from = game && game.from; game = null;
  showTab(from === "kids" ? "kids" : "games");
}
function gameFrame(title) {
  const s = section("games");
  s.append(btn("Back", closeGame), heading("games", title));
  return s;
}
// choice games
function startChoice() {
  const g = CHOICE_GAMES[game.key];
  Object.assign(game, { items: g.round(), i: 0, score: 0, answered: false, over: false, msg: "" });
  if (!game.items.length) { game.over = true; game.empty = true; return; }
  play("start"); sayQuestion();
}
function sayQuestion() {
  const it = game.items[game.i];
  if (S.gameVoice) sayNow(`Question ${game.i + 1}. ${it.q} ` + it.choices.map((c, k) => `${k + 1}, ${c}`).join(". "));
}
function drawGame() {
  if (CHOICE_GAMES[game.key]) return drawChoice();
  if (game.key === "scramble") return drawScramble();
  if (game.key === "anagrams") return drawAnagrams();
  return drawGuess();
}
function drawChoice() {
  const g = CHOICE_GAMES[game.key];
  const s = gameFrame(g.title + (game.key === "storycheck" ? `: ${kidsTopic}` : ""));
  if (game.key === "trivia") {
    const opts = [["basic0", "The whole Bible"], ["basic1", "The Old Testament"], ["basic2", "The New Testament"]]
      .concat(L.PACKS.map(p => [p[0], p[1] + " (advanced)"]));
    s.append(h("div", { class: "row" }, select("Questions from", opts, triviaSet, v => { triviaSet = v; startChoice(); drawChoice(); })));
  }
  if (game.empty) {
    s.append(h("p", { class: "question", tabindex: "-1", id: "q" }, "You have not read a chapter yet today. Go to the Read tab and read a chapter, by listening or reading for at least 20 seconds, then come back for your quiz."),
      btn("Go to the Read tab", () => { game = null; showTab("read"); }));
    return;
  }
  if (game.over) {
    s.append(h("p", { class: "question", tabindex: "-1", id: "q" }, game.msg), btn("Play again", () => { startChoice(); drawChoice(); focusQ(); }, { class: "primary" }));
    return;
  }
  const it = game.items[game.i];
  s.append(h("p", {}, `Question ${game.i + 1} of ${game.items.length}. Score ${game.score}.`),
    h("p", { class: "question", tabindex: "-1", id: "q" }, it.q));
  const box = h("div", { class: "choices" });
  it.choices.forEach((c, k) => {
    let label = `${k + 1}. ${c}`, cls = "";
    if (game.answered) { if (k === it.answer) { label = `${k + 1}. Right answer: ${c}`; cls = "right"; } else if (k === game.picked) { label = `${k + 1}. Your answer: ${c}`; cls = "wrongpick"; } }
    box.append(btn(label, () => answer(k), { class: cls }));
  });
  s.append(box);
  if (game.answered) s.append(h("p", { id: "feedback" }, game.msg), btn(game.i + 1 >= game.items.length ? "See your score" : "Next question", nextQuestion, { class: "primary", id: "next" }));
  s.append(h("div", { class: "row" }, btn("Repeat question", () => announce(`${it.q} ` + it.choices.map((c, k) => `${k + 1}, ${c}`).join(". ")))));
}
const focusQ = () => { const q = document.getElementById("q"); if (q) q.focus(); };
function answer(k) {
  if (game.answered || game.over) return;
  const it = game.items[game.i], right = k === it.answer;
  game.answered = true; game.picked = k;
  if (right) game.score++;
  game.msg = (right ? `Correct! ${it.choices[it.answer]}.` : `Not quite. The answer is ${it.choices[it.answer]}.`) + (it.explain ? " " + it.explain : "");
  drawChoice();
  const nx = document.getElementById("next"); if (nx) nx.focus();
  announce(game.msg, { sound: right ? "correct" : "wrong" });
}
function nextQuestion() {
  game.i++; game.answered = false;
  if (game.i < game.items.length) { drawChoice(); focusQ(); sayQuestion(); return; }
  game.over = true;
  const [msg, snd] = finishText(game.key, game.score, game.items.length);
  game.msg = msg; drawChoice(); focusQ(); announce(msg, { sound: snd, atk: false });
}
// typing games
function typingRow(label, onSubmit, buttonText) {
  const input = h("input", { type: "text", id: "answer", autocomplete: "off", autocapitalize: "none", "aria-label": label,
    onkeydown: e => { if (e.key === "Enter") onSubmit(input); } });
  return h("div", { class: "row" }, input, btn(buttonText, () => onSubmit(input), { class: "primary" }));
}
function tell(msg, sound) { game.msg = msg; const f = document.getElementById("feedback"); if (f) f.textContent = msg; announce(msg, { sound }); }
const spell = w => w.split("").join(", ");
function startScramble() { Object.assign(game, { words: sample(wordPool(4), 10), i: 0, score: 0, over: false }); play("start"); newScramble(); }
function newScramble() {
  const [word] = game.words[game.i];
  let mixed; do { mixed = shuffle(word.split("")).join(""); } while (mixed === word);
  Object.assign(game, { mixed, hints: 0, solved: false, msg: "Type the word and press Enter." });
  if (S.gameVoice) sayNow(`Word ${game.i + 1}. ${game.words[game.i][1]}. ${word.length} letters: ${spell(mixed)}.`);
}
function drawScramble() {
  const s = gameFrame("Word Scramble");
  if (game.over) return s.append(h("p", { class: "question", tabindex: "-1", id: "q" }, game.msg), btn("Play again", () => { startScramble(); drawScramble(); }, { class: "primary" }));
  const [word, hint] = game.words[game.i];
  s.append(h("p", {}, `Word ${game.i + 1} of ${game.words.length}. Score ${game.score}.`),
    h("p", { class: "question", tabindex: "-1", id: "q" }, `Clue: ${hint}. ${word.length} letters.`),
    h("p", { class: "big-letters", "aria-label": "Scrambled letters: " + spell(game.mixed) }, game.mixed.split("").join(" ")),
    typingRow("Your answer", checkScramble, game.solved ? "Next word" : "Check"),
    h("p", { id: "feedback" }, game.msg),
    h("div", { class: "row" },
      btn("Hint", () => { if (game.solved) return; game.hints = Math.min(game.hints + 1, word.length - 1); tell(`Hint: the word starts with ${spell(word.slice(0, game.hints))}.`, "hint"); }),
      btn("Spell letters", () => announce("Letters: " + spell(game.mixed), { sound: "letter" })),
      btn("Skip", () => { if (game.solved) return; game.solved = true; drawScramble(); tell(`The word was ${word}. Press Next word.`, "wrong"); })));
}
function checkScramble(input) {
  const [word] = game.words[game.i];
  if (game.solved) { game.i++; if (game.i >= game.words.length) { game.over = true; const [m, snd] = finishText("scramble", game.score, game.words.length, "words"); game.msg = m; drawScramble(); focusQ(); announce(m, { sound: snd }); return; }
    newScramble(); drawScramble(); document.getElementById("answer").focus(); return; }
  const g = input.value.replace(/[^A-Za-z]/g, "").toUpperCase();
  if (!g) return announce("Letters: " + spell(game.mixed), { sound: "letter" });
  if (g === word) { game.solved = true; game.score++; drawScramble(); document.getElementById("answer").focus(); tell(`Correct! ${word}. Press Enter for the next word.`, "correct"); }
  else { tell(`${g} is not it. Try again, or use Hint.`, "wrong"); input.select(); }
}
function startAnagrams() {
  const words = vocab(), pool = wordPool(7).map(p => p[0]).filter(w => w.length <= 12);
  let best = null;
  for (let k = 0; k < 40; k++) {
    const base = choice(pool), have = count(base.toLowerCase());
    const ans = words.filter(w => w !== base.toLowerCase() && w.length <= base.length && fits(w, have)).sort();
    if (!best || ans.length > best[1].length) best = [base, ans];
    if (ans.length >= 8) break;
  }
  Object.assign(game, { base: best[0], answers: best[1].slice(0, 80), found: [], over: false, letters: shuffle(best[0].split("")), msg: "Type a word and press Enter." });
  play("start");
  if (S.gameVoice) sayNow(`Make words of 3 or more letters from: ${spell(game.letters.join(""))}. There are ${game.answers.length} Bible words to find.`);
}
function count(w) { const m = {}; for (const ch of w) m[ch] = (m[ch] || 0) + 1; return m; }
function fits(w, have) { const c = count(w); return Object.keys(c).every(k => (have[k] || 0) >= c[k]); }
function drawAnagrams() {
  const s = gameFrame("Anagrams");
  s.append(h("p", { class: "question", tabindex: "-1", id: "q" }, `Make words of 3 or more letters. Each letter can be used once. Found ${game.found.length} of ${game.answers.length}.`),
    h("p", { class: "big-letters", "aria-label": "Letters: " + spell(game.letters.join("")) }, game.letters.join(" ")),
    typingRow("Your word", checkAnagram, game.over ? "New puzzle" : "Add word"),
    h("p", { id: "feedback" }, game.msg),
    h("div", { class: "row" },
      btn("Spell letters", () => announce("Letters: " + spell(game.letters.join("")), { sound: "letter" })),
      btn("Shuffle", () => { shuffle(game.letters); drawAnagrams(); announce("Letters: " + spell(game.letters.join("")), { sound: "letter" }); }),
      btn("Hint", () => { const left = game.answers.filter(w => !game.found.includes(w)); if (game.over || !left.length) return; const w = choice(left); tell(`Hint: try a ${w.length} letter word starting with ${w[0].toUpperCase()}.`, "hint"); }),
      btn("Give up", () => { if (game.over) return; game.over = true; const [m, snd] = finishText("anagrams", game.found.length, game.answers.length, "words"); game.msg = m; drawAnagrams(); tell(m + " The missing words are listed below.", snd); })),
    h("h3", {}, "Words found"), h("p", { tabindex: "0" }, game.found.slice().sort().join(", ") || "None yet."));
  if (game.over) s.append(h("h3", {}, "Words you missed"), h("p", { tabindex: "0" }, game.answers.filter(w => !game.found.includes(w)).join(", ") || "None! You found them all."));
}
function checkAnagram(input) {
  if (game.over) { startAnagrams(); drawAnagrams(); document.getElementById("answer").focus(); return; }
  const w = input.value.toLowerCase().replace(/[^a-z]/g, ""); input.value = "";
  if (!w) return announce("Letters: " + spell(game.letters.join("")), { sound: "letter" });
  if (w.length < 3) return tell(`${w} is too short. Words need 3 or more letters.`, "wrong");
  if (!fits(w, count(game.base.toLowerCase()))) return tell(`${w} cannot be made from these letters.`, "wrong");
  if (game.found.includes(w)) return tell(`You already found ${w}.`, "click");
  if (!game.answers.includes(w)) return tell(`${w} is not one of the Bible words in this puzzle.`, "wrong");
  game.found.push(w);
  if (game.found.length === game.answers.length) { game.over = true; const [m] = finishText("anagrams", game.found.length, game.answers.length, "words"); game.msg = `${w}! You found every word! ${m}`; drawAnagrams(); announce(game.msg, { sound: "win" }); }
  else { game.msg = `Yes, ${w}! ${game.found.length} of ${game.answers.length}.`; drawAnagrams(); announce(game.msg, { sound: "correct" }); }
  document.getElementById("answer").focus();
}
function startGuess() { Object.assign(game, { words: sample(wordPool(4), 5), i: 0, score: 0, over: false }); play("start"); newGuess(); }
function newGuess() {
  Object.assign(game, { tried: [], lives: 6, done: false, msg: "Type a letter and press Enter." });
  if (S.gameVoice) sayNow(`Word ${game.i + 1}. ${game.words[game.i][1]}. ${game.words[game.i][0].length} letters. 6 wrong guesses allowed.`);
}
const pattern = () => game.words[game.i][0].split("").map(c => game.tried.includes(c) ? c : "_").join(" ");
const spokenPattern = () => game.words[game.i][0].split("").map(c => game.tried.includes(c) ? c : "blank").join(", ");
function drawGuess() {
  const s = gameFrame("Guess the Word");
  if (game.over) return s.append(h("p", { class: "question", tabindex: "-1", id: "q" }, game.msg), btn("Play again", () => { startGuess(); drawGuess(); }, { class: "primary" }));
  const [word, hint] = game.words[game.i], wrong = game.tried.filter(c => !word.includes(c));
  s.append(h("p", {}, `Word ${game.i + 1} of ${game.words.length}. Score ${game.score}. Wrong guesses left: ${game.lives}.`),
    h("p", { class: "question", tabindex: "-1", id: "q" }, `Clue: ${hint}. ${word.length} letters.`),
    h("p", { class: "big-letters", "aria-label": "Word so far: " + spokenPattern() }, pattern()),
    h("p", {}, "Wrong letters: " + (wrong.join(", ") || "none") + "."),
    typingRow("Guess a letter or the whole word", checkGuess, game.done ? "Next word" : "Guess"),
    h("p", { id: "feedback" }, game.msg),
    h("div", { class: "row" }, btn("Repeat", () => announce(`${hint}. ${spokenPattern()}. ${game.lives} wrong guesses left.`))));
}
function checkGuess(input) {
  const word = game.words[game.i][0];
  const after = (msg, snd) => { game.msg = msg; drawGuess(); document.getElementById("answer").focus(); announce(msg, { sound: snd }); };
  if (game.done) { game.i++; if (game.i >= game.words.length) { game.over = true; const [m, snd] = finishText("guessword", game.score, game.words.length, "words"); game.msg = m; drawGuess(); focusQ(); announce(m, { sound: snd }); return; }
    newGuess(); drawGuess(); document.getElementById("answer").focus(); return; }
  const g = input.value.replace(/[^A-Za-z]/g, "").toUpperCase(); input.value = "";
  if (!g) return announce(`${spokenPattern()}. ${game.lives} wrong guesses left.`);
  const win = () => { game.done = true; game.score++; after(`You got it! ${word}. Press Enter for the next word.`, "correct"); };
  const miss = start => { if (game.lives <= 0) { game.done = true; after(`${start} Out of guesses. The word was ${word}. Press Enter for the next word.`, "wrong"); } else after(`${start} ${game.lives} wrong guesses left. ${spokenPattern()}.`, "wrong"); };
  if (g.length > 1) { if (g === word) { game.tried.push(...word); return win(); } game.lives--; return miss(`${g} is not the word.`); }
  if (game.tried.includes(g)) return tell(`You already tried ${g}.`, "click");
  game.tried.push(g);
  if (word.includes(g)) { if (word.split("").every(c => game.tried.includes(c))) return win();
    const n = word.split(g).length - 1; return after(`Yes, ${g} is in the word ${n === 1 ? "once" : n + " times"}. ${spokenPattern()}.`, "correct"); }
  game.lives--; miss(`No ${g}.`);
}

// ---------------------------------------------------------------- Kids
let kidsItem = ["story", 0];
renderers.kids = () => {
  const s = section("kids");
  s.append(heading("kids", "Kids Corner"), h("p", {}, "Bible stories and lessons about God for kids."));
  const [kind, i] = kidsItem;
  let title, text, ref;
  if (kind === "story") {
    const [t, passage, story, lesson, question, memory] = L.KIDS_STORIES[i], m = parseRef(memory);
    title = t; ref = parseRef(passage);
    text = `${story}\n\nWhat this teaches us: ${lesson}\n\nTalk about it: ${question}\n\nMemory verse, ${refText(...m)}: ${verse(...m)}`;
  } else {
    const [t, lesson, v] = L.KIDS_LESSONS[i]; title = t; ref = parseRef(v);
    text = `${lesson}\n\nMemory verse, ${refText(...ref)}: ${verse(...ref)}`;
  }
  kidsTopic = title;
  s.append(h("article", { class: "card" }, h("h3", { id: "kidstitle", tabindex: "-1" }, title), h("p", { class: "pre question" }, text)),
    h("div", { class: "row" },
      btn("Listen to the story", () => speakText(title + ". " + text)),
      btn("Answer questions", () => openGame("storycheck"), { class: "primary" }),
      btn("Read it in the Bible", () => goTo(...ref)),
      btn("Kids quiz", () => openGame("kids")),
      link("VeggieTales videos (opens YouTube)", "https://www.youtube.com/results?search_query=VeggieTales+official", "VeggieTales videos")));
  const pick = (k, n) => () => { kidsItem = [k, n]; renderers.kids(); document.getElementById("kidstitle").focus(); };
  s.append(h("h3", {}, "Bible stories"), h("ul", { class: "list" }, L.KIDS_STORIES.map((st, n) => h("li", {}, btn(st[0], pick("story", n), { class: "item" })))),
    h("h3", {}, "Learn about God"), h("ul", { class: "list" }, L.KIDS_LESSONS.map((le, n) => h("li", {}, btn(le[0], pick("lesson", n), { class: "item" })))));
};

// ---------------------------------------------------------------- Music
const youtube = q => "https://www.youtube.com/results?search_query=" + encodeURIComponent(q);
let hymnIndex = 0, langIndex = 0;
renderers.music = () => {
  const s = section("music");
  s.append(heading("music", "Music"), h("p", {}, "Underlined music links open YouTube in your web browser, where you can listen. The music is not part of this app."));
  const [title, writer, year, passage, about] = L.HYMNS[hymnIndex];
  const text = `${title}. Written by ${writer}, ${year}. Bible passage: ${passage}. ${about}`;
  s.append(h("h3", {}, "Classic Hymns"),
    h("div", { class: "row" }, select("Hymn", L.HYMNS.map((x, i) => [i, `${x[0]}, ${x[2]}`]), hymnIndex, v => { hymnIndex = +v; renderers.music(); })),
    h("p", { class: "card", tabindex: "0" }, text),
    h("div", { class: "row" }, link("Listen to this hymn (opens YouTube)", youtube(title + " hymn"), title),
      btn("Hear its story", () => speakText(text)), btn("Read the Bible passage", () => goTo(...parseRef(passage)))));
  s.append(h("h3", {}, "Gospel Music of All Kinds"),
    h("ul", { class: "list" }, L.MUSIC_STYLES.map(([t, d, q]) => h("li", {}, link(`${t}. ${d} (opens YouTube)`, youtube(q), t, "item")))));
  s.append(h("h3", {}, "Gospel Music in Other Languages"),
    h("div", { class: "row" }, select("Language", L.MUSIC_LANGUAGES.map((x, i) => [i, x[0]]), langIndex, v => { langIndex = +v; renderers.music(); }),
      link(`Open ${L.MUSIC_LANGUAGES[langIndex][0]} music (opens YouTube)`, youtube(L.MUSIC_LANGUAGES[langIndex][1]), L.MUSIC_LANGUAGES[langIndex][0] + " music")),
    h("p", {}, "Bibles in other languages: in the Read tab, choose Spanish, French, German or Portuguese under Translation."));
};

// ---------------------------------------------------------------- My House
function avatarText() {
  const av = S.avatar, words = {};
  for (const [key, , choices] of L.AVATAR_OPTIONS) { const m = new Map(choices); words[key] = m.get(av[key]) || choices[0][1]; }
  let t = `${av.name || "Your avatar"} has ${words.skin} skin, ${av.hair === "bald" ? "no hair" : words.haircolor + " " + words.hair}, and a ${words.shirt} shirt`;
  if (av.extra !== "none") t += `, wearing ${words.extra}`;
  if (av.friend !== "none") t += `, with ${words.friend} as a companion`;
  return t + ".";
}
function avatarSvg() {
  const av = S.avatar, opt = Object.fromEntries(L.AVATAR_OPTIONS.map(([k, , c]) => [k, c.map(x => x[0])]));
  const pick = k => opt[k].includes(av[k]) ? av[k] : opt[k][0];
  const skin = pick("skin"), hc = pick("haircolor"), shirt = pick("shirt"), hair = av.hair, ex = av.extra, fr = av.friend;
  let p = `<rect width="180" height="220" fill="#ede6fa"/><path d="M45 210 C45 140 135 140 135 210 Z" fill="${shirt}"/>`;
  if (hair === "long" || hair === "braids") p += `<rect x="52" y="70" width="76" height="${hair === "long" ? 85 : 70}" fill="${hc}"/>`;
  if (hair === "ponytail") p += `<circle cx="128" cy="78" r="14" fill="${hc}"/>`;
  p += `<rect x="80" y="120" width="20" height="22" fill="${skin}"/><circle cx="90" cy="85" r="38" fill="${skin}"/>`;
  if (hair === "curly") for (let x = 58; x < 125; x += 13) p += `<circle cx="${x}" cy="56" r="10" fill="${hc}"/>`;
  else if (hair !== "bald") p += `<path d="M51 80 A39 39 0 0 1 129 80 Z" fill="${hc}"/>`;
  if (hair === "braids") for (const x of [50, 130]) for (let y = 130; y < 170; y += 12) p += `<circle cx="${x}" cy="${y}" r="6" fill="${hc}"/>`;
  p += `<circle cx="76" cy="88" r="4" fill="#261a1a"/><circle cx="104" cy="88" r="4" fill="#261a1a"/><path d="M78 101 Q90 114 102 101" stroke="#261a1a" stroke-width="3" fill="none"/>`;
  if (ex === "glasses" || ex === "sunglasses") p += `<g stroke="#1a1a1a" stroke-width="3" fill="${ex === "sunglasses" ? "#1a1a1a" : "none"}"><circle cx="76" cy="88" r="10"/><circle cx="104" cy="88" r="10"/><path d="M86 88 H94"/></g>`;
  if (ex === "hat") p += `<rect x="48" y="50" width="84" height="8" fill="#40338c"/><rect x="62" y="22" width="56" height="30" fill="#40338c"/>`;
  if (ex === "bow") p += `<path d="M110 50 L130 40 L130 60 Z M110 50 L90 40 L90 60 Z" fill="#e64d8c"/>`;
  if (ex === "headphones") p += `<path d="M46 85 A44 44 0 0 1 134 85" stroke="#333" stroke-width="6" fill="none"/><rect x="39" y="78" width="14" height="24" fill="#333"/><rect x="127" y="78" width="14" height="24" fill="#333"/>`;
  if (ex === "crown") p += `<path d="M62 52 L62 26 L76 40 L90 22 L104 40 L118 26 L118 52 Z" fill="#f2c733"/>`;
  const fc = { guidedog: "#d9a64d", cat: "#595959", lamb: "#f7f7f7", dove: "#f7f7ff" }[fr];
  if (fr === "dove") p += `<circle cx="150" cy="40" r="10" fill="${fc}" stroke="#999"/><circle cx="162" cy="36" r="6" fill="${fc}" stroke="#999"/>`;
  else if (fc) p += `<circle cx="150" cy="195" r="16" fill="${fc}" stroke="#333"/><circle cx="160" cy="175" r="10" fill="${fc}" stroke="#333"/>` +
    (fr === "guidedog" ? `<path d="M140 185 L128 160" stroke="#eee" stroke-width="3"/>` : "");
  const wrap = h("div", { role: "img", "aria-label": avatarText() });
  wrap.innerHTML = `<svg class="avatar" viewBox="0 0 180 220" aria-hidden="true" focusable="false">${p}</svg>`;
  return wrap;
}
function houseText() {
  const parts = [];
  for (const [key, room] of L.HOUSE_ROOMS) {
    if (!S.house.rooms.includes(key)) continue;
    const things = L.HOUSE_ITEMS[key].filter(it => S.house.items.includes(it[0])).map(it => it[4]);
    parts.push(`The ${room.toLowerCase()} has ${things.length ? things.join(", ") : "nothing in it yet"}.`);
  }
  const locked = L.HOUSE_ROOMS.filter(r => !S.house.rooms.includes(r[0])).map(r => r[1].toLowerCase());
  return "Your house. " + parts.join(" ") + (locked.length ? ` Rooms still to unlock: ${locked.join(", ")}.` : "");
}
function spend(cost, what) {
  if (S.diamonds >= cost) { S.diamonds -= cost; return true; }
  const need = cost - S.diamonds;
  announce(`You need ${plural(need, "more diamond")} for ${what}. Keep your streak going and play games to earn more.`, { sound: "wrong", voice: false });
  return false;
}
renderers.house = () => {
  const s = section("house");
  s.append(heading("house", "My House"), h("p", { class: "card" }, `You have ${S.diamonds} diamonds to spend.`));
  s.append(h("h3", {}, "My Avatar"), avatarSvg(), h("p", { class: "card", tabindex: "0" }, avatarText()));
  const nameIn = h("input", { type: "text", value: S.avatar.name, maxlength: "30", "aria-label": "Avatar name",
    onchange: e => { S.avatar.name = e.target.value.trim(); save(); renderers.house(); } });
  s.append(h("div", { class: "row" }, h("label", {}, "Avatar name ", nameIn)));
  for (const [key, label, choices] of L.AVATAR_OPTIONS)
    s.append(h("div", { class: "row" }, select(label, choices, S.avatar[key], v => { S.avatar[key] = v; save(); renderers.house();
      announce(avatarText(), { voice: false, atk: true }); })));
  s.append(h("h3", {}, "My House Today"), h("p", { class: "card", tabindex: "0" }, houseText()),
    h("div", { class: "row" }, btn("Listen to my house", () => speakText(avatarText() + " " + houseText()))));
  s.append(h("h3", {}, "Shop"), h("p", {}, "Unlock a room first, then buy things for it. Each button says the price."));
  const shop = h("div", { class: "shop" });
  for (const [key, room, cost, pic, desc] of L.HOUSE_ROOMS) {
    const owned = S.house.rooms.includes(key);
    shop.append(h("h4", {}, `${pic} ${room}${owned ? "" : ` (locked, ${cost} diamonds)`}`));
    if (!owned) {
      shop.append(btn(`Unlock the ${room.toLowerCase()} for ${cost} diamonds. ${desc}`, () => {
        if (!spend(cost, "the " + room.toLowerCase())) return;
        S.house.rooms.push(key); save(); renderers.house();
        announce(`You unlocked the ${room.toLowerCase()}! You have ${S.diamonds} diamonds left. Its items are now in the shop.`, { sound: "win", voice: false });
      }));
      continue;
    }
    for (const [ik, iname, icost, ipic, idesc] of L.HOUSE_ITEMS[key]) {
      const have = S.house.items.includes(ik);
      shop.append(btn(have ? `${ipic} ${iname}: in your house` : `${ipic} Buy ${iname} for ${icost} diamonds`, () => {
        if (have || !spend(icost, iname)) return;
        S.house.items.push(ik); save(); renderers.house();
        announce(`You bought the ${iname.toLowerCase()}! You have ${S.diamonds} diamonds left.`, { sound: "bookmark", voice: false });
      }, { disabled: have, "aria-label": have ? `${iname}, in your house` : `Buy ${iname} for ${icost} diamonds, ${idesc}` }));
    }
  }
  s.append(shop);
};

// ---------------------------------------------------------------- Settings
renderers.settings = () => {
  const s = section("settings");
  s.append(heading("settings", "Settings"));
  const set = (k, after) => v => { S[k] = v; save(); if (after) after(); };
  s.append(h("h3", {}, "People and progress"),
    h("p", {}, "Progress saves by itself all the time. Each person can have their own streak, diamonds, house, avatar, bookmarks and scores."),
    h("div", { class: "row" }, select("Person using Time For Gold Bible App", listProfiles().map(n => [n, n]), PROFILE, v => switchProfile(v))));
  const newName = h("input", { type: "text", maxlength: "30", "aria-label": "New person's name" });
  s.append(h("div", { class: "row" }, newName, btn("Add person", () => {
    const n = newName.value.replace(/[^A-Za-z0-9 _-]/g, "").trim();
    if (!n) return announce("Type a name for the new person first.", { sound: "wrong", voice: false });
    if (listProfiles().includes(n) && localStorage.getItem(profileKey(n))) return announce(`${n} is already here. Choose them in the list.`, { sound: "wrong", voice: false });
    switchProfile(n);
  })));
  const box = h("textarea", { rows: "4", "aria-label": "Backup code", style: "width:100%" });
  s.append(h("p", {}, "Backup: copy your backup code to keep it safe or move it to Time For Gold Bible App on your computer. To restore, paste a backup code or the text of a backup file below."),
    box, h("div", { class: "row" },
      btn("Show and copy my backup code", () => { box.value = exportProgress(); box.select();
        if (navigator.clipboard) navigator.clipboard.writeText(box.value).catch(() => {});
        announce("Your backup code is in the box and copied, if your phone allows copying.", { voice: false }); }),
      btn("Restore from the code in the box", () => {
        if (importProgress(box.value)) { announce("Progress restored from the backup.", { sound: "win", voice: false }); renderers.settings(); }
        else announce("That is not a Time For Gold Bible App backup code.", { sound: "wrong", voice: false });
      })),
    h("h3", {}, "Reading and sound"));
  s.append(h("div", { class: "row" }, select("Read aloud with", [["voice", "The phone's voice"], ["screen reader", "My screen reader (TalkBack), verse by verse"]], S.readWith, set("readWith", stopReading))),
    h("div", { class: "row" }, select("Reading speed, words per minute", [100, 130, 150, 170, 200, 240, 280, 330].map(n => [n, String(n)]), S.rate, v => { S.rate = +v; save(); })),
    h("div", { class: "row" }, check("Say verse numbers when reading aloud", S.numbers, set("numbers"))),
    h("div", { class: "row" }, check("Keep reading into the next chapter", S.autoNext, set("autoNext"))),
    h("div", { class: "row" }, check("The phone's voice speaks game questions and answers (turn off if TalkBack reads them)", S.gameVoice, set("gameVoice"))),
    h("div", { class: "row" }, check("Sound effects", S.sounds, set("sounds"))),
    h("div", { class: "row" }, select("Text size", [[16, "Small"], [18, "Normal"], [22, "Large"], [26, "Extra large"], [32, "Huge"]], S.size, v => { S.size = +v; save(); applyLook(); })),
    h("div", { class: "row" }, select("Colors", [["system", "Light"], ["dark", "Dark"], ["contrast", "High contrast"]], S.look, v => { S.look = v; save(); applyLook(); })),
    h("div", { class: "row" }, btn("Test the voice", () => sayNow("The LORD is my shepherd; I shall not want."))),
    h("p", { class: "card" }, "About Time For Gold Bible App. The King James Version and the World English Bible are in the public domain, from eBible.org. " +
      "The New King James Version is copyrighted, so it cannot be included. Easton's Bible Dictionary (1897) is in the public domain. " +
      "The devotionals, kids stories and questions were written for Time For Gold Bible App. Licensed under the GNU AGPL version 3 or later."));
};
function applyLook() {
  document.documentElement.style.setProperty("--size", S.size + "px");
  document.body.classList.toggle("dark", S.look === "dark");
  document.body.classList.toggle("contrast", S.look === "contrast");
}

function switchProfile(name) {
  if (!name || name === PROFILE) return;
  stopReading(); save();
  PROFILE = name; S = loadProfile(name); save();
  game = null; applyLook();
  loadBible(S.translation).then(b => { B = b; const msg = checkIn(); showTab("today");
    announce(`Switched to ${name}. ` + (msg || streakText()), { sound: "start", voice: false }); });
}

// ---------------------------------------------------------------- start
/** The Android Back button: leave a game, then go to Today, then close. */
window.lampBack = () => {
  if (reading) { stopReading(); return true; }
  if (game) { closeGame(); return true; }
  if (currentTab !== "today") { showTab("today"); return true; }
  return false;
};
const tablist = document.getElementById("tabs");
tablist.addEventListener("click", e => { const b = e.target.closest("button[data-tab]"); if (b) { game = null; showTab(b.dataset.tab, false); b.focus();
  announce(`${TAB_NAMES[b.dataset.tab]} tab, ${TAB_ORDER.indexOf(b.dataset.tab) + 1} of ${TAB_ORDER.length}.`, { voice: false }); } });
tablist.addEventListener("keydown", e => {
  const i = TAB_ORDER.indexOf(currentTab);
  const to = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: TAB_ORDER.length - 1 }[e.key];
  if (to === undefined) return;
  e.preventDefault();
  const name = TAB_ORDER[(to + TAB_ORDER.length) % TAB_ORDER.length];
  game = null; showTab(name, false); document.getElementById("tabbtn-" + name).focus();
  announce(`${TAB_NAMES[name]} tab, ${TAB_ORDER.indexOf(name) + 1} of ${TAB_ORDER.length}.`, { voice: false });
});
(async () => {
  applyLook();
  B = await loadBible(S.translation);
  const msg = checkIn();
  showTab("today", false);
  const [b, c, v] = votd();
  announce(`Welcome to Time For Gold Bible App. ${msg || streakText()} Verse of the day, ${refText(b, c, v)}: ${verse(b, c, v)}`, { sound: "start", atk: false });
  document.getElementById("h-today").focus();
})();
