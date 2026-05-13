# Agent nodes

Thư mục `nodes` chứa các node thực thi từng agent trong graph.

## File

- `sql_agent.py`: xử lý câu hỏi cần SQL.
- `analysis_agent.py`: phân tích dữ liệu, tổng hợp kết quả và biểu đồ.
- `schema_advisor_agent.py`: tư vấn schema, khóa, index, modeling.
- `brainstorm_agent.py`: gợi ý hướng phân tích hoặc câu hỏi tiếp theo.

## Trách nhiệm của node

Một node nên:

- nhận state đã được resolve.
- gọi prompt/tool phù hợp.
- cập nhật state bằng kết quả rõ ràng.
- trả lỗi có kiểm soát.
- không tự bypass permission hoặc guardrail.

## Không nên làm trong node

- Không tự mở connection tới metadata DB.
- Không lưu secret vào state.
- Không trộn logic route HTTP vào node.
- Không hard-code workspace/user.
- Không tạo bảng database runtime.

## SQL node

SQL node cần đặc biệt cẩn thận:

- dùng schema context của active connection.
- sinh SQL theo dialect.
- gọi SQL tool thay vì execute trực tiếp.
- tách SQL artifact khỏi câu trả lời tự nhiên khi có thể.
- xử lý lỗi database thành thông báo dễ hiểu.

## Analysis node

Analysis node có thể dùng SQL tool và chart tool. Khi tạo chart, nên trả artifact có contract ổn định để frontend render.

## Kiểm thử

- Prompt đơn giản theo từng agent.
- Prompt auto-route.
- Lỗi connection.
- Guardrail block.
- Tool trả lỗi.
- Output không chứa secret.
