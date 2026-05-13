# Hệ thống benchmark

Tài liệu này mô tả các hệ thống được benchmark trong `scripts/benchmark/systems.py` và cách thêm system mới.

## Hệ thống hiện có

Auto-registered trong `systems.py`:

| Tên | Kind | Mô tả |
|---|---|---|
| `baseline_v1` | `baseline` | Single-LLM zero-shot. Schema markdown được pre-inject vào prompt, không tool. Không có exploration. |
| `sql_agent_starter` | `agent` | ReAct agent với 2 tools: `get_schema(table_filter)` + `execute_sql(query)`. Default cho user-facing SQL chat. |
| `sql_agent_with_retry` | `agent` | `sql_agent_starter` wrap trong outer LangGraph: validate → retry với explicit reminder nếu `execute_sql` lỗi. Max 3 retries. Đóng góp chính là quantifiable self-correction layer. |
| `analysis_agent` | `agent` | ReAct với `get_schema` + `execute_sql` + `make_chart` + 3 specialized analysis tools (`detect_anomalies`, `compare_periods`, `decompose_change`). Format reply theo template insight. Có 2 ablation flag: `enable_analysis_tools` (default True) và `enable_few_shot` (default False, append `ANALYSIS_FEW_SHOT_BLOCK` vào prompt). Dùng cho compound task benchmark, KHÔNG dùng cho Spider/BIRD. |
| `schema_advisor_agent` | `agent` | Tư vấn PK/FK/index/normalization. Ít dùng cho NL2SQL benchmark. |
| `brainstorm_agent` | `agent` | Sinh follow-up questions. Ít dùng cho NL2SQL benchmark. |

## Contract

`BenchmarkSystemSpec` (`systems.py`):

```python
@dataclass(frozen=True)
class BenchmarkSystemSpec:
    name: str                # e.g. "sql_agent_with_retry"
    kind: str                # "baseline" | "agent"
    description: str
    comparison_label: str    # hiển thị trong bảng comparison
    agent_name: str | None   # for kind=agent: profile name trong registry
```

Runner tự dispatch theo `kind`:

- `agent` → `run_agent_system(client, question, agent_name=spec.agent_name, ...)`
- `baseline` → `run_baseline_system(question, schema_markdown, ...)`

## Thêm system mới

1. Nếu là agent profile mới: thêm vào `src/pipelines/agents/profiles.py`, register builder trong `src/pipelines/agents/registry.py`. `_build_registry` trong `systems.py` sẽ auto-pick up.
2. Nếu là baseline mới (different prompt / different LLM stack): thêm entry vào `_build_registry` với `kind="baseline"`, viết `run_<name>_system` trong `run.py` và mở rộng `run_system` dispatcher.

## Multi-agent benchmark

Hiện benchmark gọi trực tiếp 1 system per question, **bỏ qua orchestrator**. Lý do: Spider/BIRD đều là pure SQL intent, orchestrator không thêm value, chỉ tốn 1 LLM call routing.

Khi cần benchmark routing accuracy (orchestrator chọn đúng agent giữa SQL/analysis/schema/brainstorm), cần dataset riêng có nhãn intent — không phải Spider/BIRD. Ghi case_id, expected_intent, actual_intent, route_confidence theo plan trong [MULTI_AGENT_BENCHMARK_PLAN.md](../../MULTI_AGENT_BENCHMARK_PLAN.md).

## Compound task benchmark — system variants

Cho **Loại B benchmark** (compound analytical task, đo tool routing chứ không phải SQL execution), system variants được tạo bởi `build_analysis_agent()` với 2 flag thay vì registry:

| Variant label | `enable_analysis_tools` | `enable_few_shot` |
|---|---|---|
| `tools_off` | False | False |
| `tools_on` | True | False |
| `tools_on_few_shot` | True | True |

Khác với Loại A (Spider/BIRD) — variants được register trong `systems.py` — Loại B variants tạo on-the-fly trong [scripts/manual_test_analysis.py:run_condition](../manual_test_analysis.py). Không cần tạo `BenchmarkSystemSpec` riêng vì cùng 1 agent code (`analysis_agent`), chỉ khác config.

## Smoke test trước khi chạy lớn

```bash
uv run python -m scripts.benchmark.run --db-id concert_singer --limit 3 \
  --systems sql_agent_with_retry,baseline_v1
```

Kiểm tra:

1. Cả 2 system trả về SQL.
2. `match=True` cho ít nhất câu đầu (nếu không, debug schema/connection).
3. `tool_calls=2` cho agent (1 get_schema + 1 execute_sql), `tool_calls=0` cho baseline.
4. Tokens/latency hợp lý.
5. JSONL output chứa đầy đủ fields (predicted_sql, predicted_rows, execution_match, latency_ms, ...).
