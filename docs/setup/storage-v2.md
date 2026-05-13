# Storage v2

Storage v2 là kiến trúc lưu trữ hiện tại của SQL Agents. Mục tiêu là đưa repo về mô hình SaaS đa tenant, tách dữ liệu nội bộ của ứng dụng khỏi database phân tích của người dùng, và gom toàn bộ schema change vào Alembic.

## Tư tưởng chính

- Metadata DB là PostgreSQL riêng, ví dụ `sql_agents_meta`.
- Dữ liệu app nội bộ nằm trong schema PostgreSQL riêng, mặc định `app`.
- User database chỉ là nguồn dữ liệu phân tích.
- SQL agent không được truy cập metadata DB.
- Admin quản trị dữ liệu nội bộ bằng Admin API/UI.
- Không backfill legacy data trong môi trường hiện tại; dev có thể reset metadata DB.

## Biến môi trường

Các biến quan trọng:

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/sql_agents_meta
META_DB_NAME=sql_agents_meta
APP_DB_SCHEMA=app
EMBEDDING_DIMENSIONS=1536
RETENTION_AUDIT_DAYS=365
RETENTION_SESSION_DAYS=30
RETENTION_DELETED_PURGE_DAYS=30
```

Nếu chạy OAuth hoặc frontend/backend khác origin, cấu hình thêm các biến auth tương ứng trong `.env`.

## Migration chính

Migration storage v2 nằm ở:

```text
alembic/versions/0008_storage_v2_app_schema.py
```

Migration này tạo:

- schema `app`.
- extension `vector` nếu PostgreSQL hỗ trợ pgvector.
- bảng tenant: `organizations`, `workspaces`, `workspace_members`.
- bảng permission: `roles`, `permissions`, `role_permissions`, `resource_grants`.
- bảng auth: `users`, `oauth_accounts`, `sessions`.
- bảng connection: `user_db_connections`, `active_connections`.
- bảng chat: `conversation_threads`, `conversation_messages`, `agent_runs`, `tool_calls`, `message_artifacts`.
- bảng memory: `memory_items`, `memory_embeddings`.
- bảng Knowledge/Dashboard.
- bảng audit và retention.
- seed permission code mặc định.

## Khởi tạo metadata database

Từ root repo:

```powershell
uv run python -m scripts.create_meta_db
uv run alembic upgrade head
```

Nếu dùng Docker Compose, đảm bảo PostgreSQL đang chạy trước:

```powershell
docker compose up -d postgres
```

## Kiểm tra migration

Kiểm tra revision Alembic:

```powershell
docker exec sql-agents-db psql -U postgres -d sql_agents_meta -c "SELECT version_num FROM public.alembic_version;"
```

Kiểm tra bảng trong schema app:

```powershell
docker exec sql-agents-db psql -U postgres -d sql_agents_meta -c "\dt app.*"
```

Kiểm tra extension vector:

```powershell
docker exec sql-agents-db psql -U postgres -d sql_agents_meta -c "SELECT extname FROM pg_extension WHERE extname = 'vector';"
```

Nếu extension không có, memory semantic search cần fallback hoặc cài image PostgreSQL có pgvector.

## Reset dev

Trong môi trường hiện tại chấp nhận reset metadata DB. Trước khi reset, backup nếu còn dữ liệu cần giữ.

Quy trình dev:

1. Dừng backend nếu đang chạy.
2. Drop database `sql_agents_meta`.
3. Tạo lại database bằng `scripts.create_meta_db`.
4. Chạy Alembic.
5. Đăng nhập lại.
6. Promote admin nếu cần.
7. Tạo lại connection tới user database.

Ví dụ:

```powershell
uv run python -m scripts.create_meta_db
uv run alembic upgrade head
uv run python scripts/promote_admin.py --email your-email@example.com
```

## Boundary nội bộ

Điểm quan trọng của storage v2 là không che bảng nội bộ bằng danh sách tên bảng global. Bảng `users` trong user database vẫn có thể là bảng business hợp lệ và phải hiển thị nếu người dùng có quyền.

Boundary đúng:

- metadata DB: database nội bộ của app.
- app schema: schema nội bộ trong metadata DB.
- user DB: datasource phân tích do user tạo connection.

Non-admin không được tạo connection tới metadata DB. Admin xem metadata bằng `/admin/schema`, không bằng chat agent.

## Lỗi thường gặp

### `InvalidCatalogNameError: database "sql_agents_meta" does not exist`

Metadata DB chưa được tạo. Chạy:

```powershell
uv run python -m scripts.create_meta_db
```

Sau đó chạy lại Alembic.

### `cannot insert multiple commands into a prepared statement`

Migration đang gửi nhiều SQL statement trong một `op.execute`. Cần tách từng statement riêng.

### `value too long for type character varying(36)`

Runtime sinh ID dài hơn UUID chuẩn. Kiểm tra model, default ID và migration column length.

### Trang admin schema không thấy bảng

Kiểm tra:

- đã chạy Alembic chưa.
- đang xem schema `app` hay `public`.
- user có quyền admin chưa.
- backend đang trỏ đúng `DATABASE_URL` chưa.

## Kiểm thử đề xuất

```powershell
uv run alembic upgrade head
uv run python -m unittest discover tests
```

Kiểm tra thủ công:

- đăng nhập user mới.
- personal workspace được tạo.
- admin xem được `/admin/schema`.
- user thường không truy cập được Admin API.
- tạo connection tới user database.
- chat không nhìn thấy metadata DB.
