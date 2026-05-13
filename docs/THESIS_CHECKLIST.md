# Checklist khoá luận — SQL Agents

Đề tài: **Xây dựng hệ thống Agentic AI hỗ trợ sinh truy vấn SQL và phân tích dữ liệu**

Checklist này chia theo phase. Mỗi item có deliverable rõ ràng để biết khi nào "xong". Tick từng ô khi hoàn thành.

---

## PHASE 1 — Engineering: Hoàn thiện tính "Agentic" (2–3 tuần)

### 1.1 Self-correction loop cho SQL Agent (P0)

- [x] Tạo file mới `src/pipelines/agents/nodes/sql_agent_with_retry.py` (giữ `sql_agent.py` cũ làm baseline)
- [x] Định nghĩa state schema mở rộng có `error_history: list[str]`, `retry_count: int`, `max_retries: int = 3`
- [x] Thêm node `validate_sql_execution`: bắt exception từ `execute_sql`, lưu error message
- [x] Thêm conditional edge: nếu lỗi và `retry_count < max_retries` → quay lại sql_agent với prompt đính kèm error
- [x] Sửa prompt để khi có error, agent biết: "Câu SQL trước báo lỗi `{error}`, hãy phân tích và viết lại"
- [x] Thêm structured logging: log mỗi retry với question_id, attempt, error
- [x] Tạo agent profile mới `sql_agent_with_retry` trong `profiles.py`
- [x] Viết unit test trong `tests/pipelines/test_sql_retry.py`: mock `execute_sql` báo lỗi, verify retry hoạt động (12/12 pass)
- [x] Test thủ công với 5 câu hỏi chắc chắn lỗi (cột không tồn tại, sai syntax) → agent fix được — `scripts/manual_test_retry.py --stress-mode`: 5/5 retry triggered, 5/5 recovered (Q4 cần 2 retries)

### 1.2 Planning step cho câu hỏi phức tạp (P1)

- [ ] Tạo `src/pipelines/agents/nodes/planner.py`
- [ ] Prompt planner: nhận câu hỏi, output JSON `{steps: [{description, type: "sql"|"analysis"}]}`
- [ ] Logic: nếu câu hỏi "đơn giản" (heuristic: < 20 từ, không có "so sánh"/"phân tích"/"và") → skip planner
- [ ] Wire planner vào graph trước sql_agent/analysis_agent
- [ ] Test với 3 câu phức tạp: "phân tích doanh thu Q1 và so sánh với Q4 năm trước, tìm sản phẩm bất thường"

### 1.3 Analysis nâng cao (P1)

Đã chọn cách tiếp cận **bộ 3 specialized SQL-template tool** thay vì pure-Python helper, vì các tool này tự lo aggregation ở DB (ít token hơn, output có SQL kèm theo để user audit).

- [x] Tách `src/pipelines/agents/tools/analysis_tools.py` — 3 tool deterministic, identifier validate qua regex + allow-list cho agg/period/method, không đi qua guardrails (template cố định, read-only by construction):
  - [x] `detect_anomalies(table, numeric_col, dim_col?, method=zscore|iqr, threshold, agg, top_n)` — outlier theo zscore (mean/stddev) hoặc IQR (Q1/Q3 fence). Hỗ trợ cả raw rows lẫn aggregated-by-dim.
  - [x] `compare_periods(table, time_col, metric_col, period, agg, lag, dim_col?, top_n)` — MoM/QoQ/YoY delta + tự tính `Δ%`, có path breakdown theo dimension qua FULL OUTER JOIN.
  - [x] `decompose_change(table, dim_col, metric_col, time_col, period, agg, top_n)` — top contributors theo `|delta|` giữa 2 bucket gần nhất, kèm `contribution_pct`.
