"""
Spider benchmark harness — runs one or more benchmark systems over a subset of
the Spider dev set and writes per-question results to JSONL.

Each selected system is evaluated on the same question set. Supported systems
are resolved from ``scripts.benchmark.systems`` and currently include the SQL
agent profiles plus the single-LLM baseline.

Usage::

    python -m scripts.benchmark.run --db-id concert_singer --limit 20
    python -m scripts.benchmark.run --db-id concert_singer --systems sql_agent_starter,baseline_v1
    python -m scripts.benchmark.run --list-systems
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from scripts.benchmark.comparison_report import DEFAULT_COMPARISON_PATH, update_comparison_report
from scripts.benchmark.systems import (
    BenchmarkSystemSpec,
    list_benchmark_systems,
    resolve_benchmark_systems,
)
from src.adapters.database import (
    DatabaseConnectionError,
    PostgresClient,
    QueryResult,
    SchemaIntrospector,
)
from src.core.observability import (
    build_runnable_config,
    flush_observability,
    get_langsmith_project,
    langsmith_is_enabled,
    langsmith_trace,
    merge_metadata,
    merge_tags,
)
from src.pipelines.agents.registry import build_agent_by_name

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv(override=True)

logger = logging.getLogger(__name__)

DEFAULT_SPIDER_ROOT = Path("data/spider")
DEFAULT_RESULTS_DIR = Path("benchmark_results")
BENCHMARK_SCHEMA_VERSION = 2

BASELINE_PROMPT = """You are a SQL expert. Given the following PostgreSQL schema:

{schema}

Write a single PostgreSQL SELECT query that answers this question:

{question}

