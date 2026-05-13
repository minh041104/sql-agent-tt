# Luồng chạy benchmark

Tài liệu này mô tả luồng dữ liệu từ dataset đầu vào tới báo cáo benchmark.

Repo có **2 loại benchmark luồng khác nhau**:

- **Loại A — Output-correctness** (Spider/BIRD chuẩn): đo execution accuracy của SQL output
- **Loại B — Process-correctness** (compound analytical task): đo tool routing accuracy

Cả hai cùng dùng infrastructure chung (PostgresClient, observability, JSONL output) nhưng có dataset format và metric khác nhau.

## Luồng A — Spider/BIRD output-correctness

```text
Dataset gốc (Spider zip / BIRD dump)
  -> converter (convert_spider.py / convert_bird.py)
  -> Postgres database (spider_<id> hoặc bird_minidev)
  -> experiment manifest (TOML)
  -> run_experiment.py
  -> BenchmarkDataset adapter (Spider / BIRD)
  -> for each system × question: run_system → finalize_outcome
  -> JSONL records
  -> evaluate.aggregate → summary.md/json
  -> comparison_report → COMPARISON.md (auto-update)
  -> (tuỳ chọn) error_analysis.py → markdown report
```

## Luồng B — Compound analytical task (process-correctness)

```text
Dataset hand-crafted (analysis_questions.py: 14 câu VN trên BIRD financial)
  -> mỗi câu có expected_tool ground truth + target_table
  -> manual_test_analysis.py
  -> build_client_for_dataset(dataset='bird_financial')  (PostgresClient → bird_minidev)
  -> for each condition × question:
       - build_analysis_agent(enable_analysis_tools=?, enable_few_shot=?)
       - agent.invoke({"messages": [HumanMessage(question)]})
       - extract tool_calls từ messages
       - check expected_tool ∈ tool_calls (hoặc negative case: KHÔNG có specialized tool)
  -> ConditionResult per condition (routing_correct, tools_called, final_answer, latency)
  -> print_condition_summary + print_compare_table_n
  -> JSON output (reports/analysis_bird_financial_*.json)
  -> Markdown report thủ công (reports/analysis_compound_task_report.md)
```

Khác biệt chính so với Luồng A:
- **Không có gold SQL** — chỉ có `expected_tool`. Không cần chạy gold để so kết quả.
- **System variants** = config flags của 1 agent (`enable_analysis_tools`, `enable_few_shot`), không phải agent profiles trong registry.
- **Không có manifest TOML** — dataset hardcoded trong `analysis_questions.py` vì nhỏ (14 câu).
- **Output không vào COMPARISON.md** — báo cáo riêng `reports/analysis_compound_task_report.md`.

Phần dưới đây áp dụng cho **Luồng A**.

## Bước 1 — Chuẩn bị dataset

Spider (1.0): tải qua `gdown`, giải nén vào `data/spider/`. Mỗi DB là một `.sqlite` riêng trong `database/<db_id>/`.

BIRD MINIDEV: tải qua `gdown`, giải nén vào `data/minidev/`. Có 3 dialect: SQLite, MySQL, PostgreSQL. Ta dùng **PostgreSQL** dump (`MINIDEV_postgresql/BIRD_dev.sql`) — tất cả 11 BIRD DBs đẩy vào schema `public` của 1 Postgres database `bird_minidev`.

Xem [docs/BENCHMARK_SETUP.md](../../docs/BENCHMARK_SETUP.md) cho hướng dẫn download chi tiết.

## Bước 2 — Convert sang Postgres

- `convert_spider.py --db-id <id>`: dùng pgloader trong Docker, tạo Postgres DB `spider_<id>`. Schema mặc định `public`.
- `convert_bird.py`: dùng `psql` (auto fallback `docker exec` nếu host thiếu psql), import dump vào `bird_minidev`. Pre-create role `xiaolongli` để `ALTER OWNER TO` trong dump không fail.

Idempotent: cả 2 hỗ trợ `--overwrite` để re-run từ đầu.

