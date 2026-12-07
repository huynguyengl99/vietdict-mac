"""Find American-English recordings on Wikimedia Commons for VietDict headwords, download them and record credits.

Usage: python fetch_us_audio.py kaikki-English.jsonl headwords.txt out_dir data/us_audio.tsv [frequency.txt] [limit]
  headwords.txt: one headword per line (Anh-Việt titles and VietDict Bổ sung titles)
  frequency.txt: words ordered by frequency (first column); the most common words are fetched first, up to limit.
Downloads are sequential and honour Wikimedia's rate limits, so a large run takes a while; reruns resume.
Set VD_CREDITS_ONLY=1 to skip downloading and only write credits for files already in out_dir.
Writes out_dir/<file>.mp3 and a TSV: word, file, author, license.
"""
import html
import os
import json
import re
import sys
import time
import urllib.parse
import urllib.error
import urllib.request
from pathlib import Path

src, heads, out_dir, tsv = sys.argv[1:5]
freq = sys.argv[5] if len(sys.argv) > 5 else None
limit = int(sys.argv[6]) if len(sys.argv) > 6 else None
UA = {"User-Agent": "VietDict-build/1.0 (open-source dictionary builder)"}
out = Path(out_dir)
out.mkdir(parents=True, exist_ok=True)

wanted = {l.strip().lower() for l in open(heads, encoding="utf-8") if l.strip()}
found = {}
for line in open(src, encoding="utf-8"):
    if "mp3_url" not in line:
        continue
    e = json.loads(line)
    w = e.get("word", "").lower()
    if e.get("lang_code") != "en" or w not in wanted or w in found:
        continue
    for s in e.get("sounds", []):
        name = s.get("audio") or ""
        tags = set(s.get("tags", []))
        if s.get("mp3_url") and (tags & {"US", "General-American"} or name.lower().startswith("en-us")):
            found[w] = (name, s["mp3_url"])
            break
print(f"{len(found)} headwords have a US recording", flush=True)


def local_name(file):
    return re.sub(r"[^\w.-]", "_", file.rsplit(".", 1)[0]) + ".mp3"


def get(url, tries=8):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(float(e.headers.get("Retry-After") or 2) + i)
        except Exception:
            time.sleep(2 * (i + 1))
    return None


def download(item):
    file, url = item
    dest = out / local_name(file)
    if dest.exists() and dest.stat().st_size > 1000:
        return None
    data = get(url)
    if data and len(data) > 1000:
        dest.write_bytes(data)
        return True
    return False


if freq:
    rank = {}
    for i, line in enumerate(open(freq, encoding="utf-8")):
        rank.setdefault(line.split()[0].lower(), i)
    order = sorted(found, key=lambda w: rank.get(w, 10**9))
    found = {w: found[w] for w in order[:limit] if w in rank}
if os.environ.get("VD_CREDITS_ONLY"):
    found = {w: v for w, v in found.items() if (out / local_name(v[0])).exists()}
files = sorted({v for v in found.values()})
ok = 0
for n, item in enumerate([] if os.environ.get("VD_CREDITS_ONLY") else files, 1):
    result = download(item)
    ok += result is not False
    if result is not None:
        time.sleep(1.0)
    if n % 250 == 0:
        print(f"  {n}/{len(files)}", flush=True)
print(f"downloaded {ok}/{len(files)} files", flush=True)


def plain(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text or ""))).strip()


credits = {}
names = [f for f, _ in files]
for i in range(0, len(names), 50):
    batch = names[i:i + 50]
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata",
                                "titles": "|".join("File:" + n for n in batch)})
    data = get("https://commons.wikimedia.org/w/api.php?" + q)
    if not data:
        continue
    for page in json.loads(data).get("query", {}).get("pages", {}).values():
        meta = (page.get("imageinfo") or [{}])[0].get("extmetadata", {})
        credits[page.get("title", "")[5:].replace(" ", "_")] = (
            plain(meta.get("Artist", {}).get("value")), plain(meta.get("LicenseShortName", {}).get("value")))
print(f"credits for {len(credits)} files", flush=True)

rows = 0
with open(tsv, "w", encoding="utf-8") as f:
    f.write("word\tfile\tauthor\tlicense\n")
    for w, (file, _) in sorted(found.items()):
        author, lic = credits.get(file.replace(" ", "_"), ("", ""))
        if not (out / local_name(file)).exists() or not lic:
            continue
        f.write(f"{w}\t{local_name(file)}\t{author}\t{lic}\n")
        rows += 1
print(f"{rows} words with audio and credits -> {tsv}")
