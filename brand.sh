#!/bin/bash
# Apply VietDict names/IDs to rebuilt/*.dictionary -> dist_bundles/
set -euo pipefail
cd "$(dirname "$0")"
VERSION="${VERSION:-1.2.0}"
rm -rf dist_bundles && mkdir -p dist_bundles

brand() {
  local src="rebuilt/$1.dictionary" dst="dist_bundles/$2.dictionary" p
  ditto "$src" "$dst"
  rm -rf "$dst/Contents/viettien_helps.app" "$dst"/Contents/*.swf
  [ -n "${6:-}" ] && cat "$6" >> "$dst/Contents/DefaultStyle.css"
  p="$dst/Contents/Info.plist"
  plutil -convert xml1 "$p"
  plutil -replace CFBundleIdentifier -string "$3" "$p"
  plutil -replace CFBundleName -string "$4" "$p"
  plutil -replace CFBundleDisplayName -string "$4" "$p"
  plutil -replace DCSDictionaryNativeDisplayName -string "$4" "$p"
  plutil -replace DCSDictionaryDetailedDisplayName -string "$4" "$p"
  plutil -replace CFBundleShortVersionString -string "$VERSION" "$p"
  plutil -replace DCSDictionaryCopyright -string "$5" "$p"
  plutil -replace DCSDictionaryManufacturerName -string "VietDict (github.com/huynguyengl99/vietdict-mac)" "$p"
  plutil -lint "$p" >/dev/null
  echo "  $2.dictionary  ->  $4"
}
VT="Dựa trên VIETTIEN Dictionary for Mac – tác giả Nguyễn Việt Khoa, Viện Ngoại ngữ, ĐH Bách khoa Hà Nội (giấy phép GNU). VietDict bổ sung tra cứu chính tả mới/cũ, không dấu và chính tả Anh-Anh."
brand anh_viet_8b_5dk VietDict_AnhViet vn.vietdict.anh-viet "VietDict Anh-Việt" "$VT" styles/main-overrides.css
brand viet_anh_8b2    VietDict_VietAnh vn.vietdict.viet-anh "VietDict Việt-Anh" "$VT" styles/main-overrides.css
brand anh_viet_bosung VietDict_BoSung  vn.vietdict.bo-sung  "VietDict Bổ sung" \
  "Từ tiếng Anh mới, chưa có trong VietDict Anh-Việt. Nguồn: Wiktionary tiếng Việt và tiếng Anh (kaikki.org / wiktextract), CC BY-SA 4.0."
