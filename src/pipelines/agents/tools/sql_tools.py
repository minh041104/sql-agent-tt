import logging
import os

from langchain_core.tools import tool

from src.adapters.database.base import DatabaseClient
from src.domains.database import SchemaInfo, TableInfo
from src.services.guardrails import get_guardrail_manager

logger = logging.getLogger(__name__)

_SCHEMA_TOOL_MAX_CHARS = int(os.getenv("SCHEMA_TOOL_MAX_CHARS", "24000"))
_SQL_RESULT_TOOL_MAX_CHARS = int(os.getenv("SQL_RESULT_TOOL_MAX_CHARS", "16000"))
_TABLE_OVERVIEW_MAX_CHARS = 4000


def build_sql_tools(client: DatabaseClient) -> list:
    """
    Build the ``get_schema`` and ``execute_sql`` tools bound to a specific
    database client.
    """
    guardrails = get_guardrail_manager()

    @tool
    def get_schema(schema_name: str = "public", table_filter: str | None = None) -> str:
        """
        Inspect the PostgreSQL database and return its structure.

        Returns a compact markdown document listing matching tables in the
        given schema (default ``public``) along with columns, primary keys,
        foreign keys, and approximate row counts. Call this **before** writing
        SQL so you know the exact table and column names to use. For large
        databases, pass ``table_filter`` with a table name, column name, or
        comma-separated keywords to keep the schema small.

        Args:
            schema_name: Name of the PostgreSQL schema to introspect.
            table_filter: Optional table/column keywords to narrow the schema.
        """
        decision = guardrails.check_schema_name(schema_name, tool_name="get_schema")
        if decision.blocked:
            guardrails.audit(
                decision,
                original_text=schema_name,
                tool_name="get_schema",
            )
            return f"Guardrail blocked get_schema: {decision.reason}"
        try:
            info = client.introspect(schema_name)
        except Exception as exc:
            logger.exception("get_schema failed")
            return f"Error fetching schema: {exc}"
        return _schema_to_limited_markdown(info, table_filter=table_filter)

    @tool
    def execute_sql(query: str) -> str:
        """
        Run a read-only SQL query against the database and return the result.

        Results are returned as a markdown table capped at 100 rows.

        Args:
            query: A single SELECT statement.
        """
        decision = guardrails.check_sql_query(query, tool_name="execute_sql")
        if decision.blocked:
            guardrails.audit(
                decision,
                original_text=query,
                tool_name="execute_sql",
            )
            return f"Guardrail blocked SQL: {decision.reason}"
        if decision.action == "sanitize" and decision.sanitized_text:
            guardrails.audit(
                decision,
                original_text=query,
                tool_name="execute_sql",
            )
            query = decision.sanitized_text
        try:
            result = client.execute_sql(query, limit=100)
        except Exception as exc:
            logger.info("execute_sql error: %s", exc)
            return f"SQL error: {exc}"
        result, _ = guardrails.filter_query_result(result, tool_name="execute_sql")
        return _limit_tool_output(
            result.to_markdown(),
            max_chars=_SQL_RESULT_TOOL_MAX_CHARS,
            label="SQL result",
        )

    return [get_schema, execute_sql]


def _schema_to_limited_markdown(info: SchemaInfo, *, table_filter: str | None = None) -> str:
    """Render schema for the LLM without letting large DBs blow the context."""
    if not info.tables:
        return f"_(schema `{info.schema}` has no tables)_"

    filters = _parse_table_filter(table_filter)
    all_tables = info.tables
    tables = [table for table in all_tables if _matches_table_filter(table, filters)] if filters else all_tables
    if not tables:
        return (
            f"# Schema: `{info.schema}`\n\n"
            f"No tables matched filter `{table_filter}`.\n\n"
            f"Available tables: {_join_names([table.name for table in all_tables])}"
        )

    lines: list[str] = [f"# Schema: `{info.schema}`", ""]
    if filters:
        lines.append(f"_Filtered by: `{table_filter}`_")
        lines.append("")
    else:
        lines.append(
            "Available tables: "
            + _join_names([table.name for table in all_tables], max_chars=_TABLE_OVERVIEW_MAX_CHARS)
        )
        lines.append("")

    omitted: list[str] = []
    current = "\n".join(lines)
    for table in tables:
        block = _table_to_markdown(table)
        next_size = len(current) + len(block) + 2
        if next_size > _SCHEMA_TOOL_MAX_CHARS:
            omitted.append(table.name)
            continue
        lines.append(block)
        current = "\n".join(lines)

    if omitted:
        lines.append(_schema_truncation_note(omitted))

    return _limit_tool_output(
        "\n".join(lines).rstrip() + "\n",
        max_chars=_SCHEMA_TOOL_MAX_CHARS,
        label="schema",
    )


def _table_to_markdown(table: TableInfo) -> str:
    row_txt = f" - ~{table.row_count} rows" if table.row_count is not None else ""
    lines = [f"## `{table.name}`{row_txt}"]
    for column in table.columns:
        flags: list[str] = []
        if column.is_primary_key:
            flags.append("PK")
        if not column.is_nullable:
            flags.append("NOT NULL")
        flag_txt = f" [{', '.join(flags)}]" if flags else ""
        lines.append(f"- `{column.name}` {column.data_type}{flag_txt}")
    if table.foreign_keys:
        lines.append("- **FKs:**")
        for fk in table.foreign_keys:
            lines.append(f"  - `{fk.column}` -> `{fk.ref_table}.{fk.ref_column}`")
    return "\n".join(lines) + "\n"


def _parse_table_filter(value: str | None) -> list[str]:
    if not value:
        return []
    return [part.strip().lower() for part in value.replace("\n", ",").split(",") if part.strip()]


def _matches_table_filter(table: TableInfo, filters: list[str]) -> bool:
    if not filters:
        return True
    table_name = table.name.lower()
    column_names = [column.name.lower() for column in table.columns]
    return any(
        token in table_name or any(token in column_name for column_name in column_names)
        for token in filters
    )


def _join_names(names: list[str], *, max_chars: int = 1200) -> str:
    text = ", ".join(f"`{name}`" for name in names)
    if len(text) <= max_chars:
        return text
    visible = []
    total = 0
    for name in names:
        piece = f"`{name}`"
        next_total = total + len(piece) + (2 if visible else 0)
        if next_total > max_chars:
            break
        visible.append(piece)
        total = next_total
    remaining = max(0, len(names) - len(visible))
    return ", ".join(visible) + (f", ... ({remaining} more)" if remaining else "")


def _schema_truncation_note(omitted: list[str]) -> str:
    return (
        "\n[Schema truncated]\n"
        f"Omitted tables: {_join_names(omitted)}.\n"
        "If a needed table or column is missing, call get_schema again with "
        "table_filter set to the relevant table/column keyword."
    )


def _limit_tool_output(text: str, *, max_chars: int, label: str) -> str:
    if len(text) <= max_chars:
        return text
    suffix = (
        f"\n\n[{label} truncated to {max_chars} characters to avoid the model "
        "context limit. Ask for a narrower table_filter or query fewer/wider rows "
        "if more detail is needed.]"
    )
    return text[: max(0, max_chars - len(suffix))].rstrip() + suffix
