"""Build source XML for "VietDict Bổ sung": English words missing from VietDict Anh-Việt, taken from
  1. Vietnamese Wiktionary (English entries defined in Vietnamese)   - kaikki.org/viwiktionary
  2. English Wiktionary (Vietnamese translations of English words)   - kaikki.org/dictionary/English
Both are CC BY-SA 4.0 (attribution in the front matter).

  3. data/vietdict_extra.tsv: modern terms written for VietDict with AI assistance

Usage: python build_supplement.py viwikt.jsonl.gz en_with_vi.jsonl viettien_keys.txt.gz out.xml [extra.tsv] [us_audio.tsv]
"""
import gzip, html, json, re, sys
from collections import defaultdict, OrderedDict
from xml.sax.saxutils import quoteattr, escape

viwikt, enwikt, heads, out = sys.argv[1:5]
extra = sys.argv[5] if len(sys.argv) > 5 else None
us_audio = {}
if len(sys.argv) > 6:
    import csv as _csv
    for row in _csv.DictReader(open(sys.argv[6], encoding="utf-8"), delimiter="\t", quoting=_csv.QUOTE_NONE):
        us_audio[row["word"]] = row["file"]
used_audio = set()
import gzip as _gz
existing = {l.rstrip("\n").lower() for l in (_gz.open(heads, "rt", encoding="utf-8") if heads.endswith(".gz") else open(heads, encoding="utf-8"))}

POS_VI = {"noun": "danh từ", "verb": "động từ", "adj": "tính từ", "adjective": "tính từ", "adv": "phó từ",
          "adverb": "phó từ", "name": "danh từ riêng", "proper noun": "danh từ riêng", "phrase": "cụm từ",
          "prep": "giới từ", "conj": "liên từ", "intj": "thán từ", "pron": "đại từ", "abbrev": "viết tắt",
          "abbreviation": "viết tắt", "prefix": "tiền tố", "suffix": "hậu tố", "num": "số từ",
          "det": "hạn định từ", "particle": "tiểu từ", "contraction": "dạng rút gọn", "symbol": "ký hiệu"}
FORM_ONLY = re.compile(r"(số nhiều của|quá khứ|phân từ|ngôi thứ ba|dạng .* của|form of|plural of)", re.I)
BAD_FORM = re.compile(r"[^A-Za-z' .\-]")

ATTESTED = re.compile(r"\s*\[(chứng thực|first attested|attested)[^\]]*\]", re.I)
ENGLISH_ONLY = re.compile(r"^[\x00-\x7f]+$")


def tidy(text):
    text = ATTESTED.sub("", text).strip().rstrip(".").strip()
    return text[:1].lower() + text[1:] if text[:2] != text[:2].upper() else text

def norm(text):
    return re.sub(r"[^\w ]", "", text.lower()).strip()

D = defaultdict(OrderedDict)
def plausible_form(word, form):
    stem = word.lower().strip("-")[:3]
    return bool(stem) and form.lower().startswith(stem) and form.lower() != word.lower()


def slot(word, pos):
    return D[word].setdefault(pos or "", {"ipa": [], "vi": [], "tr": [], "forms": set(), "vd": []})

for line in gzip.open(viwikt, "rt", encoding="utf-8"):
    e = json.loads(line)
    if e.get("lang_code") != "en": continue
    w = e.get("word", "").strip()
    if not w or w.lower() in existing: continue
    defs = [g for s in e.get("senses", []) for g in (s.get("glosses") or [])[:1] if g.strip()]
    defs = [tidy(d) for d in defs if not FORM_ONLY.search(d)]
    defs = [d for d in defs if d and not (ENGLISH_ONLY.match(d) and len(d.split()) >= 3)]
    if not defs: continue
    s = slot(w, e.get("pos"))
    s["vi"] += [d for d in defs if d not in s["vi"]]
    s["ipa"] += [x for x in e.get("sounds", []) if x.get("ipa")]
    s["forms"] |= {f["form"] for f in e.get("forms", []) if f.get("form") and not BAD_FORM.search(f["form"]) and plausible_form(w, f["form"])}

for line in open(enwikt, encoding="utf-8"):
    e = json.loads(line)
    w = e["word"].strip()
    if not w or w.lower() in existing: continue
    groups = OrderedDict()
    for t in e["tr"]:
        if t.get("w"): groups.setdefault(t.get("sense") or "", []).append(t["w"])
    if not groups: continue
    s = slot(w, e.get("pos"))
    for sense, ws in groups.items():
        ws = list(OrderedDict.fromkeys(ws))
        if (sense, ws) not in s["tr"]: s["tr"].append((sense, ws))
    s["ipa"] += [x if isinstance(x, dict) else {"ipa": x} for x in e.get("sounds", [])]
    s["forms"] |= {f for f in e.get("forms", []) if f and not BAD_FORM.search(f) and plausible_form(w, f)}

POS_EN_LABEL = {"noun": "noun", "verb": "verb", "adj": "adjective", "adv": "adverb", "name": "proper noun",
                "phrase": "phrase", "prep": "preposition", "conj": "conjunction", "intj": "interjection",
                "pron": "pronoun", "abbrev": "abbreviation", "prefix": "prefix", "suffix": "suffix",
                "num": "numeral", "det": "determiner", "particle": "particle", "contraction": "contraction",
                "symbol": "symbol", "adjective": "adjective", "adverb": "adverb", "abbreviation": "abbreviation"}
