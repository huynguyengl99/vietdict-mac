#!/bin/bash
# Install VietDict into ~/Library/Dictionaries (no admin password needed)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/Library/Dictionaries"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "Đang giải nén..."
pkgutil --expand-full "$HERE/VietDict.pkg" "$TMP/pkg" >/dev/null
mkdir -p "$DEST"
for d in "$TMP"/pkg/*/Payload/*.dictionary; do
  name="$(basename "$d")"
  echo "Đang cài $name -> $DEST"
  rm -rf "$DEST/$name"
  ditto "$d" "$DEST/$name"
  xattr -dr com.apple.quarantine "$DEST/$name" 2>/dev/null || true
done
killall Dictionary 2>/dev/null || true
echo
echo "Xong! Mở ứng dụng Từ điển > Cài đặt (⌘,) và đánh dấu VietDict Anh-Việt, VietDict Việt-Anh, VietDict Bổ sung."
