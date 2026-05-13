# So sánh kết quả benchmark

Tài liệu này hướng dẫn cách đọc và tạo báo cáo so sánh giữa nhiều hệ thống SQL Agents. Section `## 2.` được tự động cập nhật bởi `scripts/benchmark/comparison_report.py` sau mỗi lần chạy benchmark.

## 1. Mục tiêu

- Biết phiên bản nào tốt hơn.
- Tìm nhóm lỗi phổ biến.
- Tách lỗi routing, lỗi schema understanding, lỗi SQL và lỗi execution.
- Có dữ liệu để quyết định thay prompt, tool hoặc guardrail.

## 2. So sánh kết quả benchmark (quantitative)

Số liệu được cập nhật tự động từ `bird_smoke_starter_vs_retry`.

| Phương pháp | EX acc. | Errors | Latency avg (ms) | Latency p95 (ms) | In tok avg | Out tok avg | Tool calls avg |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | 33.0% | 1 | 1444.7 | 2106 | 1004.8 | 83.1 | 0.0 |
| Agent (Starter) | 25.0% | 0 | 4663.1 | 9004 | 7222.7 | 234.8 | 3.0 |
| sql_agent_with_retry | 28.6% | 0 | 4410.8 | 7514 | 6606.0 | 224.4 | 2.8 |

**Ghi chú cột**

- **EX acc.**: Execution Accuracy — khớp kết quả thực thi (order-insensitive trừ khi gold có `ORDER BY`).
- **Errors**: số câu SQL chạy ra lỗi.
- **Latency**: thời gian end-to-end một câu hỏi.
- **In/Out tok avg**: token input/output trung bình mỗi câu.
- **Tool calls avg**: số lần gọi tool trung bình.

## 3. Chỉ số nên theo dõi

- `execution_accuracy`: SQL chạy ra kết quả đúng.
- `exact_match`: SQL trùng với SQL chuẩn nếu dataset hỗ trợ.
- `valid_sql_rate`: tỷ lệ SQL parse/chạy được.
- `runtime_error_rate`: tỷ lệ lỗi khi execute.
- `blocked_rate`: tỷ lệ bị guardrail chặn.
- `avg_latency_ms`: thời gian trung bình.
- `tool_call_count`: số tool call trung bình.

## 4. Nhóm lỗi

Khi phân tích thủ công, nên gắn nhãn:

- `routing_error`: orchestrator chọn sai agent.
- `schema_error`: hiểu sai bảng/cột/quan hệ.
- `aggregation_error`: sai group by, count, sum, distinct.
- `filter_error`: sai điều kiện lọc.
- `join_error`: sai join.
- `time_error`: sai xử lý ngày/tháng/timezone.
- `permission_error`: bị chặn do quyền hoặc guardrail.
- `execution_error`: SQL không chạy được.

## 5. Báo cáo tối thiểu

Một báo cáo so sánh nên có:

- tên experiment.
- commit hash.
- dataset và số mẫu.
- danh sách system.
- bảng metric tổng hợp.
- top lỗi theo nhóm.
- ví dụ câu hỏi thất bại đáng chú ý.

## 6. Cách đọc kết quả

Không chỉ nhìn exact match. Với SQL, hai câu khác nhau vẫn có thể cho cùng kết quả. Execution accuracy thường phản ánh trải nghiệm người dùng tốt hơn, nhưng cũng phụ thuộc dữ liệu test.

Nếu một system latency cao hơn nhưng accuracy chỉ tăng rất ít, cần cân nhắc chi phí. Nếu accuracy tăng mạnh ở câu hỏi phức tạp, có thể đáng giữ cho mode analysis hoặc auto-route.

## 7. Lưu ý

- So sánh phải dùng cùng dataset split.
- Model và temperature phải được ghi lại.
- Không so sánh kết quả từ database đã thay dữ liệu.
- Với LLM, nên chạy nhiều seed hoặc nhiều lần nếu muốn đo ổn định.
