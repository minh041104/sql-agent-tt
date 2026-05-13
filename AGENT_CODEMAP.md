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

- `src/pipelines/agents/`: khai báo agent profile và builder.
- `src/pipelines/agents/prompts/`: system prompt theo từng agent.
- `src/pipelines/agents/tools/`: tool đọc schema, chạy SQL, phân tích kết quả.
- `src/pipelines/agents/nodes/`: node/helper cho pipeline agent.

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
