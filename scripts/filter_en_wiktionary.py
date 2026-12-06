#!/usr/bin/env python3
"""Read English Wiktionary JSONL (kaikki.org) on stdin; keep English words that have Vietnamese translations.
Usage: python filter_en_wiktionary.py out.jsonl < kaikki.org-dictionary-English.jsonl"""
import sys, json
out = open(sys.argv[1], "w", encoding="utf-8")
n = k = 0
for line in sys.stdin:
    n += 1
    if '"vi"' not in line and 'Vietnamese' not in line:
        continue
    try: e = json.loads(line)
    except Exception: continue
    if e.get("lang_code") != "en": continue
    tr = [t for t in e.get("translations", []) if t.get("code") == "vi" or t.get("lang") == "Vietnamese"]
    for s in e.get("senses", []):
        tr += [t for t in s.get("translations", []) if t.get("code") == "vi" or t.get("lang") == "Vietnamese"]
    if not tr: continue
    k += 1
    out.write(json.dumps({"word": e["word"], "pos": e.get("pos"), "sounds": [{"ipa": x["ipa"], "tags": x.get("tags", []), "raw_tags": x.get("raw_tags", [])} for x in e.get("sounds", []) if x.get("ipa")][:8],
        "forms": [f.get("form") for f in e.get("forms", []) if f.get("form")][:12],
        "gloss": [ (s.get("glosses") or [""])[0] for s in e.get("senses", [])][:6],
        "tr": [{"w": t.get("word"), "sense": t.get("sense"), "roman": t.get("roman")} for t in tr]}, ensure_ascii=False) + "\n")
print(n, "entries scanned,", k, "with Vietnamese translations", file=sys.stderr)