- [x] Update `ANALYSIS_SYSTEM_PROMPT` với bảng "khi nào dùng tool nào" theo trigger keyword (bất thường/outlier → detect_anomalies, so với tháng/quý/năm trước → compare_periods, vì sao/đóng góp lớn nhất → decompose_change).
- [x] Wire vào `build_analysis_agent()` qua `enable_analysis_tools=True` (default); flag `False` cho ablation baseline analysis-without-tools.
- [x] 33 unit test trong `tests/pipelines/test_analysis_tools.py` cover SQL template shape + identifier injection + tool wrapper validation + Δ summary helper.
- [x] Manual smoke `scripts/manual_test_analysis.py` với 5 câu hỏi tiếng Việt, mỗi câu target 1 tool, in tools_called + expected_tool_used cho từng câu (chế độ `--disable-analysis-tools` để chạy ablation).
- [x] **Mở rộng dataset thí nghiệm**: `scripts/benchmark/analysis_questions.py` với 14 câu hỏi tiếng Việt trên BIRD MINIDEV `financial` (schema banking Czech 1993-1998, 1.05M rows, 4500 accounts, schema xa lạ với hệ thống → test generalization). Phân loại: 5 anomaly + 4 period + 3 decompose + 2 negative case.
- [x] **Refactor `manual_test_analysis.py`**: thêm `--dataset bird_financial`, `--compare` (chạy đồng thời tools_on + tools_off + bảng so sánh), `--save` JSON output structured.
- [x] **Chạy headline experiment** 14 câu × 2 condition trên BIRD financial → kết quả: **routing_accuracy +50.0pp** (tools_on 64.3% vs tools_off 14.3%), specialized_tool_usage +50.0pp, final_answer_rate cả hai 100%, latency trade-off +10s. Per category: anomaly 60%, period 50%, decompose 67%, negative case 100% (no over-routing). Source: [reports/analysis_compound_task_report.md](../reports/analysis_compound_task_report.md), [reports/analysis_bird_financial.json](../reports/analysis_bird_financial.json).
- [x] **Ablation 2 — Few-shot tool routing**: 7 ví dụ trên schema `sql_agents` (KHÔNG leak BIRD financial), inject qua flag `enable_few_shot`. 3-condition ablation 14 câu BIRD financial: tools_off 14.3% → tools_on 57.1% (+42.9pp) → tools_on_few_shot **71.4%** (+57.1pp tổng, +14.3pp do few-shot). Pareto improvement (0 regression), latency thấp hơn 0.18s. Source: [reports/analysis_bird_financial_ablation.json](../reports/analysis_bird_financial_ablation.json).
- [x] **LangSmith tracing**: wired vào `manual_test_analysis.py` với rich metadata (qid, condition, expected_tool, target_table). 28+42 traces upload thành công lên project `thesis_benchmark`. Có waterfall sequence cho diagram chương 4.

### 1.4 Observability (LangSmith) (P1)

- [x] Wire LangSmith vào benchmark Spider/BIRD ([scripts/benchmark/run.py:249,300](../scripts/benchmark/run.py)) với rich metadata per system run (dataset, db_id, question_id, difficulty, system_name).
- [x] Wire LangSmith vào compound task benchmark ([scripts/manual_test_analysis.py](../scripts/manual_test_analysis.py)) với metadata per question (condition, expected_tool, target_table, qid).
- [x] Sử dụng `LANGSMITH_PROJECT` (app) và `LANGSMITH_BENCHMARK_PROJECT` (benchmark) tách biệt qua [src/core/observability.py](../src/core/observability.py).
- [x] Tracing context manager (`langsmith_trace`) + `flush_observability` đảm bảo trace upload xong trước khi script exit.
- [x] Test: 70 traces upload thành công (28 traced experiment + 42 ablation 3-condition) lên project `thesis_benchmark`.

### 1.5 Faithfulness check (DONE Option A)

- [x] **Vấn đề xác định**: hệ thống có guardrail mềm trong prompt (`do not fabricate numbers` tại [analysis.py:134](../src/pipelines/agents/prompts/analysis.py)) nhưng KHÔNG đo thực tế.
- [x] **Option A triển khai**: [scripts/benchmark/faithfulness_check.py](../scripts/benchmark/faithfulness_check.py) — regex extract số từ `final_answer` + tool outputs, match verbatim hoặc ±1% tolerance, score = matched/total per question.
- [x] Mở rộng `QuestionRunResult.tool_outputs` để capture `ToolMessage.content` (truncate 6000 chars). Re-run ablation v2 để có data.
- [x] Kết quả 3 condition: `tools_off` 60.5% / `tools_on` 60.4% / `tools_on_few_shot` **64.9%** macro. Few-shot dẫn đầu (+4.4pp). Source: [reports/analysis_bird_financial_faithfulness.md](../reports/analysis_bird_financial_faithfulness.md).
- [x] **Insight**: tools_off ≈ tools_on faithfulness (60%) — specialized tools KHÔNG auto-faithful. Q9 case study: tools_off bịa số (0/5 match), tools_on tránh được. Few-shot vừa route đúng vừa faithful → Pareto.
- [ ] **Option B — LLM-as-judge** (future work): cần để phủ qualitative claims không bắt được bởi numerical regex. ~1 ngày + $5-15 API.

