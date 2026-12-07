#!/bin/bash
# Refresh VietDict Bổ sung from the latest Wiktionary and rebuild the DMG
set -euo pipefail
cd "$(dirname "$0")"
[ -d rebuilt/anh_viet_8b_5dk.dictionary ] && [ -d rebuilt/viet_anh_8b2.dictionary ] || ./build_main.sh
mkdir -p cache build_src

fetch() {
  rm -f "$2"
  for i in 1 2 3 4 5 6 7 8 9 10; do curl -fL -C - --retry 5 -o "$2" "$1" && return 0; sleep 10; done
  return 1
}
echo "- Downloading Vietnamese Wiktionary"
fetch https://kaikki.org/viwiktionary/raw-wiktextract-data.jsonl.gz cache/viwikt.jsonl.gz
[ -f cache/en_freq.txt ] || fetch https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/en/en_50k.txt cache/en_freq.txt
echo "- Downloading English Wiktionary (3.4 GB)"
fetch https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl cache/en.jsonl
python3 scripts/filter_en_wiktionary.py cache/en_with_vi.jsonl < cache/en.jsonl

python3 scripts/build_supplement.py cache/viwikt.jsonl.gz cache/en_with_vi.jsonl \
  data/viettien_en_keys.txt.gz build_src/supplement.xml data/vietdict_extra.tsv
echo "- Fetching US recordings from Wikimedia Commons (most common ${US_AUDIO_LIMIT:-6000} words)"
{ gunzip -c data/viettien_en_keys.txt.gz; grep -o 'd:title="[^"]*"' build_src/supplement.xml | cut -d'"' -f2; } > cache/en_headwords.txt
python3 scripts/fetch_us_audio.py cache/en.jsonl cache/en_headwords.txt cache/us_audio data/us_audio.tsv \
  cache/en_freq.txt "${US_AUDIO_LIMIT:-6000}"
python3 scripts/extract_ipa.py cache/en.jsonl cache/en_headwords.txt data/en_ipa.tsv
rm -f cache/en.jsonl

python3 scripts/build_supplement.py cache/viwikt.jsonl.gz cache/en_with_vi.jsonl \
  data/viettien_en_keys.txt.gz build_src/supplement.xml data/vietdict_extra.tsv data/us_audio.tsv
./build_supplement_dict.sh build_src/supplement.xml
./brand.sh
./build.sh
