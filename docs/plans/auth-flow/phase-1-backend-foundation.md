# Phase 1 - Nền tảng backend auth

Phase này đã hoàn tất và được thay thế bằng storage v2.

## Nội dung đã có trong code

- SQLAlchemy async engine trong `src/auth/db.py`.
- Model user/session/OAuth trong `src/auth/models.py`.
- Metadata schema `app` dùng chung cho toàn bộ dữ liệu nội bộ.
- Dependency `current_user` và `optional_user` trong `src/auth/deps.py`.
- Session cookie HTTP-only `sa_session`.

## Khác biệt so với thiết kế ban đầu

Thiết kế ban đầu chỉ tập trung auth. Code hiện tại đã mở rộng sang SaaS multi-tenant với organizations, workspaces, workspace_members, roles, permissions và resource_grants.

## Kiểm thử liên quan

- Login/register/OAuth smoke test.
- `GET /api/auth/me` khi có và không có cookie.
- Session hết hạn hoặc user bị deactivate.
- User mới có personal workspace.

## Quy tắc bảo trì

- Không tạo bảng bằng raw SQL runtime.
- Không dùng sync psycopg cho metadata repository mới.
- Không đọc ORM attribute sau rollback nếu object có thể bị expire; lưu primitive id sớm.