POS_EN = {v: k for k, v in POS_VI.items() if k in ("noun", "verb", "adj", "adv", "phrase")}
POS_EN.update({"cụm từ": "phrase", "viết tắt": "abbrev"})
if extra:
    import csv
    for row in csv.DictReader(open(extra, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        w = row["word"].strip()
        s = slot(w, POS_EN.get(row["pos"], row["pos"]))
        s["vd"] += [d for d in row["definitions"].split("|") if d]
        s["forms"] |= {a for a in row["alternates"].split("|") if a}

UK_TAGS, US_TAGS = {"UK", "Received-Pronunciation"}, {"US", "General-American"}

def region(sound):
    tags, raw = set(sound.get("tags", [])), " ".join(sound.get("raw_tags", []))
    uk, us = bool(tags & UK_TAGS or "Anh" in raw), bool(tags & US_TAGS or "Mỹ" in raw or "Hoa Kỳ" in raw)
    if uk or us:
        return "UK/US" if uk and us else "UK" if uk else "US"
    return "" if not tags and not raw else None

def pronunciations(sounds):
    picked = {}
    for snd in sounds:
        r = region(snd)
        if r is None:
            continue
        ipa = snd["ipa"].strip()
        if not ipa.startswith(("/", "[")):
            ipa = f"/{ipa}/"
        for key in (r.split("/") if r == "UK/US" else [r]):
            picked.setdefault(key, (r, ipa))
    order = [picked[k] for k in ("UK", "US") if k in picked]
    order = list(dict.fromkeys(order))
    if not order and "" in picked:
        order = [picked[""]]
    return order

def recording(src, label, tip):
    return f'<span class="pb" title="{tip}" onclick="this.firstChild.play()"><audio src={quoteattr(src)}></audio>{label}</span>'


def voice(text, lang, label):
    js = "var u=new SpeechSynthesisUtterance(this.dataset.w);u.lang=this.lang;speechSynthesis.cancel();speechSynthesis.speak(u)"
    return f'<span class="pb tts" lang="{lang}" title="Giọng máy" data-w={quoteattr(text)} onclick="{js}">{label}</span>'


def entry_xml(i, word, poses):
    keys = {word}
    body = [f'<h1 class="hw">{escape(word)}</h1>']
    ipa = dict((r, i) for r, i in pronunciations([x for s in poses.values() for x in s["ipa"]]))
    us_file = us_audio.get(word.lower())
    if us_file:
        used_audio.add(us_file)
    uk_btn = voice(word, "en-GB", "")
    us_btn = recording(".us/" + us_file, "", "Ghi âm") if us_file else voice(word, "en-US", "")
    uk_ipa = ipa.get("UK") or ipa.get("UK/US") or ipa.get("")
    us_ipa = ipa.get("US") or ipa.get("UK/US")
    row = lambda b, r, i: (f'<span class="pr">{b}<span class="rg">{r}</span>'
                           + (f'<span class="ipa">{escape(i)}</span>' if i else "") + "</span>")
    parts = [row(uk_btn, "UK", uk_ipa), row(us_btn, "US", us_ipa)]
    body.append(f'<div class="prons">{"".join(parts)}</div>')
    for pos, s in poses.items():
        keys |= s["forms"]
        en = POS_EN_LABEL.get(pos, "")
        en_html = f'<span class="en">{en}</span>' if en and POS_VI.get(pos, pos) != en else ""
        body.append(f'<div class="pos">{escape(POS_VI.get(pos, pos))}{en_html}</div><ol class="senses">')
        for d in s["vi"][:12]:
            body.append(f"<li>{escape(d)}</li>")
        for d in s["vd"]:
            body.append(f"<li>{escape(d)}</li>")
        known = {norm(p) for d in s["vi"] for p in re.split(r"[,;]", d)}
        for sense, ws in s["tr"][:12]:
            ws = [w for w in ws if norm(w) not in known] if s["vi"] else ws
            if not ws:
                continue
            ctx = f' <span class="ctx">({escape(sense)})</span>' if sense else ""
            body.append(f"<li>{escape(', '.join(ws))}{ctx}</li>")
        body.append("</ol>")
    if any(s["vd"] for s in poses.values()):
        body.append('<p class="src">Nghĩa biên soạn cho VietDict, có hỗ trợ của AI.</p>')
    idx = "\n".join(f"<d:index d:value={quoteattr(k)} d:title={quoteattr(word)}/>" for k in sorted(keys))
    return (f'<d:entry id="s{i}" d:title={quoteattr(word)}>\n{idx}\n' + "\n".join(body) + "\n</d:entry>\n")

front = """<d:entry id="front_back_matter" d:title="VietDict Bổ sung">
<h1>VietDict Bổ sung</h1>
<p>Từ tiếng Anh bổ sung (từ mới, thuật ngữ hiện đại) chưa có trong VietDict Anh-Việt.</p>
<p>Nguồn: Wiktionary tiếng Việt và Wiktionary tiếng Anh (qua kaikki.org / wiktextract),
giấy phép <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>.</p>
</d:entry>
"""
n = 0
with open(out, "w", encoding="utf-8") as o:
    o.write('<?xml version="1.0" encoding="UTF-8"?>\n<d:dictionary xmlns="http://www.w3.org/1999/xhtml" '
            'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">\n' + front)
    for word in sorted(D, key=str.lower):
        o.write(entry_xml(n, word, D[word])); n += 1
    o.write("</d:dictionary>\n")
open(out + ".us-used.txt", "w", encoding="utf-8").write("".join(f + "\n" for f in sorted(used_audio)))
print(f"{n} supplementary entries -> {out}")
