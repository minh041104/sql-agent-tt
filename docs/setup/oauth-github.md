# Thiết lập OAuth GitHub

OAuth GitHub dùng backend endpoint `/api/auth/github/login` và callback `/api/auth/github/callback`.

## URL local chuẩn

Nếu dùng localhost:

```env
APP_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:5173
```

GitHub OAuth App cần callback URL:

```text
http://localhost:8000/api/auth/github/callback
```

## Biến môi trường

```env
GITHUB_CLIENT_ID=...
GITHUB_CLIENT_SECRET=...
```

## Các bước

1. Vào GitHub Developer Settings.
2. Tạo OAuth App.
3. Điền Homepage URL là frontend local.
4. Điền Authorization callback URL như trên.
5. Lưu client id/secret vào `.env`.
6. Restart backend.
7. Login từ `/login`.

## Email GitHub

Nếu profile GitHub không public email, backend gọi endpoint email của GitHub để lấy primary email. Nếu GitHub không trả email, login sẽ thất bại với lỗi không có email.
