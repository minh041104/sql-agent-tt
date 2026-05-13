# Agent pipeline

Thư mục `src/pipelines/agents` chứa logic multi-agent của SQL Agents. Pipeline nhận prompt người dùng, chọn agent phù hợp, gọi tool và trả kết quả về API/streaming.

## Thành phần chính

- `graph.py`: xây dựng luồng điều phối agent.
- `registry.py`: đăng ký agent profile.
- `config.py`: cấu hình agent.
- `profiles.py`: metadata agent.
- `state.py`: state truyền qua graph.
- `sql_agent.py`: logic SQL agent hoặc wrapper tương thích.
- `nodes/`: node xử lý từng agent.
- `prompts/`: prompt hệ thống.
- `tools/`: tool gọi database hoặc tạo artifact.

## Agent hiện có

- Orchestrator: định tuyến prompt.
- SQL Agent: sinh và chạy SQL.
- Analysis Agent: phân tích dữ liệu và có thể dùng chart.
- Schema Advisor Agent: gợi ý schema/modeling.
- Brainstorm Agent: hỗ trợ ý tưởng và câu hỏi khám phá.

## Luồng cơ bản

1. API nhận prompt.
2. Backend resolve user, workspace và active connection.
3. Orchestrator chọn agent hoặc mode đã chọn.
4. Agent đọc schema context nếu cần.
5. Agent gọi SQL tool/chart tool nếu cần.
6. Guardrail kiểm tra truy vấn.
7. Kết quả được stream hoặc trả về JSON.
8. Conversation, tool call và artifact được lưu vào metadata DB nếu cấu hình cho phép.

## Quy tắc an toàn

- Agent chỉ dùng user database từ active connection.
- Không cho agent truy cập metadata DB nội bộ.
- SQL phải đi qua guardrail.
- Tool cần timeout và limit.
- Không đưa secret vào prompt.

## Khi thêm agent mới

1. Thêm prompt trong `prompts`.
2. Thêm node trong `nodes`.
3. Đăng ký profile trong `profiles.py` hoặc `registry.py`.
4. Cập nhật orchestrator nếu agent cần auto-route.
5. Cập nhật frontend i18n nếu có mode mới.
6. Thêm test cho route/tool quan trọng.

## Observability

Nếu LangSmith được bật, pipeline nên ghi trace đủ để debug:

- prompt mode.
- agent được chọn.
- tool call.
- lỗi guardrail.
- latency.

Không ghi secret hoặc dữ liệu nhạy cảm vào trace.
