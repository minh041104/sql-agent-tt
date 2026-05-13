# Benchmark Setup

Hướng dẫn chuẩn bị môi trường chạy benchmark cho khoá luận trên Spider và BIRD. Dùng cùng với [docs/THESIS_CHECKLIST.md](THESIS_CHECKLIST.md) Phase 2.

Repo đã có sẵn:

- `scripts/benchmark/run.py` — Spider runner.
- `scripts/benchmark/run_experiment.py` — manifest-driven runner.
- `scripts/benchmark/convert_spider.py` — Spider SQLite → Postgres (qua pgloader Docker).
- `scripts/benchmark/convert_bird.py` — BIRD MINIDEV PostgreSQL dump → Postgres.
- `scripts/benchmark/evaluate.py` — execution accuracy.
- `scripts/benchmark/comparison_report.py` — bảng so sánh tự động.
- Manifests trong `scripts/benchmark/experiments/`.

Cần thiết lập 1 lần:

1. Download Spider / BIRD dataset.
2. Cấu hình env vars deterministic cho benchmark.
3. Chuyển dataset sang Postgres.
4. Chạy thử smoke test.

## 1. Cấu hình env cho benchmark

Thêm vào `.env` (hoặc tạo `.env.benchmark` riêng và load thủ công):

```env
# Cố định model có version để reproducible
OPENAI_MODEL=gpt-4o-mini-2024-07-18

# Nhiệt độ 0 cho benchmark (override default 0.1)
SQL_AGENT_TEMPERATURE=0.0

# LangSmith tracing tách riêng
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=lsv2_...
LANGSMITH_PROJECT=sql-agents-app
LANGSMITH_BENCHMARK_PROJECT=khoaluan-benchmark
```

**Note**: model `gpt-5.4-mini-2026-03-17` (đang dùng trong `.env`) cũng OK — chỉ cần version cụ thể, đừng dùng alias `gpt-4o-mini` không version vì OpenAI sẽ rotate theo thời gian, kết quả benchmark không thể tái lập.

## 2. Spider dataset

### Download

Repo gốc: <https://yale-lily.github.io/spider> (Spider 1.0).

Tải `spider.zip` (~85 MB), giải nén vào `data/spider/`. Cấu trúc:

```text
data/spider/
├── dev.json              # questions với gold SQL
├── train_spider.json
├── tables.json
└── database/             # mỗi DB là 1 thư mục con chứa <db_id>.sqlite
    ├── concert_singer/
    │   └── concert_singer.sqlite
    ├── flight_2/
    │   └── flight_2.sqlite
    └── ...
```

### Chuyển sang Postgres

Mỗi Spider DB sẽ thành 1 Postgres database tên `spider_<db_id>`. Cần Docker Desktop để chạy pgloader.

```powershell
# Chuyển 1 DB
uv run python -m scripts.benchmark.convert_spider --db-id concert_singer

# Chuyển từng DB (Spider dev có 20 DB)
foreach ($id in @("concert_singer","flight_2","pets_1","car_1","tvshow")) {
    uv run python -m scripts.benchmark.convert_spider --db-id $id
}

# Overwrite nếu cần load lại
uv run python -m scripts.benchmark.convert_spider --db-id concert_singer --overwrite
```

Verify:

```powershell
docker exec sql-agents-db psql -U postgres -l | Select-String spider_
```

### Spider — danh sách 20 DB của dev set

```
academic, baseball_1, battle_death, car_1, cre_Doc_Template_Mgt,
concert_singer, course_teach, cre_Theme_park, dog_kennels, employee_hire_evaluation,
flight_2, museum_visit, network_1, orchestra, pets_1,
poker_player, real_estate_properties, singer, student_transcripts_tracking,
tvshow, voter_1, world_1, wta_1
```

(Tổng 1034 questions trong `dev.json` — chạy hết tốn vài chục $ tuỳ model.)

## 3. BIRD dataset

### Download

Repo gốc: <https://bird-bench.github.io>. Cho khoá luận khuyên dùng **MINIDEV** (~500 question representative subset, nhỏ hơn full dev 1500 question, dễ chạy).

Download MINIDEV PostgreSQL package (~1 GB), giải nén:

```text
data/minidev/
└── MINIDEV_postgresql/
    └── BIRD_dev.sql   # 1 dump SQL chứa cả 11 BIRD databases
```

