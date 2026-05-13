# Hướng dẫn làm việc với repo

Tài liệu này dành cho AI/coding assistant khi làm việc trong repo SQL Agents. Mục tiêu là giữ thay đổi nhất quán với kiến trúc hiện tại, tránh làm lẫn dữ liệu nội bộ và dữ liệu phân tích của người dùng.

## Nguyên tắc chính

- Đọc code hiện có trước khi sửa.
- Ưu tiên pattern sẵn có trong `src/routers`, `src/services`, `frontend/src`.
- Không tự ý reset hoặc revert thay đổi chưa chắc là của mình.
- Không expose metadata DB cho SQL agent thường.
- Mọi schema change của metadata DB phải qua Alembic.
- Không thêm lazy `ensure_schema()` tạo bảng runtime.

## Kiến trúc cần nhớ

- Backend FastAPI nằm trong `src/app.py` và các router con.
- Metadata ORM nằm trong `src/auth/models.py`, schema mặc định `app`.
- Session DB dùng SQLAlchemy async qua `src/auth/db.py`.
- User database đi qua adapter trong `src/adapters/database`.
- Workspace/permission nằm trong `src/services/workspaces.py`.
- Memory dùng `src/services/memory/repository.py`, không dùng raw psycopg sync.
- Guardrail audit ghi vào `app.audit_events`.

## Khi sửa backend

- Nếu endpoint cần user hiện tại, dùng `current_user`.
- Nếu endpoint cần workspace permission, dùng dependency trong `src/auth/deps.py` như `require_chat_run`, `require_connection_read`, `require_dashboard_manage`.
- Nếu code có thể rollback session, lưu `user_id = user.id` sớm để tránh ORM object bị expire gây lỗi async lazy load.
- Nếu truy cập metadata DB trong service, dùng SQLAlchemy async `AsyncSession`.
- Nếu truy cập user database, dùng `DatabaseClient` từ active connection.

## Khi sửa frontend

- Giữ phong cách Hextech hiện tại.
- Dùng i18n cho text mới trong `frontend/src/i18n/locales/en.json` và `vi.json`.
- Chat SSE nằm ở `frontend/src/api/agents.js` và `ChatPanel.jsx`.
- Admin Schema nằm ở `frontend/src/routes/AdminSchemaPage.jsx`.

## Kiểm thử tối thiểu

```powershell
uv run python -m unittest discover tests
cd frontend
npm run build
uv run alembic upgrade head
```

## Các lỗi hay gặp

- `database "sql_agents_meta" does not exist`: chạy `uv run python -m scripts.create_meta_db`.
- `mismatching_state` OAuth: đang trộn `localhost` và `127.0.0.1`; dùng một host duy nhất.
- `HTTP 401`: chưa login hoặc cookie session không đúng host.
- `HTTP 409`: chưa có active database connection.
- `HTTP 500` sau memory insert: kiểm tra ID length, transaction rollback và async SQLAlchemy.
