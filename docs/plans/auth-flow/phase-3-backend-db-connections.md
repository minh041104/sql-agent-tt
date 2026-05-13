# Phase 3 - Backend database connections

Connection backend hiện đã được scope theo workspace trong storage v2.

## Bảng liên quan

- `app.user_db_connections`: connection đã lưu, secret được mã hóa.
- `app.active_connections`: connection active theo `user_id` và `workspace_id`.

## API chính

- `GET /api/connections`
- `POST /api/connections`
- `GET /api/connections/active`
- `POST /api/connections/{id}/activate`
- `POST /api/connections/{id}/test`
- `DELETE /api/connections/{id}`

## Permission

- Đọc connection cần `connection.read`.
- Tạo/sửa/xóa connection cần `connection.write`.

## Guard quan trọng

Non-admin không được tạo hoặc dùng connection tới metadata DB `META_DB_NAME`. Metadata DB là dữ liệu nội bộ của app, không phải nguồn phân tích cho SQL agent.

## Test cần giữ

- User không thấy connection workspace khác.
- Active connection theo workspace.
- Secret không trả thô ra API.
- Business table tên `users` vẫn visible trong user DB.
