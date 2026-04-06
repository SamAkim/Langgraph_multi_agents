"""
JSON Generator Agent
====================
Creates Job Config JSON and Job Step Config JSONs from
SQL file names and user-provided configuration metadata.
Names and metadata are derived from the SQL file names themselves.
"""
import os
import json
import re
from pathlib import Path

from langchain_core.messages import SystemMessage, HumanMessage

from state import GraphState
from config import JSON_OUTPUT_DIR, DEFAULT_USER_INPUTS
from llm_utils import invoke_llm


# ── Helpers ────────────────────────────────────────────────────────────────────

def _derive_user_inputs(sql_files: list[str]) -> dict:
    """
    Derive project metadata from SQL file names.
    E.g. RFDH_OSFI_L3_ACCOUNT_COMMERCIAL_CA.sql
         → project=RFDH_OSFI, module=L3_ACCOUNT, etc.
    """
    inputs = dict(DEFAULT_USER_INPUTS)  # start with defaults

    if not sql_files:
        return inputs

    # Use the first SQL file name to infer project/module
    first_file = Path(sql_files[0]).stem  # e.g. RFDH_OSFI_L3_ACCOUNT_COMMERCIAL_CA
    parts = first_file.split("_")

    if len(parts) >= 2:
        inputs["project_name"] = "_".join(parts[:2])  # e.g. RFDH_OSFI
    if len(parts) >= 4:
        inputs["module_name"] = "_".join(parts[2:4])   # e.g. L3_ACCOUNT

    # Derive job name from common prefix of all SQL files
    stems = [Path(f).stem for f in sql_files]
    if stems:
        # Find common prefix
        prefix = os.path.commonprefix(stems).rstrip("_")
        if prefix:
            inputs["job_name"] = prefix
        else:
            inputs["job_name"] = inputs["project_name"] + "_" + inputs["module_name"]
    
    return inputs


def _sql_name_to_step_name(sql_path: str) -> str:
    """Convert SQL file path to a step name."""
    return Path(sql_path).stem  # e.g. RFDH_OSFI_L3_ACCOUNT_COMMERCIAL_CA


def _extract_json(response_text: str) -> dict:
    """Extract JSON from LLM response, stripping markdown fences."""
    match = re.search(r"```(?:json)?\s*\n(.*?)```", response_text, re.DOTALL)
    text = match.group(1).strip() if match else response_text.strip()
    return json.loads(text)


# ── Job Config Builder ─────────────────────────────────────────────────────────

def _build_job_config(sql_files: list[str], user_inputs: dict) -> dict:
    """Build the Job Config JSON structure."""
    job_name = user_inputs.get("job_name", "DEFAULT_JOB")
    job_steps = {}

    for idx, sql_path in enumerate(sql_files):
        step_name = _sql_name_to_step_name(sql_path)
        step_order = (idx + 1) * 100  # 100, 200, 300 …

        job_steps[step_name] = {
            "job_step_order": str(step_order),
            "source_details": {
                "source_db": user_inputs.get("source_db", ""),
                "source_schema": user_inputs.get("source_schema", ""),
                "source_sql_file": Path(sql_path).name,
            },
            "target_details": {
                "target_db": user_inputs.get("target_db", ""),
                "target_schema": user_inputs.get("target_schema", ""),
            },
        }

    return {
        "job_name": job_name,
        "lob": user_inputs.get("lob", ""),
        "sub_lob": user_inputs.get("sub_lob", ""),
        "release_version": user_inputs.get("release_version", ""),
        "job_steps": job_steps,
    }


# ── Job Step Config Builder ───────────────────────────────────────────────────

def _build_job_step_config(sql_path: str, user_inputs: dict) -> dict:
    """Build a single Job Step Config JSON."""
    step_name = _sql_name_to_step_name(sql_path)
    return {
        "job_step_execution": {
            step_name: {
                "source_file_param": {
                    "sql_file": Path(sql_path).name,
                    "sql_file_path": str(sql_path),
                },
                "is_global_param": False,
                "target_db_connection_ssm": user_inputs.get(
                    "target_db_connection_ssm", ""
                ),
                "target_db": user_inputs.get("target_db", ""),
                "target_schema": user_inputs.get("target_schema", ""),
            }
        }
    }


# ── Agent Node ─────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert data engineer specializing in ETL job configuration.
Review the provided Job Config JSON and Job Step Config JSONs for correctness and completeness.
If the configuration looks correct, return it as-is in valid JSON format.
If improvements are needed, make minimal adjustments and return the corrected JSON.
Return ONLY valid JSON, no explanations."""


def json_agent_node(state: GraphState) -> dict:
    """
    LangGraph node: generate JSON config files.

    Reads: sql_files
    Writes: user_inputs, job_config, job_config_path,
            job_step_configs, job_step_config_paths
    """
    sql_files = state["sql_files"]

    print(f"\n{'='*60}")
    print(f"[JSON AGENT] Generating configuration files")
    print(f"{'='*60}")

    JSON_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Derive user inputs from SQL file names
    user_inputs = _derive_user_inputs(sql_files)
    print(f"  [INFO] Derived job_name:     {user_inputs.get('job_name')}")
    print(f"  [INFO] Derived project_name: {user_inputs.get('project_name')}")
    print(f"  [INFO] Derived module_name:  {user_inputs.get('module_name')}")

    # ── Build Job Config ───────────────────────────────────────────────────
    job_config = _build_job_config(sql_files, user_inputs)

    # Use LLM to validate / enrich
    validate_msg = HumanMessage(
        content=f"Review and validate this Job Config JSON. Return corrected JSON only:\n\n```json\n{json.dumps(job_config, indent=2)}\n```"
    )
    try:
        response_text = invoke_llm(
            [SystemMessage(content=SYSTEM_PROMPT), validate_msg],
            caller="JSON Agent",
        )
        job_config = _extract_json(response_text)
    except Exception as e:
        print(f"  [WARN] LLM validation skipped (using raw config): {e}")

    # Save Job Config
    job_name = job_config.get("job_name", "job")
    job_config_path = JSON_OUTPUT_DIR / f"{job_name}_job_config.json"
    job_config_path.write_text(json.dumps(job_config, indent=2), encoding="utf-8")
    print(f"\n  [OK] Job Config: {job_config_path.name}")

    # ── Build Job Step Configs ─────────────────────────────────────────────
    job_step_configs: list[dict] = []
    job_step_config_paths: list[str] = []

    for sql_path in sql_files:
        step_config = _build_job_step_config(sql_path, user_inputs)
        step_name = _sql_name_to_step_name(sql_path)

        # Save step config
        step_path = JSON_OUTPUT_DIR / f"{step_name}_step_config.json"
        step_path.write_text(json.dumps(step_config, indent=2), encoding="utf-8")

        job_step_configs.append(step_config)
        job_step_config_paths.append(str(step_path))
        print(f"  [OK] Step Config: {step_path.name}")

    print(f"\n  [DONE] Total config files: {1 + len(job_step_config_paths)}")

    return {
        "user_inputs": user_inputs,
        "job_config": job_config,
        "job_config_path": str(job_config_path),
        "job_step_configs": job_step_configs,
        "job_step_config_paths": job_step_config_paths,
    }
