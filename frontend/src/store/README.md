# Store frontend

Thư mục `frontend/src/store` chứa Zustand store cho trạng thái phía client.

## Store hiện có

- `useAuthStore.js`: user hiện tại, trạng thái đăng nhập và helper auth.
- `useWorkspaceStore.js`: workspace hiện tại và danh sách workspace.
- `useAgentStore.js`: agent mode, model và cấu hình agent.
- `useSettingsStore.js`: thiết lập giao diện.
- `agentModelOptions.js`: danh sách model/agent option cho UI.

## Nguyên tắc

- Store chỉ lưu trạng thái cần cho UI.
- Dữ liệu backend quan trọng nên lấy từ API/cache, không xem store là source of truth lâu dài.
- Không lưu password, database secret hoặc token nhạy cảm.
- Preference có liên quan workspace phải phân tách theo workspace.
- Khi logout, cần clear state người dùng.

## Auth store

Auth store nên phản ánh dữ liệu từ `/api/auth/me`. Nếu backend trả `401`, frontend phải chuyển về trạng thái chưa đăng nhập.

## Workspace store

Workspace store cần giữ:

- workspace hiện tại.
- danh sách workspace user có quyền.
- trạng thái loading/error.

Khi workspace thay đổi, các dữ liệu phụ thuộc như connection, thread, knowledge và dashboard cần refresh.

## Agent store

Agent store giữ lựa chọn UI như:

- agent mode.
- model.
- tùy chọn routing nếu có.

Không lưu prompt history nhạy cảm lâu dài nếu chưa có chính sách retention rõ.

## Kiểm thử thủ công

- Reload sau login.
- Logout rồi login bằng user khác.
- Switch workspace.
- Đổi agent mode và gửi chat.
- Xóa localStorage và kiểm tra app khởi tạo lại bình thường.
