# Phase 2 - OAuth backend

OAuth backend hiện hỗ trợ Google và GitHub.

## Endpoint hiện tại

- `GET /api/auth/google/login`
- `GET /api/auth/google/callback`
- `GET /api/auth/github/login`
- `GET /api/auth/github/callback`

Sau callback thành công, backend tạo session và redirect về `FRONTEND_BASE_URL/auth/callback?status=ok`.

## Lưu ý quan trọng

OAuth state dùng session middleware cookie `sa_oauth_state`. Cookie này phụ thuộc host. Local dev phải dùng một cặp host nhất quán: `localhost` với `localhost`, hoặc `127.0.0.1` với `127.0.0.1`.

## Admin bootstrap

Trong OAuth callback, `_promote_initial_admin(user)` sẽ promote nếu email nằm trong `INITIAL_ADMIN_EMAILS`. Nếu user đã có session cũ, chỉ refresh trang không chạy callback. Cần logout/login lại.

## Bảo trì

- Token OAuth được mã hóa trước khi lưu.
- Nếu provider không trả email, login phải fail rõ ràng.
- Khi update OAuth account, vẫn đảm bảo personal workspace tồn tại.
