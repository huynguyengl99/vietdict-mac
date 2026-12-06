"""Remove play buttons whose audio is missing/broken and add buttons to entries that have an unused recording.
Usage: python fix_audio.py in.xml audio_dir out.xml"""
import html, os, re, sys
from xml.sax.saxutils import quoteattr

src, audio_dir, dst = sys.argv[1:4]
files = {f: os.path.getsize(os.path.join(audio_dir, f)) for f in os.listdir(audio_dir) if f.endswith(".mp3")}
by_lower = {f.lower(): f for f in files}
ok = lambda f: by_lower.get(f.lower()) is not None and files[by_lower[f.lower()]] > 1000

button_re = re.compile(r'<a onclick="this.firstChild.play\(\)" class="t"><audio src="\.s/([^"]*)"></audio>▸</a>')
data = open(src, encoding="utf-8").read()
linked = {html.unescape(m).lower() for m in button_re.findall(data)}

removed = 0
def drop_dead(m):
    global removed
    if ok(html.unescape(m.group(1))):
        return m.group(0)
    removed += 1
    return ""
data = button_re.sub(drop_dead, data)

added = 0
def add_button(m):
    global added
    title = html.unescape(m.group(2))
    f = title + ".mp3"
    if f.lower() in linked or not ok(f) or 'class="t"' in m.group(0):
        return m.group(0)
    added += 1
    real = by_lower[f.lower()]
    btn = f'<a onclick="this.firstChild.play()" class="t"><audio src={quoteattr(".s/" + real)}></audio>▸</a>'
    return m.group(0).replace('<span class="c">™</span>', '<span class="c">™</span>' + btn, 1)
data = re.sub(r'(<d:entry\b[^>]*d:title="([^"]*)"[^>]*>.*?<span class="c">™</span>(?:<a onclick[^>]*>)?)', add_button, data, flags=re.S)

used = {html.unescape(m) for m in re.findall(r'<audio src="\.s/([^"]*)"', data)}
open(dst, "w", encoding="utf-8").write(data)
open(dst + ".audio-used.txt", "w", encoding="utf-8").write("\n".join(sorted(used)) + "\n")
print(f"removed {removed} dead buttons, added {added} buttons, {len(used)} recordings used -> {dst}")