Cùng với `mini_dev_postgresql.json` chứa questions (lưu cùng mức `data/minidev/` hoặc `data/minidev/mini_dev_postgresql.json`).

### Import vào Postgres

```powershell
uv run python -m scripts.benchmark.convert_bird --bird-root data/minidev
# Hoặc overwrite
uv run python -m scripts.benchmark.convert_bird --bird-root data/minidev --overwrite
```

Script tự detect: nếu `psql` không có trên host (Windows thường thiếu), tự động fallback dùng `docker exec` qua container `sql-agents-db`. Force docker mode bằng `--use-docker`.

Sau khi import, **mỗi BIRD database là một schema** trong Postgres database `bird_minidev`. Verify:

```powershell
docker exec sql-agents-db psql -U postgres -d bird_minidev -c "\dn"
```

Sẽ thấy các schema: `card_games`, `formula_1`, `superhero`, `toxicology`, ...

### Chạy benchmark BIRD

```powershell
# Smoke test 5 câu trên formula_1
uv run python -m scripts.benchmark.run --dataset bird --db-id formula_1 --limit 5

# Manifest-driven (2 schemas × 10 questions)
uv run python -m scripts.benchmark.run_experiment \
  --manifest scripts/benchmark/experiments/bird_smoke.toml
```

Runner tự đặt `search_path = <db_id>, public` cho connection và inject `evidence` của BIRD vào prompt (chuẩn theo official BIRD evaluator).

## 4. Smoke test (Spider 1 DB)

Đảm bảo LLM key đã có trong `.env`, container Postgres đang chạy.

```powershell
# Chạy 5 question đầu của concert_singer qua starter agent + baseline
uv run python -m scripts.benchmark.run --db-id concert_singer --limit 5

# Liệt kê available systems (gồm sql_agent_with_retry mới)
uv run python -m scripts.benchmark.run --list-systems

# Chạy ablation 3 hệ
uv run python -m scripts.benchmark.run --db-id concert_singer --limit 5 \
  --systems sql_agent_starter,sql_agent_with_retry,baseline_v1
```

Kết quả ghi vào `benchmark_results/`:

- `<db_id>_<timestamp>.jsonl` — chi tiết per-question
- `<db_id>_<timestamp>.meta.json` — metadata run
- `scripts/benchmark/COMPARISON.md` — bảng so sánh tổng hợp (auto-update)

## 5. Manifest-driven experiments

Khuyến khích dùng manifest TOML để reproducible:

```powershell
# Liệt kê manifests có sẵn
uv run python -m scripts.benchmark.run_experiment --list-manifests

# Chạy 1 experiment
uv run python -m scripts.benchmark.run_experiment \
  --manifest scripts/benchmark/experiments/spider_retry_ablation.toml
```

Output: `benchmark_results/experiments/<name>_<timestamp>/` chứa:

- Bản copy manifest gốc + manifest normalized JSON
- `runs/<db_id>_<ts>.jsonl` cho từng dataset
- `summary.md` + `summary.json`

## 6. Checklist Phase 2.1

- [x] Download Spider 1.0 → `data/spider/` (1.8 GB)
- [x] Download BIRD MINIDEV → `data/minidev/` (3.3 GB)
- [x] Chuyển Spider DB sang Postgres (`convert_spider.py` cho từng `db_id`)
- [x] Chuyển BIRD dump sang Postgres (`convert_bird.py`, có docker fallback + role placeholder)
- [x] Generalize runner cho BIRD — `BenchmarkDataset` abstraction, BIRD evidence injection
- [x] BIRD manifest `bird_smoke.toml`
- [x] Tests cho Spider/BIRD adapters (19 tests)
- [x] Smoke test Spider end-to-end (5/5 match)
- [x] Smoke test BIRD end-to-end (sql_agent_with_retry 2/3, retry recovered Q1)
- [x] Filter schema_markdown cho BIRD baseline (`allowed_tables(db_id)` → 7x giảm prompt size, fair comparison)
- [ ] Pin `OPENAI_MODEL=gpt-4o-mini-2024-07-18` (hoặc model có version)
- [ ] Set `SQL_AGENT_TEMPERATURE=0.0` cho benchmark
- [ ] Set `LANGSMITH_BENCHMARK_PROJECT=khoaluan-benchmark`