## Bước 3 — Cấu hình experiment

Manifest TOML mô tả:

- `name`, `description`, `results_dir`, `baseline`, `update_comparison`.
- `systems = [...]`: danh sách system name từ `systems.py`.
- `[[datasets]]`: mỗi entry có `kind` (`spider`/`bird`), `db_id`, `limit`, optional `spider_root`/`bird_root`.

Ví dụ:

```toml
name = "spider_retry_ablation"
systems = ["baseline_v1", "sql_agent_starter", "sql_agent_with_retry"]

[[datasets]]
kind = "spider"
db_id = "concert_singer"
limit = 50
```

## Bước 4 — Chạy system

Runner (`run.py:run_benchmark`):

1. Build `BenchmarkDataset` adapter qua `build_dataset(spec)`.
2. Tạo `PostgresClient` qua `dataset.make_client(db_id)`.
   - Spider: `dbname=spider_<id>`, schema `public`.
   - BIRD: `dbname=bird_minidev`, schema `public` (tất cả BIRD DBs nằm trong public).
3. Introspect schema, **filter bằng `dataset.allowed_tables(db_id)`** nếu có (BIRD: chỉ giữ các tables trong `dev_tables.json` của db_id).
4. Load questions: `dataset.load_questions(db_id, limit)` → `list[QuestionSpec]`.
5. Render question: `dataset.render_question(q)` (BIRD: append `evidence` thành "Hint:").
6. Với mỗi question, chạy mỗi system:
   - `agent` kind: `run_agent_system` → invoke LangGraph agent với `(user, question)`.
   - `baseline` kind: `run_baseline_system` → ChatOpenAI một call, schema markdown đã filter.
7. `finalize_outcome`: chạy predicted SQL + gold SQL trên cùng client, so kết quả qua `execution_match`.

## Bước 5 — Đánh giá

`evaluate.aggregate(jsonl_paths)` tính:

- `execution_accuracy`: kết quả thực thi khớp gold (order-sensitive khi gold có ORDER BY).
- `errors`: SQL chạy ra exception.
- `latency` avg + P95.
- `input/output tokens` avg.
- `tool_calls` avg.
- Per-DB breakdown.
- Liệt kê broken gold (gold SQL không chạy được trên Postgres) → bị exclude khỏi accuracy denominator.
- Liệt kê 15 mismatches (câu có ít nhất 1 system sai) — useful cho debug nhanh.

## Bước 6 — Báo cáo

- `comparison_report.update_comparison_report(jsonl)` inject bảng quantitative vào `COMPARISON.md` section `## 2.` (auto-fallback append nếu anchor không tìm thấy).
- `run_experiment.py` ghi `summary.md` + `summary.json` cho mỗi experiment vào `benchmark_results/experiments/<name>_<ts>/`.

## Bước 7 — Phân tích lỗi (tuỳ chọn)

`error_analysis.py` đọc JSONL, heuristic-bucket failures (`schema_linking`, `join_mismatch`, `aggregation_mismatch`, `empty_result`, `partial_overlap`, `semantic_other`, `type_mismatch`, ...) và mine retry recoveries/losses. Output markdown với side-by-side gold/predicted SQL cho từng case.

## Lưu ý tái lập

- Ghi commit hash trước khi chạy (ghi vào `description` của manifest).
- Pin `OPENAI_MODEL=<model>-<date>` (KHÔNG dùng alias `gpt-4o-mini`).
- Đặt `SQL_AGENT_TEMPERATURE=0.0` cho deterministic (vẫn còn LLM noise ±2-3pp).
- Mỗi setting nên chạy ≥ 2 lần để có std dev.
- LangSmith tracing: `LANGSMITH_BENCHMARK_PROJECT=khoaluan-benchmark` để tách trace với app.
- Spider gold preprocessing rewrites SQLite-style `"..."` literals → `'...'` (handle qualified identifier `T1."col"` đúng). BIRD gold đã PostgreSQL-flavored, identity transform.
