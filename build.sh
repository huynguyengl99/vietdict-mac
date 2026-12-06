#!/bin/bash
# Builds dist/VIETTIEN-Dictionaries.dmg from the bundles in src/.
set -euo pipefail
cd "$(dirname "$0")"
VERSION=6.0
rm -rf build dist && mkdir -p build/pkgroot build/dmg dist
find src -name .DS_Store -delete

# 1) Installer package -> /Library/Dictionaries
ditto src build/pkgroot
pkgbuild --analyze --root build/pkgroot build/components.plist
plutil -replace 0.BundleIsRelocatable -bool NO build/components.plist
plutil -replace 1.BundleIsRelocatable -bool NO build/components.plist
pkgbuild --root build/pkgroot --component-plist build/components.plist --install-location /Library/Dictionaries \
  --identifier vn.viettien.dictionaries --version "$VERSION" \
  --ownership recommended build/VIETTIEN-component.pkg
cat > build/distribution.xml <<XML
<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="2">
  <title>VIETTIEN Anh-Việt / Việt-Anh Dictionaries</title>
  <options customize="never" require-scripts="false" hostArchitectures="arm64,x86_64"/>
  <volume-check><allowed-os-versions><os-version min="11.0"/></allowed-os-versions></volume-check>
  <domains enable_localSystem="true"/>
  <choices-outline><line choice="default"/></choices-outline>
  <choice id="default" title="VIETTIEN Dictionaries"><pkg-ref id="vn.viettien.dictionaries"/></choice>
  <pkg-ref id="vn.viettien.dictionaries" version="$VERSION" onConclusion="none">VIETTIEN-component.pkg</pkg-ref>
</installer-gui-script>
XML
productbuild --distribution build/distribution.xml --package-path build build/dmg/VIETTIEN-Dictionaries.pkg

# 2) DMG contents
cp installer/Install.command installer/README.txt build/dmg/

# 3) DMG (LZFSE compressed, macOS 10.11+)
hdiutil create -volname "VIETTIEN Dictionaries" -srcfolder build/dmg -fs HFS+ -format ULFO -ov dist/VIETTIEN-Dictionaries.dmg
rm -rf build
ls -lh dist
