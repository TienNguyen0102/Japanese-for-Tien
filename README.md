# Japanese for Tien 🇯🇵

Website học tiếng Nhật N2 cá nhân, xây dựng bằng Next.js 15 + React 19 + TypeScript.

## Những chức năng đang có (V1.1)

- **Từ vựng:** 40 từ đã nhập từ Quyển 1; cách đọc, nghĩa và ví dụ.
- **Kanji:** 32 chữ đã nhập từ Quyển 1; âm On/Kun, nghĩa, âm Hán Việt và từ ghép.
- **Ngữ pháp:** 10 mẫu đã nhập từ Quyển 1; công thức, giải thích và ví dụ.
- **Mục tiêu theo ngày:** 20 từ, 10 Kanji, 3 mẫu ngữ pháp. Từng phần được theo dõi độc lập.
- **Lịch sử:** lưu lại hoạt động theo ngày, tổng số mục từng học, số câu đúng/tổng lượt trả lời.
- **Bài kiểm tra:** trắc nghiệm chọn nghĩa, chọn cách đọc, điền mẫu và **tự gõ đáp án**.
- **Ôn tập:** giữ danh sách câu sai và cho luyện lại.

**Dữ liệu lưu bằng `localStorage` trên chính trình duyệt**. Chưa có tài khoản hay đồng bộ giữa các thiết bị. Nên tránh xóa dữ liệu trình duyệt nếu muốn giữ lịch sử.

Phiên bản V1.1 có cơ chế chuyển tiến độ V1 cũ (`jft-progress-v1`) sang cấu trúc V2 (`jft-progress-v2`) khi nâng cấp. Các câu hỏi làm sai cũ tiếp tục lưu nếu vẫn tìm được ID.

## Cài và chạy

```bash
npm install
npm run dev
```

Mở `http://localhost:3000`. Kiểm tra bằng `npm run typecheck` và `npm run build`.

## Triển khai

1. Upload **nội dung bên trong** thư mục này lên nhánh `main` của GitHub (không upload ZIP nguyên khối).
2. Kết nối GitHub repository với Vercel; chọn Next.js và Root Directory `./` nếu các file `package.json`, `app`, `lib` ở gốc.
3. Mỗi lần commit lên `main`, Vercel sẽ tự triển khai nếu cấu hình tự động deploy được bật.

## Nguồn dữ liệu

- `[N2-HKI1][NP-TV-QUYỂN 1].pdf` — từ vựng và ngữ pháp.
- `[N2-HKI1][KANJI - QUYỂN 1].pdf` — Hán tự.

Dữ liệu hiện mới được nhập **một phần** để kiểm tra UX và tính đúng đắn. Không tuyên bố đây là toàn bộ nội dung hai quyển. Những câu ví dụ rút ngắn/biên soạn cần được rà soát tiếp trước khi mở rộng toàn bộ tài liệu.
