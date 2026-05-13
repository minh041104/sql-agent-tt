# Phase 5 - Trang quản lý kết nối cơ sở dữ liệu

Tài liệu này mô tả trang quản lý database connection ở frontend và các API tương ứng ở backend. Trang này là điểm người dùng cấu hình nguồn dữ liệu phân tích. Đây không phải metadata database nội bộ của ứng dụng.

## Mục tiêu

- Cho phép người dùng tạo, kiểm tra, chọn làm active và xóa connection.
- Hỗ trợ các adapter đang có trong backend: PostgreSQL, MySQL và SQLite.
- Không trả secret đã lưu về frontend.
- Gắn connection với `organization_id` và `workspace_id` theo kiến trúc storage v2.
- Chặn người dùng thường tạo connection trỏ vào metadata database nội bộ.

## File chính

- `frontend/src/routes/DatabasesPage.jsx`: trang quản lý connection.
- `frontend/src/api/connections.js`: client gọi API connection.
- `frontend/src/components/databases/ConnectionFormModal.jsx`: form tạo/sửa connection.
- `frontend/src/components/databases/ConnectionCard.jsx`: thẻ hiển thị từng connection.
- `frontend/src/components/databases/DbTypeSelector.jsx`: chọn loại database.
- `frontend/src/components/databases/EmptyState.jsx`: trạng thái khi chưa có connection.
- `src/routers/connections.py`: route backend cho connection.
- `src/services/connections.py`: service xử lý nghiệp vụ connection.
- `src/auth/models.py`: model `Connection`.

## Luồng người dùng

1. Người dùng vào trang database.
2. Frontend gọi API danh sách connection trong workspace hiện tại.
3. Nếu chưa có connection, hiển thị empty state và nút tạo mới.
4. Người dùng nhập thông tin kết nối.
5. Backend kiểm tra quyền workspace trước khi lưu.
6. Secret được mã hóa trước khi ghi vào metadata DB.
7. Người dùng có thể test connection.
8. Nếu test thành công, connection có thể được đặt làm active.
9. Chat agent sử dụng active connection để introspect schema và chạy truy vấn.

## Quy tắc active connection

- Mỗi user trong một workspace nên có một connection active mặc định.
- Khi chưa có active connection, các API chat/schema có thể trả `409` để frontend điều hướng về trang database.
- Active connection phải thuộc workspace hiện tại.
- Không được dùng connection của workspace khác, kể cả khi biết ID.

## Bảo mật

- Không bao giờ trả `password`, token hoặc connection secret về frontend.
- Secret phải lưu dạng mã hóa bằng khóa ứng dụng.
- Non-admin không được tạo connection tới `META_DB_NAME`.
- SQL agent chỉ được dùng user database, không được dùng metadata DB.
- API phải kiểm tra permission trước khi đọc, ghi hoặc xóa connection.

## Kiểm thử đề xuất

- Tạo connection PostgreSQL hợp lệ và test thành công.
- Tạo connection sai mật khẩu và kiểm tra thông báo lỗi.
- Đặt một connection làm active.
- Đảm bảo workspace A không thấy connection của workspace B.
- Đảm bảo response không chứa secret.
- Đảm bảo non-admin bị chặn khi connection trỏ vào metadata DB.
