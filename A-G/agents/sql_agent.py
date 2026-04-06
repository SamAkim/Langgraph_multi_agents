"""
SQL Generator Agent
===================
Groups mapping rows by target table, builds prompts with mapping metadata
and build criteria, then uses Gemini to generate production-quality SQL
SELECT statements. Writes one .sql file per target table.
"""
import json
import re
from pathlib import Path

from langchain_core.messages import SystemMessage, HumanMessage

from state import GraphState
from config import SQL_OUTPUT_DIR
from llm_utils import invoke_llm




# ── Helpers ────────────────────────────────────────────────────────────────────

def _group_by_target_table(parsed_mapping: list[dict]) -> dict[str, list[dict]]:
    """Group mapping rows by (Target Table Schema, Target Table Name)."""
    groups: dict[str, list[dict]] = {}
    for row in parsed_mapping:
        schema = str(row.get("Target Table Schema", "")).strip()
        table = str(row.get("Target Table Name", "")).strip()
        if not table:
            continue
        key = f"{schema}.{table}" if schema else table
        groups.setdefault(key, []).append(row)
    return groups


def _find_build_criteria(
    build_criteria: list[dict], target_table: str
) -> list[dict]:
    """Find build criteria entries relevant to a target table."""
    relevant = []
    target_lower = target_table.lower()
    for bc in build_criteria:
        obj_name = str(bc.get("DnA Object Name", "")).strip().lower()
        if obj_name and obj_name in target_lower or target_lower in obj_name:
            relevant.append(bc)
    # If no exact match, return all (the model will filter)
    return relevant if relevant else build_criteria


def _build_column_table(rows: list[dict]) -> str:
    """Build a markdown table of column mappings for the prompt."""
    headers = [
        "Source Schema", "Source Table Name", "Source Field Name",
        "Source Data Type and Precision",
        "Mapping logic to Target Field (for developer)",
        "Target Column Name", "Target Data Type and Precision",
        "Primary Key", "Nullable",
    ]
    lines = ["| " + " | ".join(headers) + " |"]
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for r in rows:
        vals = [str(r.get(h, "")).strip() for h in headers]
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def _build_criteria_text(criteria: list[dict]) -> str:
    """Format build criteria for the prompt."""
    if not criteria:
        return "No specific build criteria provided."
    parts = []
    for bc in criteria:
        alias = bc.get("Mapping Alias", "")
        text = bc.get("Build Criteria", "")
        parts.append(f"Alias: {alias}\n{text}")
    return "\n\n".join(parts)


def _extract_sql(response_text: str) -> str:
    """Extract clean SQL from LLM response, stripping markdown fences."""
    # Try to find SQL in code fences
    match = re.search(r"```(?:sql)?\s*\n(.*?)```", response_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return response_text.strip()


def _make_filename(schema: str, table: str) -> str:
    """Generate SQL filename: <SCHEMA>_<TABLE>.sql"""
    schema_clean = schema.strip().replace(".", "_").replace(" ", "_")
    table_clean = table.strip().replace(".", "_").replace(" ", "_")
    if schema_clean:
        return f"{schema_clean}_{table_clean}.sql"
    return f"{table_clean}.sql"


# ── Agent Node ─────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert SQL developer specializing in enterprise data warehouse ETL.

Your task is to generate a production-quality SQL SELECT statement based on the column mapping
and build criteria provided.

Rules:
1. Generate ONLY a single SELECT statement — no DDL, no comments, no explanation.
2. Use the exact target column names as aliases (AS clause).
3. Apply the transformation logic from "Mapping logic to Target Field (for developer)" column.
4. Apply JOINs, WHERE filters, GROUP BY, and aliases from the Build Criteria.
5. Use proper SQL formatting with each column on its own line.
6. If a mapping logic says "DIRECT" or is empty, just select the source column directly.
7. Include source table aliases as defined in the build criteria.
8. Return only valid SQL."""


def sql_agent_node(state: GraphState) -> dict:
    """
    LangGraph node: generate SQL files from mapping data.

    Reads: parsed_mapping, build_criteria
    Writes: sql_files
    """
    parsed_mapping = state["parsed_mapping"]
    build_criteria = state.get("build_criteria", [])

    print(f"\n{'='*60}")
    print(f"[SQL AGENT] Generating SQL files")
    print(f"{'='*60}")

    SQL_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    groups = _group_by_target_table(parsed_mapping)
    sql_file_paths: list[str] = []

    for target_key, rows in groups.items():
        parts = target_key.split(".", 1)
        schema = parts[0] if len(parts) > 1 else ""
        table = parts[-1]

        print(f"\n  [GEN] Generating SQL for: {target_key}")
        print(f"     Columns: {len(rows)}")

        # Build prompt
        col_table = _build_column_table(rows)
        relevant_criteria = _find_build_criteria(build_criteria, target_key)
        criteria_text = _build_criteria_text(relevant_criteria)

        human_msg = f"""Generate a SQL SELECT statement for target table: {target_key}

## Column Mappings
{col_table}

## Build Criteria (JOINs, Filters, Aliases, Grouping)
{criteria_text}

Generate the complete SQL SELECT statement now."""

        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=human_msg),
        ]

        response_text = invoke_llm(messages, caller="SQL Agent")
        sql_content = _extract_sql(response_text)

        # Write SQL file
        filename = _make_filename(schema, table)
        filepath = SQL_OUTPUT_DIR / filename
        filepath.write_text(sql_content, encoding="utf-8")
        sql_file_paths.append(str(filepath))

        print(f"     [OK] Saved: {filename}")

    print(f"\n  [DONE] Total SQL files generated: {len(sql_file_paths)}")

    return {"sql_files": sql_file_paths}
