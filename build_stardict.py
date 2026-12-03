#!/usr/bin/env python3
"""Convert the "Ten dictionaries for Arabic language" dataset (Mendeley Data,
doi:10.17632/gxr3j4tdk5.3, CC BY 4.0, by Nisrean Thalji & Zeyad Thalji)
into StarDict dictionaries (.ifo/.idx/.dict/.syn) for Boox and other readers.

Usage: python3 build_stardict.py <csv_dir> <out_dir>
"""
import csv, glob, html, os, re, struct, sys, collections, datetime

csv.field_size_limit(10**9)

DICTS = [
    # (output id, Arabic title, english title, csv glob patterns)
    ("lisan_al_arab",   "لسان العرب – ابن منظور",            "Lisan al-Arab",        ["lesan_*.csv"]),
    ("taj_al_arus",     "تاج العروس من جواهر القاموس – الزبيدي", "Taj al-Arus",          ["Tag Al-*.csv"]),
    ("qamus_muhit",     "القاموس المحيط – الفيروزآبادي",       "Al-Qamus al-Muhit",    ["almuheet_*.csv"]),
    ("sihah",           "الصحاح في اللغة – الجوهري",           "Al-Sihah (al-Jawhari)", ["Alsehah*.csv"]),
    ("asas_al_balagha", "أساس البلاغة – الزمخشري",             "Asas al-Balagha",      ["asas.csv"]),
    ("al_ayn",          "العين – الخليل بن أحمد الفراهيدي",     "Kitab al-Ayn",         ["Ein.csv"]),
    ("misbah_munir",    "المصباح المنير – الفيومي",            "Al-Misbah al-Munir",   ["AlMesbah.csv"]),
    ("mughrib",         "المغرب في ترتيب المعرب – المطرزي",     "Al-Mughrib",           ["AlMaghreb.csv"]),
]

DIACRITICS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ​-‏‪-‮﻿]")
ALEFS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})

def bare(s):
    return DIACRITICS.sub("", s).strip()

def variants(word):
    """Lookup forms for a word: raw, without diacritics, alef-normalised, and
    with common one-letter conjunctions / the definite article removed."""
    out = set()
    w = word.strip(" \t*()[]،,.:؛؟!\"'«»")
    if not w:
        return out
    out.add(w)
    b = bare(w)
    if not b:
        return out
    stems = {b}
    if len(b) > 3 and b[0] in "وف":
        stems.add(b[1:])
    for s in list(stems):
        for pre in ("بال", "كال", "فال", "وال", "ال"):
            if s.startswith(pre) and len(s) - len(pre) >= 2:
                stems.add(s[len(pre):])
                break
        if s.startswith("لل") and len(s) > 3:
            stems.add(s[2:])
    for s in stems:
        out.add(s)
        out.add(s.translate(ALEFS))
        if s.startswith("ء"):  # roots like ءبد are written أبد in running text
            out.add("أ" + s[1:])
            out.add("ا" + s[1:])
    return {x for x in out if x and len(x.encode()) < 256}

BRACKETS = re.compile(r"\[+([^\[\]]*)\]+")

def to_html(root, text):
    t = text.strip()
    # Drop the leading "*root*" marker the source puts at the start of each entry.
    t = re.sub(r"^\*\s*\[?[^*\]]*\]?\s*\*\s*", "", t)
    t = re.sub(r"^\[[^\]]*\]\s+", "", t) if t.startswith("[" + root) else t
    t = html.escape(t, quote=False)
    t = BRACKETS.sub(lambda m: f"<b>{m.group(1)}</b>" if m.group(1).strip() else "", t)
    t = t.replace("[", "").replace("]", "")
    t = re.sub(r"[ \t ]{2,}", "  ", t).strip()
    return t

def sort_key(b):
    # StarDict order: g_ascii_strcasecmp, then strcmp.
    return (b.lower(), b)

