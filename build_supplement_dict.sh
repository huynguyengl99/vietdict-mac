#!/bin/bash
# Compile build_src/supplement.xml -> rebuilt/anh_viet_bosung.dictionary
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"; DDK="${DDK:-$ROOT/tools/ddk}"
SRC="$(cd "$(dirname "${1:-$ROOT/build_src/supplement.xml}")" && pwd)/$(basename "${1:-supplement.xml}")"
WORK="$ROOT/build/work_bosung"; rm -rf "$WORK" && mkdir -p "$WORK" "$ROOT/rebuilt"
cp "$ROOT/supplement/Info.plist" "$ROOT/supplement/DefaultStyle.css" "$WORK/"
cd "$WORK"; export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
DICT_BUILD_TOOL_DIR="$DDK" DICT_BUILD_TOOL_BIN="$DDK/bin" DICT_DEV_KIT_OBJ_DIR=objects \
  "$DDK/bin/build_dict.sh" -v 10.6 anh_viet_bosung "$SRC" DefaultStyle.css Info.plist 
rm -rf "$ROOT/rebuilt/anh_viet_bosung.dictionary"
ditto objects/anh_viet_bosung.dictionary "$ROOT/rebuilt/anh_viet_bosung.dictionary"
cd "$ROOT" && rm -rf "$WORK" && echo "Built rebuilt/anh_viet_bosung.dictionary"
