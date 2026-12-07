"""Extract UK and US IPA for headwords from English Wiktionary (kaikki.org JSONL).
Usage: python extract_ipa.py kaikki-English.jsonl headwords.txt out.tsv"""
import json
import sys

src, heads, out = sys.argv[1:4]
UK, US = {"UK", "Received-Pronunciation"}, {"US", "General-American"}
wanted = {l.strip().lower() for l in open(heads, encoding="utf-8") if l.strip()}
ipa = {}
for line in open(src, encoding="utf-8"):
    if '"ipa"' not in line:
        continue
    e = json.loads(line)
    w = e.get("word", "").lower()
    if e.get("lang_code") != "en" or w not in wanted:
        continue
    slot = ipa.setdefault(w, {})
    for s in e.get("sounds", []):
        if not s.get("ipa"):
            continue
        tags = set(s.get("tags", []))
        for region, names in (("UK", UK), ("US", US)):
            if tags & names:
                slot.setdefault(region, s["ipa"])
with open(out, "w", encoding="utf-8") as f:
    f.write("word\tuk\tus\n")
    for w in sorted(ipa):
        r = ipa[w]
        if r:
            f.write(f"{w}\t{r.get('UK', '')}\t{r.get('US', '')}\n")
print(sum(1 for r in ipa.values() if r), "words with UK/US IPA ->", out)