---

## PHASE 2 — Benchmark & Đánh giá (2–3 tuần)

### 2.1 Setup benchmark infrastructure

- [x] Download Spider 1.0 → `data/spider/` (1034 questions, 20 DBs, 1.8 GB)
- [x] Download BIRD MINIDEV → `data/minidev/` (500 questions, 11 schemas, 3.3 GB)
- [x] Convert Spider qua `scripts/benchmark/convert_spider.py` (concert_singer, flight_2, world_1)
- [x] Convert BIRD qua `scripts/benchmark/convert_bird.py` (docker fallback + role placeholder + UTF-8 encoding fix)
- [x] Generalize runner cho BIRD (Phase 2.1c): `BenchmarkDataset` ABC + Spider/BIRD adapters
- [x] BIRD evidence injection vào prompt + `allowed_tables(db_id)` filter cho fair baseline
- [x] Pin model version: `OPENAI_MODEL=gpt-5.4-mini-2026-03-17` (date-versioned, reproducible)
- [x] Manifests: `spider_retry_ablation.toml`, `bird_smoke.toml`
- [x] 21 unit tests cho benchmark helpers (preprocess_gold_sql, execution_match, ...) + 19 tests cho Spider/BIRD adapters
- [ ] Verify Spider/BIRD evaluator chuẩn (clone repo gốc — hiện ta dùng EX accuracy custom qua `execution_match`, không phải eval script gốc)
- [ ] Cấu hình `LANGSMITH_BENCHMARK_PROJECT=khoaluan-benchmark` để tách trace (đã doc trong BENCHMARK_SETUP.md, chưa set vào `.env`)
- [ ] Cố định `SQL_AGENT_TEMPERATURE=0.0` cho benchmark (hiện 0.1 default, có noise)

### 2.2 Chạy benchmark chính

- [x] **Run 1 — Vanilla LLM baseline** (`baseline_v1` trong `systems.py`): zero-shot + schema + question
  - [x] Spider 145 questions (3 DBs × ~50) → **86.1% EX**
  - [x] BIRD 112 questions (3 schemas × ~30-50) → **33.0% EX**
  - [x] JSONL ở `benchmark_results/experiments/*/runs/`
- [x] **Run 2 — Single-agent ReAct** (`sql_agent_starter`)
  - [x] Spider → **67.2% EX** (-18.9pp vs baseline)
  - [x] BIRD → **25.0% EX** (-8.0pp vs baseline)
- [x] **Run 3 — Agent + retry** (`sql_agent_with_retry`)
  - [x] Spider → **68.9% EX** (+1.7pp vs starter)
  - [x] BIRD → **28.6% EX** (+3.6pp vs starter)
- [ ] Run mỗi setting ≥ 2 lần để có std dev (hiện chỉ 1 run / setting; LLM noise có thể ±2-3pp)
- [ ] (Out of scope cho session này) Multi-agent với orchestrator + knowledge — chưa benchmark vì orchestrator route theo intent, benchmark Spider/BIRD chỉ test SQL intent

### 2.3 Ablation studies

