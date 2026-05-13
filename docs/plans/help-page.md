# Kế hoạch - Trang trợ giúp

Trang trợ giúp giúp người dùng hiểu nhanh cách dùng SQL Agents mà không phải đọc tài liệu kỹ thuật. Nội dung nên ngắn gọn trong UI, nhưng tài liệu nguồn vẫn cần rõ ràng để dễ bảo trì.

## File chính

- `frontend/src/routes/HelpPage.jsx`: route trang trợ giúp.
- `frontend/src/components/help/HelpContent.jsx`: vùng nội dung.
- `frontend/src/components/help/HelpSidebar.jsx`: danh sách chủ đề.
- `frontend/src/components/help/HelpTopicLink.jsx`: liên kết chủ đề.
- `frontend/src/help/sections.vi.js`: nội dung tiếng Việt.
- `frontend/src/help/sections.en.js`: nội dung tiếng Anh.
- `frontend/src/help/index.js`: export danh sách section.

## Mục tiêu

- Giải thích các luồng chính: kết nối database, chat, schema, analysis, knowledge, dashboard.
- Có ví dụ prompt thực tế.
- Có phần xử lý lỗi thường gặp.
- Không đưa quá nhiều thuật ngữ nội bộ vào UI.
- Hỗ trợ song ngữ qua i18n.

## Chủ đề nên có

- Bắt đầu nhanh.
- Kết nối database.
- Chat với SQL Agent.
- Auto-route và các agent chuyên biệt.
- Xem schema và Data Modeling Canvas.
- Lưu Knowledge.
- Pin Dashboard.
- Quản trị workspace và admin.
- Lỗi thường gặp.

## Nguyên tắc viết nội dung

- Dùng câu ngắn, trực tiếp.
- Ví dụ prompt phải gần với dữ liệu kinh doanh.
- Tránh hứa agent luôn đúng.
- Nhắc người dùng kiểm tra SQL trước khi dùng cho quyết định quan trọng.
- Không mô tả chi tiết kỹ thuật nhạy cảm như secret hoặc cấu trúc metadata DB.

## Kiểm thử đề xuất

- Đổi ngôn ngữ và kiểm tra nội dung đúng locale.
- Mở trực tiếp URL `/help`.
- Click từng chủ đề trên sidebar.
- Kiểm tra mobile layout.
- Đảm bảo text không tràn khỏi container.
