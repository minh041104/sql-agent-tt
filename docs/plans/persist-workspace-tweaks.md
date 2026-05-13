# Kế hoạch - Lưu tinh chỉnh workspace

Tài liệu này mô tả cách lưu các tùy chỉnh nhỏ của workspace ở frontend mà không trộn với dữ liệu nghiệp vụ quan trọng.

## Bối cảnh

Frontend có nhiều trạng thái tiện ích như agent đang chọn, panel đang mở, layout chat, tùy chọn schema canvas và bộ lọc. Một phần có thể lưu local để tăng trải nghiệm, nhưng không nên nhầm với dữ liệu workspace thật trong metadata DB.

## Nguyên tắc

- Dữ liệu nghiệp vụ phải lưu ở backend theo workspace.
- Tùy chỉnh UI cá nhân có thể lưu localStorage.
- Khóa localStorage cần chứa user ID và workspace ID.
- Không lưu secret, query result lớn hoặc dữ liệu preview nhạy cảm.
- Khi workspace đổi, UI phải đọc đúng bộ tùy chỉnh tương ứng.

## File liên quan

- `frontend/src/store/useWorkspaceStore.js`: workspace hiện tại.
- `frontend/src/store/useAgentStore.js`: agent và model.
- `frontend/src/store/useSettingsStore.js`: thiết lập UI.
- `frontend/src/components/DataModeling/persistence.js`: lưu layout canvas.

## Dạng key đề xuất

Ví dụ:

```text
sql-agents:{userId}:{workspaceId}:settings
sql-agents:{userId}:{workspaceId}:{connectionId}:canvas
```

Không dùng key global như `sql-agents-settings` nếu dữ liệu có liên quan workspace.

## Dữ liệu nên lưu local

- Agent mode gần nhất.
- Panel đang mở.
- Kích thước sidebar.
- Layout canvas.
- Bộ lọc schema không nhạy cảm.
- Ngôn ngữ UI nếu là preference cá nhân.

## Dữ liệu không nên lưu local

- Database password.
- Access token.
- Full query result.
- Nội dung audit.
- Metadata nội bộ.
- File hoặc artifact nhạy cảm.

## Kiểm thử đề xuất

- Đổi workspace và kiểm tra UI không dùng nhầm setting.
- Logout/login user khác trên cùng browser.
- Xóa localStorage và kiểm tra app vẫn chạy.
- Schema canvas giữ layout khi reload.
- Secret không xuất hiện trong DevTools localStorage.
