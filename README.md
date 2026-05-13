# SQL Agents

SQL Agents là ứng dụng hỏi đáp dữ liệu bằng ngôn ngữ tự nhiên trên cơ sở dữ liệu quan hệ. Người dùng đăng nhập, tạo workspace, kết nối database phân tích, rồi chat để hệ thống đa agent định tuyến câu hỏi tới agent phù hợp: viết SQL, phân tích kết quả, tư vấn schema hoặc brainstorm.

Repo này gồm:

- **Backend**: FastAPI, SQLAlchemy async, Alembic, LangChain + LangGraph (multi-agent orchestration), SSE streaming.
- **Frontend**: React 18 + Vite, React Router, Zustand, TanStack Query, React Flow, i18next (EN/VI).
- **Metadata DB**: PostgreSQL riêng (mặc định `sql_agents_meta`, schema `app`) — lưu user, session, workspace, connection, knowledge, dashboard, threads, audit.
- **User database**: database phân tích do người dùng tự kết nối (PostgreSQL, MySQL hoặc SQLite).
Metadata DB và user database là hai phần tách biệt. Agent chỉ truy vấn user database ở chế độ đọc và bị giới hạn bởi guardrail.

## Tính năng chính

- **Multi-agent orchestrator**: phân loại intent (`sql`, `analysis`, `schema`, `brainstorm`, `chat`) bằng rules + LLM fallback, định tuyến tới đúng agent.
- **4 agent profile** dựa trên LangGraph: `sql_agent_starter` (ReAct viết SQL), `analysis_agent` (phân tích kết quả + 3 tool chuyên dụng `detect_anomalies` / `compare_periods` / `decompose_change`), `schema_advisor_agent` (tư vấn schema), `brainstorm_agent`.
- **Đa LLM provider**: OpenAI, Anthropic Claude, Google Gemini, OpenRouter. Hai chế độ: `direct` (key của từng provider) và `openrouter` (một key cho mọi model).
- **Đa loại database**: PostgreSQL (kèm pgvector), MySQL, SQLite qua adapter chung.
- **Conversation memory**: threads + turns, hỗ trợ câu hỏi theo ngữ cảnh.
- **Knowledge base**: instructions (chỉ thị tùy biến) và SQL pairs (few-shot example) giúp agent học theo phong cách dữ liệu của bạn.
- **Dashboard**: ghim các câu hỏi thành tile, auto refresh.
- **Workspace + RBAC**: tổ chức theo organization → workspace → member với role/permission.
- **Auth**: password + OAuth (Google, GitHub), session cookie, rate limit login.
- **Admin panel**: quản lý user, schema visibility, table preview.
- **Streaming SSE**: agent stream token + tool call về frontend theo thời gian thực.
- **Guardrails**: chặn truy vấn ghi, chặn truy cập metadata DB, scope validation.
- **Observability**: tích hợp LangSmith (optional) cho tracing.

## Yêu cầu

- Python `3.11+`
- `uv`
- Node.js `18+`
- npm
- Docker Desktop (nếu dùng PostgreSQL local bằng `docker compose`)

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

```powershell
Copy-Item .env.example .env
```

Mở `.env` và kiểm tra tối thiểu:

```env
ENVIRONMENT=development
APP_SECRET_KEY=change-me-min-32-chars-random-string
APP_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:5173

POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=sql_agents

METADATA_DB_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/sql_agents_meta

OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
OPENROUTER_API_KEY=
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openrouter:openai/gpt-4o-mini
```

Ghi chú:

