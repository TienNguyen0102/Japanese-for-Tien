# Japanese for Tien 🇯🇵 — V1.2

Web học từ vựng, Kanji và ngữ pháp tiếng Nhật N2 cho mục đích cá nhân. Next.js 15, React 19, TypeScript.

## Tình trạng

- Từ vựng: **40 mục** đã có trên web (chưa phải toàn bộ Quyển 1).
- Kanji: **32 chữ** đã có trên web (chưa phải toàn bộ Quyển 1).
- Ngữ pháp: **10 mẫu** đã có trên web (chưa phải toàn bộ Quyển 1).
- Luyện tập trắc nghiệm + tự gõ, ôn câu sai, tiến độ 20/10/3/ngày độc lập, lịch sử trên trình duyệt.

**Điểm mới V1.2:** Nội dung bài học tách khỏi giao diện thành `data/*.json`. Mẫu ngữ pháp mới có thể có câu điền chỗ trống riêng, không cần cập nhật danh sách hardcode trong giao diện. Có hướng dẫn xử lý PDF (`specs/learning-content.md`), công cụ tạo bản nháp cần đối chiếu PDF và công cụ nhập dữ liệu đã kiểm duyệt.

## Cấu trúc thư mục

```text
app/                     Giao diện Next.js
lib/data.ts              Kiểu dữ liệu + nguồn JSON cho web
data/*.json              Dữ liệu đã duyệt, được đưa lên website
data/manifest.json       Tệp nguồn và trạng thái nhập liệu
specs/learning-content.md    Quy tắc trích xuất, kiểm duyệt và đưa lên web
materials/               PDF nguồn — chỉ thêm khi repo Private
scripts/extract_review.py    PDF -> bản nháp cần kiểm duyệt
scripts/import-reviewed.mjs Bản đã duyệt -> data/*.json
scripts/validate-content.mjs Kiểm tra định dạng/ID/trường bắt buộc
.github/workflows/review-materials.yml  Tạo bản nháp qua GitHub Actions
```

## Cài, kiểm tra, chạy

```bash
npm install
npm run content:check
npm run build
npm run dev
```

Vercel tự build từ `main` sau khi được GitHub cấp quyền phù hợp. Không cần chạy Python để deploy. Site **không tự đọc PDF từ thư mục `materials/` khi truy cập**; chỉ đọc JSON đã duyệt qua `lib/data.ts`.

## Nhập thêm từ PDF

1. Chuyển repo sang **Private** trước khi upload tài liệu nguồn.
2. Upload PDF vào `materials/` (đặt tên như danh sách trong `materials/README.md`).
3. Trong GitHub Actions chọn **Extract materials for human review** → **Run workflow**, tải artifact `japanese-content-review-queue` (hoặc chạy Python script tương đương).
4. AI hoặc người đối chiếu trực tiếp trang PDF; chuyển thành mảng JSON có đầy đủ trường, `reviewed: true` và `source: {"document":"...pdf", "page": 7}`.
5. Nhập bằng lệnh `node scripts/import-reviewed.mjs --type vocabulary --input <file.json> --apply` (thay `vocabulary` bằng `kanji` / `grammar` theo từng bộ). Lệnh không tự ghi đè mục đã tồn tại.
6. Chạy `npm run content:check`, commit `data/*.json` lên GitHub; Vercel triển khai bản mới.

**Không tự động đưa nội dung chưa rà soát lên website**, tránh lỗi ký tự tiếng Nhật do PDF.

## Bảo toàn tiến độ

Giữ ID cũ của từng mục. Tiến độ và lịch sử sử dụng `localStorage` trên thiết bị; chưa đồng bộ giữa thiết bị. Khi sang ngày, không xóa dữ liệu từng học. Nếu xóa storage của trình duyệt, lịch sử cá nhân sẽ mất.

## Bản quyền

Chỉ lưu PDF khi có quyền sử dụng phù hợp. Tránh phát tán tài liệu gốc và hàng đợi trích xuất công khai. Repo Private không biến tài liệu thành nội dung được phép tái phân phối.
