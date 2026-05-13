# Bản đồ code cho hệ thống agent

Tài liệu này giúp đọc nhanh phần agent trong repo.

## Entry point API

- `src/routers/api.py`: endpoint `/api/query`, `/api/agents/{name}`, `/api/route`, `/api/schema`, `/api/tables/preview`.
- `src/routers/streaming.py`: chuẩn hóa event SSE, strip SQL khỏi message hiển thị, emit tool/result/done/error.
- `frontend/src/api/agents.js`: client SSE bằng `@microsoft/fetch-event-source`.
- `frontend/src/components/ChatPanel.jsx`: UI chat, composer, live status, stop/reuse/copy/save/pin.

## Orchestrator

- `src/services/orchestrator.py`: phân loại intent bằng rules trước, LLM fallback sau.
- Intent hỗ trợ: `chat`, `sql`, `analysis`, `schema`, `brainstorm`.
- Intent `chat` được trả lời trực tiếp bởi orchestrator, không cần gọi specialist agent.

## Agent profiles

- `src/pipelines/agents/profiles.py`: khai báo profile (name, description, prompt, model, temperature).
- `src/pipelines/agents/registry.py`: factory `build_agent_by_name(name)` map name → builder.
- `src/pipelines/agents/prompts/`: system prompt theo từng agent.
- `src/pipelines/agents/tools/`:
  - `sql_tools` (`get_schema`, `execute_sql`) — schema introspection + read-only SQL.
  - `chart_tools` (`make_chart`) — render fenced ```chart``` block cho UI.
  - `analysis_tools` (`detect_anomalies`, `compare_periods`, `decompose_change`) — deterministic SQL templates cho 3 pattern phân tích phổ biến (zscore/IQR outlier, MoM/YoY delta, contribution decomposition). Tất cả identifier validate qua regex `^[A-Za-z_][A-Za-z0-9_]*$`, agg/period/method qua allow-list, không đi qua guardrails (template cố định, read-only).
- `src/pipelines/agents/nodes/`: builder cho từng agent.
  - `sql_agent.py` — ReAct SQL agent (baseline scaffold).
  - `sql_agent_with_retry.py` — wrap `sql_agent` trong outer LangGraph self-correction loop (state: `messages`/`retry_count`/`error_history`; max 3 retries; explicit reminder prompt sau mỗi lỗi `execute_sql`). Dùng cho ablation đo đóng góp của L3 outer retry.
  - `analysis_agent.py` — ReAct với SQL + chart + analysis_tools. Hai flag ablation:
    - `enable_analysis_tools=False` → giả lập "analysis-without-specialized-tools" baseline (chỉ get_schema/execute_sql/make_chart).
    - `enable_few_shot=True` → append `ANALYSIS_FEW_SHOT_BLOCK` (7 ví dụ trên schema `sql_agents`) vào prompt. Dùng cho ablation đo đóng góp của few-shot routing.
  - `schema_advisor_agent.py`, `brainstorm_agent.py` — specialist khác.

## Prompts

- `src/pipelines/agents/prompts/starter.py` — `STARTER_SYSTEM_PROMPT` cho `sql_agent`.
- `src/pipelines/agents/prompts/analysis.py` — `ANALYSIS_SYSTEM_PROMPT` (main) + `ANALYSIS_FEW_SHOT_BLOCK` (7 ví dụ tool-routing trên schema `sql_agents`, KHÔNG dùng schema BIRD financial để tránh leak). Inject qua `build_analysis_agent(enable_few_shot=True)`.
- `src/pipelines/agents/prompts/{orchestrator, schema_advisor, brainstorm, sql}.py` — prompts cho specialist khác.

## Observability (LangSmith tracing)

- `src/core/observability.py` — `langsmith_trace` context manager + `build_runnable_config` helper + `flush_observability` finalizer.
- Env: `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT` (app), `LANGSMITH_BENCHMARK_PROJECT` (benchmark).
- Wired vào:
  - `main.py` (FastAPI app runtime).
  - `scripts/benchmark/run.py` (Spider/BIRD harness, per-system rich metadata).
  - `scripts/manual_test_analysis.py` (compound task benchmark, per-question tags `qid:N`, `condition:X`, `expected_tool:Y`).

## Database adapter

- `src/adapters/database/base.py`: interface chung.
- `src/adapters/database/postgres.py`: Postgres client, pool, introspection, read-only execute.
- `src/adapters/database/mysql.py`: MySQL client.
- `src/adapters/database/schema_introspector.py`: lấy table, column, foreign key, row count.

## Guardrail

- `src/services/guardrails/manager.py`: kiểm tra input, scope, routing, SQL tool input/output, memory item.
- `src/services/guardrails/audit.py`: ghi non-allow decision vào `app.audit_events`.
- Non-admin không được truy vấn metadata DB bằng SQL agent.

## Memory

- `src/services/memory/manager.py`: chuẩn bị context, ghi turn, ghi episode, extract memory sau response.
- `src/services/memory/repository.py`: SQLAlchemy async repository cho `app.conversation_*`, `app.memory_*`, `app.agent_runs`, `app.tool_calls`.

## Frontend agent UX

- `ChatPanel.jsx`: nhận SSE event và map sang phase `routing`, `thinking`, `using_tool`, `showing_result`, `done`, `error`, `cancelled`.
- `ResultsPanel`: nhận result cuối cùng để xem bảng và SQL.
- `SchemaPanel` và `DataModelingCanvas`: xem schema user database.
- `AdminSchemaPage`: xem schema nội bộ metadata DB.
