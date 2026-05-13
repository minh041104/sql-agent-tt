# So sánh kết quả benchmark

Tài liệu này hướng dẫn cách đọc và tạo báo cáo so sánh giữa nhiều hệ thống SQL Agents.

## Mục tiêu

- Biết phiên bản nào tốt hơn.
- Tìm nhóm lỗi phổ biến.
- Tách lỗi routing, lỗi schema understanding, lỗi SQL và lỗi execution.
- Có dữ liệu để quyết định thay prompt, tool hoặc guardrail.

## Chỉ số nên theo dõi

- `execution_accuracy`: SQL chạy ra kết quả đúng.
- `exact_match`: SQL trùng với SQL chuẩn nếu dataset hỗ trợ.
- `valid_sql_rate`: tỷ lệ SQL parse/chạy được.
- `runtime_error_rate`: tỷ lệ lỗi khi execute.
- `blocked_rate`: tỷ lệ bị guardrail chặn.
- `avg_latency_ms`: thời gian trung bình.
- `tool_call_count`: số tool call trung bình.

## Nhóm lỗi

Khi phân tích thủ công, nên gắn nhãn:

- `routing_error`: orchestrator chọn sai agent.
- `schema_error`: hiểu sai bảng/cột/quan hệ.
- `aggregation_error`: sai group by, count, sum, distinct.
- `filter_error`: sai điều kiện lọc.
- `join_error`: sai join.
- `time_error`: sai xử lý ngày/tháng/timezone.
- `permission_error`: bị chặn do quyền hoặc guardrail.
- `execution_error`: SQL không chạy được.

## Báo cáo tối thiểu

Một báo cáo so sánh nên có:

- tên experiment.
- commit hash.
- dataset và số mẫu.
- danh sách system.
- bảng metric tổng hợp.
- top lỗi theo nhóm.
- ví dụ câu hỏi thất bại đáng chú ý.

## Cách đọc kết quả

Không chỉ nhìn exact match. Với SQL, hai câu khác nhau vẫn có thể cho cùng kết quả. Execution accuracy thường phản ánh trải nghiệm người dùng tốt hơn, nhưng cũng phụ thuộc dữ liệu test.

Nếu một system latency cao hơn nhưng accuracy chỉ tăng rất ít, cần cân nhắc chi phí. Nếu accuracy tăng mạnh ở câu hỏi phức tạp, có thể đáng giữ cho mode analysis hoặc auto-route.

## Lưu ý

- So sánh phải dùng cùng dataset split.
- Model và temperature phải được ghi lại.
- Không so sánh kết quả từ database đã thay dữ liệu.
- Với LLM, nên chạy nhiều seed hoặc nhiều lần nếu muốn đo ổn định.