Return ONLY the SQL query. No explanation, no markdown, no code fences."""


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class RunOutcome:
    """Result of running one benchmark system on one question."""

    predicted_sql: str
    predicted_rows: list[list[Any]] = field(default_factory=list)
    predicted_columns: list[str] = field(default_factory=list)
    execution_error: str | None = None
    execution_match: bool = False
    latency_ms: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    tool_calls: int = 0


@dataclass
class QuestionResult:
    db_id: str
    question_id: int
    question: str
    gold_sql: str
    gold_rows: list[list[Any]]
    gold_columns: list[str]
    gold_error: str | None
    benchmark_version: int
    system_names: list[str]
    systems: dict[str, RunOutcome]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _rows_to_tuples(rows: list[dict[str, Any]], columns: list[str]) -> list[tuple]:
    return [tuple(r.get(c) for c in columns) for r in rows]


def execution_match(
    pred: QueryResult | None,
    gold: QueryResult | None,
    gold_sql: str,
) -> bool:
    """
    Execution accuracy check.

    - Order-sensitive compare if gold SQL contains ORDER BY.
    - Order-insensitive compare otherwise.
    - Column labels are ignored; only the tuple of values matters, keyed by
      positional order in each row.
    """
    if pred is None or gold is None:
        return False
    if len(pred.columns) != len(gold.columns):
        return False
    pred_rows = _rows_to_tuples(pred.rows, pred.columns)
    gold_rows = _rows_to_tuples(gold.rows, gold.columns)
    has_order_by = bool(re.search(r"\bORDER\s+BY\b", gold_sql, re.IGNORECASE))
    if has_order_by:
        return pred_rows == gold_rows
    return sorted(map(repr, pred_rows)) == sorted(map(repr, gold_rows))


def safe_execute(client: PostgresClient, sql: str) -> tuple[QueryResult | None, str | None]:
    """Run ``sql`` read-only and return (result, error) — never raises."""
    try:
        return client.execute_sql(sql, limit=500), None
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"


def preprocess_gold_sql(sql: str) -> str:
    """
    Rewrite Spider's SQLite-style double-quoted string literals to Postgres
    single quotes. Spider gold SQL contains things like
    ``WHERE Region = "Caribbean"`` which SQLite parses as a string but
    Postgres parses as a (usually non-existent) identifier.

    We only touch ``"..."`` that looks like a literal: no embedded double
    quotes and not already followed by ``.`` (which would indicate a
    qualified identifier like ``"Stadium"."id"``).
    """

    def _replace(match: re.Match[str]) -> str:
        inner = match.group(1)
        return "'" + inner.replace("'", "''") + "'"

    return re.sub(r'"([^"]*)"(?!\s*\.)', _replace, sql)


def extract_sql_from_agent(messages: list[Any]) -> str:
    """
    Return the last SQL that the agent actually asked the tool to execute.

    We walk the message list backwards and return the ``query`` argument of
    the most recent ``execute_sql`` tool call.
    """
    for msg in reversed(messages):
        tool_calls = getattr(msg, "tool_calls", None) or []
        for tc in reversed(tool_calls):
            name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
            args = tc.get("args") if isinstance(tc, dict) else getattr(tc, "args", None)
            if name == "execute_sql" and isinstance(args, dict) and "query" in args:
                return args["query"]
    return ""


def count_tokens_and_tools(messages: list[Any]) -> tuple[int, int, int]:
    """Sum input/output tokens and tool-call count across AIMessages."""
    in_toks = 0
    out_toks = 0
    tool_calls = 0
    for msg in messages:
        if isinstance(msg, AIMessage):
            usage = getattr(msg, "usage_metadata", None) or {}
            in_toks += int(usage.get("input_tokens", 0) or 0)
            out_toks += int(usage.get("output_tokens", 0) or 0)
            tool_calls += len(getattr(msg, "tool_calls", None) or [])
    return in_toks, out_toks, tool_calls


def strip_sql_fences(text: str) -> str:
    """Strip ```sql ... ``` code fences and surrounding whitespace."""
    text = text.strip()
    match = re.match(r"^```(?:sql)?\s*(.*?)\s*```$", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return text


def print_available_systems() -> None:
    print("Available benchmark systems:\n")
    for spec in list_benchmark_systems():
        print(f"- {spec.name}: {spec.description}")


# ---------------------------------------------------------------------------
# Run one question through each system
# ---------------------------------------------------------------------------


def run_agent_system(
    client: PostgresClient,
    question: str,
    *,
    agent_name: str,
    model: str | None,
    trace_project: str | None = None,
    trace_tags: list[str] | None = None,
    trace_metadata: dict[str, Any] | None = None,
) -> tuple[RunOutcome, list[Any]]:
    agent = build_agent_by_name(agent_name, client=client, model=model)
    invoke_config = build_runnable_config(
        run_name=f"benchmark:{agent_name}",
        tags=trace_tags,
        metadata=trace_metadata,
    )
    t0 = time.perf_counter()
    try:
        with langsmith_trace(project_name=trace_project):
            result = agent.invoke({"messages": [("user", question)]}, config=invoke_config)
    except Exception as exc:
        elapsed = (time.perf_counter() - t0) * 1000
        outcome = RunOutcome(
            predicted_sql="",
            execution_error=f"{agent_name} error: {exc}",
            latency_ms=elapsed,
        )
        return outcome, []
    elapsed = (time.perf_counter() - t0) * 1000

    messages = result.get("messages", [])
    predicted_sql = extract_sql_from_agent(messages)
    in_toks, out_toks, tool_count = count_tokens_and_tools(messages)

    return (
        RunOutcome(
            predicted_sql=predicted_sql,
            latency_ms=elapsed,
            input_tokens=in_toks,
            output_tokens=out_toks,
            tool_calls=tool_count,
        ),
        messages,
    )


def run_baseline_system(
    question: str,
    schema_markdown: str,
    *,
    model: str | None,
    trace_project: str | None = None,
    trace_tags: list[str] | None = None,
    trace_metadata: dict[str, Any] | None = None,
) -> RunOutcome:
    resolved_model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    llm = ChatOpenAI(model=resolved_model, temperature=0.1)
    prompt = BASELINE_PROMPT.format(schema=schema_markdown, question=question)
    invoke_config = build_runnable_config(
        run_name="benchmark:baseline_v1",
        tags=trace_tags,
        metadata=trace_metadata,
    )
    t0 = time.perf_counter()
    try:
        with langsmith_trace(project_name=trace_project):
            resp = llm.invoke(
                [
                    SystemMessage(content="You write PostgreSQL SELECT queries."),
                    HumanMessage(content=prompt),
                ],
                config=invoke_config,
            )
    except Exception as exc:
        elapsed = (time.perf_counter() - t0) * 1000
        return RunOutcome(
            predicted_sql="",
            execution_error=f"baseline_v1 LLM error: {exc}",
            latency_ms=elapsed,
        )
    elapsed = (time.perf_counter() - t0) * 1000

    usage = getattr(resp, "usage_metadata", None) or {}
    return RunOutcome(
        predicted_sql=strip_sql_fences(getattr(resp, "content", "") or ""),
        latency_ms=elapsed,
        input_tokens=int(usage.get("input_tokens", 0) or 0),
        output_tokens=int(usage.get("output_tokens", 0) or 0),
        tool_calls=0,
    )


def run_system(
    spec: BenchmarkSystemSpec,
    *,
    client: PostgresClient,
    question: str,
    schema_markdown: str,
    model: str | None,
    trace_project: str | None = None,
    trace_tags: list[str] | None = None,
    trace_metadata: dict[str, Any] | None = None,
) -> RunOutcome:
    if spec.kind == "agent":
        outcome, _ = run_agent_system(
            client,
            question,
            agent_name=spec.agent_name or spec.name,
            model=model,
            trace_project=trace_project,
            trace_tags=trace_tags,
            trace_metadata=trace_metadata,
        )
        return outcome
    if spec.kind == "baseline":
        return run_baseline_system(
            question,
            schema_markdown,
            model=model,
            trace_project=trace_project,
            trace_tags=trace_tags,
            trace_metadata=trace_metadata,
        )
    raise ValueError(f"Unsupported benchmark system kind: {spec.kind}")


def finalize_outcome(
    outcome: RunOutcome,
    *,
    client: PostgresClient,
    gold_result: QueryResult | None,
    gold_sql: str,
) -> RunOutcome:
    pred_result, pred_error = (
        safe_execute(client, outcome.predicted_sql)
        if outcome.predicted_sql
        else (None, "no SQL produced")
    )
    outcome.execution_error = pred_error
    if pred_result is not None:
        outcome.predicted_rows = _rows_to_tuples(pred_result.rows, pred_result.columns)
        outcome.predicted_columns = pred_result.columns
    outcome.execution_match = execution_match(pred_result, gold_result, gold_sql)
    return outcome


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------


def load_spider_questions(spider_root: Path, db_id: str, limit: int | None) -> list[dict]:
    dev_path = spider_root / "dev.json"
    if not dev_path.exists():
        raise FileNotFoundError(f"Spider dev.json not found at {dev_path}")
    with dev_path.open(encoding="utf-8") as file:
        questions = json.load(file)
    filtered = [q for q in questions if q["db_id"] == db_id]
    if limit:
        filtered = filtered[:limit]
    return filtered


def write_run_metadata(
    meta_path: Path,
    *,
    db_id: str,
    pg_dbname: str,
    model: str | None,
    limit: int | None,
    system_names: list[str],
    langsmith_project: str | None,
) -> None:
    metadata = {
        "benchmark_version": BENCHMARK_SCHEMA_VERSION,
        "created_at_unix": int(time.time()),
        "db_id": db_id,
        "pg_dbname": pg_dbname,
        "model_override": model,
        "limit": limit,
        "systems": system_names,
        "langsmith": {
            "enabled": langsmith_is_enabled(),
            "project": langsmith_project,
        },
    }
    with meta_path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2)


def run_benchmark(
    db_id: str,
    spider_root: Path,
    results_dir: Path,
    *,
    limit: int | None = None,
    model: str | None = None,
    systems: str | None = None,
    update_comparison: bool = True,
    trace_project: str | None = None,
    trace_tags: list[str] | None = None,
    trace_metadata: dict[str, Any] | None = None,
) -> Path:
    selected_systems = resolve_benchmark_systems(systems)
    system_names = [spec.name for spec in selected_systems]
    pg_dbname = f"spider_{db_id}"
    resolved_trace_project = trace_project or get_langsmith_project("benchmark")
    client = PostgresClient(dbname=pg_dbname)
    try:
        client.check_connection()
    except DatabaseConnectionError as exc:
        raise RuntimeError(f"Benchmark database '{pg_dbname}' is unavailable. {exc}") from exc
    schema_markdown = SchemaIntrospector(client).introspect("public").to_markdown()

    questions = load_spider_questions(spider_root, db_id, limit)
    if not questions:
        raise RuntimeError(f"No Spider questions found for db_id={db_id}")

    results_dir.mkdir(parents=True, exist_ok=True)
    out_path = results_dir / f"{db_id}_{int(time.time())}.jsonl"
    meta_path = out_path.with_suffix(".meta.json")
    write_run_metadata(
        meta_path,
        db_id=db_id,
        pg_dbname=pg_dbname,
        model=model,
        limit=limit,
        system_names=system_names,
        langsmith_project=resolved_trace_project,
    )

    print(f"Running {len(questions)} questions against {pg_dbname} -> {out_path}")
    print(f"Systems: {', '.join(system_names)}")

    name_width = max(len(name) for name in system_names)

    try:
        with out_path.open("w", encoding="utf-8") as out_file:
            for idx, q in enumerate(questions):
                question = q["question"]
                gold_sql = q["query"]

                print(f"\n[{idx + 1}/{len(questions)}] {question}")

                gold_sql_exec = preprocess_gold_sql(gold_sql)
                gold_result, gold_error = safe_execute(client, gold_sql_exec)

                system_outcomes: dict[str, RunOutcome] = {}
                for spec in selected_systems:
                    system_trace_tags = merge_tags(
                        ["benchmark", "spider", db_id, spec.kind, spec.name],
                        trace_tags,
                    )
                    system_trace_metadata = merge_metadata(
                        {
                            "entrypoint": "scripts.benchmark.run",
                            "dataset": "spider",
                            "db_id": db_id,
                            "pg_dbname": pg_dbname,
                            "question_id": idx,
                            "system_name": spec.name,
                            "system_kind": spec.kind,
                            "benchmark_version": BENCHMARK_SCHEMA_VERSION,
                            "model_override": model or "",
                            "results_file": out_path.name,
                        },
                        trace_metadata,
                    )
                    outcome = run_system(
                        spec,
                        client=client,
                        question=question,
                        schema_markdown=schema_markdown,
                        model=model,
                        trace_project=resolved_trace_project,
                        trace_tags=system_trace_tags,
                        trace_metadata=system_trace_metadata,
                    )
                    finalized = finalize_outcome(
                        outcome,
                        client=client,
                        gold_result=gold_result,
                        gold_sql=gold_sql,
                    )
                    system_outcomes[spec.name] = finalized
                    print(
                        f"  {spec.name.ljust(name_width)} "
                        f"match={finalized.execution_match}  "
                        f"tools={finalized.tool_calls}  "
                        f"tokens={finalized.input_tokens}/{finalized.output_tokens}  "
                        f"{finalized.latency_ms:.0f}ms"
                    )

                record = QuestionResult(
                    db_id=db_id,
                    question_id=idx,
                    question=question,
                    gold_sql=gold_sql,
                    gold_rows=_rows_to_tuples(gold_result.rows, gold_result.columns) if gold_result else [],
                    gold_columns=gold_result.columns if gold_result else [],
                    gold_error=gold_error,
                    benchmark_version=BENCHMARK_SCHEMA_VERSION,
                    system_names=system_names,
                    systems=system_outcomes,
                )
                out_file.write(json.dumps(asdict(record), default=str) + "\n")
                out_file.flush()
    finally:
        flush_observability()

    print(f"\nDone. Results: {out_path}")
    print(f"Run metadata: {meta_path}")
    if update_comparison:
        update_comparison_report(out_path)
        print(f"Updated comparison report: {DEFAULT_COMPARISON_PATH}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Spider benchmark across one or more systems.")
    parser.add_argument("--db-id", help="Spider database id to benchmark.")
    parser.add_argument(
        "--spider-root",
        type=Path,
        default=DEFAULT_SPIDER_ROOT,
        help="Path to Spider dataset root containing 'dev.json' and 'database/'.",
    )
    parser.add_argument(
        "--results-dir",
        type=Path,
        default=DEFAULT_RESULTS_DIR,
        help="Directory to write JSONL results.",
    )
    parser.add_argument("--limit", type=int, default=20, help="Max questions to run.")
    parser.add_argument("--model", default=None, help="Override the model for all systems.")
    parser.add_argument(
        "--systems",
        default=None,
        help="Comma-separated system names to run, or 'all'. Defaults to sql_agent_starter,baseline_v1.",
    )
    parser.add_argument(
        "--list-systems",
        action="store_true",
        help="Print the available benchmark systems and exit.",
    )
    parser.add_argument(
        "--skip-comparison-update",
        action="store_true",
        help="Do not update scripts/benchmark/COMPARISON.md after the run.",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")

    if args.list_systems:
        print_available_systems()
        return

    if not args.db_id:
        parser.error("--db-id is required unless --list-systems is used.")

    run_benchmark(
        db_id=args.db_id,
        spider_root=args.spider_root,
        results_dir=args.results_dir,
        limit=args.limit,
        model=args.model,
        systems=args.systems,
        update_comparison=not args.skip_comparison_update,
    )


if __name__ == "__main__":
    main()
