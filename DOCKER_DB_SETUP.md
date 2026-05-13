# Thiết lập PostgreSQL bằng Docker

Repo dùng PostgreSQL cho hai mục đích khác nhau:

- Database phân tích của người dùng, ví dụ `sql_agents` (seed mẫu HR/business operations) hoặc database bạn tự kết nối.
- Metadata DB nội bộ của app, mặc định `sql_agents_meta`, schema `app`.

Hai loại dữ liệu này phải được hiểu tách biệt. SQL agent xử lý dữ liệu phân tích; auth, workspace, connection, memory, audit và dashboard nằm trong metadata DB.

## Khởi động container

```powershell
docker compose up -d postgres
```

Kiểm tra container:

```powershell
docker ps
```

Kiểm tra Postgres trả lời:

```powershell
docker exec sql-agents-db psql -U postgres -c "SELECT version();"
```

## Tạo metadata DB

Nếu Alembic báo database `sql_agents_meta` không tồn tại, chạy:

```powershell
uv run python -m scripts.create_meta_db
```

Sau đó chạy migration:

```powershell
uv run alembic upgrade head
```

## Kiểm tra schema app

```powershell
docker exec sql-agents-db psql -U postgres -d sql_agents_meta -c "\dt app.*"
```

Kỳ vọng có các bảng như `app.users`, `app.workspaces`, `app.conversation_messages`, `app.memory_items`, `app.audit_events`.

## Reset dev metadata DB

Trong môi trường dev hiện tại, storage v2 chấp nhận reset metadata DB thay vì backfill dữ liệu cũ. Trước khi reset hãy chắc chắn bạn không cần session, connection, dashboard hoặc memory cũ.

Quy trình thường dùng:

1. Dừng backend.
2. Drop/recreate `sql_agents_meta` bằng script hoặc psql.
3. Chạy `uv run alembic upgrade head`.
4. Login lại và tạo active connection mới.

Không reset database phân tích nếu bạn chỉ muốn làm sạch dữ liệu app nội bộ.
