# Kế hoạch - Ẩn SQL khỏi câu trả lời tự nhiên

Tài liệu này mô tả cách giảm việc SQL thô xuất hiện trong câu trả lời cuối của agent, nhưng vẫn giữ khả năng copy SQL khi người dùng cần.

## Bối cảnh

Người dùng thường muốn câu trả lời dễ hiểu trước, không phải đọc SQL dài. Tuy nhiên SQL vẫn rất quan trọng để kiểm tra, copy, lưu Knowledge hoặc debug. Vì vậy cần tách phần trả lời tự nhiên và artifact SQL.

## Mục tiêu

- Câu trả lời chính tập trung vào kết quả và diễn giải.
- SQL được lưu riêng trong message artifact hoặc metadata.
- Nút copy SQL vẫn hoạt động.
- Streaming không để lộ block SQL không mong muốn.
- Không thay đổi backend/SSE contract lớn nếu chưa cần.

## File liên quan

- `frontend/src/components/ChatPanel.jsx`: render message, action row và copy SQL.
- `tests/test_streaming_strip_sql.py`: test loại bỏ SQL khỏi streaming text.
- `src/routers/streaming.py`: luồng SSE.
- `src/pipelines/agents/prompts/sql.py`: hướng dẫn SQL Agent.
- `src/pipelines/agents/tools/sql_tools.py`: tool chạy SQL.

## Quy tắc hiển thị

- Nếu message có SQL artifact, hiển thị nút copy SQL.
- Không render SQL dài trực tiếp trong bubble nếu câu trả lời đã có tóm tắt.
- Nếu user hỏi rõ "hãy cho tôi SQL", có thể hiển thị SQL.
- Nếu SQL bị guardrail chặn, cần nói rõ lý do ở mức người dùng hiểu được.

## Quy tắc backend

- Không chỉ dựa vào frontend regex để ẩn SQL.
- Agent prompt nên yêu cầu trả lời ngắn gọn và để SQL ở channel/artifact riêng nếu có.
- Streaming parser cần xử lý code fence SQL bị sinh ra ngoài ý muốn.
- Test phải bao gồm SQL fenced block, inline SQL và text tiếng Việt.

## Kiểm thử đề xuất

- Prompt bình thường trả lời không kèm SQL thô.
- Nút copy SQL vẫn copy được câu SQL đúng.
- Prompt yêu cầu SQL rõ ràng thì SQL được hiển thị.
- Streaming không nhấp nháy block SQL rồi mới biến mất.
- Save Knowledge vẫn lưu được Q + SQL khi có SQL.
