# Auth module

Thư mục `src/auth` xử lý đăng nhập, session, OAuth, admin, role, permission và model metadata nội bộ.

## File chính

- `models.py`: SQLAlchemy models cho user, session, workspace, role, permission và các resource app.
- `db.py`: engine/session cho metadata DB.
- `router.py`: route auth người dùng.
- `accounts.py`: tạo user, đăng nhập và logic tài khoản.
- `passwords.py`: hash, verify và policy mật khẩu.
- `sessions.py`: tạo/thu hồi session.
- `oauth.py`: Google/GitHub OAuth.
- `deps.py`: dependency lấy current user, workspace context và permission.
- `roles.py`: permission code và role mặc định.
- `admin_deps.py`: dependency admin.
- `admin_router.py`: Admin API quản lý user.
- `admin_service.py`: nghiệp vụ admin.
- `audit_router.py`: API audit.
- `crypto.py`: mã hóa secret.
- `rate_limit.py`: rate limit nhẹ cho auth.

## Auth flow

Backend hỗ trợ:

- email/password.
- Google OAuth.
- GitHub OAuth.
- session cookie.
- logout phiên hiện tại.
- logout tất cả phiên.

Sau khi user mới được tạo, hệ thống tự tạo personal organization/workspace mặc định.

## Permission model

Storage v2 dùng permission code rõ ràng, ví dụ:

- `connection.read`
- `connection.write`
- `chat.run`
- `knowledge.write`
- `dashboard.manage`
- `admin.audit.read`

Service layer phải resolve workspace trước, sau đó kiểm tra permission trước khi đọc/ghi resource.

## Admin

Platform admin dùng Admin API riêng. Admin không nên quản trị metadata bằng SQL agent.

Quy tắc an toàn:

- Không hạ quyền admin cuối cùng.
- Không khóa admin cuối cùng.
- Ghi audit cho hành động nhạy cảm.
- Không trả password hash hoặc secret.

## Metadata models

`models.py` là nơi tập trung model app nội bộ. Các model nên có:

- `organization_id` nếu resource thuộc tenant.
- `workspace_id` nếu resource thuộc workspace.
- `created_at`, `updated_at`.
- `deleted_at` nếu hỗ trợ soft delete.
- index theo tenant/workspace cho truy vấn phổ biến.

## Lỗi thường gặp

- `401`: chưa đăng nhập, cookie sai domain hoặc session hết hạn.
- `403`: đã đăng nhập nhưng thiếu quyền.
- OAuth `mismatching_state`: callback dùng host khác với host bắt đầu login, ví dụ trộn `localhost` và `127.0.0.1`.
- Không có quyền admin sau login: user chưa được promote hoặc session cũ chưa refresh.

## Kiểm thử

```bash
uv run python -m unittest discover tests
```

Nên có test cho:

- register/login/logout.
- session revoke.
- admin permission.
- workspace isolation.
- bootstrap admin.
