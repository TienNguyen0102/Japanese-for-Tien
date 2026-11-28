# Dữ liệu học N2

- `vocabulary.json`: danh sách mục từ với `id`, `word`, `reading`, `meaning`, `example`.
- `kanji.json`: chữ Hán với `id`, `char`, `hanviet`, `on`, `kun`, `meaning`, `example`.
- `grammar.json`: mẫu ngữ pháp với `id`, `pattern`, `meaning`, `usage`, `example`, `translation` và `exercise` (nếu câu điền chỗ trống đã kiểm duyệt).
- `manifest.json`: tài liệu nguồn và trạng thái nhập liệu.

Mọi mục có thể có `source: { "document": "...pdf", "page": 12 }` để truy xuất đúng trang PDF. **Không đoán số trang:** chỉ nhập khi đã đối chiếu.

**Giữ nguyên ID** của dữ liệu hiện có để không mất liên kết với lịch sử học lưu trên máy. Sau khi thêm nội dung vào JSON, website tự lấy nội dung mới trong lần build Vercel tiếp theo. Không cần sửa thêm code giao diện hay hardcode câu hỏi ngữ pháp.

**Số mục ban đầu (chưa phải toàn bộ tài liệu):** 40 từ, 32 Kanji, 10 mẫu ngữ pháp. Nếu nhập thêm, hãy ghi rõ phần đã kiểm duyệt và phần chưa kiểm duyệt.
