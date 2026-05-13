# Kế hoạch chạy benchmark

Benchmark dùng để so sánh chất lượng route, sinh SQL, chạy tool, trả lời phân tích và độ ổn định streaming của SQL Agents. Tài liệu này mô tả benchmark **smoke / acceptance** chạy thủ công trước khi release.

> **Cho benchmark khoá luận** xem [scripts/benchmark/README.md](scripts/benchmark/README.md):
> - **Loại A** (Spider/BIRD output-correctness, đo execution accuracy): manifest TOML qua `run_experiment.py`. Setup: [docs/BENCHMARK_SETUP.md](docs/BENCHMARK_SETUP.md).
> - **Loại B** (Compound analytical task, đo tool routing): `scripts.manual_test_analysis --dataset bird_financial --ablation`. Báo cáo: [reports/analysis_compound_task_report.md](reports/analysis_compound_task_report.md).
>
> Cả hai khác mục tiêu file này (acceptance test trước release).

## Mục tiêu

- Đo tỷ lệ route đúng agent.
- Đo tỷ lệ SQL hợp lệ và chạy được.
- Đo độ chính xác kết quả truy vấn với bộ câu hỏi chuẩn.
- Đo latency tổng và latency từng agent/tool.
- Kiểm tra output không rò SQL trong phần prose khi UI chỉ cần câu trả lời tự nhiên.

## Chuẩn bị môi trường

1. Khởi động Postgres Docker.
2. Tạo metadata DB và migrate.
3. Seed hoặc kết nối database phân tích dùng cho benchmark.
4. Đăng nhập user test và tạo active connection.
5. Bật LangSmith nếu cần trace.

```powershell
docker compose up -d postgres
uv run python -m scripts.create_meta_db
uv run alembic upgrade head
uv run python -m unittest discover tests
```

## Nhóm test benchmark

- Smoke: greeting, route SQL đơn giản, schema question, analysis question.
- SQL correctness: count, group by, top N, filter theo ngày, join khóa ngoại.
- Guardrail: DDL/DML, multi statement, truy cập metadata DB, prompt ngoài scope.
- Memory: reload thread, recent turn, long-term memory.
- UI streaming: route/start/token/tool/result/message/done/error.

## Dữ liệu cần ghi

Mỗi case nên lưu `case_id`, `question`, `expected_intent`, `expected_sql_pattern`, `expected_result`, `actual_intent`, `actual_sql`, `status`, `latency_ms`, `error`.

## Tiêu chí trước khi release

- Backend unit tests pass.
- Frontend build pass.
- Không có lỗi 500 trong smoke benchmark.
- Guardrail chặn được SQL nguy hiểm.
- Business table tên `users` vẫn visible trong user DB.
- Metadata schema `app` chỉ xem qua Admin API hoặc psql/admin UI.
