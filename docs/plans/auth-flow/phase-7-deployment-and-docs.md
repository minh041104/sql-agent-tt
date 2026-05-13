# Phase 7 - Deployment và tài liệu vận hành

Phase này chuẩn hóa cách chạy dự án ở môi trường dev, test và production. Trọng tâm là metadata database, OAuth callback, secret, migration và frontend build.

## Tài liệu liên quan

- `README.md`: tổng quan dự án và cách chạy nhanh.
- `DOCKER_DB_SETUP.md`: chạy PostgreSQL bằng Docker.
- `docs/setup/storage-v2.md`: reset và migrate metadata DB storage v2.
- `docs/setup/oauth-google.md`: cấu hình Google OAuth.
- `docs/setup/oauth-github.md`: cấu hình GitHub OAuth.
- `docs/setup/production-checklist.md`: checklist production.
- `LANGSMITH_OBSERVABILITY.md`: tracing và observability.

## Biến môi trường quan trọng

- `APP_SECRET_KEY`: khóa ký session/JWT và mã hóa dữ liệu nhạy cảm.
- `DATABASE_URL`: metadata database nội bộ.
- `META_DB_NAME`: tên metadata database, mặc định thường là `sql_agents_meta`.
- `APP_DB_SCHEMA`: schema app nội bộ, mặc định `app`.
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`.
- `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, `GITHUB_REDIRECT_URI`.
- `FRONTEND_URL`: URL frontend để redirect sau OAuth.
- `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`.

## Quy trình deploy backend

1. Tạo metadata database PostgreSQL riêng.
2. Cài extension `vector` nếu dùng memory semantic search.
3. Cấu hình `.env` hoặc secret manager.
4. Chạy `uv run alembic upgrade head`.
5. Bootstrap admin đầu tiên bằng `scripts/promote_admin.py`.
6. Chạy backend bằng `uvicorn` hoặc process manager.
7. Kiểm tra `/api/health`.

## Quy trình deploy frontend

1. Cấu hình `VITE_API_BASE` đúng backend public URL nếu frontend chạy tách domain.
2. Chạy `npm install`.
3. Chạy `npm run build`.
4. Serve thư mục `frontend/dist` bằng backend hoặc static host.
5. Kiểm tra login, OAuth callback và các route admin.

## Lưu ý production

- Bắt buộc dùng HTTPS cho OAuth và cookie secure.
- Không expose metadata DB ra mạng ngoài.
- Không dùng SQLite làm metadata store production.
- Không để secret trong Git.
- Bật log và tracing ở mức phù hợp.
- Có chiến lược backup metadata DB.

## Smoke test sau deploy

- Đăng ký hoặc đăng nhập user.
- Admin truy cập được `/admin/users` và `/admin/schema`.
- Tạo connection tới user database.
- Gửi prompt chat đơn giản.
- Copy SQL, lưu Knowledge và pin Dashboard.
- Kiểm tra audit event nếu bật audit.
