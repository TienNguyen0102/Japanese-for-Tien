# Tài liệu học gốc (chỉ thêm sau khi repo Private)

Upload hai file PDF đã cung cấp vào thư mục này **sau khi chuyển GitHub repository sang Private**:

- `[N2-HKI1][NP-TV-QUYỂN 1].pdf` — 130 trang, từ vựng và ngữ pháp.
- `[N2-HKI1][KANJI - QUYỂN 1].pdf` — 50 trang, Kanji.

AI/Codex có thể đọc các PDF trong repository, hoặc chạy `python scripts/extract_review.py` để tạo hàng đợi ứng viên cần kiểm duyệt ở `.generated/review-queue.json`.

File `.generated` bị Git bỏ qua; **không tải hàng đợi thô lên web**. Các bản JSON được kiểm chứng mới đưa vào `data/`.

Xem `specs/learning-content.md` để biết quy tắc import và kiểm tra.
