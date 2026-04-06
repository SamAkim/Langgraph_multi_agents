"""
LangGraph shared state definition.

Every agent reads from and writes to this state.
The graph ensures sequential execution, so no reducers are needed –
each key is overwritten by the responsible node.
"""
from typing import TypedDict


class GraphState(TypedDict, total=False):
    # ── Input ──────────────────────────────────────────────────────────────
    mapping_file_path: str              # Absolute path to the input .xlsx

    # ── Parser outputs ─────────────────────────────────────────────────────
    parsed_mapping: list[dict]          # Rows from mapping sheet(s)
    build_criteria: list[dict]          # Rows from build‑criteria sheet

    # ── SQL Agent outputs ──────────────────────────────────────────────────
    sql_files: list[str]                # Paths to generated .sql files

    # ── JSON Agent inputs / outputs ────────────────────────────────────────
    user_inputs: dict                   # Project metadata (derived from SQL names)
    job_config: dict                    # Full job config dict
    job_config_path: str                # Path to saved job_config.json
    job_step_configs: list[dict]        # List of step config dicts
    job_step_config_paths: list[str]    # Paths to saved step config JSONs

    # ── DAG Agent outputs ──────────────────────────────────────────────────
    dag_file_path: str                  # Path to generated DAG .py file
