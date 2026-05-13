# Benchmark SQL Agents

Thư mục `scripts/benchmark` chứa công cụ chạy benchmark cho hệ thống SQL Agents.

Hai loại benchmark khác nhau cùng tồn tại trong repo:

| Loại | Mục đích | Metric chính | Vị trí |
|---|---|---|---|
| **A. Output-correctness** (Spider/BIRD chuẩn) | "Agent có sinh SQL đúng kết quả không?" | Execution Accuracy (EX) | `run.py` + `run_experiment.py` (folder này) |
| **B. Process-correctness** (compound analytical task) | "Agent có chọn đúng tool chuyên dụng cho phân tích không?" | Routing Accuracy | `scripts/manual_test_analysis.py` + `analysis_questions.py` (folder này) |

Hai loại đo HAI khía cạnh khác nhau của chất lượng — thesis cần cả hai để defend cả "sinh truy vấn SQL" và "phân tích dữ liệu" trong tên đề tài.

## File chính

### Loại A — Spider/BIRD output-correctness benchmark

- `run.py` — entrypoint chạy benchmark trên một db_id (Spider hoặc BIRD).
- `run_experiment.py` — chạy experiment theo manifest TOML, tổng hợp summary.
- `experiment_manifest.py` — parse và validate manifest.
- `datasets.py` — `BenchmarkDataset` ABC + `SpiderDataset` + `BirdDataset`. Add adapter mới ở đây.
- `systems.py` — registry các hệ thống (auto-include mọi agent profile).
- `evaluate.py` — tính execution accuracy, latency, token, render summary.
- `comparison_report.py` — auto-update `COMPARISON.md` sau mỗi run.
- `error_analysis.py` — heuristic classifier + retry recovery/loss mining từ JSONL.
- `convert_spider.py` — Spider SQLite → Postgres (qua pgloader Docker).
- `convert_bird.py` — BIRD MINIDEV PostgreSQL dump → Postgres (auto-fallback `docker exec` khi thiếu local psql).

### Loại B — Compound analytical task benchmark

- `analysis_questions.py` — bộ 14 câu tiếng Việt trên BIRD `financial` (5 anomaly + 4 period + 3 decompose + 2 negative case), mỗi câu có `expected_tool` ground truth.
- `../manual_test_analysis.py` (root scripts) — runner cho compound benchmark; hỗ trợ `--ablation` 3 condition (tools_off / tools_on / tools_on_few_shot), `--compare` 2 condition, hoặc single condition. Output JSON structured + console summary.
- Output: `reports/analysis_compound_task_report.md` (báo cáo đầy đủ cho thesis chương 5), `reports/analysis_bird_financial_ablation.json` (raw data).

## Manifest experiments

```text
scripts/benchmark/experiments/
  spider_smoke.toml             # 1 DB × 5 questions — quick sanity
  spider_multi_db.toml          # 2 DBs × 20 questions
  spider_retry_ablation.toml    # 3 DBs × ~50 questions × 3 systems (baseline / starter / retry)
  bird_smoke.toml               # 3 schemas × ~50 questions × 3 systems
```

## Quy trình benchmark

1. Download Spider + BIRD theo [docs/BENCHMARK_SETUP.md](../../docs/BENCHMARK_SETUP.md).
2. Convert dataset sang Postgres (`convert_spider.py` cho mỗi Spider DB; `convert_bird.py` 1 lần cho toàn bộ BIRD).
3. Chọn manifest TOML phù hợp.
4. Chạy `run_experiment.py`.
5. Đọc `summary.md` + `summary.json` trong `benchmark_results/experiments/<run>/`.
6. (Tuỳ chọn) Chạy `error_analysis.py` trên JSONL để phân loại lỗi.

## Ví dụ chạy

### Loại A — Spider/BIRD

```bash
# Smoke 1 db (Spider)
uv run python -m scripts.benchmark.run --db-id concert_singer --limit 5

# Smoke BIRD (BIRD = schema trong DB bird_minidev)
uv run python -m scripts.benchmark.run --dataset bird --db-id formula_1 --limit 5

# Manifest-driven (recommended cho benchmark thật)
uv run python -m scripts.benchmark.run_experiment \
  --manifest scripts/benchmark/experiments/spider_retry_ablation.toml

# Liệt kê manifests / systems
uv run python -m scripts.benchmark.run_experiment --list-manifests
uv run python -m scripts.benchmark.run --list-systems

# Error analysis sau khi có JSONL
uv run python -m scripts.benchmark.error_analysis \
  benchmark_results/experiments/<run>/runs/*.jsonl \
  --out reports/error_analysis.md
```

### Loại B — Compound analytical task

```bash
# Smoke 1 câu trên dataset sql_agents
uv run python -m scripts.manual_test_analysis --questions 1

# Headline experiment 14 câu BIRD financial × 3-condition ablation
uv run python -m scripts.manual_test_analysis --dataset bird_financial --ablation \
  --save reports/analysis_bird_financial_ablation.json

# 2-condition compare (tools_on vs tools_off)
uv run python -m scripts.manual_test_analysis --dataset bird_financial --compare

# Single condition with few-shot
uv run python -m scripts.manual_test_analysis --dataset bird_financial --few-shot
```

## Hệ thống có sẵn

### Cho Loại A (Spider/BIRD)

- `baseline_v1` — single-LLM zero-shot (schema markdown trong prompt, không tool).
- `sql_agent_starter` — ReAct agent với `get_schema` + `execute_sql`.
- `sql_agent_with_retry` — starter wrap trong outer LangGraph self-correction loop (max 3 retries).
- `analysis_agent`, `schema_advisor_agent`, `brainstorm_agent` — auto-included nhưng ít dùng cho NL2SQL benchmark.

### Cho Loại B (compound task)

`analysis_agent` chạy ở 3 cấu hình ablation, control bởi 2 flag trong `build_analysis_agent()`:

| Cấu hình | `enable_analysis_tools` | `enable_few_shot` | Tools agent có |
|---|---|---|---|
| `tools_off` | False | False | get_schema, execute_sql, make_chart |
| `tools_on` | True | False | + detect_anomalies, compare_periods, decompose_change |
| `tools_on_few_shot` | True | True | + 7 ví dụ tool-routing trong system prompt |

## Lưu ý

- Benchmark gọi LLM nên cần API key. Chạy 145 + 112 questions × 3 systems tốn ~$1-2 với gpt-4o-mini-class.
- Kết quả nên lưu manifest + commit SHA để tái lập.
- Đặt `SQL_AGENT_TEMPERATURE=0.0` cho reproducible (default 0.1 có noise).
- Pin model có version: `gpt-5.4-mini-2026-03-17` thay vì alias `gpt-5.4-mini`.

## Tài liệu liên quan

- [docs/BENCHMARK_SETUP.md](../../docs/BENCHMARK_SETUP.md) — setup full (download, convert, env).
- [FLOW.md](FLOW.md) — luồng chạy benchmark.
- [SYSTEMS.md](SYSTEMS.md) — định nghĩa system + adapter pattern.
- [COMPARISON.md](COMPARISON.md) — bảng so sánh tổng hợp (auto-updated).
- [docs/THESIS_CHECKLIST.md](../../docs/THESIS_CHECKLIST.md) — checklist khoá luận theo phase.
