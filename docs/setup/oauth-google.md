# Thiết lập OAuth Google

OAuth Google dùng Authlib ở backend và redirect qua FastAPI.

## URL local chuẩn

Nếu `.env` dùng localhost:

```env
APP_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:5173
```

Google Cloud Console cần Authorized redirect URI:

```text
http://localhost:8000/api/auth/google/callback
```

Khi test, mở app bằng `http://localhost:5173/login`. Không trộn với `127.0.0.1`.

## Biến môi trường

```env
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
```

## Các bước

1. Tạo OAuth Client trong Google Cloud Console.
2. Chọn Web application.
3. Thêm redirect URI đúng với `APP_BASE_URL`.
4. Thêm test user nếu app ở chế độ Testing.
5. Lưu client id/secret vào `.env`.
6. Restart backend.
7. Login lại từ `/login`.

## Lỗi thường gặp

- `mismatching_state`: host tạo state và host callback khác nhau, hoặc cookie bị xóa/chặn.
- `redirect_uri_mismatch`: URI trong Google Console không khớp `APP_BASE_URL`.
- Login xong không thành admin: email chưa nằm trong `INITIAL_ADMIN_EMAILS` hoặc chưa login lại sau khi đổi `.env`.
