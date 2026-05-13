# Hệ thống benchmark

Tài liệu này mô tả cách định nghĩa các hệ thống được benchmark trong `scripts/benchmark/systems.py`.

## Khái niệm system

Một system là một cách trả lời câu hỏi natural language to SQL. System nhận câu hỏi, schema context và cấu hình chạy; sau đó trả về SQL hoặc kết quả lỗi.

Ví dụ system:

- Baseline cố định.
- SQL Agent đơn.
- Orchestrator chọn agent.
- Analysis Agent có tool SQL.
- Phiên bản prompt thử nghiệm.

## Contract đầu vào

Một lần chạy benchmark nên truyền vào:

- `question`: câu hỏi tự nhiên.
- `db_id`: database ID.
- `schema`: schema hoặc đường dẫn database.
- `expected_sql`: SQL chuẩn nếu có.
- `metadata`: thông tin phụ.

## Contract đầu ra

Một system nên trả:

- `predicted_sql`: SQL sinh ra.
- `answer`: câu trả lời tự nhiên nếu có.
- `error`: lỗi nếu thất bại.
- `latency_ms`: thời gian chạy.
- `tool_calls`: danh sách tool call nếu có.
- `raw`: dữ liệu debug tùy chọn.

## Quy tắc khi thêm system mới

- Đặt tên system ổn định, dễ đọc.
- Không hard-code secret.
- Không phụ thuộc vào trạng thái local khó tái lập.
- Có timeout.
- Ghi rõ model/prompt/tool version nếu system gọi LLM.

## Multi-agent

Khi benchmark orchestrator multi-agent, cần ghi thêm:

- agent được chọn.
- route confidence nếu có.
- số bước tool.
- lỗi ở bước nào.
- SQL cuối cùng đến từ agent nào.

Thông tin này giúp phân biệt lỗi routing với lỗi sinh SQL.

## Kiểm thử system

Trước khi chạy dataset lớn:

1. Chạy 1 đến 3 câu hỏi smoke.
2. Kiểm tra SQL có được trả về.
3. Kiểm tra lỗi connection.
4. Kiểm tra evaluator đọc được output.
5. Kiểm tra output có đủ metadata để debug.
