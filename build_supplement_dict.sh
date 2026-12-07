#!/bin/bash
# Compile build_src/supplement.xml -> rebuilt/anh_viet_bosung.dictionary
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; DDK="${DDK:-$ROOT/tools/ddk}"
SRC="$(cd "$(dirname "${1:-$ROOT/build_src/supplement.xml}")" && pwd)/$(basename "${1:-supplement.xml}")"
WORK="$ROOT/build/work_bosung"; rm -rf "$WORK" && mkdir -p "$WORK" "$ROOT/rebuilt"
cp "$ROOT/supplement/Info.plist" "$ROOT/supplement/DefaultStyle.css" "$WORK/"
cd "$WORK"; export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
DICT_BUILD_TOOL_DIR="$DDK" DICT_BUILD_TOOL_BIN="$DDK/bin" DICT_DEV_KIT_OBJ_DIR=objects \
  "$DDK/bin/build_dict.sh" -v 10.6 anh_viet_bosung "$SRC" DefaultStyle.css Info.plist >/dev/null
US_DIR="${US_AUDIO_DIR:-$ROOT/cache/us_audio}"; DEST_US=objects/anh_viet_bosung.dictionary/Contents/.us
if [ -s "$SRC.us-used.txt" ]; then
  mkdir -p "$DEST_US"
  while IFS= read -r f; do [ -f "$US_DIR/$f" ] && cp "$US_DIR/$f" "$DEST_US/" || true; done < "$SRC.us-used.txt"
  cp "$ROOT/data/us_audio.tsv" "$DEST_US/CREDITS.tsv"
fi
rm -rf "$ROOT/rebuilt/anh_viet_bosung.dictionary"
ditto objects/anh_viet_bosung.dictionary "$ROOT/rebuilt/anh_viet_bosung.dictionary"
cd "$ROOT" && rm -rf "$WORK" && echo "Built rebuilt/anh_viet_bosung.dictionary"
