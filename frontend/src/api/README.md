# API client frontend

Thư mục `frontend/src/api` chứa các hàm gọi backend. Mục tiêu là gom logic `fetch`, parse response và xử lý lỗi ở một nơi, để component không phải tự lặp lại boilerplate.

## File hiện có

- `auth.js`: đăng ký, đăng nhập, logout, lấy user hiện tại.
- `connections.js`: tạo, test, active và xóa database connection.
- `threads.js`: conversation thread.
- `agents.js`: gửi prompt và nhận kết quả agent.
- `knowledge.js`: lưu và đọc Knowledge.
- `dashboard.js`: pin và đọc Dashboard.
- `admin.js`: Admin API cho user và schema nội bộ.

## Quy tắc chung

- Luôn gọi backend qua helper thống nhất nếu file đã có pattern.
- Giữ `credentials: "include"` khi API dùng cookie/session.
- Không swallow lỗi backend. Hãy trả lỗi đủ thông tin để UI hiển thị rõ.
- Không log payload nhạy cảm như password hoặc database secret.
- Không tự quyết định permission ở frontend. Frontend chỉ điều hướng và hiển thị; backend là nguồn kiểm tra quyền cuối cùng.

## Workspace context

Storage v2 dùng workspace context. API cũ có thể dựa vào active workspace mặc định. API mới nên ưu tiên path rõ ràng, ví dụ:

```text
/api/workspaces/{workspaceId}/...
```

Khi dùng cache key, cần đưa workspace ID vào key nếu dữ liệu phụ thuộc workspace.

## Admin API

`admin.js` chỉ nên dùng trong route admin. Các API admin yêu cầu tài khoản có quyền platform admin hoặc permission tương ứng.

Ví dụ nhóm chức năng:

- User management.
- Audit.
- Schema metadata nội bộ.

## Xử lý lỗi

Các lỗi thường gặp:

- `401`: chưa đăng nhập hoặc session hết hạn.
- `403`: không đủ quyền.
- `404`: resource không tồn tại hoặc không thuộc workspace.
- `409`: thiếu active connection hoặc trạng thái conflict.
- `500`: lỗi backend.

UI nên hiển thị thông báo thân thiện, nhưng vẫn giữ thông tin kỹ thuật tối thiểu cho debug trong development.