- [x] **Ablation A — Tắt retry loop** (Spider/BIRD, single-SQL): starter vs with_retry trên cả Spider + BIRD. Delta +1.7pp Spider, +3.6pp BIRD (case `financial` retry +12.5pp). Source: `benchmark_results/experiments/spider_retry_ablation_*/`, `bird_smoke_starter_vs_retry_*/`.
- [x] **Ablation B — Specialized analysis tools** (BIRD financial compound, 14q): `tools_off` vs `tools_on`. Delta **+42.9pp routing accuracy**. Source: [reports/analysis_bird_financial_ablation.json](../reports/analysis_bird_financial_ablation.json).
- [x] **Ablation C — Few-shot routing examples** (BIRD financial compound, 14q): `tools_on` vs `tools_on_few_shot`. Delta **+14.3pp routing**, 0 regression (Pareto). Source: idem.
- [ ] **Ablation D — Tắt knowledge (SQL pairs trong workspace)**: chưa setup — knowledge module thuộc workspace runtime, chưa có path inject vào benchmark agent. (DEFER, không kịp 10 ngày.)
- [ ] **Ablation E — Tắt orchestrator**: out of scope — benchmark vốn skip orchestrator (test trực tiếp sql_agent / analysis_agent, không qua intent routing). Mark là "không áp dụng".
- [x] Tổng hợp ablation: `benchmark_results/experiments/*/summary.md` + `summary.json` (auto-update qua `comparison_report.py`)
- [x] Auto-update bảng tổng hợp `scripts/benchmark/COMPARISON.md`

### 2.4 Đánh giá analysis

> **Đã thay thế** plan LLM-as-judge ban đầu bằng **compound task benchmark** (xem §1.3 + §2.3 ablation B/C). Routing accuracy là metric chính, vì:
> - Đo được rule-based, deterministic, reproducible
> - Trực tiếp test giả thuyết "specialized tools có giá trị"
> - Không tốn API budget cho judge LLM

- [x] **Bộ 14 câu** trên BIRD financial (5 anomaly + 4 period + 3 decompose + 2 negative case) — [scripts/benchmark/analysis_questions.py](../scripts/benchmark/analysis_questions.py)
- [x] **Metric**: routing_accuracy + specialized_tool_usage + final_answer_rate + avg_latency
- [x] **3-condition ablation chạy live** trên dataset xa lạ (BIRD financial), kết quả ở [reports/analysis_compound_task_report.md](../reports/analysis_compound_task_report.md)
- [ ] **Faithfulness check** (xem §1.5) — chưa quyết định triển khai
- [ ] (Optional, nếu có thời gian) Mở rộng dataset 14 → 30 câu để giảm variance per-category

### 2.5 Đo hiệu năng

- [x] Latency avg + P95 cho mỗi system × dataset (capture trong JSONL + summary.md)
- [x] Token consumption (input/output) trung bình mỗi câu
- [ ] Cost ước tính ($) per 1000 query (cần convert tokens × price model)
- [ ] Vẽ chart accuracy vs cost (Pareto frontier) cho báo cáo

### 2.6 Error analysis

- [x] Tool: `scripts/benchmark/error_analysis.py` — heuristic classifier + retry recovery/loss mining
- [x] Phân tích 75 case SAI trên BIRD MINIDEV (112 - 37 baseline correct)
- [x] Phân loại theo bucket (heuristic):
  - [x] `schema_linking`: 1 (gần như không có — agent tools tránh hallucinate tốt)
  - [x] `join_mismatch`: 17 (retry) / 15 (starter) / 19 (baseline)
  - [x] `aggregation_mismatch`: 10 (retry) / 8 (starter) / 4 (baseline) — agents thêm GROUP BY thừa
  - [x] `empty_result`: 2 (retry) / 6 (starter) / 5 (baseline) — retry fix được 4/6
  - [x] `partial_overlap`: 5/5/5 — sai value/case
  - [x] `semantic_other`: 46 (retry) / 50 (starter) / 41 (baseline)
- [x] Retry impact: 9 recoveries / 5 losses → net +4 correct
- [x] Case study 5 recoveries trên `financial` (Q89 case-sensitivity, Q95 simplify CTE, Q100/119/120 bỏ joins thừa)
- [x] Reports: `reports/bird_full_error_analysis.md` + `reports/bird_financial_error_analysis.md`
- [x] Insight key: retry value chủ yếu **simplify SQL over-engineered**, không chỉ fix execution error

---

### 2.7 Cải tiến đã làm trong quá trình benchmark

- [x] Fix bug `preprocess_gold_sql` — regex match `"."` giữa qualified identifier như literal → hand-rolled scanner
- [x] Fix `comparison_report.py` regex anchor — restructure COMPARISON.md với `## 2.` ... `## 3.`, fallback append
- [x] Fix subprocess UTF-8 encoding cho `convert_bird.py` (cp1252 crash trên Windows)
- [x] Fix docker stdin pipe truncation cho file lớn → switch sang `docker cp` + `psql --file`
- [x] Pre-create role `xiaolongli` để dump không rollback
- [x] `baseline_v1` đọc temperature từ env (`SQL_AGENT_TEMPERATURE`)
- [x] Audit guardrail skip silently khi không có event loop (sync CLI context)

