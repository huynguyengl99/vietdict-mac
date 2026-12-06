"""Add extra search keys to Vietnamese dictionary source XML so lookups work with either
tone-mark style (old "hoá, thuỷ, toà" / new "hóa, thủy, tòa") and with plain "d" for "đ".

Usage: python vi_search_variants.py in.xml out.xml
"""
import html, re, sys, unicodedata as ud
from xml.sax.saxutils import quoteattr

TONES = "̣̀́̃̉"   # huyền, sắc, ngã, hỏi, nặng

def swap_tone_style(syl: str) -> str:
    """Move the tone mark between o/u and a/e/y in open syllables ending in oa, oe, uy."""
    d = ud.normalize("NFD", syl)
    tone = next((c for c in d if c in TONES), None)
    if not tone:
        return syl
    base = d.replace(tone, "")
    m = re.search(r"(?i)(?<!q)(o)(a|e)$|(?<!q)(u)(y)$", ud.normalize("NFC", base))
    if not m:
        return syl
    b = ud.normalize("NFC", base)
    i = m.start()
    chars = []
    for c in d:
        if c in TONES: chars[-1] += c
        elif ud.combining(c) and chars: chars[-1] += c
        else: chars.append(c)
    pos = next(k for k, c in enumerate(chars) if tone in c)
    target = i + 1 if pos == i else i
    clean = [ud.normalize("NFC", c.replace(tone, "")) for c in chars]
    clean[target] = ud.normalize("NFC", clean[target] + tone)
    return "".join(clean)

def variants(key: str) -> set[str]:
    key = ud.normalize("NFC", key)
    swapped = " ".join(swap_tone_style(s) for s in key.split(" "))
    out = {swapped}
    for k in (key, swapped):
        if "đ" in k or "Đ" in k:
            out.add(k.replace("đ", "d").replace("Đ", "D"))
    out.discard(key)
    return out

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    idx_re = re.compile(r'<d:index d:value=("[^"]*"|\'[^\']*\')([^>]*)/>')
    added = 0
    with open(src, encoding="utf-8") as f, open(dst, "w", encoding="utf-8") as o:
        for line in f:
            m = idx_re.match(line)
            o.write(line)
            if not m:
                continue
            val = m.group(1)[1:-1]
            raw = html.unescape(val)
            rest = re.sub(r'\s*d:priority="\d+"', "", m.group(2))
            for v in sorted(variants(raw)):
                o.write(f"<d:index d:value={quoteattr(v)}{rest}/>\n")
                added += 1
    print(f"added {added} search keys -> {dst}")
