# Scripts migrations legacy

Thư mục `scripts/migrations` chứa các SQL migration cũ từng dùng cho một số bảng nội bộ như memory, guardrail hoặc thread index.

## Trạng thái hiện tại

Kiến trúc storage v2 đã chuẩn hóa schema nội bộ qua Alembic. Vì vậy, các SQL script trong thư mục này nên được xem là legacy hoặc tài liệu tham khảo, không phải đường migration chính cho metadata DB mới.

Migration chính hiện nằm ở:

```text
alembic/versions/
```

## File legacy

- `001_memory.sql`: bảng memory cũ.
- `002_guardrails.sql`: bảng guardrail cũ.
- `003_conversation_threads_index.sql`: index thread cũ.

## Quy tắc mới

- Tất cả thay đổi schema app nội bộ phải đi qua Alembic.
- Không tạo bảng runtime bằng `ensure_schema()` rải rác.
- Metadata DB dùng schema `APP_DB_SCHEMA`, mặc định `app`.
- Extension `vector` phải được tạo qua Alembic migration khi dùng pgvector.
- Repository metadata nên dùng SQLAlchemy async thống nhất.

## Khi cần migration mới

1. Tạo revision Alembic mới.
2. Đặt tên revision rõ mục đích.
3. Dùng schema từ config nếu migration hỗ trợ.
4. Thêm index và constraint cần thiết.
5. Chạy `uv run alembic upgrade head` trên metadata DB sạch.
6. Chạy test regression.

## Không dùng cho production

Không chạy trực tiếp các file SQL legacy này lên metadata DB storage v2 nếu chưa kiểm tra kỹ. Chúng có thể tạo bảng ngoài schema `app` hoặc trùng trách nhiệm với bảng Alembic mới.