---

## PHASE 3 — Tài liệu khoá luận (song song với Phase 2)

### 3.1 Diagram

- [ ] **Architecture diagram tổng**: User → Frontend → Backend → Orchestrator → Agents → Tools → DB. Dùng draw.io hoặc mermaid.
- [ ] **LangGraph flow** cho từng agent (sql_agent, analysis_agent) — show state, nodes, edges
- [ ] **Sequence diagram** cho 1 user query: user gửi → SSE start → orchestrator route → sql_agent ReAct loop → execute_sql → result → SSE stream → frontend render
- [ ] **ER diagram metadata DB** (users, workspaces, connections, threads, knowledge, dashboards)
- [ ] **Self-correction loop diagram** (state machine với retry transition)

### 3.2 Báo cáo (chương)

- [ ] **Chương 1 — Mở đầu**:
  - [ ] Lý do chọn đề tài
  - [ ] Mục tiêu
  - [ ] Đóng góp (3–4 bullet ngắn)
  - [ ] Cấu trúc báo cáo
- [ ] **Chương 2 — Tổng quan / Cơ sở lý thuyết**:
  - [ ] Bài toán Text-to-SQL: định nghĩa, độ khó, lịch sử
  - [ ] Benchmark Spider, BIRD: giới thiệu, metric
  - [ ] LLM-based NL2SQL: zero-shot, few-shot, fine-tuning, agentic
  - [ ] Agentic AI paradigm: ReAct, Reflexion, planning, tool-use, memory
  - [ ] LangChain & LangGraph
  - [ ] Phân tích dữ liệu tự động bằng LLM
  - [ ] (Optional) RAG cho schema linking
- [ ] **Chương 3 — Thiết kế hệ thống**:
  - [ ] Kiến trúc tổng thể (kèm diagram)
  - [ ] Orchestrator: intent classification (rule + LLM fallback)
  - [ ] SQL Agent: ReAct loop, tools, prompt design
  - [ ] Self-correction mechanism
  - [ ] Analysis Agent: tools, output format
  - [ ] Knowledge base: instructions vs SQL pairs, retrieval
  - [ ] Memory: thread/turn structure
  - [ ] Guardrails: scope validation
- [ ] **Chương 4 — Cài đặt**:
  - [ ] Tech stack chọn lựa và lý do
  - [ ] Backend structure
  - [ ] Frontend structure (ngắn)
  - [ ] Multi-DB adapter
  - [ ] Multi-LLM provider
  - [ ] Deployment (workspace/RBAC/OAuth) — 1–2 trang là đủ
- [ ] **Chương 5 — Đánh giá**:
  - [ ] Setup thực nghiệm (dataset, metric, model, hardware)
  - [ ] Bảng kết quả chính (Spider + BIRD × 3 systems)
  - [ ] Bảng ablation
  - [ ] Đánh giá phân tích (LLM-as-judge)
  - [ ] Hiệu năng & chi phí
  - [ ] Phân tích lỗi
  - [ ] Discussion (so với SOTA, hạn chế)
- [ ] **Chương 6 — Kết luận**:
  - [ ] Đóng góp đã đạt
  - [ ] Hạn chế
  - [ ] Hướng phát triển

### 3.3 Phụ lục

- [ ] Hướng dẫn cài đặt (link tới README)
- [ ] Danh sách prompt đầy đủ
- [ ] Danh sách câu hỏi trong bộ test tiếng Việt (nếu có)
- [ ] Source code link + commit SHA dùng để chạy benchmark

---

## PHASE 4 — Polish & Plus points (1–2 tuần, nếu có thời gian)

### 4.1 Bộ test tiếng Việt (P2)

- [ ] Build 50–100 câu hỏi tiếng Việt trên `sql_agents` hoặc 1 DB tiếng Việt khác
- [ ] Chia tier: easy (20) / medium (20) / hard (10)
- [ ] Label SQL ground truth thủ công
- [ ] Chạy full system trên bộ này
- [ ] So sánh accuracy VI vs EN (cùng câu hỏi dịch)
- [ ] Viết section trong chương 5

