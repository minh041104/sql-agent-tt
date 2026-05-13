# Phase 4 - Frontend router auth

Frontend hiện dùng React Router và Zustand auth store.

## Thành phần chính

- `frontend/src/store/useAuthStore.js`: trạng thái `unknown`, `loading`, `guest`, `authed`.
- `frontend/src/routes/ProtectedRoute.jsx`: chặn route cần login.
- `frontend/src/routes/AdminRoute.jsx`: chặn route cần admin.
- `frontend/src/api/auth.js`: API login/register/logout/me.

## Luồng auth

1. App mount, route protected gọi `refresh()` nếu status `unknown`.
2. `GET /api/auth/me` xác định user hiện tại.
3. Nếu `authenticated=true`, store user và kích hoạt storage theo user id.
4. Nếu guest, redirect login.

## Lưu ý local

Frontend dev nên dùng same-origin proxy `/api` để cookie ổn định. `frontend/.env.development` có thể để `VITE_API_BASE=`. Nếu OAuth dùng `localhost`, mở app bằng `http://localhost:5173`.
