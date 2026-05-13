# Kỹ năng: đơn giản hóa mã nguồn

Kỹ năng này dùng khi cần đọc một phần codebase và đề xuất hoặc thực hiện refactor nhỏ để mã dễ hiểu hơn, ít trùng lặp hơn và ít rủi ro hơn.

## Khi sử dụng

Dùng kỹ năng này khi nhiệm vụ là:

- làm code dễ đọc hơn.
- giảm duplication.
- tách hàm quá dài.
- đặt tên lại cho rõ nghĩa.
- loại bỏ nhánh logic thừa.
- gom validation lặp lại.
- chuẩn hóa pattern theo phần còn lại của repo.

Không dùng kỹ năng này để redesign lớn nếu chưa có yêu cầu rõ. Với repo SQL Agents, các thay đổi lớn về storage, auth, permission hoặc agent contract cần có kế hoạch và test riêng.

## Nguyên tắc

- Đọc code xung quanh trước khi sửa.
- Giữ hành vi cũ nếu user không yêu cầu đổi behavior.
- Ưu tiên pattern đã có trong repo.
- Không tự ý đổi API contract.
- Không tự ý đổi SSE event contract.
- Không tự ý bypass guardrail hoặc permission.
- Không đưa secret vào log, prompt hoặc test fixture.
- Thêm test khi refactor chạm logic quan trọng.

## Checklist trước khi sửa

1. Xác định file và chức năng đang được refactor.
2. Tìm caller chính.
3. Tìm test hiện có.
4. Xác định behavior cần giữ.
5. Chọn thay đổi nhỏ nhất đủ cải thiện.

## Checklist sau khi sửa

1. Chạy test liên quan.
2. Chạy build nếu sửa frontend.
3. Kiểm tra diff không chứa refactor ngoài phạm vi.
4. Kiểm tra không làm lộ secret hoặc dữ liệu nội bộ.
5. Ghi lại thay đổi chính cho người dùng.

## Lưu ý riêng cho repo này

- Backend dùng FastAPI, SQLAlchemy async và Alembic cho metadata DB.
- Metadata app nằm trong PostgreSQL schema `app`.
- SQL agent chỉ dùng user database, không dùng metadata DB.
- Frontend giữ phong cách dark Hextech và inline style/convention hiện có.
- Chat UX cần giữ Enter-to-send, Shift+Enter newline, stop streaming, copy SQL, save Knowledge và pin Dashboard.
