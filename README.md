# VIETTIEN Anh-Việt / Việt-Anh for macOS (Apple Silicon)

Repackaging of the VIETTIEN dictionaries (by Nguyễn Việt Khoa, Viện Ngoại ngữ – ĐH Bách khoa Hà Nội,
released under GNU licence) for Apple's built-in **Dictionary.app**, with an installer that works on
modern Macs (Apple Silicon, macOS 11 Big Sur and later).

| Dictionary | Entries |
|---|---|
| VT Anh-Việt (v6.0b1.b5) | 423,787 |
| VT Việt-Anh (v6.0b1) | 453,000 |

The dictionaries use Apple's standard dictionary format, which doesn't depend on Intel or Apple Silicon.
Only the bundled `viettien_helps.app` is Intel-only, and lookups don't need it.

## Install

Download `VIETTIEN-Dictionaries.dmg` from [Releases](../../releases), open it, then either:

- double-click **VIETTIEN-Dictionaries.pkg** (installs to `/Library/Dictionaries` for all users).
  The package is unsigned: the first time, right-click → **Open**.
- or double-click **Install.command** (installs to `~/Library/Dictionaries`, no admin password).

Then open **Dictionary → Settings (⌘,)** and tick *VT Anh-Việt* and *VT Việt-Anh*.

## Repository layout

| Path | What |
|---|---|
| `src/*.dictionary` | Original compiled dictionary bundles (audio in `.s/`, images in `.i/` and `images/`) |
| `installer/` | `Install.command` and `README.txt` shipped in the DMG |
| `build.sh` | Builds `dist/VIETTIEN-Dictionaries.dmg` (pkg + DMG) |
| `extract_body.py` | Decodes `Body.data` into Dictionary Development Kit XML |
| `export_tsv.py` | Converts that XML to `headword<TAB>definition` TSV |

## Build

```sh
./build.sh                       # -> dist/VIETTIEN-Dictionaries.dmg

mkdir -p export
python3 extract_body.py src/anh_viet_8b_5dk.dictionary/Contents/Body.data export/anh_viet.xml
python3 extract_body.py src/viet_anh_8b2.dictionary/Contents/Body.data export/viet_anh.xml
python3 export_tsv.py export/anh_viet.xml export/anh_viet.tsv
python3 export_tsv.py export/viet_anh.xml export/viet_anh.tsv
```

The exported XML/TSV files are attached to each release (`.xz` compressed).
