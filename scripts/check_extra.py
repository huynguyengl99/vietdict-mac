#!/usr/bin/env python3
"""Validate data/vietdict_extra.tsv. Usage: python3 scripts/check_extra.py [file.tsv]"""
import csv
import gzip
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TSV = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data/vietdict_extra.tsv"
KEYS = ROOT / "data/viettien_en_keys.txt.gz"
POS = {"danh từ", "động từ", "tính từ", "phó từ", "cụm từ", "viết tắt", "thán từ",
       "giới từ", "liên từ", "đại từ", "danh từ riêng", "số từ", "tiền tố", "hậu tố"}
HEADER = ["word", "alternates", "pos", "definitions"]

existing = {l.strip().lower() for l in gzip.open(KEYS, "rt", encoding="utf-8")}
errors, seen = [], {}

lines = TSV.read_text(encoding="utf-8").splitlines()
if lines[0].split("\t") != HEADER:
    errors.append(f"dòng 1: tiêu đề phải là {' TAB '.join(HEADER)}")

for n, line in enumerate(lines[1:], start=2):
    if not line.strip():
        errors.append(f"dòng {n}: dòng trống")
        continue
    cols = line.split("\t")
    if len(cols) != 4:
        errors.append(f"dòng {n}: cần đúng 4 cột cách nhau bằng Tab, đang có {len(cols)}")
        continue
    word, alts, pos, defs = (c.strip() for c in cols)
    if not word:
        errors.append(f"dòng {n}: thiếu từ")
    if pos not in POS:
        errors.append(f"dòng {n} ({word}): từ loại '{pos}' không hợp lệ, dùng một trong: {', '.join(sorted(POS))}")
    if not defs or any(not d.strip() for d in defs.split("|")):
        errors.append(f"dòng {n} ({word}): thiếu nghĩa hoặc có nghĩa rỗng giữa các dấu |")
    if word.lower() in existing:
        errors.append(f"dòng {n} ({word}): từ này đã có trong VietDict Anh-Việt")
    for key in [word, *filter(None, alts.split("|"))]:
        k = key.strip().lower()
        if k in seen:
            where = "chỉ khác chữ hoa/thường (không cần, tra cứu không phân biệt)" if seen[k] == n else f"trùng với dòng {seen[k]}"
            errors.append(f"dòng {n} ({word}): '{key}' {where}")
        seen[k] = n

if errors:
    print(f"❌ {len(errors)} lỗi trong {TSV.name}:")
    print("\n".join("  - " + e for e in errors))
    sys.exit(1)
print(f"✅ {TSV.name}: {len(lines) - 1} mục từ hợp lệ")
