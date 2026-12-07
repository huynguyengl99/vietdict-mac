#!/bin/bash
# Rebuild the main dictionaries from src/ (~40 min, needs tools/ddk)
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-.venv/bin/python}"
if [ ! -x "$PY" ]; then python3 -m venv .venv && .venv/bin/pip -q install pyglossary lxml biplist dmgbuild; PY=.venv/bin/python; fi
mkdir -p build_src
"$PY" scripts/dump_full_source.py src/anh_viet_8b_5dk.dictionary build_src/anh_viet.src.xml
"$PY" scripts/dump_full_source.py src/viet_anh_8b2.dictionary    build_src/viet_anh.src.xml
python3 scripts/en_search_variants.py build_src/anh_viet.src.xml build_src/anh_viet.xml
python3 scripts/vi_search_variants.py build_src/viet_anh.src.xml build_src/viet_anh.xml
python3 scripts/fix_audio.py build_src/anh_viet.xml src/anh_viet_8b_5dk.dictionary/Contents/.s build_src/anh_viet.audio.xml
"$PY" scripts/fix_xml.py build_src/anh_viet.audio.xml build_src/anh_viet.fixed.xml
"$PY" scripts/fix_xml.py build_src/viet_anh.xml build_src/viet_anh.fixed.xml
"$PY" scripts/enhance_entries.py en build_src/anh_viet.fixed.xml build_src/anh_viet.final.xml data/us_audio.tsv data/en_ipa.tsv
"$PY" scripts/enhance_entries.py vi build_src/viet_anh.fixed.xml build_src/viet_anh.final.xml
AUDIO_LIST=build_src/anh_viet.audio.xml.audio-used.txt ./rebuild_dict.sh src/anh_viet_8b_5dk.dictionary build_src/anh_viet.final.xml rebuilt
./rebuild_dict.sh src/viet_anh_8b2.dictionary    build_src/viet_anh.final.xml rebuilt