- LLM key có thể đặt trong `.env` (mặc định cho mọi user) hoặc trong **Settings → Model Providers** ở từng user.
- Chế độ `direct` cần key của provider tương ứng với model đang chọn (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`).
- Chế độ `openrouter` chỉ cần `OPENROUTER_API_KEY`; backend sẽ từ chối key/model của direct provider khi đang ở mode này.
- Backend vẫn khởi động được nếu thiếu key, nhưng việc chat sẽ lỗi cho tới khi cấu hình xong.
- Dùng nhất quán `localhost` cho cả backend và frontend. Đừng trộn `localhost` và `127.0.0.1` (gây lỗi cookie/OAuth).
- Đổi `APP_SECRET_KEY` thành chuỗi ổn định riêng. Khi key đổi, session và credential đã mã hóa trước đó có thể không đọc lại được.
- OAuth Google/GitHub là tùy chọn — cấu hình `GOOGLE_CLIENT_ID/SECRET`, `GITHUB_CLIENT_ID/SECRET` nếu muốn bật. Xem `docs/setup/oauth-google.md` và `docs/setup/oauth-github.md`.
- LangSmith tracing là tùy chọn — bật bằng `LANGSMITH_TRACING=true` + `LANGSMITH_API_KEY`.

### 2. Khởi động PostgreSQL

```powershell
docker compose up -d postgres
```

Container mặc định:

- Image: `ankane/pgvector:latest`
- Container name: `sql-agents-db`
- Host port: `5433`
- User / password: `postgres` / `postgres`
- Database phân tích mẫu: `sql_agents` (seed từ `scripts/seed/sample_hr.sql`)
- Metadata database: `sql_agents_meta` (tự tạo bởi `scripts/init-db.sh` khi volume mới)

Kiểm tra:

```powershell
docker ps
docker exec sql-agents-db psql -U postgres -d sql_agents -c "SELECT 1;"
```

Nếu volume cũ và Alembic báo thiếu metadata database, tạo thủ công bằng script ở bước sau.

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

Backend API ở `http://localhost:8000`. Kiểm tra health:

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

Frontend ở `http://localhost:5173`. Trong development, frontend gọi API qua proxy trong `frontend/vite.config.js`, nên thường không cần `frontend/.env`. Chỉ đặt `VITE_API_BASE` nếu chạy backend ở origin khác.

## Dùng App Lần Đầu

1. Mở `http://localhost:5173`.
2. Đăng ký bằng email/password hoặc đăng nhập OAuth (nếu đã cấu hình Google/GitHub).
3. Vào trang **Databases** và tạo connection tới database mẫu:

   ```text
   Type:     PostgreSQL
   Host:     localhost
   Port:     5433
   Database: sql_agents
   Username: postgres
   Password: postgres
   Schema:   public
   ```

4. Test connection → Save → **Activate** connection đó.
5. Vào **Settings → Model Providers**:
   - Chọn `Direct Providers` nếu dùng key OpenAI/Anthropic/Gemini riêng.
   - Chọn `OpenRouter` nếu muốn dùng một key cho nhiều model.
   - Bật/tắt model trong **Model Catalog** để chọn model nào sẽ xuất hiện trong workspace.
6. (Tuỳ chọn) Vào **Knowledge** để thêm instruction hoặc SQL pair làm few-shot ví dụ.
7. Vào workspace và thử:

   ```text
   How many active employees work in the Engineering department?
   ```

   Hoặc một câu phân tích:

   ```text
   Phân tích doanh thu theo tháng và chỉ ra xu hướng bất thường.
   ```

Nếu app chuyển bạn về `/databases` hoặc API trả `409`, nghĩa là user hiện tại chưa có active connection.

## Tài Khoản Admin

Bootstrap admin bằng `.env`:

```env
INITIAL_ADMIN_EMAILS=you@example.com,other@example.com
```

Restart backend rồi đăng nhập lại bằng email đó. Biến này chỉ promote, không tự hạ quyền khi xóa email khỏi danh sách.

Promote user đã tồn tại bằng script:

```powershell
uv run python -m scripts.promote_admin you@example.com
```

Kiểm tra trong metadata DB:

```powershell
docker exec sql-agents-db psql -U postgres -d sql_agents_meta -c "SELECT email, role, is_active FROM app.users;"
```

Trang admin:

```text
http://localhost:5173/admin
http://localhost:5173/admin/users
http://localhost:5173/admin/schema
```

## Chạy CLI Agent

Repo có entrypoint CLI ở `main.py` để chạy nhanh một câu hỏi qua một agent profile, không cần web UI.

Liệt kê agent profile:

```powershell
uv run python main.py --list-agents
```

Chạy một câu hỏi (mặc định dùng `sql_agent_starter`):

```powershell
uv run python main.py "How many active employees work in the Engineering department?"
```

Chỉ định agent + model:

```powershell
uv run python main.py --agent sql_agent_starter --model gpt-4o-mini "Top 5 sản phẩm bán chạy quý này?"
```

CLI dùng biến `POSTGRES_*` trong `.env` (mặc định database `sql_agents`), không qua workspace/connection của web UI.

## Benchmark

Repo có **2 loại benchmark** đo 2 khía cạnh khác nhau của chất lượng:

### Loại A — Output-correctness (Spider 1.0 + BIRD MINIDEV)

Đo "agent có sinh SQL ra đúng kết quả không?" — execution accuracy là metric chính.

- `scripts/benchmark/convert_spider.py` / `convert_bird.py` — import dataset vào Postgres (BIRD có docker fallback).
- `scripts/benchmark/datasets.py` — `BenchmarkDataset` ABC + Spider/BIRD adapters, có `allowed_tables` filter và evidence injection.
- `scripts/benchmark/run.py` / `run_experiment.py` — runner cho 1 db_id hoặc theo manifest TOML.
- `scripts/benchmark/evaluate.py` — execution accuracy + latency P95 + token tracking.
- `scripts/benchmark/error_analysis.py` — heuristic classifier + retry recovery/loss mining.
- `scripts/benchmark/comparison_report.py` — auto-update bảng so sánh `COMPARISON.md`.

Hệ thống: `baseline_v1` (single LLM zero-shot), `sql_agent_starter` (ReAct), `sql_agent_with_retry` (ReAct + outer self-correction loop).

```powershell
# Smoke 5 questions
uv run python -m scripts.benchmark.run --db-id concert_singer --limit 5

# Full ablation Spider
uv run python -m scripts.benchmark.run_experiment `
  --manifest scripts/benchmark/experiments/spider_retry_ablation.toml

# Error analysis sau ablation
uv run python -m scripts.benchmark.error_analysis `
  benchmark_results/experiments/<run>/runs/*.jsonl --out reports/analysis.md
```

### Loại B — Process-correctness (Compound analytical task)

Đo "agent có chọn đúng tool chuyên dụng cho compound analytical task không?" — routing accuracy là metric chính.

- `scripts/benchmark/analysis_questions.py` — 14 câu tiếng Việt trên BIRD `financial` (5 anomaly + 4 period + 3 decompose + 2 negative case), mỗi câu có `expected_tool` ground truth.
- `scripts/manual_test_analysis.py` — runner hỗ trợ 3-condition ablation (`tools_off` / `tools_on` / `tools_on_few_shot`).

```powershell
# Headline experiment 14 câu × 3-condition ablation
uv run python -m scripts.manual_test_analysis --dataset bird_financial --ablation `
  --save reports/analysis_bird_financial_ablation.json
```

Báo cáo chi tiết: [reports/analysis_compound_task_report.md](reports/analysis_compound_task_report.md).

### Tài liệu liên quan

- Setup download/convert: [docs/BENCHMARK_SETUP.md](docs/BENCHMARK_SETUP.md)
- Checklist khoá luận: [docs/THESIS_CHECKLIST.md](docs/THESIS_CHECKLIST.md)
- Luồng benchmark chi tiết (Loại A + B): [scripts/benchmark/FLOW.md](scripts/benchmark/FLOW.md)
- Hệ thống có sẵn: [scripts/benchmark/SYSTEMS.md](scripts/benchmark/SYSTEMS.md)
- LangSmith tracing: bật `LANGSMITH_TRACING=true` + set `LANGSMITH_API_KEY` + `LANGSMITH_BENCHMARK_PROJECT`. Trace tự upload với rich metadata cho cả 2 loại benchmark.

## Build Production Local

Build frontend:

```powershell
cd frontend
npm run build
cd ..
```

Chạy backend (đã có `frontend/dist`):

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

Kiểm tra migration:

```powershell
uv run alembic upgrade head
```

## Cấu Trúc Repo

```
src/
├── app.py                    # FastAPI entrypoint
├── routers/                  # API routers
│   ├── api.py                # /api/query, /api/route, /api/agents (SSE)
│   ├── threads.py            # /api/threads (conversation memory)
│   ├── connections.py        # /api/connections (user DB)
│   ├── knowledge.py          # /api/knowledge (instructions, SQL pairs)
│   ├── dashboard.py          # /api/dashboard (pinned tiles)
│   ├── model_providers.py    # /api/model-providers
│   ├── workspaces.py         # /api/workspaces
│   └── admin_schema.py       # /api/admin/schema
├── services/                 # Business logic
│   ├── orchestrator.py       # Intent classifier
│   ├── memory/               # Conversation history
│   ├── guardrails/           # Scope validation
│   ├── knowledge.py
│   ├── workspaces.py
│   └── model_providers.py
├── auth/                     # Auth + ORM models
│   ├── models.py             # SQLAlchemy models (app schema)
│   ├── router.py             # /auth/* (password + OAuth)
│   ├── admin_router.py
│   ├── oauth.py              # Google + GitHub
│   └── deps.py               # Permission dependencies
├── adapters/
│   ├── database/             # postgres / mysql / sqlite
│   └── llms/                 # openai / openrouter / langchain wrappers
├── pipelines/agents/         # LangGraph agents
│   ├── nodes/                # sql_agent / analysis / schema_advisor / brainstorm
│   ├── prompts/
│   ├── tools/                # execute_sql, get_schema
│   ├── profiles.py
│   └── registry.py
├── core/                     # config, logger, observability
└── domains/                  # Pydantic data contracts

frontend/src/
├── routes/                   # HomePage, WorkspacePage, DatabasesPage, SettingsPage, AdminPage, ...
├── api/                      # HTTP clients (agents.js, auth.js, connections.js, ...)
├── store/                    # Zustand stores
├── components/
├── hooks/
├── i18n/locales/             # en.json, vi.json
└── utils/

scripts/
├── create_meta_db.py         # Bootstrap metadata DB
├── promote_admin.py          # CLI promote admin
├── init-db.sh                # Docker init hook
├── seed/sample_hr.sql        # Seed HR data
└── benchmark/                # BIRD/Spider benchmark pipeline

src/alembic/versions/         # Migration history (0001 → 0009)
tests/                        # Unit + integration tests
```

## Troubleshooting

### Không kết nối được PostgreSQL

```powershell
docker ps
docker logs sql-agents-db
docker exec sql-agents-db psql -U postgres -d sql_agents -c "SELECT 1;"
```

Nếu port `5433` bị chiếm, đổi `POSTGRES_PORT` trong `.env` rồi chạy lại `docker compose up -d postgres`.

### Alembic báo database `sql_agents_meta` không tồn tại

```powershell
uv run python -m scripts.create_meta_db
uv run alembic upgrade head
```

### Login được nhưng không chat được (HTTP 409)

Chưa có active database connection. Vào `/databases`, tạo connection, test, save và activate.

### Chat báo lỗi LLM hoặc authentication

Kiểm tra provider mode trong **Settings → Model Providers** và key tương ứng:

- `direct`: cần key của provider chứa model đang chọn (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`).
- `openrouter`: chỉ cần `OPENROUTER_API_KEY`; backend sẽ reject key/model của direct provider trong runtime.

