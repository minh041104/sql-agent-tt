# Benchmark SQL Agents

Thư mục `scripts/benchmark` chứa công cụ chạy benchmark cho hệ thống SQL Agents. Mục tiêu là đo chất lượng sinh SQL, khả năng chọn agent/tool và độ ổn định khi chạy trên bộ dữ liệu chuẩn.

## File chính

- `run.py`: entrypoint chạy benchmark đơn giản.
- `run_experiment.py`: chạy experiment theo manifest.
- `experiment_manifest.py`: đọc và validate manifest.
- `datasets.py`: loader dataset.
- `systems.py`: định nghĩa hệ thống được benchmark.
- `evaluate.py`: đánh giá kết quả.
- `comparison_report.py`: tạo báo cáo so sánh.
- `convert_spider.py`: chuyển đổi Spider dataset.
- `convert_bird.py`: chuyển đổi BIRD dataset.

## Thư mục experiment

```text
scripts/benchmark/experiments/
  spider_smoke.toml
  spider_multi_db.toml
```

Các file TOML mô tả dataset, số mẫu, hệ thống cần chạy và output mong muốn.

## Quy trình benchmark

1. Chuẩn bị dataset.
2. Chuyển đổi dataset sang format nội bộ nếu cần.
3. Cấu hình connection hoặc database path.
4. Chạy experiment.
5. Đánh giá SQL sinh ra.
6. Tạo báo cáo so sánh.

## Ví dụ chạy

```bash
uv run python -m scripts.benchmark.run_experiment scripts/benchmark/experiments/spider_smoke.toml
```

Hoặc chạy entrypoint đơn giản nếu script hỗ trợ:

```bash
uv run python scripts/benchmark/run.py
```

## Lưu ý

- Benchmark có thể gọi LLM nên cần cấu hình API key.
- Dataset lớn có thể tốn chi phí và thời gian.
- Không chạy benchmark production trực tiếp trên database thật nếu chưa có guardrail và limit rõ.
- Kết quả nên lưu kèm manifest để tái lập.

## Tài liệu liên quan

- `FLOW.md`: luồng chạy benchmark.
- `SYSTEMS.md`: các hệ thống được so sánh.
- `COMPARISON.md`: cách đọc báo cáo so sánh.
- `BENCHMARK_EXECUTION_PLAN.md`: kế hoạch chạy benchmark cấp repo.
- `MULTI_AGENT_BENCHMARK_PLAN.md`: kế hoạch benchmark multi-agent.
