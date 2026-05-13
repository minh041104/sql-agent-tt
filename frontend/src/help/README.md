# Nội dung trợ giúp

Thư mục `frontend/src/help` chứa dữ liệu cho trang `/help`.

## File

- `sections.vi.js`: nội dung tiếng Việt.
- `sections.en.js`: nội dung tiếng Anh.
- `index.js`: export section theo locale.

## Nguyên tắc nội dung

- Viết cho người dùng cuối, không chỉ cho lập trình viên.
- Ưu tiên hướng dẫn theo tác vụ: kết nối database, chat, xem schema, lưu Knowledge.
- Ví dụ prompt nên thực tế và ngắn.
- Không đưa secret, URL nội bộ hoặc cấu hình nhạy cảm vào nội dung help.
- Không hứa kết quả tuyệt đối. Người dùng vẫn cần kiểm tra SQL và kết quả quan trọng.

## Cấu trúc section đề xuất

Mỗi section nên có:

- `id`: định danh ổn định.
- `title`: tiêu đề hiển thị.
- `summary`: mô tả ngắn.
- `content`: các đoạn hướng dẫn.
- `examples`: ví dụ prompt hoặc thao tác.

## Khi thêm chủ đề mới

1. Thêm nội dung vào cả `sections.vi.js` và `sections.en.js`.
2. Kiểm tra sidebar trong `HelpSidebar`.
3. Kiểm tra link trực tiếp tới section nếu có anchor.
4. Kiểm tra mobile layout.

## Chủ đề nên duy trì

- Bắt đầu nhanh.
- Database connection.
- Chat và agent mode.
- Schema explorer.
- Data Modeling Canvas.
- Knowledge.
- Dashboard.
- Admin.
- Xử lý lỗi thường gặp.
