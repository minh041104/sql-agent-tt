# Thư mục public

Thư mục `frontend/public` chứa tài nguyên tĩnh được Vite phục vụ trực tiếp ở root URL của frontend.

## Khi nào đặt file ở đây

Đặt file vào `public` khi:

- File cần URL tĩnh ổn định.
- File không cần import qua JavaScript.
- File không cần xử lý bởi bundler.
- File là favicon, logo tĩnh, manifest hoặc asset public đơn giản.

## Khi nào không đặt file ở đây

Không nên đặt ở `public` nếu:

- Asset chỉ dùng trong một component cụ thể.
- Asset cần hash/cache busting qua bundler.
- Asset là dữ liệu runtime nhạy cảm.
- Asset là file sinh ra từ build.

## Quy tắc sử dụng

Nếu có file:

```text
frontend/public/logo.svg
```

Frontend có thể tham chiếu bằng:

```text
/logo.svg
```

Không cần import trong React.

## Lưu ý bảo mật

Mọi file trong `public` đều có thể được người dùng tải trực tiếp. Không đặt secret, token, dump database hoặc thông tin nội bộ nhạy cảm trong thư mục này.
