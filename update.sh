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
echo "- Downloading English Wiktionary (3.4 GB)"
fetch https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl cache/en.jsonl
python3 scripts/filter_en_wiktionary.py cache/en_with_vi.jsonl < cache/en.jsonl
rm -f cache/en.jsonl

python3 scripts/build_supplement.py cache/viwikt.jsonl.gz cache/en_with_vi.jsonl \
  data/viettien_en_keys.txt.gz build_src/supplement.xml
./build_supplement_dict.sh build_src/supplement.xml
./brand.sh
./build.sh
