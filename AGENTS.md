# Instructions for AI agents / Codex — Japanese for Tien

1. Before editing learning content, **read `specs/learning-content.md` and `data/README.md`**.
2. User-provided source PDFs belong in `materials/`, only once this repository is Private. Do not put PDF bytes or unreviewed PDF extraction into `public/` or into the published JSON datasets.
3. Prefer source-grounded content. Use `scripts/extract_review.py` to prepare review candidates, then visually check the corresponding original PDF page. Keep provenance with `source.document` and `source.page` for every new entry.
4. Never automatically treat the raw review queue as correct; normalize carefully (kanji variants, ruby/furigana, columns, example translations).
5. Data used by the app is in `data/vocabulary.json`, `data/kanji.json`, `data/grammar.json`. The UI imports via `lib/data.ts`. **Do not hardcode new lessons or grammar fill templates in `app/page.tsx`.**
6. Preserve all existing IDs and localStorage semantics so progress survives new data imports.
7. Follow the user's confirmed scope: 20 vocab, 10 Kanji, 3 grammar patterns as independent daily targets; practice in multiple-choice and typing modes; review wrong answers. No unrequested features.
8. Run `npm run content:check` and (with dependencies available) `npm run typecheck && npm run build` before shipping. Be honest if full build cannot be performed.
9. The source material may be copyrighted. Keep its distribution limited to authorized private use.

## Quyết định đã được chủ sở hữu phê duyệt

Chủ tài liệu yêu cầu đưa dữ liệu PDF đã trích xuất trực tiếp lên phần học **dù chưa kiểm duyệt từng mục**, với nhãn `reviewed:false`; không đoán bù dữ liệu rỗng. Sử dụng `scripts/publish-draft.mjs` cho dữ liệu mới; quy trình chạy tự động trong `.github/workflows/review-materials.yml`. Các lưu ý duyệt thủ công ở trên vẫn là hướng dẫn đảm bảo chất lượng, không phải điều kiện chặn nhập liệu khi chủ sở hữu đã đồng ý hiển thị bản chưa duyệt.
