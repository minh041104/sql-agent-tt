# Kế hoạch kiểm thử end-to-end

E2E test kiểm tra luồng thật từ frontend tới backend, metadata DB và database phân tích.

## Luồng bắt buộc

1. Mở app ở đúng host (`localhost` hoặc `127.0.0.1`, không trộn).
2. Login hoặc register.
3. Tạo workspace cá nhân nếu chưa có.
4. Tạo database connection.
5. Đặt active connection.
6. Gửi prompt chat.
7. Xem result, copy SQL, lưu knowledge, pin dashboard.
8. Mở Admin Schema bằng admin account.

## Case chat

- Gửi “chào”: route `chat`, stream token, done.
- Gửi “có bao nhiêu ...”: route SQL, có result.
- Gửi câu phân tích: route Analysis.
- Gửi câu schema: route Schema Advisor.
- Stop stream giữa chừng: UI dừng loading và phase `cancelled`.

## Case admin

- Non-admin vào `/admin/users`: bị chặn.
- Admin vào `/admin/users`: xem danh sách user.
- Admin vào `/admin/schema`: thấy schema `app` và bảng nội bộ.
- Preview `app.users`: trả dữ liệu qua Admin API.

## Case lỗi

- Chưa login: request `/api/query` trả 401.
- Chưa active connection: request chat cần DB trả 409.
- Metadata DB chưa migrate: Alembic/health báo lỗi.
- OAuth trộn host: callback báo mismatching state.

## Kết quả kỳ vọng

- Backend không có stack trace 500.
- Frontend không hiển thị `Failed to fetch` khi server đang chạy.
- Cookie session tồn tại trên đúng host.
- `python -m unittest discover tests` pass.
- `npm run build` pass.