### 4.2 Schema retrieval cho DB lớn (P2)

- [ ] Implement embedding-based table retrieval: embed table description, top-k khi nhận câu hỏi
- [ ] Tích hợp vào prompt: thay vì pass full schema, chỉ pass top-k tables
- [ ] Đo accuracy trên DB Spider có schema lớn

### 4.3 Scope cleanup (P3)

- [ ] Quyết định: giữ hay cắt `brainstorm_agent` và `schema_advisor_agent`?
  - Nếu không có chỗ đo trong benchmark → cắt khỏi báo cáo (vẫn giữ trong code, chỉ không claim)
- [ ] Đảm bảo các feature engineering (workspace/RBAC/OAuth/dashboard) chỉ chiếm ≤ 15% báo cáo

---

## PHASE 5 — Chuẩn bị bảo vệ (1 tuần cuối)

### 5.1 Slide

- [ ] Slide 1–2: Bài toán + tại sao quan trọng
- [ ] Slide 3: Đóng góp chính (3 bullet)
- [ ] Slide 4–5: Architecture overview (1 diagram lớn)
- [ ] Slide 6–8: Self-correction + một feature đặc trưng
- [ ] Slide 9–10: Demo (video hoặc live)
- [ ] Slide 11–13: Kết quả benchmark (bảng + chart)
- [ ] Slide 14: Ablation
- [ ] Slide 15: Hạn chế + hướng phát triển
- [ ] Slide 16: Q&A

### 5.2 Demo

- [ ] Quay video 2–3 phút show 3 use case:
  - Câu hỏi đơn giản → SQL đúng
  - Câu hỏi gây lỗi → self-correction
  - Câu hỏi phân tích → analysis_agent với chart
- [ ] Có backup video nếu live demo lỗi
- [ ] Test trên `sql_agents` đảm bảo data sẵn sàng

### 5.3 Câu hỏi hội đồng hay hỏi (chuẩn bị trước)

- [ ] "Đâu là đóng góp của em so với chỉ dùng GPT-4 + prompt SQL?" → bảng so sánh ablation
- [ ] "Tại sao chọn LangGraph mà không phải framework khác?" → so sánh ngắn với AutoGen, CrewAI
- [ ] "Hệ thống chạy trên DB lớn (1000 tables) thì sao?" → schema retrieval (nếu làm) hoặc roadmap
- [ ] "Làm sao đảm bảo SQL không phá DB?" → guardrail scope, read-only mode
- [ ] "Tiếng Việt có support không?" → có prompt hỗ trợ + (nếu có) bộ test riêng
- [ ] "Cost vận hành?" → chart accuracy vs cost
- [ ] "Multi-agent có thực sự cần thiết không?" → ablation tắt orchestrator
- [ ] "So với DIN-SQL / MAC-SQL / Spider 2.0 leaderboard?" → discussion section

### 5.4 Kiểm tra cuối

- [ ] Báo cáo đã proofread, không còn lỗi chính tả
- [ ] Source code commit hết, push lên GitHub public hoặc private cho hội đồng
- [ ] README cập nhật với link tới báo cáo
- [ ] Có file `BENCHMARK_RESULTS.md` tổng hợp kết quả (cho hội đồng quick check)
- [ ] Backup mọi thứ (code + báo cáo + slide + video) lên cloud

---

## Tổng số việc

- **P0 bắt buộc**: ~60 task (~5 tuần)
- **P1 nên có**: ~25 task (~2 tuần)
- **P2 plus**: ~15 task (~1.5 tuần)
- **Defense prep**: ~25 task (~1 tuần)

**Total**: ~125 task, dự kiến ~9–10 tuần làm full-time, hoặc 14–16 tuần nếu vừa làm vừa học.

---

## Tiến độ tổng hợp (cập nhật 2026-05-12)

