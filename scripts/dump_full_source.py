"""Dump an Apple .dictionary bundle to Dictionary Development Kit source XML, *including* every
search key (d:index) from KeyText.data, so a rebuild finds exactly what the original finds.

Needs: pip install pyglossary lxml biplist
Usage: python dump_full_source.py src/anh_viet_8b_5dk.dictionary out.xml
"""
import sys, re
from xml.sax.saxutils import quoteattr
from pyglossary.glossary_v2 import Glossary
from pyglossary.plugins.appledict_bin.reader import Reader
from pyglossary.plugins.appledict_bin.key_data import KeyData

Glossary.init()
src, out = sys.argv[1], sys.argv[2]
r = Reader(Glossary())
for _ in r.open(src):
    pass
order = r._properties.key_text_variable_fields
head_re = re.compile(rb"^(<d:entry\b[^>]*>)", re.S)
n = keys = 0
with open(out, "wb") as o:
    o.write(b'<?xml version="1.0" encoding="UTF-8"?>\n<d:dictionary xmlns="http://www.w3.org/1999/xhtml" '
            b'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">\n')
    for body, addr in r.yieldEntryBytes(r._file, r._properties):
        body = body.rstrip(b"\x00\n")
        if not body.strip():
            continue
        idx = []
        seen = set()
        for raw in r._keyTextData.get(addr, []):
            k = KeyData.fromRaw(raw, order)
            sig = (k.keyword, k.headword, k.entryTitle, k.anchor)
            if not k.keyword or sig in seen:
                continue
            seen.add(sig)
            attrs = f"d:value={quoteattr(k.keyword)}"
            if k.entryTitle: attrs += f" d:title={quoteattr(k.entryTitle)}"
            if k.anchor: attrs += f" d:anchor={quoteattr(k.anchor)}"
            if k.parentalControl: attrs += ' d:parental-control="1"'
            if k.priority: attrs += f' d:priority="{k.priority}"'
            idx.append(f"<d:index {attrs}/>")
        keys += len(idx)
        m = head_re.match(body)
        if m and idx:
            body = m.group(1) + ("\n" + "\n".join(idx)).encode() + body[m.end():]
        o.write(body + b"\n")
        n += 1
    o.write(b"</d:dictionary>\n")
print(f"{n} entries, {keys} index keys -> {out}")