def read_rows(csv_dir, patterns):
    files = []
    for p in patterns:
        files += glob.glob(os.path.join(csv_dir, p))
    def natural(f):
        return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", os.path.basename(f))]
    for f in sorted(set(files), key=natural):
        with open(f, encoding="utf-8-sig", newline="") as fh:
            r = csv.reader(fh, delimiter=";")
            next(r)
            for row in r:
                if len(row) >= 6:
                    yield row

def build(csv_dir, out_dir, did, title_ar, title_en, patterns):
    entries = collections.OrderedDict()   # root -> [html parts]
    derivs = collections.defaultdict(set)  # root -> derivative words
    for row in read_rows(csv_dir, patterns):
        root = bare(row[0]).replace(" ", "")
        if not root:
            continue
        body = to_html(root, row[5])
        if len(bare(re.sub("<[^>]+>", "", body))) < 2:
            continue
        entries.setdefault(root, [])
        if body not in entries[root]:
            entries[root].append(body)
        derivs[root].update(row[2].split())

    words = []
    for root, parts in entries.items():
        defi = f"<b>{html.escape(root)}</b><br>" + "<hr>".join(parts)
        words.append((root.encode("utf-8"), defi.encode("utf-8")))
    words.sort(key=lambda x: sort_key(x[0]))
    headset = {w for w, _ in words}

    d = os.path.join(out_dir, did)
    os.makedirs(d, exist_ok=True)
    idx = bytearray()
    with open(os.path.join(d, did + ".dict"), "wb") as fd:
        off = 0
        for w, defi in words:
            fd.write(defi)
            idx += w + b"\0" + struct.pack(">II", off, len(defi))
            off += len(defi)
    with open(os.path.join(d, did + ".idx"), "wb") as fi:
        fi.write(idx)

    pos = {w.decode(): i for i, (w, _) in enumerate(words)}
    syn = set()
    # Forms that are themselves another root's headword (incl. alef-normalised)
    # must not be redirected: the source's derivative lists contain some noise.
    root_forms = {}
    for root in pos:
        for f in (root, root.translate(ALEFS)):
            root_forms.setdefault(f, set()).add(root)
    for root, i in pos.items():
        forms = variants(root)
        for dv in derivs.get(root, ()):
            forms |= {f for f in variants(dv)
                      if root in root_forms.get(bare(f), {root}) or bare(f) not in root_forms}
        for f in forms:
            fb = f.encode("utf-8")
            if fb != root.encode("utf-8"):
                syn.add((fb, i))
    syn = sorted(syn, key=lambda x: (sort_key(x[0]), x[1]))
    with open(os.path.join(d, did + ".syn"), "wb") as fs:
        for fb, i in syn:
            fs.write(fb + b"\0" + struct.pack(">I", i))

    desc = (f"{title_en}. Converted from the dataset “Ten dictionaries for Arabic language” "
            f"by Nisrean Thalji &amp; Zeyad Thalji, Mendeley Data V3, doi:10.17632/gxr3j4tdk5.3, "
            f"licensed CC BY 4.0. Changes: reformatted as StarDict, entries keyed by root, "
            f"derived words added as lookup synonyms.")
    ifo = ("StarDict's dict ifo file\n"
           "version=3.0.0\n"
           f"bookname={title_ar}\n"
           f"wordcount={len(words)}\n"
           f"synwordcount={len(syn)}\n"
           f"idxfilesize={len(idx)}\n"
           "author=Data: N. Thalji & Z. Thalji (CC BY 4.0)\n"
           f"description={desc}\n"
           f"date={datetime.date.today().isoformat()}\n"
           "sametypesequence=h\n")
    with open(os.path.join(d, did + ".ifo"), "w", encoding="utf-8", newline="\n") as fo:
        fo.write(ifo)
    print(f"{did:16} headwords={len(words):6} synonyms={len(syn):7} dict={off/1e6:6.1f} MB")

def main():
    csv_dir, out_dir = sys.argv[1], sys.argv[2]
    for did, ar, en, pats in DICTS:
        build(csv_dir, out_dir, did, ar, en, pats)

if __name__ == "__main__":
    main()
