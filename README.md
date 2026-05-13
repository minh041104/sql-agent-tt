# SQL Agents

SQL Agents là ứng dụng hỏi đáp dữ liệu bằng ngôn ngữ tự nhiên trên cơ sở dữ liệu quan hệ. Người dùng đăng nhập, tạo workspace, kết nối database phân tích, rồi chat để agent sinh SQL đọc dữ liệu, phân tích kết quả, xem schema, lưu knowledge và ghim dashboard.

Repo này gồm:

- Backend: FastAPI, SQLAlchemy async, Alembic, LangChain/LangGraph.
- Frontend: React + Vite, React Router, Zustand, TanStack Query, React Flow.
- Metadata DB: PostgreSQL riêng, mặc định database `sql_agents_meta`, schema `app`.
- User database: database phân tích do người dùng kết nối, ví dụ database mẫu `xau_news`.

Metadata DB và user database phải được hiểu là hai phần tách biệt. Metadata DB lưu user, session, workspace, connection, memory, knowledge, dashboard và audit. Agent chỉ truy vấn user database ở chế độ đọc.

## Yêu cầu

- Python `3.11+`
- `uv`
- Node.js `18+`
- npm
- Docker Desktop, nếu dùng PostgreSQL local bằng `docker compose`

Kiểm tra nhanh:

```powershell
python --version
uv --version
node --version
npm --version
docker --version
```

## Chạy Local

Các lệnh dưới đây dùng PowerShell và chạy từ thư mục gốc repo.

### 1. Tạo file môi trường

Nếu chưa có `.env`, copy từ file mẫu:

```powershell
Copy-Item .env.example .env
```

Mở `.env` và kiểm tra tối thiểu các biến này:

```env
ENVIRONMENT=development
APP_SECRET_KEY=change-me-min-32-chars-random-string
APP_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:5173

POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=xau_news

METADATA_DB_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/sql_agents_meta

OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
OPENROUTER_API_KEY=
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openrouter:openai/gpt-5.4-mini
OPENAI_MODEL=gpt-4o-mini
```

Ghi chú:

- Có thể cấu hình LLM bằng `.env` hoặc trong Settings của từng user.
- Chế độ `direct` dùng OpenAI, Anthropic và Gemini trực tiếp.
- Chế độ `openrouter` chỉ dùng `OPENROUTER_API_KEY`; backend sẽ từ chối model/key direct provider trong runtime.
- Backend vẫn có thể khởi động nếu chưa có key LLM, nhưng hỏi đáp bằng agent sẽ lỗi cho tới khi có key phù hợp với provider mode.
- Dùng thống nhất `localhost` cho cả backend và frontend. Không trộn `localhost` với `127.0.0.1` khi chạy OAuth/session cookie.
- Đổi `APP_SECRET_KEY` thành chuỗi ổn định của bạn. Nếu key thay đổi, session và credential đã mã hóa trước đó có thể không đọc lại được.

### 2. Khởi động PostgreSQL

```powershell
docker compose up -d postgres
```

Container mặc định:

- Host port: `5433`
- User: `postgres`
- Password: `postgres`
- Database phân tích mẫu: `xau_news`
- Metadata database: `sql_agents_meta`

Kiểm tra container:

```powershell
docker ps
docker exec sql-agents-db psql -U postgres -d xau_news -c "SELECT 1;"
```

Khi volume Docker được tạo mới, script trong `scripts/init-db.sh` sẽ tự tạo `sql_agents_meta`. Nếu bạn dùng volume cũ hoặc Alembic báo thiếu database, chạy thêm bước tạo DB ở phần kế tiếp.

### 3. Cài dependency backend và migrate metadata DB

```powershell
uv sync
uv run python -m scripts.create_meta_db
uv run alembic upgrade head
```

Kiểm tra bảng metadata:

```powershell
docker exec sql-agents-db psql -U postgres -d sql_agents_meta -c "\dt app.*"
```

### 4. Chạy backend

```powershell
uv run uvicorn src.app:app --reload --host localhost --port 8000
```

Backend API chạy ở:

```text
http://localhost:8000
```

Kiểm tra health:

```powershell
Invoke-RestMethod http://localhost:8000/api/health
```

### 5. Cài dependency frontend và chạy Vite

Mở terminal PowerShell thứ hai:

```powershell
cd frontend
npm install
npm run dev -- --host localhost --port 5173
```

Frontend chạy ở:

```text
http://localhost:5173
```

Trong development, frontend gọi API qua proxy trong `frontend/vite.config.js`, nên thường không cần tạo `frontend/.env`. Chỉ đặt `VITE_API_BASE` nếu bạn cố ý chạy backend ở origin khác proxy mặc định.

