"""Add pronunciation buttons, turn subject areas into labelled sections and drop duplicated term blocks.

Usage: python enhance_entries.py en|vi in.xml out.xml [us_audio.tsv] [en_ipa.tsv]
  en: Anh-Việt (UK recording or voice, US recording or voice)   vi: Việt-Anh (Vietnamese voice)
"""
import csv
import html
import re
import sys
import urllib.parse
from xml.sax.saxutils import quoteattr

from lxml import etree

mode, src, dst = sys.argv[1:4]
us_audio = {}
if len(sys.argv) > 4:
    for row in csv.DictReader(open(sys.argv[4], encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        us_audio[row["word"]] = row["file"]
ipa_table = {}
if len(sys.argv) > 5:
    for row in csv.DictReader(open(sys.argv[5], encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        ipa_table[row["word"]] = (row["uk"], row["us"])

DOMAINS = {
    "K.tế": ("💼", "Kinh tế"), "xây dựng": ("🏗️", "Xây dựng"), "dầu khí": ("🛢️", "Dầu khí"),
    "toán - tin": ("💻", "Toán - Tin học"), "điện tử - viễn thông": ("📡", "Điện tử - Viễn thông"),
    "hóa học - vật liệu": ("⚗️", "Hóa học - Vật liệu"), "y học": ("🩺", "Y học"), "điện lạnh": ("❄️", "Điện lạnh"),
    "cơ khí - công trình": ("⚙️", "Cơ khí - Công trình"), "điện": ("⚡", "Điện"),
    "giao thông - vận tải": ("🚚", "Giao thông - Vận tải"), "vật lý": ("🔭", "Vật lý"), "ô tô": ("🚗", "Ô tô"),
    "đo lường - điều khiển": ("📏", "Đo lường - Điều khiển"), "VT-CNTT": ("🌐", "Viễn thông - CNTT"),
    "môi trường": ("🌱", "Môi trường"), "dệt may": ("🧵", "Dệt may"), "thực phẩm": ("🍲", "Thực phẩm"),
    "ttck": ("📈", "Chứng khoán"), "Stock market": ("📈", "Chứng khoán"), "Thị trường chứng khoán": ("📈", "Chứng khoán"),
}
NS = b'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng"'
PARSER = etree.XMLParser(resolve_entities=False, huge_tree=True)
OLD_BUTTON = re.compile(r'<a onclick="this.firstChild.play\(\)" class="t"><audio src="(\.s/[^"]*)"></audio>▸</a>')
SECTION_END = r'(?=<span class="thn">|<span class="fi">|<span class="bk">|</ul>|</pre>)'
THN = re.compile(r'<span class="thn">\s*Ng\.:\s*([^<]*?)\s*</span>(.*?)' + SECTION_END, re.S)
FI_BLOCK = re.compile(r'<span class="fi">\s*THUẬT NGỮ</span>.*?(?=<span class="fi">|<span class="bk">|</ul>|</pre>)', re.S)
VA_TECH = re.compile(r'<font color="#0061ff"><b>\s*K\.TẾ - K\.THUẬT</b>\s*(.*?)</font>(.*?)(?=</ul>|</pre>)', re.S)


POS_ABBR = re.compile(r"(?<![\w.])(ng\.đt\.|n\.đt\.|pht\.|dt\.|tt\.|đt\.|gt\.|lt\.)")
POS_FULL = {"ng.đt.": "ngoại động từ", "n.đt.": "nội động từ", "pht.": "phó từ", "dt.": "danh từ",
            "tt.": "tính từ", "đt.": "động từ", "gt.": "giới từ", "lt.": "liên từ"}
LT = re.compile(r'(<span class="lt">)(.*?)(</span>)', re.S)


POS_EN = [
    ("động tính từ quá khứ", "past participle"), ("ngoại động từ", "transitive verb"), ("nội động từ", "intransitive verb"), ("từ cảm thán", "interjection"),
    ("danh từ", "noun"), ("động từ", "verb"), ("tính từ", "adjective"), ("phó từ", "adverb"), ("trạng từ", "adverb"),
    ("giới từ", "preposition"), ("liên từ", "conjunction"), ("từ nối", "conjunction"), ("đại từ", "pronoun"),
    ("thán từ", "interjection"), ("cảm thán", "interjection"), ("từ cảm", "interjection"), ("số từ", "numeral"),
    ("mạo từ", "article"), ("thành ngữ", "idiom"), ("tục ngữ", "proverb"), ("viết tắt", "abbreviation"),
    ("khẩu ngữ", "colloquial"), ("định ngữ", "attributive"), ("tiền tố", "prefix"), ("hậu tố", "suffix"),
]
LT_PLAIN = re.compile(r'<span class="lt">([^<]*)</span>')


def english_pos(text):
    core = re.sub(r"\(.*?\)", " ", text).strip() or text
    rest, found = core.lower(), []
    for vi, en in POS_EN:
        if vi in rest:
            rest = rest.replace(vi, " ")
            if en not in found:
                found.append(en)
    if "số nhiều" in text and found == ["noun"]:
        found = ["plural noun"]
    return " / ".join(found)


def add_english_pos(e):
    def repl(m):
        en = english_pos(m.group(1))
        return f'<span class="lt">{m.group(1).strip()}<span class="en">{en}</span></span>' if en else m.group(0)
    return LT_PLAIN.sub(repl, e)


def expand_pos(e):
    return LT.sub(lambda m: m.group(1) + POS_ABBR.sub(lambda x: POS_FULL[x.group(1)], m.group(2)) + m.group(3), e)


def recording(src, label, tip):
    return f'<span class="pb" title="{tip}" onclick="this.firstChild.play()"><audio src={quoteattr(src)}></audio>{label}</span>'


def voice(word, lang, label):
    js = "var u=new SpeechSynthesisUtterance(this.dataset.w);u.lang=this.lang;speechSynthesis.cancel();speechSynthesis.speak(u)"
    return f'<span class="pb tts" lang="{lang}" title="Giọng máy" data-w={quoteattr(word)} onclick="{js}">{label}</span>'


IPA_M = re.compile(r'<span class="m">[^<]*?(/[^/<]+/)')


def pron_row(button, label, ipa):
    ipa_html = f'<span class="ipa">{html.escape(ipa)}</span>' if ipa else ""
    return f'<span class="pr">{button}<span class="rg">{label}</span>{ipa_html}</span>'


def section(icon, label, body):
    return (f'<details open="open" class="dom"><summary><span class="ico">{icon}</span>{html.escape(label)}</summary>'
            f'{body.lstrip(chr(10))}</details>')


def valid(entry):
    try:
        etree.fromstring(entry.replace("<d:entry ", "<d:entry " + NS.decode() + " ", 1).encode(), PARSER)
        return True
    except etree.XMLSyntaxError:
        return False


def dedupe_terms(e):
    seen, out, last = set(), [], 0
    for m in FI_BLOCK.finditer(e):
        key = re.sub(r"\s+", " ", m.group(0)).strip()
        out.append(e[last:m.start()])
        if key not in seen:
            out.append(m.group(0))
            seen.add(key)
        last = m.end()
    out.append(e[last:])
    return "".join(out)


def thn_section(m, wrap):
    raw = m.group(1).strip()
    icon, label = DOMAINS.get(raw, ("📘", raw))
    if wrap:
        return section(icon, label, m.group(2))
    return f'<span class="dom-h"><span class="ico">{icon}</span>{html.escape(label)}</span>' + m.group(2)


def enhance_en(e, title):
    m = OLD_BUTTON.search(e)
    uk = recording(m.group(1), "", "Ghi âm") if m else voice(title, "en-GB", "")
    us_file = us_audio.get(title.lower())
    us = recording(".us/" + us_file, "", "Ghi âm") if us_file else voice(title, "en-US", "")
    uk_ipa, us_ipa = ipa_table.get(title.lower(), ("", ""))
    if not uk_ipa:
        old_ipa = IPA_M.search(e)
        uk_ipa = old_ipa.group(1) if old_ipa else ""
    group = f'<span class="au">{pron_row(uk, "UK", uk_ipa)}{pron_row(us, "US", us_ipa)}</span>'
    e = re.sub(r'<span class="m">\s*' + re.escape(html.escape(title, quote=False)) + r'\s*/[^/<]+/\s*</span>\n?', "", e, count=1)
    e = re.sub(r'(<ul>(?:<p class="ap">[^<]*</p>)?\s*)<span class="m">', r'\1<span class="m mv">', e, count=1)
    if m:
        e = e[:m.start()] + group + e[m.end():]
    elif '<span class="c">™</span>' in e:
        e = e.replace('<span class="c">™</span>', '<span class="c">™</span>' + group, 1)
    else:
        e = e.replace("</h1>", "</h1>" + group, 1)
    e = add_english_pos(expand_pos(dedupe_terms(e)))
    wrapped = THN.sub(lambda x: thn_section(x, True), e)
    return bullets(wrapped if valid(wrapped) else THN.sub(lambda x: thn_section(x, False), e))


MEANING_LINE = re.compile(r"((?:^|<ul>|</p>)[ \t]+◦\s+)([^<\n]+)", re.M)
ENGLISH_TERM = re.compile(r"^[A-Za-z][A-Za-z' .\-]*[A-Za-z.]$")


def link_terms(m):
    items = []
    for part in m.group(2).split(";"):
        term = part.strip()
        if ENGLISH_TERM.match(term) and len(term.split()) <= 4:
            href = "x-dictionary:d:" + urllib.parse.quote(term)
            lead = part[:len(part) - len(part.lstrip())]
            items.append(f'{lead}<a class="xl" href="{href}">{html.escape(term)}</a>{part[len(lead) + len(term):]}')
        else:
            items.append(html.escape(html.unescape(part), quote=False))
    return m.group(1) + ";".join(items)


VA_POS = re.compile(r'<font color="#4f7a28"><b>\s*([^<]*?)\.?\s*</b></font>')
BULLET = re.compile(r"(^|\n|</li>|</summary>|<ul>|</p>)([ \t]*)◦[ \t]*")


def bullets(e):
    def repl(m):
        level = "bl bl2" if len(m.group(2)) >= 5 else "bl"
        return f'{m.group(1)}<span class="{level}">•</span>'
    return BULLET.sub(repl, e)


def enhance_vi(e, title):
    e = MEANING_LINE.sub(link_terms, e)
    e = add_english_pos(VA_POS.sub(lambda m: f'<span class="lt">{m.group(1)}</span>', e))
    group = f'<span class="au">{voice(title, "vi-VN", "Nghe")}</span>'
    if '<span class="c">™</span>' in e:
        e = e.replace('<span class="c">™</span>', '<span class="c">™</span>' + group, 1)
    else:
        e = e.replace("</h1>", "</h1>" + group, 1)
    wrapped = VA_TECH.sub(lambda x: section("🛠️", "Kinh tế - Kỹ thuật",
                                            f'<span class="dom-word">{x.group(1)}</span>{x.group(2)}'), e)
    if valid(wrapped):
        return bullets(wrapped)
    return bullets(VA_TECH.sub(lambda x: '<span class="dom-h"><span class="ico">🛠️</span>Kinh tế - Kỹ thuật</span>'
                       f'<span class="dom-word">{x.group(1)}</span>{x.group(2)}', e))


ENTRY = re.compile(r'<d:entry\b[^>]*d:title="([^"]*)"[^>]*>.*?</d:entry>', re.S)
fn = enhance_en if mode == "en" else enhance_vi
data = open(src, encoding="utf-8").read()
stats = {"entries": 0, "us_recordings": 0, "unchanged_invalid": 0}
out, last, used = [], 0, set()
for m in ENTRY.finditer(data):
    out.append(data[last:m.start()])
    title = html.unescape(m.group(1))
    new = fn(m.group(0), title)
    if not valid(new):
        new = m.group(0)
        stats["unchanged_invalid"] += 1
    stats["entries"] += 1
    stats["us_recordings"] += '.us/' in new
    used.update(re.findall(r'<audio src="\.us/([^"]+)"', new))
    out.append(new)
    last = m.end()
out.append(data[last:])
open(dst, "w", encoding="utf-8").write("".join(out))
open(dst + ".us-used.txt", "w", encoding="utf-8").write("".join(html.unescape(f) + "\n" for f in sorted(used)))
print(stats, "->", dst)
