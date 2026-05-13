# Utils frontend

Thư mục `frontend/src/utils` chứa các helper nhỏ, không phụ thuộc nhiều vào React component.

## File hiện có

- `typeColor.js`: ánh xạ kiểu dữ liệu hoặc loại thông tin sang màu hiển thị.

## Khi nào thêm utility

Thêm vào `utils` khi logic:

- được dùng ở nhiều component.
- không chứa side effect lớn.
- không phụ thuộc trực tiếp vào DOM phức tạp.
- có thể kiểm thử độc lập nếu cần.

## Khi nào không nên thêm

Không nên đưa vào `utils` nếu:

- logic chỉ dùng trong một component.
- logic là API client, nên đặt ở `api`.
- logic là state, nên đặt ở `store`.
- logic là layout riêng của Data Modeling Canvas, nên đặt trong thư mục `DataModeling`.

## Quy tắc

- Hàm nên nhỏ và có tên rõ.
- Tránh helper quá chung chung như `misc.js`.
- Không lưu biến runtime global trong utility.
- Nếu helper xử lý dữ liệu người dùng, cần chịu được input thiếu hoặc sai kiểu.
