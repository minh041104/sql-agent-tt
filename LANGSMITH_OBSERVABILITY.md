# LangSmith Observability

LangSmith dùng để quan sát luồng agent, prompt, tool call và lỗi LLM trong quá trình phát triển. Tính năng này tùy chọn; app vẫn chạy khi không cấu hình LangSmith.

## Biến môi trường

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=...
LANGSMITH_PROJECT=sql-agents
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

Nếu không muốn tracing, đặt `LANGSMITH_TRACING=false`.

## Khi nào nên bật

- Debug orchestrator route sai agent.
- Kiểm tra SQL agent có gọi tool đúng input không.
- Theo dõi độ trễ LLM và tool.
- So sánh prompt/model giữa các lần thử nghiệm.
- Điều tra lỗi streaming nhưng backend log chưa đủ chi tiết.

## Dữ liệu nhạy cảm

Không gửi dữ liệu bí mật lên LangSmith nếu môi trường không cho phép. Query result, prompt, schema và message người dùng có thể xuất hiện trong trace tùy cấu hình chain/tool. Với dữ liệu thật, cần chính sách masking hoặc tắt tracing.

## Luồng debug gợi ý

1. Bật `LANGSMITH_TRACING=true`.
2. Restart backend để config được đọc lại.
3. Gửi một prompt trong chat.
4. Mở project LangSmith tương ứng.
5. Kiểm tra route decision, system prompt, tool input, tool output và final message.

LangSmith là observability cho LLM runtime. Các lỗi auth, permission, migration, database connection và Admin API vẫn cần xem backend log, test suite và metadata DB.
