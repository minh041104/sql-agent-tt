# Phase 9 - Quản trị người dùng

Phase này mô tả trang admin user management. Mục tiêu là để admin quản lý user, role, trạng thái tài khoản và session mà không cần truy cập trực tiếp metadata database.

## Mục tiêu

- Admin xem danh sách user.
- Admin tìm kiếm theo email hoặc tên.
- Admin xem chi tiết user.
- Admin đổi role hoặc trạng thái tài khoản.
- Admin thu hồi session khi cần.
- Admin xem audit event liên quan.

## File chính

- `frontend/src/routes/AdminUsersPage.jsx`: trang quản trị user.
- `frontend/src/components/admin/UserDetailDrawer.jsx`: drawer chi tiết user.
- `frontend/src/api/admin.js`: client gọi Admin API.
- `src/auth/admin_router.py`: route admin user.
- `src/auth/admin_service.py`: nghiệp vụ admin.
- `src/auth/admin_deps.py`: dependency yêu cầu admin.
- `src/auth/audit_router.py`: route audit nếu được bật.

## Endpoint tiêu biểu

- `GET /api/admin/users`: danh sách user.
- `GET /api/admin/users/{id}`: chi tiết user.
- `PATCH /api/admin/users/{id}`: cập nhật user.
- `POST /api/admin/users/{id}/sessions/revoke`: thu hồi session.
- `GET /api/admin/audit`: xem audit event.

## Quy tắc an toàn

- Chỉ platform admin được vào API admin.
- Không được tự xóa hoặc tự khóa admin cuối cùng.
- Không được hạ quyền admin cuối cùng trong hệ thống.
- Mọi hành động nhạy cảm cần ghi audit.
- Không trả password hash, OAuth token hoặc secret.

## UX đề xuất

- Bảng user có filter theo trạng thái và role.
- Drawer chi tiết hiển thị user, session gần đây, workspace membership và audit.
- Hành động nguy hiểm cần confirm rõ.
- Lỗi permission cần hiển thị dễ hiểu, không chỉ hiện mã HTTP.

## Kiểm thử đề xuất

- Non-admin vào `/admin/users` bị chặn.
- Admin xem được danh sách user.
- Admin đổi trạng thái user thường.
- Không thể khóa admin cuối cùng.
- Force logout làm user bị thu hồi phiên.
- Audit event được ghi cho hành động nhạy cảm.
