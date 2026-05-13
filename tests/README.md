# Tests

Thư mục `tests` chứa test regression cho backend và một số hành vi quan trọng của agent/streaming/storage.

## Chạy toàn bộ test

Từ root repo:

```bash
uv run python -m unittest discover tests
```

Nếu đã kích hoạt môi trường ảo phù hợp, có thể chạy:

```bash
python -m unittest discover tests
```

## Khi nào cần thêm test

Thêm hoặc cập nhật test khi thay đổi:

- auth/session/admin.
- workspace hoặc tenant isolation.
- permission.
- database connection.
- schema visibility.
- guardrail.
- memory.
- streaming chat.
- logic strip SQL khỏi output.
- migration/storage model.

## Nhóm test nên có

- Auth: register, login, logout, session revoke.
- Admin: non-admin bị chặn, admin xem user/schema.
- Workspace: user workspace A không đọc/sửa workspace B.
- Connection: secret không lộ, active connection đúng scope.
- Schema visibility: bảng business tên `users` vẫn visible.
- Guardrail: SQL nguy hiểm bị chặn.
- Memory: insert/search/fallback/soft delete.
- Streaming: phase, cancel, strip SQL.

## Lưu ý về database test

Một số test có thể cần metadata DB PostgreSQL và Alembic migration. Trước khi chạy nhóm storage:

```bash
uv run python scripts/create_meta_db.py
uv run alembic upgrade head
```

Test không nên phụ thuộc vào dữ liệu cá nhân trong máy dev. Nếu cần seed data, tạo fixture rõ trong test.

## Quy tắc viết test

- Test phải độc lập, không phụ thuộc thứ tự.
- Không gọi LLM thật trong unit test mặc định.
- Mock external service khi có thể.
- Không ghi secret thật vào fixture.
- Tên test nên mô tả hành vi, không chỉ mô tả implementation.
