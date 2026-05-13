# Giải thích dự án SQL Agents

SQL Agents là một ứng dụng hỗ trợ tương tác với cơ sở dữ liệu bằng ngôn ngữ tự nhiên. Mục tiêu không chỉ là sinh SQL, mà còn tạo một workspace làm việc hằng ngày: chat, xem schema, phân tích kết quả, lưu tri thức, ghim dashboard và quản trị dữ liệu nội bộ.

## Vì sao cần nhiều agent

Một câu hỏi dữ liệu có thể thuộc nhiều kiểu khác nhau:

- Cần truy vấn: “Có bao nhiêu đơn hàng tháng này?”
- Cần phân tích: “Vì sao doanh thu giảm?”
- Cần hiểu schema: “Bảng nào liên kết với khách hàng?”
- Cần gợi ý: “Tôi nên hỏi gì tiếp?”
- Chỉ là chat ngắn: “Chào”.

Orchestrator phân loại intent rồi route sang agent phù hợp. Nhờ vậy UI không ép người dùng chọn đúng tab từ đầu.

## Tách metadata DB và user DB

Thiết kế mới dùng metadata DB riêng `sql_agents_meta`, schema `app`. Đây là dữ liệu nội bộ của SaaS: user, session, workspace, connection, memory, dashboard, audit. Database mà người dùng kết nối chỉ là nguồn dữ liệu phân tích.

Việc tách này giải quyết nhiều lỗi cũ:

- Không còn tạo bảng memory/guardrail runtime lẫn trong user database.
- Bảng nghiệp vụ tên `users` không bị ẩn nhầm.
- App data có `organization_id` và `workspace_id` để chuẩn bị multi-tenant.
- Admin xem dữ liệu nội bộ qua Admin API, không qua NL-to-SQL agent.

## Luồng chat

1. Frontend tạo user message và agent placeholder.
2. Gửi POST SSE tới `/api/query`.
3. Backend kiểm tra auth, workspace permission và active connection.
4. Guardrail kiểm tra input/scope.
5. Memory và Knowledge context được chuẩn bị.
6. Orchestrator route intent.
7. Agent stream token/tool/result.
8. Frontend cập nhật live status row và result panel.
9. Backend lưu conversation, run, tool call và memory.

## Luồng quản trị

Admin có thể quản lý user ở `/admin/users`, xem schema nội bộ ở `/admin/schema`, đọc audit qua Admin API và kiểm tra metadata bằng psql trong dev. Admin Schema đọc trực tiếp metadata DB `sql_agents_meta.app`, không phụ thuộc active connection.

## Ranh giới an toàn

- SQL tool chỉ nên chạy SELECT/WITH read-only.
- Non-admin bị chặn truy cập metadata database.
- Guardrail chặn SQL nguy hiểm và audit decision quan trọng.
- Retention service có trách nhiệm purge session/audit/deleted resources theo policy.

## Những phần nên phát triển tiếp

- UI chọn workspace và quản lý member/role chi tiết.
- Retention job chạy nền theo lịch.
- Vector search memory thật sự dùng embedding service/pgvector.
- Admin API cho audit, deletion jobs và export dữ liệu nội bộ.
- Test tenant isolation rộng hơn cho mọi resource.
