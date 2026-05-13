# Kế hoạch - Data Modeling Canvas

Data Modeling Canvas là màn hình trực quan hóa schema database, bảng, cột và quan hệ. Mục tiêu là hỗ trợ người dùng hiểu dữ liệu trước khi chat hoặc viết truy vấn.

## Bối cảnh hiện tại

Frontend có thư mục `frontend/src/components/DataModeling` với các thành phần:

- `DataModelingCanvas.jsx`: canvas chính.
- `TableNode.jsx`: node bảng.
- `RelationshipEdge.jsx`: cạnh quan hệ.
- `TableInspector.jsx`: panel chi tiết bảng.
- `CanvasToolbar.jsx`: thanh công cụ.
- `layout.js`: logic bố cục.
- `persistence.js`: lưu trạng thái canvas.
- `relationshipModel.js`: chuẩn hóa quan hệ.

Backend cung cấp schema qua `src/routers/schemas.py` và introspector ở `src/adapters/database/schema_introspector.py`.

## Mục tiêu

- Hiển thị schema của active connection.
- Cho phép tìm bảng/cột nhanh.
- Hiển thị khóa chính, khóa ngoại, kiểu dữ liệu và mô tả.
- Cho phép preview dữ liệu có kiểm soát.
- Lưu layout theo user/workspace/connection để lần sau mở lại vẫn quen.

## Phạm vi dữ liệu

- Chỉ hiển thị user database của active connection.
- Không hiển thị metadata DB cho SQL agent hoặc user thường.
- Trang admin schema nội bộ là luồng riêng tại `/admin/schema`.
- Schema visibility phải dựa trên database boundary, không ẩn theo tên bảng global.

## UX đề xuất

- Canvas chiếm phần lớn màn hình.
- Sidebar hoặc inspector hiển thị chi tiết bảng được chọn.
- Search tập trung vào tên bảng, tên cột và mô tả.
- Toolbar có zoom, fit view, refresh schema và đổi layout.
- Bảng nhiều cột cần hiển thị gọn, có scroll nội bộ.

## Persistence

Trạng thái nên lưu theo khóa gồm:

- user ID
- workspace ID
- connection ID
- schema name
- canvas version

Dữ liệu nên gồm vị trí node, mức zoom, bảng đang mở và filter hiện tại. Không lưu dữ liệu preview nhạy cảm vào localStorage.

## Kiểm thử đề xuất

- Schema nhỏ dưới 10 bảng.
- Schema lớn trên 100 bảng.
- Bảng có nhiều khóa ngoại.
- Bảng không có khóa chính.
- Refresh schema sau khi database thay đổi.
- Đổi workspace/connection không dùng nhầm layout cũ.
