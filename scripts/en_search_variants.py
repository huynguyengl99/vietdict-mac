"""Add British-spelling search keys to the English->Vietnamese source XML, so e.g.
"realise", "organised", "favours", "colour", "metre", "analyse" find "realize", "color", "meter", "analyze".
Only adds a key when that spelling isn't already a headword/key of its own.
Usage: python en_search_variants.py in.xml out.xml
"""
import html, re, sys
from xml.sax.saxutils import quoteattr

RULES = [
    (re.compile(r"iz(e|es|ed|ing|ation|ations|er|ers)$"), r"is\1"),
    (re.compile(r"yz(e|es|ed|ing)$"), r"ys\1"),
    (re.compile(r"([^aeiou])or(s|ed|ing|ful|ite|ites|less|ation)?$"), r"\1our\2"),
    (re.compile(r"vior(s|al|ally)?$"), r"viour\1"),
    (re.compile(r"(cent|met|theat|lit|fib|lust|sabe|somb|spect|calib|mana)er(s)?$"), r"\1re\2"),
    (re.compile(r"(trave|mode|labe|cance|fue|signa|quarre|mode)l(ed|ing|er|ers)$"), r"\1ll\2"),
    (re.compile(r"(defen|offen|licen|preten)se(s)?$"), r"\1ce\2"),
]
SKIP_OUR = {"for", "or", "nor", "minor", "major", "motor", "actor", "doctor", "author", "error", "mirror",
            "terror", "horror", "director", "editor", "senior", "junior", "sector", "factor", "tutor"}

US_OF_UK = [(re.compile(r"ise$"), "ize"), (re.compile(r"yse$"), "yze"), (re.compile(r"our$"), "or"),
            (re.compile(r"re$"), "er"), (re.compile(r"ence$"), "ense")]

def uk_inflections(w, known):
    """Inflected forms of a British spelling whose American counterpart is a known key."""
    if not w.isascii() or " " in w or len(w) < 4:
        return set()
    for rx, us in US_OF_UK:
        if rx.search(w) and rx.sub(us, w).lower() in known:
            break
    else:
        return set()
    if w.endswith("e"):
        forms = {w + "s", w + "d", w[:-1] + "ing"}
    else:
        forms = {w + "s", w + "ed", w + "ing"}
    if w.endswith("ise") or w.endswith("yse"):
        forms |= {w[:-1] + "ation", w[:-1] + "ations", w + "r", w + "rs"}
    return forms

def variants(w):
    out = set()
    if not w.isascii() or len(w) < 5 or " " in w:
        return out
    for rx, rep in RULES:
        if rx.pattern.startswith("([^aeiou])or") and (w.lower() in SKIP_OUR or w.lower().rstrip("s") in SKIP_OUR):
            continue
        v = rx.sub(rep, w)
        if v != w:
            out.add(v)
    return out

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    idx_re = re.compile(r'<d:index d:value=("[^"]*"|\'[^\']*\')([^>]*)/>')
    lines = open(src, encoding="utf-8").readlines()
    existing = {html.unescape(m.group(1)[1:-1]).lower() for l in lines if (m := idx_re.match(l))}
    existing |= {html.unescape(t).lower() for l in lines for t in re.findall(r'd:title="([^"]*)"', l[:400]) if l.startswith("<d:entry")}
    known = set(existing)
    added = 0
    with open(dst, "w", encoding="utf-8") as o:
        for line in lines:
            o.write(line)
            m = idx_re.match(line)
            if not m: continue
            key = html.unescape(m.group(1)[1:-1])
            news = variants(key)
            for b in news | {key}:
                news |= uk_inflections(b, known)
            for v in sorted(news):
                if v.lower() in existing: continue
                existing.add(v.lower())
                o.write(f"<d:index d:value={quoteattr(v)}{m.group(2)}/>\n"); added += 1
    print(f"added {added} British-spelling keys -> {dst}")
