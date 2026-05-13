# Checklist production

Đây là checklist tối thiểu trước khi đưa SQL Agents ra môi trường thật.

## Bảo mật

- Đặt `ENVIRONMENT=production`.
- Đặt `APP_SECRET_KEY` cố định và đủ mạnh.
- Bật HTTPS và `SESSION_COOKIE_SECURE=true`.
- Không commit `.env` thật.
- Mã hóa secret connection bằng key ổn định.
- Chỉ admin mới truy cập Admin API.
- Chặn non-admin tạo connection tới metadata DB.

## Database

- Metadata DB là Postgres riêng.
- Chạy `alembic upgrade head` trong deploy pipeline.
- Bật backup cho `sql_agents_meta`.
- Kiểm tra extension `vector` nếu dùng memory embedding.
- Có retention job cho session/audit/deleted resources.

## Frontend

- Build bằng `npm run build`.
- Cấu hình `FRONTEND_BASE_URL` đúng domain production.
- OAuth callback URI trên Google/GitHub khớp production URL.

## Observability

- Log backend được thu thập tập trung.
- LangSmith bật có kiểm soát dữ liệu nhạy cảm.
- Có health check cho `/api/health`.

## Kiểm thử trước release

```powershell
uv run python -m unittest discover tests
cd frontend
npm run build
```

Chạy thêm smoke E2E: login, tạo connection, chat SQL, chat analysis, Admin Schema, Admin Users.
