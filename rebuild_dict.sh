#!/bin/bash
# Usage: ./rebuild_dict.sh <original.dictionary> <source.xml> <output_dir>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
[ -n "${AUDIO_LIST:-}" ] && AUDIO_LIST="$(cd "$(dirname "$AUDIO_LIST")" && pwd)/$(basename "$AUDIO_LIST")"
ORIG="$(cd "$1" && pwd)"; SRC="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"; OUT="$3"
DDK="${DDK:-$ROOT/tools/ddk}"
NAME="$(basename "$ORIG" .dictionary)"
WORK="$ROOT/build/work_$NAME"
rm -rf "$WORK" && mkdir -p "$WORK/OtherResources" "$OUT"
rsync -a --exclude .DS_Store --exclude 'Body.data' --exclude 'KeyText.*' --exclude 'EntryID.*' \
      --exclude Info.plist --exclude DefaultStyle.css \
      --exclude viettien_helps.app --exclude '*.swf' "$ORIG/Contents/" "$WORK/OtherResources/"
plutil -convert xml1 -o "$WORK/Info.plist" "$ORIG/Contents/Info.plist"
cp "$ORIG/Contents/DefaultStyle.css" "$WORK/DefaultStyle.css"
cd "$WORK"
export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
DICT_BUILD_TOOL_DIR="$DDK" DICT_BUILD_TOOL_BIN="$DDK/bin" DICT_DEV_KIT_OBJ_DIR=objects \
  "$DDK/bin/build_dict.sh" -v 10.6 "$NAME" "$SRC" DefaultStyle.css Info.plist
# build_dict.sh skips hidden resource folders
for h in OtherResources/.[!.]*; do
  [ -e "$h" ] || continue
  dest="objects/$NAME.dictionary/Contents/$(basename "$h")"
  if [ "$(basename "$h")" = .s ] && [ -n "${AUDIO_LIST:-}" ]; then
    mkdir -p "$dest"
    while IFS= read -r f; do [ -f "$h/$f" ] && cp "$h/$f" "$dest/" || true; done < "$AUDIO_LIST"
  else
    ditto "$h" "$dest"
  fi
done
US_DIR="${US_AUDIO_DIR:-$ROOT/cache/us_audio}"; DEST_US="objects/$NAME.dictionary/Contents/.us"
if [ -s "$SRC.us-used.txt" ]; then
  mkdir -p "$DEST_US"
  while IFS= read -r f; do [ -f "$US_DIR/$f" ] && cp "$US_DIR/$f" "$DEST_US/" || true; done < "$SRC.us-used.txt"
  cp "$ROOT/data/us_audio.tsv" "$DEST_US/CREDITS.tsv"
fi
rm -rf "$ROOT/$OUT/$NAME.dictionary" 2>/dev/null || true
cd "$ROOT" && ditto "$WORK/objects/$NAME.dictionary" "$OUT/$NAME.dictionary"
rm -rf "$WORK"
echo "Built $OUT/$NAME.dictionary"
