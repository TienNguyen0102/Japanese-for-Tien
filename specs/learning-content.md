# Japanese for Tien — Quy tắc dữ liệu học (Spec V1.2)

## Mục tiêu

Website học cá nhân cho JLPT N2, nguồn chính là tài liệu chủ sở hữu dự án đưa vào `materials/` sau khi repo đặt ở chế độ Private. Duy trì ba phần độc lập:

- Từ vựng: mục tiêu 20 từ/ngày
- Kanji: mục tiêu 10 chữ/ngày
- Ngữ pháp: mục tiêu 3 mẫu/ngày

Một ngày vẫn được ghi nhận khi mới học một phần. Có kiểm tra nghĩa, cách đọc, điền từ và ngữ pháp; lựa chọn đáp án và gõ tự luận; ôn câu sai. Không tự ý thêm chức năng khác.

## Luồng xử lý nội dung

`materials/*.pdf` → `python scripts/extract_review.py` → `.generated/review-queue.json` (**bản nháp**) → đối chiếu trực tiếp từng mục với **PDF gốc** → JSON đã kiểm duyệt → `node scripts/import-reviewed.mjs` → `data/*.json` → import trong `lib/data.ts` → website.

**Không tự động đưa dữ liệu PDF trích xuất thô lên website.** PDF phức tạp có furigana, bảng 2 cột và lỗi ký tự. Script chỉ giúp phát hiện ứng viên để rà soát; ứng viên chưa đủ điều kiện làm câu hỏi. Nếu thiếu nghĩa/âm đọc, đánh dấu chưa đủ thông tin, không bịa đáp án.

## Quy tắc nhập

1. Giữ **thứ tự gốc** theo bài, sau đó mới chia nhóm 20 / 10 / 3 cho mục tiêu hằng ngày.
2. Giữ nguyên các ID đã phát hành để không làm hỏng lịch sử người dùng (`v01`, `k01`, `g01`...).
3. Từ vựng cần: `word`, `reading`, `meaning`, `example`; đối chiếu furigana với từ Nhật, không suy ra cách đọc từ kanji nếu chưa chắc.
4. Kanji cần: `char`, `hanviet`, `on`, `kun`, `meaning`, `example`. Nếu nguồn không cung cấp âm Kun, dùng `—` như quy ước dữ liệu hiện tại; không bịa thêm.
5. Ngữ pháp cần: `pattern`, `meaning`, `usage`, `example`, `translation`. Chỉ thêm `exercise.prompt`/`answer` nếu đã xác định chính xác câu, vị trí trống và đáp án; có thể thêm `exercise.alternatives` cho đáp án tương đương.
6. Dữ liệu mới phải kèm `source.document` và `source.page` (số trang của tệp PDF, tính từ 1). Có thể kiểm lại số trang in trên giấy nếu lệch với PDF.
7. Phải kiểm tra lỗi sai rõ ràng do PDF (`⽇`/`日`, tách furigana, tách dòng, dấu kéo dài, bảng hai cột) bằng cách xem trang gốc trước khi xuất bản.
8. Nội dung lấy trực tiếp từ PDF phải ghi nhận xuất xứ; ví dụ do AI tự biên soạn cần ghi rõ là ví dụ biên soạn và được rà soát tính chính xác tiếng Nhật, không gán nhầm là trích nguyên văn.
9. Không thêm toàn bộ nội dung tài liệu khi chưa kiểm duyệt; tiến độ nhập liệu phải công khai số mục đã kiểm tra.
10. Khi thêm dữ liệu vào `data/*.json`, chạy `npm run content:check` trước khi build/deploy.

## Quy tắc riêng tư

- Repo còn Public thì **không commit PDF gốc hoặc dữ liệu trích xuất thô quy mô lớn**.
- Sau khi Private: đặt PDF trong `materials/`. Vercel cần quyền truy cập repo Private để build.
- Không đưa PDF nguyên bản, `.generated/review-queue.json` hay nội dung trích xuất thô vào thư mục `public/` để người truy cập tải từ web.
- Quyền lưu trữ tài liệu trên kho cá nhân không đồng nghĩa với quyền chia sẻ/tái phát hành; cần tôn trọng quyền tác giả.

## Phạm vi hiện tại

Dữ liệu đã được nhập một phần: 40 từ vựng, 32 Kanji và 10 mẫu ngữ pháp từ hai tài liệu N2 Quyển 1. Hai tệp PDF có lần lượt 130 và 50 trang. Chưa nhập đầy đủ toàn bộ quyển. Đây là số lượng dữ liệu khởi đầu, không phải số lượng chính thức của tài liệu.
