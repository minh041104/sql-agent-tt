# Kế hoạch - Scope guardrail

Scope guardrail kiểm soát truy vấn và hành động của agent để đảm bảo người dùng chỉ thao tác trong phạm vi được phép. Đây là lớp bảo vệ quan trọng khi hệ thống cho phép agent sinh SQL và gọi tool.

## Bối cảnh hiện tại

Backend có service guardrail trong `src/services/guardrails`:

- `manager.py`: điều phối kiểm tra.
- `policies.py`: chính sách.
- `models.py`: kiểu dữ liệu.
- `audit.py`: ghi audit.

SQL tool nằm ở `src/pipelines/agents/tools/sql_tools.py`. Connection và workspace permission được xử lý ở `src/services/connections.py` và `src/services/workspaces.py`.

## Mục tiêu

- Chặn truy vấn nguy hiểm khi user không có quyền.
- Không cho SQL agent truy cập metadata DB nội bộ.
- Không ẩn nhầm bảng business chỉ vì tên bảng trùng như `users`.
- Ràng buộc truy vấn theo active workspace và active connection.
- Ghi audit cho quyết định quan trọng.

## Nguyên tắc boundary mới

Không dùng danh sách tên bảng global như `INTERNAL_SCHEMA_TABLES` để quyết định bảng nội bộ. Boundary đúng là:

- Metadata DB nội bộ nằm ở database riêng.
- Bảng app nằm trong schema `APP_DB_SCHEMA`, mặc định `app`.
- User database là datasource phân tích và có thể có bảng tên `users`, `roles`, `audit_events`.
- Non-admin không được tạo connection tới metadata DB.
- Admin xem metadata qua Admin API, không qua SQL agent.

## Chính sách truy vấn

- Mặc định chỉ cho `SELECT` với user thường.
- Chặn `DROP`, `TRUNCATE`, `ALTER`, `CREATE`, `GRANT`, `REVOKE` nếu không có quyền rõ ràng.
- Chặn multi-statement nếu không được hỗ trợ an toàn.
- Giới hạn timeout và số dòng.
- Log truy vấn bị chặn cùng lý do.

## Kiểm thử đề xuất

- User database có bảng `users` vẫn hiển thị trong schema.
- Metadata DB bị chặn với non-admin.
- Query `DROP TABLE` bị chặn.
- Query đọc workspace khác bị chặn ở service layer.
- Guardrail ghi audit event khi chặn truy vấn.
- Truy vấn SELECT hợp lệ vẫn chạy bình thường.
