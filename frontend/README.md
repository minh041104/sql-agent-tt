# Frontend SQL Agents

Frontend là ứng dụng React/Vite cho SQL Agents. Ứng dụng cung cấp workspace chat, quản lý database connection, schema explorer, Knowledge, Dashboard, trang trợ giúp và khu vực admin.

## Công nghệ chính

- React + Vite.
- React Router cho routing.
- Zustand cho state phía client.
- TanStack Query cho data fetching/cache nếu route hoặc component cần.
- CSS thuần với token trong `frontend/src/styles`.
- i18n nội bộ trong `frontend/src/i18n`.

## Cấu trúc thư mục

```text
frontend/
  public/                 Tài nguyên public tĩnh
  src/
    api/                  API client gọi backend
    components/           Component dùng lại trong workspace
    components/DataModeling/
                            Canvas trực quan hóa schema
    help/                 Nội dung trang trợ giúp song ngữ
    hooks/                Hook dùng lại
    i18n/                 Locale và helper dịch
    routes/               Trang chính theo route
    store/                Zustand store
    styles/               Token và global CSS
    utils/                Helper nhỏ
```

## Cài đặt và chạy

Từ thư mục `frontend`:

```bash
npm install
npm run dev
```

Mặc định Vite chạy ở:

```text
http://localhost:5173
```

Nếu backend chạy cùng origin hoặc được proxy, `VITE_API_BASE` có thể để trống. Trong development hiện tại `frontend/.env.development` dùng:

```text
VITE_API_BASE=
```

Nếu frontend và backend chạy khác origin, đặt:

```text
VITE_API_BASE=http://127.0.0.1:8000
```

## Build production

```bash
npm run build
```

Kết quả build nằm trong:

```text
frontend/dist
```

Backend có thể mount SPA từ thư mục này khi chạy `src.app:app`.

## Route chính

- `/`: workspace chat chính.
- `/login`: đăng nhập.
- `/register`: đăng ký.
- `/auth/callback`: nhận OAuth callback.
- `/databases`: quản lý connection.
- `/workspace`: workspace settings cơ bản.
- `/settings`: thiết lập cá nhân.
- `/help`: trợ giúp.
- `/admin`: trang admin tổng quan.
- `/admin/users`: quản lý user.
- `/admin/schema`: xem schema metadata nội bộ.

## API client

Các file trong `frontend/src/api` bọc `fetch` và giữ shape response nhất quán:

- `auth.js`: login, register, logout, me.
- `connections.js`: database connection.
- `threads.js`: conversation thread.
- `agents.js`: chat/query.
- `knowledge.js`: Knowledge.
- `dashboard.js`: Dashboard pin.
- `admin.js`: Admin API.

## State phía client

- `useAuthStore`: user hiện tại và trạng thái đăng nhập.
- `useWorkspaceStore`: workspace hiện tại.
- `useAgentStore`: agent mode và model đang chọn.
- `useSettingsStore`: tùy chọn giao diện.

State nghiệp vụ vẫn phải lấy từ backend. Local store chỉ dùng cho trải nghiệm UI và cache nhẹ.

## Nguyên tắc UX

- Giữ visual style dark Hextech hiện tại.
- Không thay đổi backend contract nếu chỉ cải thiện frontend.
- Chat composer cần ổn định khi textarea tăng chiều cao.
- Khi streaming, không kéo viewport xuống nếu user đã scroll lên.
- Các action như copy SQL, save Knowledge và pin Dashboard phải luôn nằm ở vị trí dễ đoán.

## Kiểm tra nhanh

```bash
npm run build
```

Sau khi build, mở app và kiểm tra:

- Login/logout.
- Tạo connection.
- Chat bằng active connection.
- Schema explorer.
- Admin schema nếu tài khoản có quyền admin.
