# Services backend

Thư mục `src/services` chứa logic nghiệp vụ dùng bởi router và pipeline agent.

## File và thư mục chính

- `workspaces.py`: tạo personal workspace, resolve context, kiểm tra membership.
- `connections.py`: quản lý database connection và secret.
- `knowledge.py`: Knowledge theo workspace.
- `dashboard.py`: Dashboard pin theo workspace.
- `orchestrator.py`: điều phối nghiệp vụ chat/orchestrator nếu có.
- `schema_visibility.py`: quyết định schema/table nào được hiển thị.
- `retention.py`: retention, soft delete và purge.
- `memory/`: semantic memory.
- `guardrails/`: chính sách an toàn truy vấn/tool.

## Vai trò service layer

Service layer là nơi nên đặt:

- kiểm tra permission.
- tenant isolation.
- validation nghiệp vụ.
- transaction.
- gọi repository.
- mã hóa/giải mã secret.
- mapping lỗi domain sang HTTP-friendly error.

Router nên gọi service thay vì tự query database trực tiếp, trừ trường hợp rất đơn giản.

## Workspace context

Hầu hết resource app phải có:

- `organization_id`
- `workspace_id`

Service phải resolve context trước khi query. Không tin workspace ID do frontend gửi nếu chưa kiểm tra membership/permission.

## Metadata access

Metadata DB nên dùng SQLAlchemy async thống nhất. Raw adapter như PostgreSQL/MySQL/SQLite chỉ dùng cho user datasource.

## Retention

Các dữ liệu như session, audit, conversation và deleted resource cần policy retention rõ:

- soft delete bằng `deleted_at`.
- purge theo số ngày cấu hình.
- audit giữ theo policy riêng.

## Kiểm thử

Ưu tiên test service cho:

- user workspace A không đọc resource workspace B.
- thiếu permission bị chặn.
- secret không bị lộ.
- soft delete/purge.
- fallback khi external dependency lỗi.
