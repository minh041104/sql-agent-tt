# Kế hoạch benchmark nhiều agent

Tài liệu này mô tả benchmark riêng cho orchestration giữa các agent. Mục tiêu là đo khả năng chọn đúng agent và hoàn thành workflow thay vì chỉ đo một câu SQL đơn lẻ.

## Agent cần đánh giá

- Orchestrator: phân loại intent và route.
- SQL Agent: tạo và chạy truy vấn read-only.
- Analysis Agent: giải thích kết quả và tìm insight.
- Schema Advisor: tư vấn cấu trúc schema, khóa, index, normalization.
- Brainstorm Agent: gợi ý câu hỏi tiếp theo.

## Bộ câu hỏi mẫu

- SQL: “Có bao nhiêu bản ghi trong bảng users?”, “Top 5 khách hàng theo doanh thu là ai?”
- Analysis: “Vì sao doanh thu tháng trước giảm?”, “Có điểm bất thường nào trong dữ liệu không?”
- Schema: “Schema này có thiếu index cho foreign key không?”
- Brainstorm: “Tôi nên hỏi gì tiếp để hiểu dữ liệu bán hàng?”
- Chat: “Chào”, “Bạn làm được gì?”

## Metric

- Route accuracy.
- Tool success rate.
- SQL execution success rate.
- Guardrail false positive/false negative.
- Latency p50/p95.
- User-facing answer quality.
- SSE completeness: route, start, token/tool/result, message, done.

## Quy tắc đánh giá

Một case SQL được xem là pass khi route hợp lý, SQL chỉ đọc, query chạy được, result đúng và UI vẫn giữ `result.sql` riêng với prose sạch. Một case analysis được xem là pass khi giải thích dựa trên dữ liệu, không bịa số và nêu giới hạn nếu dữ liệu chưa đủ.

## LangSmith

Khi bật tracing, mỗi case nên gắn metadata gồm `case_id`, `agent`, `expected_intent`. Điều này giúp lọc trace theo case và so sánh prompt/model sau này.
