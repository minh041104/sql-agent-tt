# Agent prompts

Thư mục `prompts` chứa prompt hệ thống cho từng agent.

## File

- `orchestrator.py`: định tuyến agent.
- `sql.py`: SQL Agent.
- `analysis.py`: Analysis Agent.
- `schema_advisor.py`: Schema Advisor.
- `brainstorm.py`: Brainstorm Agent.
- `starter.py`: starter prompt hoặc prompt chung.

## Nguyên tắc viết prompt

- Nói rõ vai trò agent.
- Nói rõ tool nào được phép dùng.
- Nói rõ giới hạn an toàn.
- Không yêu cầu agent truy cập metadata DB.
- Không đưa secret vào prompt.
- Giữ output có cấu trúc khi frontend/backend cần parse.

## SQL prompt

SQL prompt cần nhấn mạnh:

- chỉ dùng schema được cung cấp.
- không bịa bảng/cột.
- dùng dialect đúng với connection.
- ưu tiên `SELECT`.
- không sinh câu lệnh phá hủy dữ liệu.
- trả lời tự nhiên rõ ràng.
- SQL nên tách thành artifact hoặc phần riêng để UI copy được.

## Orchestrator prompt

Orchestrator cần chọn agent theo ý định:

- câu hỏi dữ liệu hoặc cần truy vấn: SQL.
- phân tích sâu, so sánh, xu hướng: Analysis.
- hỏi về cấu trúc bảng, khóa, index: Schema Advisor.
- muốn gợi ý câu hỏi hoặc hướng khai thác: Brainstorm.

## Khi sửa prompt

1. Ghi rõ mục tiêu thay đổi.
2. Chạy smoke test với vài prompt đại diện.
3. Kiểm tra streaming output.
4. Kiểm tra SQL không bị lộ sai chỗ.
5. Nếu thay đổi routing, chạy benchmark hoặc test auto-route.

## Rủi ro

Prompt thay đổi nhỏ có thể làm output format đổi. Nếu frontend hoặc parser phụ thuộc format, cần cập nhật test tương ứng.
