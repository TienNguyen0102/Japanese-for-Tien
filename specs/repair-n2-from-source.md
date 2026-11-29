# Japanese for Tien — Sửa dữ liệu bị thiếu từ PDF

## Mục tiêu

Sửa dữ liệu N2 của **cả Quyển 1, 2, 3** từ 6 PDF trong `materials/`, tập trung vào:

- `vocabulary.reading`, `vocabulary.meaning`, `vocabulary.example`
- `kanji.on`, `kanji.hanviet`, `kanji.meaning`, `kanji.example`
- `grammar.meaning`, `grammar.usage`, `grammar.translation`
- Tìm thêm Kanji ở **đầu mục có chữ lớn**, bị công cụ trích xuất cũ bỏ sót.

Không suy đoán cách đọc, nghĩa hay nghĩa Hán Việt từ kiến thức bên ngoài nguồn. Dữ liệu lấy lại từ PDF vẫn có `reviewed:false` và `repairEvidence` để đối chiếu. Các trường còn trống được liệt kê trong artifact `n2-repair-audit`.

## Quy trình

1. Giữ 6 PDF ở thư mục `materials/`, giữ nguyên tên file.
2. Thay đúng **2 file** từ bản vá này:
   - `scripts/repair_n2_content.py` (file mới)
   - `.github/workflows/import-all-n2.yml` (ghi đè)
3. Commit lên `main`.
4. Chọn **Actions → Import all N2 PDFs to website data → Run workflow**.
5. Kiểm tra trạng thái workflow và tải **n2-repair-audit** để xem `before`, `after`, `newKanjiCandidates`, `missingSourceFiles`, `unresolvedCount`.
6. Chờ Vercel deploy commit dữ liệu; so sánh số lượng/tiến độ trên web.

Có thể chạy lặp lại mà không cố ý nhân đôi Kanji đã nhập. Script dùng `source.document` và `source.page` cho từng mục; các ID hiện có không thay đổi. Kanji mới được cấp ID tiếp theo.

## Giới hạn có chủ đích

Không đảm bảo mọi mục trích xuất từ PDF đều đầy đủ: PDF có chữ vỡ, furigana sai vị trí hoặc bản scan có thể cần đối chiếu thủ công. Script **không dùng bản dịch đoán**, không lấy phần giải nghĩa của từ khác làm nghĩa của mục hiện tại khi không tìm thấy vị trí tương ứng. Nếu một mục không được xác định chính xác từ trang nguồn thì để nguyên, ghi báo cáo.

Đặc biệt: số lượng Kanji ở Quyển 3 trước sửa thấp; `newKanjiCandidates` cho biết script phát hiện thêm bao nhiêu đầu mục in rõ chữ Hán. Một mục mới không có trường cần thiết sẽ tiếp tục ở trạng thái chưa kiểm duyệt và không được dùng làm đáp án bài kiểm tra.

Để tránh ảnh hưởng tiến độ, **không xóa** các ID đã công bố hoặc xóa `localStorage` trên trình duyệt.
