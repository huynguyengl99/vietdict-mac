#!/bin/bash
# Package dist_bundles/ into dist/VietDict.dmg
set -euo pipefail
cd "$(dirname "$0")"
[ -x .venv/bin/dmgbuild ] || { python3 -m venv .venv && .venv/bin/pip -q install pyglossary lxml biplist dmgbuild; }
VERSION="${VERSION:-1.1.1}"
[ -d dist_bundles ] || ./brand.sh
rm -rf build/pkg && mkdir -p build/pkg/root build/pkg/dmg dist
ditto dist_bundles build/pkg/root
find build/pkg/root -name .DS_Store -delete

pkgbuild --analyze --root build/pkg/root build/pkg/components.plist
n=$(python3 -c "import plistlib; print(len(plistlib.load(open('build/pkg/components.plist', 'rb'))))")
for ((i=0; i<n; i++)); do plutil -replace $i.BundleIsRelocatable -bool NO build/pkg/components.plist; done
pkgbuild --root build/pkg/root --component-plist build/pkg/components.plist \
  --install-location /Library/Dictionaries --identifier vn.vietdict.pkg --version "$VERSION" \
  --ownership recommended build/pkg/VietDict-component.pkg
cat > build/pkg/distribution.xml <<XML
<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="2">
  <title>VietDict – Từ điển Anh-Việt / Việt-Anh</title>
  <options customize="never" require-scripts="false" hostArchitectures="arm64,x86_64"/>
  <volume-check><allowed-os-versions><os-version min="11.0"/></allowed-os-versions></volume-check>
  <domains enable_localSystem="true"/>
  <choices-outline><line choice="default"/></choices-outline>
  <choice id="default" title="VietDict"><pkg-ref id="vn.vietdict.pkg"/></choice>
  <pkg-ref id="vn.vietdict.pkg" version="$VERSION" onConclusion="none">VietDict-component.pkg</pkg-ref>
</installer-gui-script>
XML
productbuild --distribution build/pkg/distribution.xml --package-path build/pkg build/pkg/dmg/VietDict.pkg
cp installer/Install.command installer/README.txt build/pkg/dmg/
swiftc -O installer/dmg/background.swift -o build/pkg/background_tool
build/pkg/background_tool build/pkg/background.tiff
rm -f dist/VietDict.dmg
.venv/bin/dmgbuild -s installer/dmg/settings.py -D src=build/pkg/dmg -D background=build/pkg/background.tiff \
  "VietDict $VERSION" dist/VietDict.dmg
rm -rf build/pkg
ls -lh dist
