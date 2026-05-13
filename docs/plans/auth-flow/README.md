# Auth flow - hồ sơ thiết kế

Thư mục này lưu lại các phase thiết kế auth trước đây. Phần lớn đã được triển khai và hiện được hợp nhất vào kiến trúc storage v2.

## Trạng thái hiện tại

- User, OAuth account và session nằm trong `app.users`, `app.oauth_accounts`, `app.sessions`.
- Email/password và Google/GitHub OAuth đã có backend/frontend flow.
- Admin role dùng `role='admin'` trên user.
- Workspace cá nhân được tạo tự động khi register/OAuth.
- Admin UI có `/admin/users` và `/admin/schema`.

## Các phase lịch sử

- Phase 1: nền tảng backend auth.
- Phase 2: OAuth backend.
- Phase 3: database connection backend.
- Phase 4: frontend router/auth.
- Phase 5: trang connection.
- Phase 6: workspace integration.
- Phase 7: deployment/docs.
- Phase 8: email/password auth.
- Phase 9: admin user management.

Các file phase không còn là checklist bắt buộc nguyên trạng. Khi có khác biệt, code hiện tại và README gốc là nguồn sự thật.

## Điểm cần chú ý khi phát triển tiếp

- Nếu thêm role/permission mới, seed qua Alembic và service `WorkspaceService`.
- Nếu thêm admin endpoint, dùng `require_admin`.
- Nếu thêm resource workspace-scoped, phải có `organization_id` và `workspace_id`.
- Không lưu secret thô trong metadata DB.
