# Japanese for Tien 🇯🇵 — V1.2

Web học từ vựng, Kanji và ngữ pháp tiếng Nhật N2 cho mục đích cá nhân. Next.js 15, React 19, TypeScript.

## Tình trạng

- Từ vựng: **402 mục** đang có trong bản code chuẩn bị upload (398 ứng viên Quyển 1 + 4 mục cũ giữ lại, chưa hoàn tất kiểm tra).
- Kanji: **132 chữ** trích xuất Quyển 1 (chưa hoàn tất kiểm tra).
- Ngữ pháp: **44 mẫu** trích xuất Quyển 1 (chưa hoàn tất kiểm tra).
- Luyện tập trắc nghiệm + tự gõ, ôn câu sai, tiến độ 20/10/3/ngày độc lập, lịch sử trên trình duyệt.

**Điểm mới V1.2:** Nội dung bài học tách khỏi giao diện thành `data/*.json`. Mẫu ngữ pháp mới có thể có câu điền chỗ trống riêng, không cần cập nhật danh sách hardcode trong giao diện. Có hướng dẫn xử lý PDF (`specs/learning-content.md`), công cụ tạo bản nháp, công cụ nhập dữ liệu đã kiểm duyệt và công cụ cho phép xuất bản dữ liệu trích xuất chưa kiểm duyệt với cảnh báo.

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

## Nhập toàn bộ tài liệu (HKI1/HKI2)

**Lưu ý quan trọng:** Bốn PDF trong GitHub không tự trở thành bài học. Khi repo đã Private, vào **Actions → Extract all N2 material candidates (review required) → Run workflow** để trích xuất từ toàn bộ `materials/*.pdf`. Tải artifact `japanese-all-materials-review` để kiểm tra nội dung. Script tạo bản nháp (không tự điền các trường thiếu và không đưa lên web). Sau khi kiểm tra từng mục và bổ sung `reviewed:true`, dùng `scripts/import-reviewed.mjs` để đưa vào `data/*.json`.

Trong phiên làm việc 28/11/2026, đã đọc đầy đủ hai PDF Quyển 1 tại môi trường trích xuất, tạo **398 ứng viên từ vựng, 132 Kanji và 44 ngữ pháp**; tất cả vẫn là dữ liệu thô cần xác minh. Hai tài liệu Quyển 2 chỉ xác nhận có trong repo, chưa tải được tệp gốc vào môi trường để kiểm duyệt. Không được ghi nhận là “đã nhập toàn bộ” cho tới khi bốn tài liệu đều qua kiểm tra.

Tránh chuyển PDF và file thô sang `public/` hoặc trang web công khai nếu không có quyền tái phân phối nội dung.


## Tự động nhập toàn bộ PDF vào website (yêu cầu mới)

Tác giả tài liệu cho phép đưa bản trích xuất lên website ngay cả khi một số mục chưa được đối chiếu thủ công.

- **Dữ liệu hiện tại trong ZIP này:** trích từ 2 PDF Quyển 1 đang có trong phiên xử lý, cùng các mục cũ cần giữ ID; xem `data/manifest.json`.
- **Nhập đủ Quyển 1 và Quyển 2:** upload các file ZIP này vào repository, giữ nguyên 4 PDF trong `materials/`; mở GitHub → Actions → **Import all N2 PDFs to website data** → **Run workflow**. Workflow sẽ trích cả 4 PDF, lưu `data/*.json`, và commit. Khi Vercel nhận commit, web có thể cập nhật.
- Trên thẻ học, dữ liệu chưa duyệt được gắn cảnh báo; trường không trích được giữ rỗng, không tự bịa. Bài kiểm tra bỏ qua loại câu hỏi thiếu đáp án.
- Trước khi chạy workflow, trong **Settings → Actions → General → Workflow permissions** bảo đảm GitHub Actions có quyền ghi Contents (nếu repository cho phép).
- Nếu muốn hoàn tác, sử dụng tính năng Revert trên commit nhập dữ liệu, không cần force-push.
