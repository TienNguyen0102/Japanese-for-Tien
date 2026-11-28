#!/usr/bin/env python3
"""PDF -> hàng đợi rà soát (KHÔNG xuất bản trực tiếp vào web).

Dùng: python scripts/extract_review.py
Cần: pip install -r requirements-extract.txt
Đọc PDF trong materials/, ghi .generated/review-queue.json.
"""
from __future__ import annotations
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    import fitz
except ImportError:
    sys.exit("Thiếu PyMuPDF. Chạy: pip install -r requirements-extract.txt")

BASE = Path(__file__).resolve().parents[1]
MATERIALS = BASE / "materials"
OUTPUT = BASE / ".generated" / "review-queue.json"

# Tự động phát hiện *ứng viên*, không suy đoán nghĩa, âm đọc hay đáp án.
KANJI_HEADING = re.compile(r"(?m)^\s*(\d{1,3})\.\s*([一-龯々])\s*$")
GRAMMAR_HEADING = re.compile(r"(?m)^\s*(\d{1,2})\s*[.．]\s*((?:[〜～]|お[・／]|ご[・／]|特別)[^\n]{1,60})\s*$")
VOCAB_MARKER = re.compile(r"語彙\s*[:：]")
GRAMMAR_MARKER = re.compile(r"[文⽂]法\s*[:：]")
LESSON_MARKER = re.compile(r"第\s*([0-9一二三四五六七八九十]+)\s*課")


def normalize_text(text: str) -> str:
    # NFKC giúp đọc chữ tương thích trong PDF, nhưng ứng viên vẫn phải so với trang gốc.
    return unicodedata.normalize("NFKC", text).replace("\u00ad", "")


def extract(path: Path, kind: str):
    result = {"document": path.name, "kind": kind, "pages": 0,
              "candidates": [], "reviewRequired": True}
    vocab_section = False
    lesson = None
    with fitz.open(path) as doc:
        result["pages"] = len(doc)
        for index, page in enumerate(doc):
            text = normalize_text(page.get_text("text"))
            match = LESSON_MARKER.search(text)
            if match:
                lesson = match.group(1)
            page_no = index + 1  # Trang PDF thực, không phải số trang in trên trang.
            if kind == "kanji":
                matches = list(KANJI_HEADING.finditer(text))
                for j, m in enumerate(matches):
                    raw = text[m.start():matches[j + 1].start() if j + 1 < len(matches) else len(text)]
                    result["candidates"].append({
                        "type": "kanji", "number": int(m.group(1)), "char": m.group(2),
                        "sourcePage": page_no, "lesson": lesson,
                        "rawExcerpt": raw[:1800], "reviewed": False
                    })
            else:
                # Mỗi trang bảng từ vựng thường có 2 cột và furigana; giữ nguyên đoạn
                # để người/AI đối chiếu từng mục thay vì đoán sai từ từ văn bản phẳng.
                vocab_here = bool(VOCAB_MARKER.search(text))
                grammar_here = bool(GRAMMAR_MARKER.search(text))
                if vocab_here:
                    vocab_section = True
                if grammar_here:
                    vocab_section = False
                if vocab_section and page_no >= 6:
                    result["candidates"].append({
                        "type": "vocabulary-page", "lesson": lesson,
                        "sourcePage": page_no, "rawExcerpt": text[:10000], "reviewed": False
                    })
                for m in (GRAMMAR_HEADING.finditer(text) if page_no >= 6 else []):
                    result["candidates"].append({
                        "type": "grammar", "number": int(m.group(1)),
                        "patternCandidate": m.group(2).strip(), "lesson": lesson,
                        "sourcePage": page_no, "rawExcerpt": text[m.start():m.start()+1300],
                        "reviewed": False
                    })
    return result


def main():
    paths = sorted(MATERIALS.glob("*.pdf"))
    if not paths:
        sys.exit("Chưa có PDF trong materials/. Sau khi repo Private, thêm file tài liệu rồi chạy lại.")
    result = {"formatVersion": 1, "status": "draft-needs-review", "sources": []}
    for path in paths:
        kind = "kanji" if "KANJI" in path.name.upper() else "vocabulary-grammar"
        result["sources"].append(extract(path, kind))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã tạo bản nháp cần kiểm duyệt: {OUTPUT}")
    for src in result["sources"]:
        from collections import Counter
        print(src["document"], src["pages"], "trang, ứng viên:", dict(Counter(x["type"] for x in src["candidates"])))
    print("Chưa có dữ liệu mới nào được xuất bản lên website.")


if __name__ == "__main__":
    main()
