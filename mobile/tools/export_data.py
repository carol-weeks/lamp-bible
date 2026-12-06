#!/usr/bin/env python3
"""Export the Bibles, dictionary and game content from the desktop app for the phone app (www/data)."""
import gzip
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "mobile", "www", "data")
sys.path.insert(0, ROOT)
import lamp_data  # noqa: E402

os.makedirs(OUT, exist_ok=True)
for code in ("kjv", "web", "rv1909", "lsg", "luther", "almeida"):
    books = [[] for _ in range(66)]
    with gzip.open(os.path.join(ROOT, "data", code + ".tsv.gz"), "rt", encoding="utf-8") as f:
        for line in f:
            b, c, v, t = line.rstrip("\n").split("\t", 3)
            b, c, v = int(b) - 1, int(c), int(v)
            while len(books[b]) < c:
                books[b].append([])
            vs = books[b][c - 1]
            while len(vs) < v:
                vs.append("")
            vs[v - 1] = t
    with open(os.path.join(OUT, code + ".json"), "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, separators=(",", ":"))

dic = []
with gzip.open(os.path.join(ROOT, "data", "easton.tsv.gz"), "rt", encoding="utf-8") as f:
    for line in f:
        term, body = line.rstrip("\n").split("\t", 1)
        dic.append([term, body.replace("\\n", "\n\n")])
with open(os.path.join(OUT, "easton.json"), "w", encoding="utf-8") as f:
    json.dump(dic, f, ensure_ascii=False, separators=(",", ":"))

names = ["TRIVIA", "WHO_SAID", "TRUE_FALSE", "WORDS", "FAMOUS", "PACKS", "TOPICS", "VERSE_REFLECTIONS", "PLANS",
         "DEVOTIONALS", "QUOTES", "KIDS_STORIES", "KIDS_LESSONS", "KIDS_QUIZ", "KIDS_CHECK",
         "HOUSE_ROOMS", "HOUSE_ITEMS", "AVATAR_OPTIONS", "HYMNS", "MUSIC_STYLES", "MUSIC_LANGUAGES"]
content = {n: getattr(lamp_data, n) for n in names}
with open(os.path.join(OUT, "..", "content.js"), "w", encoding="utf-8") as f:
    f.write("// Made by mobile/tools/export_data.py from lamp_data.py. Do not edit by hand.\n")
    f.write("window.LAMP = " + json.dumps(content, ensure_ascii=False, indent=0) + ";\n")
print("exported to", OUT)
