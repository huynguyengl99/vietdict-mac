"""Convert the exported XML into a simple TSV: headword <TAB> plain-text definition (newlines as \\n)."""
import re, sys, html
src, out = sys.argv[1], sys.argv[2]
entry_re = re.compile(rb'<d:entry[^>]*?d:title="([^"]*)"[^>]*>(.*?)</d:entry>', re.S)
tag_re = re.compile(r'<[^>]+>')
n = 0
with open(src, "rb") as f, open(out, "w", encoding="utf-8") as o:
    data = f.read()
    for m in entry_re.finditer(data):
        title = html.unescape(m.group(1).decode("utf-8", "replace"))
        body = m.group(2).decode("utf-8", "replace")
        body = re.sub(r'<h1>.*?</h1>', '', body, count=1, flags=re.S)
        text = html.unescape(tag_re.sub('', body)).replace('™', '').strip()
        text = re.sub(r'\n\s*\n+', '\n', text)
        o.write(title.replace('\t', ' ') + '\t' + text.replace('\\', '\\\\').replace('\n', '\\n').replace('\t', ' ') + '\n')
        n += 1
print(n, "rows ->", out)
