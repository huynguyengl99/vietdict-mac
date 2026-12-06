"""Remove <script> elements, repair malformed entries and drop the per-entry xmlns:d (the DDK adds its own) in dictionary source XML (unclosed <font>, stray tags...) so the
current Dictionary Development Kit accepts them. Valid entries are written unchanged.
Usage: python fix_xml.py in.xml out.xml      (needs lxml)
"""
import re, sys
from lxml import etree
src, dst = sys.argv[1], sys.argv[2]
NS = b'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng"'
SCRIPT_RE = re.compile(rb"<script\b.*?</script>", re.S | re.I)
entry_re = re.compile(rb"<d:entry\b.*?</d:entry>", re.S)
strict = etree.XMLParser(resolve_entities=False, huge_tree=True)
loose = etree.XMLParser(recover=True, resolve_entities=False, huge_tree=True)
data = open(src, "rb").read()
start = data.index(b"<d:entry")
fixed = bad = 0
with open(dst, "wb") as o:
    o.write(data[:start])
    last = start
    for m in entry_re.finditer(data, start):
        o.write(data[last:m.start()])
        e = m.group(0)
        if NS not in e[:300]:
            e = e.replace(b"<d:entry", b"<d:entry " + NS, 1)
        e = SCRIPT_RE.sub(b"", e)
        try:
            etree.fromstring(e, strict)
        except etree.XMLSyntaxError:
            root = etree.fromstring(e, loose)
            if root is None:
                bad += 1; last = m.end(); continue
            e = etree.tostring(root, encoding="utf-8")
            fixed += 1
        o.write(e.replace(b"<d:entry " + NS + b" ", b"<d:entry ", 1))
        last = m.end()
    o.write(data[last:])
print(f"repaired {fixed} entries, dropped {bad} -> {dst}")