## Dùng App Lần Đầu

1. Mở `http://localhost:5173`.
2. Đăng ký tài khoản bằng email/password hoặc đăng nhập OAuth nếu đã cấu hình Google/GitHub.
3. Vào trang Databases.
4. Tạo connection tới database mẫu:

```text
Type: PostgreSQL
Host: localhost
Port: 5433
Database: xau_news
Username: postgres
Password: postgres
Schema: public
```

5. Bấm test connection, lưu connection, rồi activate connection đó.
6. Vào Settings -> Model Providers:
   - Chọn `Direct Providers` nếu bạn dùng key OpenAI/Anthropic/Gemini.
   - Chọn `OpenRouter` nếu bạn muốn dùng một key OpenRouter cho nhiều model.
   - Bật/tắt model trong Model Catalog để quyết định model nào xuất hiện trong Workspace Tweaks.
7. Quay lại workspace và hỏi thử:

```text
How many active employees work in the Engineering department?
```

Nếu app chuyển bạn về `/databases` hoặc API trả `409`, nghĩa là user hiện tại chưa có active connection.

## Tài Khoản Admin

Cách bootstrap admin bằng `.env`:

```env
INITIAL_ADMIN_EMAILS=you@example.com
```

Restart backend, sau đó đăng nhập lại bằng email đó. Biến này chỉ promote user thành admin, không tự hạ quyền khi bạn xóa email khỏi danh sách.

Nếu user đã tồn tại, có thể promote bằng script:

```powershell
uv run python -m scripts.promote_admin you@example.com
```

Kiểm tra user trong metadata DB:

```powershell
docker exec sql-agents-db psql -U postgres -d sql_agents_meta -c "SELECT email, role, is_active FROM app.users;"
```

Trang admin chính:

```text
http://localhost:5173/admin
http://localhost:5173/admin/users
http://localhost:5173/admin/schema
```

## Chạy CLI Agent

Ngoài web app, repo có entrypoint CLI trong `main.py`.

Liệt kê agent profile:

```powershell
uv run python main.py --list-agents
```

Chạy một câu hỏi:

```powershell
uv run python main.py "How many active employees work in the Engineering department?"
```

CLI dùng `POSTGRES_*` trong `.env`, tức là mặc định truy vấn database `xau_news`.

## Build Production Local

Build frontend:

```powershell
cd frontend
npm run build
cd ..
```

Chạy backend sau khi đã có `frontend/dist`:

```powershell
uv run uvicorn src.app:app --host 0.0.0.0 --port 8000
```

Khi `frontend/dist` tồn tại, backend sẽ mount React SPA ở `/`.

## Kiểm Thử

Backend:

```powershell
uv run python -m unittest discover tests
```

Frontend:

```powershell
cd frontend
npm run build
```

## Troubleshooting

### Không kết nối được PostgreSQL

Kiểm tra container và port:

```powershell
docker ps
docker logs sql-agents-db
docker exec sql-agents-db psql -U postgres -d xau_news -c "SELECT 1;"
```

Nếu port `5433` bị chiếm, đổi `POSTGRES_PORT` trong `.env` rồi chạy lại:

```powershell
docker compose up -d postgres
```

### Alembic báo database `sql_agents_meta` không tồn tại

Chạy:

```powershell
uv run python -m scripts.create_meta_db
uv run alembic upgrade head
```

### Login được nhưng không chat được

Thường do chưa active database connection. Vào `/databases`, tạo connection, test, lưu và activate.

### Chat báo lỗi LLM hoặc authentication

Kiểm tra provider mode trong Settings và key tương ứng:

- `direct`: cần key của provider chứa model đang chọn, ví dụ `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` hoặc `GOOGLE_API_KEY`.
- `openrouter`: chỉ dùng `OPENROUTER_API_KEY`; direct provider keys/model sẽ bị disable và backend sẽ reject.

Sau khi sửa `.env`, restart backend. Nếu lưu key trong Settings thì không cần sửa `.env`.

### Cookie/OAuth/session hoạt động bất thường

Giữ URL nhất quán:

```env
APP_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:5173
```

Chạy backend/frontend cũng bằng `localhost`, không dùng xen kẽ `127.0.0.1`.

### Muốn reset dữ liệu dev

Nếu chỉ muốn làm sạch user/session/workspace/connection/memory/dashboard, reset metadata DB `sql_agents_meta`. Không drop database phân tích nếu bạn vẫn cần dữ liệu mẫu.

Quy trình an toàn trong dev:

1. Dừng backend.
2. Drop/recreate `sql_agents_meta`.
3. Chạy `uv run alembic upgrade head`.
4. Login lại và tạo active connection mới.
