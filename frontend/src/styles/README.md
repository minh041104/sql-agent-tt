# Styles frontend

Thư mục `frontend/src/styles` chứa CSS nền tảng của giao diện.

## File

- `tokens.css`: biến màu, spacing, shadow, border và các token dùng chung.
- `global.css`: reset nhẹ, body, typography và style global.

## Visual style

Ứng dụng đang dùng phong cách dark Hextech:

- nền tối xanh đen.
- điểm nhấn vàng/amber.
- cyan cho trạng thái kỹ thuật hoặc agent.
- border mảnh.
- typography gọn, dễ scan.

Khi thêm UI mới, nên giữ cùng ngôn ngữ thị giác thay vì tạo theme riêng.

## Nguyên tắc CSS

- Ưu tiên dùng token thay vì hard-code màu lặp lại.
- Không tạo section dạng card lồng card.
- Text trong button phải đủ chỗ trên mobile.
- Component cố định như toolbar, icon button, tile nên có kích thước ổn định.
- Tránh layout bị nhảy khi loading hoặc streaming.
- Không dùng màu chỉ để truyền thông tin quan trọng; cần có text/icon hỗ trợ.

## Responsive

- Kiểm tra desktop rộng, laptop và mobile.
- Sidebar cần có trạng thái thu gọn hoặc scroll hợp lý.
- Textarea/chat composer không được che action chính.
- Bảng và inspector cần overflow rõ ràng.

## Khi thêm token

1. Đặt tên theo ý nghĩa, không theo màu cụ thể nếu có thể.
2. Kiểm tra component đang dùng token tương tự chưa.
3. Tránh tạo nhiều biến chỉ khác rất nhỏ.
4. Kiểm tra contrast trên nền tối.
