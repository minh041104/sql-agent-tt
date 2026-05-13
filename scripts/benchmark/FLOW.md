# Luồng chạy benchmark

Tài liệu này mô tả luồng dữ liệu từ dataset đầu vào tới báo cáo benchmark.

## Luồng tổng quát

```text
Dataset gốc
  -> converter
  -> format nội bộ
  -> experiment manifest
  -> benchmark runner
  -> system under test
  -> evaluator
  -> comparison report
```

## Bước 1 - Chuẩn bị dataset

Dataset có thể đến từ Spider, BIRD hoặc bộ câu hỏi nội bộ. Dataset cần có ít nhất:

- câu hỏi tự nhiên.
- database hoặc schema liên quan.
- SQL chuẩn nếu đánh giá exact match.
- metadata bổ sung nếu cần.

## Bước 2 - Convert

Script convert chuẩn hóa dataset về format dễ chạy trong repo.

- `convert_spider.py`: xử lý Spider.
- `convert_bird.py`: xử lý BIRD.

Converter nên giữ thông tin database ID, question, expected SQL và split train/dev/test nếu có.

## Bước 3 - Cấu hình experiment

Manifest TOML mô tả:

- dataset path.
- số mẫu.
- random seed nếu sampling.
- hệ thống cần chạy.
- output directory.
- cấu hình đánh giá.

## Bước 4 - Chạy system

Runner gọi hệ thống được định nghĩa trong `systems.py`. Một system có thể là:

- baseline rule-based.
- SQL agent hiện tại.
- orchestrator multi-agent.
- phiên bản thử nghiệm với prompt/tool khác.

## Bước 5 - Đánh giá

Evaluator có thể đo:

- exact match SQL.
- execution accuracy.
- lỗi runtime.
- thời gian chạy.
- tỷ lệ guardrail block.
- số lần gọi tool.

## Bước 6 - Báo cáo

`comparison_report.py` gom kết quả thành báo cáo so sánh. Báo cáo nên trả lời:

- hệ thống nào đúng hơn.
- lỗi thường gặp là gì.
- database nào khó.
- prompt/tool nào cần cải thiện.

## Lưu ý tái lập

- Ghi lại commit hash.
- Ghi lại manifest.
- Ghi lại model name.
- Ghi lại cấu hình temperature.
- Không trộn kết quả từ nhiều môi trường nếu database khác nhau.
