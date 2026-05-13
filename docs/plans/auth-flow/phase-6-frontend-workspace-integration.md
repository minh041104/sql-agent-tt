# Phase 6 - Tích hợp workspace ở frontend

Phase này đưa khái niệm workspace vào trải nghiệm frontend. Backend đã có workspace mặc định cho user mới, nên frontend có thể hoạt động ngay cả khi chưa có màn hình quản trị workspace đầy đủ.

## Mục tiêu

- Đọc danh sách workspace của người dùng.
- Dùng active workspace mặc định khi client chưa chọn workspace.
- Gửi request theo workspace context mà không phá vỡ API cũ.
- Chuẩn bị UI để quản lý member, role và permission ở các phase sau.

## Backend liên quan

- `GET /api/workspaces`: lấy danh sách workspace người dùng có quyền truy cập.
- `POST /api/workspaces/{id}/switch`: chuyển active workspace.
- `src/services/workspaces.py`: resolve `WorkspaceContext`.
- `src/auth/deps.py`: dependency kiểm tra user, admin và permission.
- `src/auth/models.py`: các bảng `Organization`, `Workspace`, `WorkspaceMember`, `Role`, `Permission`.

## Frontend liên quan

- `frontend/src/store/useWorkspaceStore.js`: lưu workspace hiện tại ở frontend.
- `frontend/src/components/workspace/WorkspaceHeader.jsx`: header chính của workspace.
- `frontend/src/components/workspace/UserMenu.jsx`: menu tài khoản và admin.
- `frontend/src/routes/WorkspacePage.jsx`: trang workspace.
- `frontend/src/api/auth.js`: thông tin phiên đăng nhập.

## Quy tắc UX

- Nếu user chỉ có một workspace, UI không nên làm rối bằng selector quá lớn.
- Nếu có nhiều workspace, selector cần hiển thị tên workspace rõ ràng.
- Khi switch workspace, cần refresh dữ liệu phụ thuộc: connection, chat thread, knowledge, dashboard.
- Cấu hình giao diện cá nhân có thể lưu theo user, nhưng dữ liệu nghiệp vụ phải theo workspace.

## Quy tắc kỹ thuật

- API cũ vẫn dùng active workspace mặc định.
- API mới nên nhận workspace từ path hoặc context server-side.
- Frontend không được tự tin vào workspace ID nếu backend chưa xác thực permission.
- Query cache nên có workspace ID trong key để tránh lẫn dữ liệu.

## Kiểm thử đề xuất

- User mới đăng nhập và thấy personal workspace.
- Switch workspace rồi reload trang vẫn đúng context.
- Connection, knowledge và dashboard đổi theo workspace.
- User không phải member không truy cập được workspace.
- UI hiển thị lỗi rõ khi workspace bị xóa hoặc user mất quyền.
