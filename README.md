# Japanese for Tien 🇯🇵

Website tự học tiếng Nhật N2, bản V1.

## Tính năng

- Học riêng 3 phần: **20 từ vựng**, **10 Kanji**, **3 mẫu ngữ pháp** mỗi ngày (mục tiêu, không bắt buộc hoàn thành).
- Thẻ kiến thức có cách đọc, ý nghĩa, từ ghép, ví dụ.
- Bài kiểm tra chọn nghĩa, chọn cách đọc, điền từ/ngữ pháp theo câu, ghép chữ với âm Hán Việt và ôn câu sai.
- Ghi nhận nội dung học mỗi ngày, lưu tiến độ và câu trả lời sai trên **localStorage**, theo từng trình duyệt (chưa đồng bộ đa thiết bị).
- Responsive desktop/mobile.

## Khởi chạy

Yêu cầu Node.js 20+.

```bash
npm install
npm run dev
```

Mở http://localhost:3000. Kiểm tra kiểu dữ liệu: `npm run typecheck`. Triển khai: import repository vào Vercel, framework Next.js, deploy.

## Nguồn dữ liệu

Dữ liệu ban đầu trong `lib/data.ts`, nhập thủ công dựa trên hai PDF N2 – Ngân Sakumi Quyển 1 do người dùng cung cấp:
- Ngữ pháp & từ vựng: trang in 7–8, 12–14.
- Kanji: trang in 3–5.

**Đây là bộ dữ liệu mẫu ngày đầu**, không phải toàn bộ tài liệu PDF. Một số ví dụ rút ngắn/biên soạn để phù hợp bài kiểm tra. Cần kiểm chứng trước khi mở rộng ra toàn quyển; tránh đưa lỗi trong bản PDF vào dữ liệu.

## Lưu ý

- Không có đăng nhập, server database hay Vercel project được tạo sẵn.
- Bài tập là trắc nghiệm có phản hồi ngay; chưa có kéo-thả nối cặp hoặc nhập tự do. Có thể nâng cấp trong các phiên bản kế tiếp.