Sau khi sửa `.env`, restart backend. Nếu lưu key trong Settings UI thì không cần sửa `.env`.

### OAuth báo `mismatching_state`

Đang trộn `localhost` và `127.0.0.1`. Dùng một host duy nhất cho cả `APP_BASE_URL`, `FRONTEND_BASE_URL`, backend và frontend.

```env
APP_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:5173
```

### Cookie/session bất thường

Cùng nguyên nhân với mismatch host. Ngoài ra, đảm bảo `APP_SECRET_KEY` không thay đổi giữa các lần restart trong dev.

### HTTP 401

Chưa login hoặc cookie session không đúng host. Kiểm tra `SESSION_COOKIE_NAME` (mặc định `sa_session`) và `SESSION_COOKIE_SECURE=false` trong dev (HTTPS only nếu `true`).

### HTTP 500 sau memory insert

Kiểm tra ID length, transaction rollback và async SQLAlchemy. Memory dùng repository ở `src/services/memory/repository.py`, không dùng raw psycopg sync.

### Muốn reset dữ liệu dev

Chỉ reset metadata DB `sql_agents_meta`, không drop database phân tích nếu vẫn cần dữ liệu mẫu:

1. Dừng backend.
2. Drop / recreate `sql_agents_meta`.
3. `uv run alembic upgrade head`
4. Login lại và tạo active connection mới.
