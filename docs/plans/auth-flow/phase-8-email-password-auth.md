# Phase 8 - Đăng nhập bằng email và mật khẩu

Phase này bổ sung phương thức đăng nhập nội bộ bằng email và mật khẩu, song song với OAuth. Đây là luồng cần thiết cho môi trường demo, nội bộ hoặc khi người dùng không dùng Google/GitHub.

## Endpoint chính

- `POST /api/auth/register`: đăng ký tài khoản mới.
- `POST /api/auth/login`: đăng nhập bằng email và mật khẩu.
- `POST /api/auth/logout`: đăng xuất phiên hiện tại.
- `POST /api/auth/logout/all`: thu hồi toàn bộ phiên của user.
- `POST /api/auth/password/change`: đổi mật khẩu.
- `GET /api/auth/me`: lấy thông tin user hiện tại.

## File chính

- `src/auth/router.py`: định nghĩa route auth.
- `src/auth/accounts.py`: nghiệp vụ tạo user và xác thực.
- `src/auth/passwords.py`: hash, verify và policy mật khẩu.
- `src/auth/sessions.py`: quản lý session.
- `src/auth/models.py`: model user/session.
- `frontend/src/routes/LoginPage.jsx`: trang đăng nhập.
- `frontend/src/routes/RegisterPage.jsx`: trang đăng ký.
- `frontend/src/store/useAuthStore.js`: trạng thái auth frontend.

## Chính sách mật khẩu

Các biến môi trường nên được dùng để điều chỉnh chính sách:

- `PASSWORD_MIN_LENGTH`
- `PASSWORD_REQUIRE_UPPERCASE`
- `PASSWORD_REQUIRE_LOWERCASE`
- `PASSWORD_REQUIRE_NUMBER`
- `PASSWORD_REQUIRE_SPECIAL`

Trong development có thể đặt chính sách mềm hơn. Trong production nên yêu cầu độ dài đủ lớn và bật rate limit.

## Luồng đăng ký

1. Frontend gửi email, tên và mật khẩu.
2. Backend chuẩn hóa email.
3. Backend kiểm tra email đã tồn tại chưa.
4. Mật khẩu được hash bằng thuật toán an toàn.
5. User mới được tạo.
6. Service workspace tạo personal organization/workspace mặc định.
7. Backend tạo session và trả thông tin user.

## Luồng đăng nhập

1. User nhập email và mật khẩu.
2. Backend kiểm tra rate limit.
3. Backend verify password hash.
4. Nếu hợp lệ, tạo session.
5. Frontend lưu trạng thái đã đăng nhập qua cookie/session.

## Rủi ro cần chú ý

- Không log mật khẩu hoặc token.
- Không trả password hash trong API.
- Không tiết lộ email tồn tại hay không bằng thông báo quá chi tiết ở production.
- Cần thu hồi session khi user bị khóa.
- Cần bảo vệ admin bootstrap để không tạo admin tùy tiện.

## Kiểm thử đề xuất

- Đăng ký user mới thành công.
- Đăng ký trùng email bị từ chối.
- Login sai mật khẩu bị từ chối.
- Login đúng mật khẩu tạo session.
- Logout làm `/api/auth/me` trả 401.
- Đổi mật khẩu làm mật khẩu cũ không còn dùng được.
