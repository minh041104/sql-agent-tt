# Kế hoạch - Công cụ biểu đồ cho Analysis Agent

Tài liệu này mô tả hướng phát triển công cụ biểu đồ cho Analysis Agent. Mục tiêu là để agent không chỉ trả lời bằng văn bản hoặc SQL, mà còn có thể tạo cấu hình biểu đồ có thể render ngay trong frontend.

## Bối cảnh hiện tại

Frontend đã có `frontend/src/components/charts/InlineChart.jsx` để hiển thị biểu đồ inline. Backend có nhóm tool trong `src/pipelines/agents/tools/chart_tools.py`. Analysis Agent nằm ở `src/pipelines/agents/nodes/analysis_agent.py` và prompt ở `src/pipelines/agents/prompts/analysis.py`.

## Mục tiêu

- Agent có thể chọn loại biểu đồ phù hợp với dữ liệu.
- Output biểu đồ có contract ổn định để frontend render.
- Không trộn dữ liệu lớn trực tiếp vào message nếu có thể lưu artifact.
- Giữ trải nghiệm chat mượt: trạng thái tool rõ, kết quả hiển thị có thể copy/pin.

## Contract biểu đồ đề xuất

Một artifact biểu đồ nên có các trường chính:

- `type`: loại artifact, ví dụ `chart`.
- `chartType`: `bar`, `line`, `area`, `pie`, `scatter`, `table`.
- `title`: tiêu đề ngắn.
- `description`: mô tả ngắn nếu cần.
- `xKey`: cột dùng làm trục X.
- `yKeys`: danh sách cột số.
- `series`: cấu hình series nếu cần nhiều đường/cột.
- `data`: dữ liệu đã giới hạn kích thước.
- `sourceQuery`: SQL tạo ra dữ liệu, nếu được phép hiển thị.
- `metadata`: đơn vị, currency, timezone, sample size.

## Quy tắc chọn biểu đồ

- Dữ liệu theo thời gian: ưu tiên line hoặc area.
- So sánh category: ưu tiên bar.
- Tỷ trọng ít nhóm: pie hoặc donut, nhưng tránh khi quá nhiều nhóm.
- Tương quan hai biến số: scatter.
- Dữ liệu chi tiết nhiều cột: table.
- Nếu dữ liệu không đủ hoặc kiểu cột mơ hồ, agent nên giải thích thay vì ép biểu đồ.

## Backend cần giữ

- Không thay đổi SSE contract chính nếu chưa cần.
- Artifact có thể đi qua `message_artifacts` trong storage v2.
- Tool phải giới hạn số dòng trả về để tránh payload quá lớn.
- SQL phải tiếp tục đi qua guardrail và active connection.

## Frontend cần giữ

- `InlineChart` phải chịu được dữ liệu thiếu trường phụ.
- Khi chart lỗi render, UI nên fallback sang bảng dữ liệu hoặc JSON tóm tắt.
- Action row của message vẫn giữ copy, save, pin nếu applicable.
- Theme phải theo dark Hextech hiện tại, không làm redesign riêng.

## Kiểm thử đề xuất

- Prompt tạo biểu đồ doanh thu theo tháng.
- Prompt so sánh top 10 sản phẩm.
- Prompt có dữ liệu quá lớn và kiểm tra sampling/limit.
- Prompt không có cột số và kiểm tra fallback.
- Copy/pin message có chart không làm mất nội dung.
