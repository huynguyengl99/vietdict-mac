#!/bin/bash
# Alternative installer: puts the VIETTIEN dictionaries into YOUR user Dictionaries folder
# (~/Library/Dictionaries) without needing an admin password. Unpacks them from the .pkg next to this script.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/Library/Dictionaries"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "Unpacking..."
pkgutil --expand-full "$HERE/VIETTIEN-Dictionaries.pkg" "$TMP/pkg" >/dev/null
mkdir -p "$DEST"
for d in "$TMP"/pkg/*/Payload/*.dictionary; do
  name="$(basename "$d")"
  echo "Installing $name -> $DEST"
  rm -rf "$DEST/$name"
  ditto "$d" "$DEST/$name"
  xattr -dr com.apple.quarantine "$DEST/$name" 2>/dev/null || true
done
killall Dictionary 2>/dev/null || true
echo
echo "Done. Open Dictionary > Settings (Cmd+,) and tick 'VT Anh-Việt' and 'VT Việt-Anh'."