| Phase | Trạng thái | Ghi chú |
|---|---|---|
| 1.1 Self-correction loop | **DONE** 9/9 | 12 unit tests + manual stress mode 5/5 recovered |
| 1.2 Planner | TODO (DEFER) | Không kịp 10 ngày; mark là future work |
| 1.3 Analysis nâng cao | **DONE 11/11** | 3 specialized tool + 33 unit test + 14-q BIRD financial 3-condition ablation: +57.1pp routing với few-shot, Pareto improvement |
| 1.4 Observability (LangSmith) | **DONE 5/5** | Wired vào cả benchmark Spider/BIRD và compound task. 70 traces upload `thesis_benchmark` |
| 1.5 Faithfulness check | **DONE Option A 5/6** | Few-shot dẫn đầu 64.9%, tools_off ≈ tools_on (60%). LLM-as-judge (Option B) là future work |
| 2.1 Setup benchmark | **DONE** 8/11 | Còn: evaluator gốc, LANGSMITH project, temp=0.0 |
| 2.2 Chạy benchmark chính | **DONE** 6/7 | Còn: ≥ 2 run/setting cho std dev |
| 2.3 Ablation | **DONE 3/5** | A (retry, +1.7/3.6pp), B (specialized tools, +42.9pp), C (few-shot, +14.3pp). D/E mark DEFER hoặc out-of-scope |
| 2.4 Đánh giá analysis | **DONE 3/5** | Bộ 14 câu compound + ablation đã thay thế LLM-as-judge plan. Còn: faithfulness, mở rộng dataset |
| 2.5 Hiệu năng | DONE 2/4 | Latency + tokens captured. Cần cost chart |
| 2.6 Error analysis | **DONE** | 75 case BIRD bucketed, 5 case study, insights to memory |
| 2.7 Bugs phát hiện trong benchmark | **DONE** | 7 bugs fix |
| 3.x Tài liệu | TODO | Diagram + báo cáo chương 1-6 — block lớn nhất còn lại |
| 4.x Polish (VI/schema retrieval/cleanup) | TODO (DEFER) | Không kịp 10 ngày |
| 5.x Defense prep | TODO | Slide + demo cuối session |

**Đã có evidence cho thesis chương 5**:
- 3 benchmark chính: Spider 122q, BIRD 112q (Loại A — output correctness), BIRD financial 14q × 3 condition (Loại B — process correctness)
- 3 ablation độc lập: retry layer, specialized tools, few-shot prompt
- LangSmith trace evidence: 70 traces upload, có waterfall sequence cho diagram
- Self-correction stress test (5/5 recoveries)
- Error analysis report (75 BIRD failures bucketed, 5 case studies)
- Auto-updated comparison tables

**Findings thesis-worthy**:
1. Baseline (single LLM + full schema) **beats** multi-agent trên Spider single-SQL (-18.9pp) và BIRD (-8.0pp) → trade-off context
2. Multi-agent **wins +57.1pp routing** trên compound analytical tasks (BIRD financial 14q) → headline finding
3. Self-correction L3 outer retry consistently giúp agent (+1.7 - +3.6pp), case `financial` +12.5pp
4. Retry chủ yếu **simplify** SQL over-engineered, không chỉ fix execution error
5. Specialized analysis tools là Pareto win (0 regression) khi thêm few-shot examples
6. Few-shot routing examples giúp +14.3pp, latency THẤP HƠN (agent đến đúng tool nhanh hơn)
7. Schema generalization: ví dụ trên `sql_agents`, test trên BIRD `financial` (Czech bank xa lạ) — vẫn cải thiện routing rõ rệt
8. Agents tránh hallucinate columns tốt (`schema_linking` chỉ 1 case BIRD), nhưng over-add GROUP BY (`aggregation_mismatch` tăng 4 → 8 → 10 với retry)
9. **Faithfulness**: tools_on_few_shot dẫn đầu 64.9% — specialized tools KHÔNG auto-faithful (60% tied với tools_off), nhưng + few-shot là Pareto win. Q9 tools_off bịa 5/5 số → tool grounds answer.
10. **Variance disclosure** (HONEST): tools_on routing accuracy swing ±28pp giữa 2 runs (57.1% v1 → 85.7% v2); tools_on_few_shot ổn định hơn ±7pp → few-shot **giảm variance**, không chỉ tăng trung bình.

**Còn phải làm trong 10 ngày**:
- (P0) Viết chương 4 + 5 thesis với data đã có
- (P0) Diagrams (architecture, LangGraph flow, sequence)
- (P0) Slide + demo
- (P1, optional) Faithfulness check — quyết định option
- (P1, optional) Improve retry prompt cho aggregation_mismatch
