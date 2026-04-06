"""
DAG Generator Agent
===================
Generates an Airflow DAG Python file from the Job Config and
Job Step Config JSONs. Does NOT read SQL files.
"""
import json
import re
from pathlib import Path

from langchain_core.messages import SystemMessage, HumanMessage

from state import GraphState
from config import DAG_OUTPUT_DIR
from llm_utils import invoke_llm


def _extract_python(response_text: str) -> str:
    """Extract Python code from LLM response, stripping markdown fences."""
    match = re.search(r"```(?:python)?\s*\n(.*?)```", response_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return response_text.strip()


# ── Agent Node ─────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert Apache Airflow developer.

Your task is to generate a production-quality Airflow DAG Python file.

Rules:
1. Use standard Airflow 2.x imports.
2. Use PythonOperator for each task.
3. Each task should represent one job step.
4. Maintain execution order based on job_step_order from the config.
5. Chain tasks using >> operator in the correct order.
6. Include proper DAG default_args (owner, retries, start_date, etc.).
7. Each task's python_callable should be a function that logs the step execution.
8. Include the job step config path as a parameter for each task.
9. Generate ONLY valid Python code — no explanations, no markdown.
10. The DAG file must be completely self-contained and runnable."""


def dag_agent_node(state: GraphState) -> dict:
    """
    LangGraph node: generate Airflow DAG from JSON configs.

    Reads: job_config, job_step_configs, job_config_path, job_step_config_paths
    Writes: dag_file_path

    IMPORTANT: This agent does NOT access SQL files.
    """
    job_config = state["job_config"]
    job_step_configs = state.get("job_step_configs", [])
    job_step_config_paths = state.get("job_step_config_paths", [])

    print(f"\n{'='*60}")
    print(f"[DAG AGENT] Generating Airflow DAG")
    print(f"{'='*60}")

    DAG_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    job_name = job_config.get("job_name", "default_job")
    job_steps = job_config.get("job_steps", {})

    # Sort steps by order
    sorted_steps = sorted(
        job_steps.items(),
        key=lambda x: int(x[1].get("job_step_order", 0)),
    )

    # Build step details for the prompt
    step_details = []
    for step_name, step_info in sorted_steps:
        order = step_info.get("job_step_order", "0")
        # Find matching step config path
        matching_path = ""
        for sc_path in job_step_config_paths:
            if step_name in sc_path:
                matching_path = sc_path
                break
        step_details.append({
            "step_name": step_name,
            "job_step_order": order,
            "source_details": step_info.get("source_details", {}),
            "target_details": step_info.get("target_details", {}),
            "step_config_path": matching_path,
        })

    # Build the prompt
    human_msg = f"""Generate an Airflow DAG Python file for the following job:

## Job Details
- Job Name: {job_name}
- LOB: {job_config.get('lob', '')}
- Sub-LOB: {job_config.get('sub_lob', '')}
- Release Version: {job_config.get('release_version', '')}

## Job Steps (in execution order)
{json.dumps(step_details, indent=2)}

## Requirements
1. DAG ID should be: {job_name}_dag
2. Create one PythonOperator task per job step
3. Task IDs should be: task_<job_step_order> (e.g., task_100, task_200)
4. Chain all tasks in order: task_100 >> task_200 >> task_300
5. Each task's callable should print/log the step name and config path
6. Include proper default_args and DAG configuration
7. Schedule interval should be None (manual trigger)

Generate the complete DAG Python file now."""

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=human_msg),
    ]

    response_text = invoke_llm(messages, caller="DAG Agent")
    dag_content = _extract_python(response_text)

    # Write DAG file
    dag_filename = f"{job_name}_dag.py"
    dag_filepath = DAG_OUTPUT_DIR / dag_filename
    dag_filepath.write_text(dag_content, encoding="utf-8")

    print(f"\n  [OK] DAG file: {dag_filename}")
    print(f"  [INFO] Steps in DAG: {len(sorted_steps)}")

    # Print task chain preview
    chain = " >> ".join([f"task_{s['job_step_order']}" for s in step_details])
    print(f"  [CHAIN] Task chain: {chain}")

    return {"dag_file_path": str(dag_filepath)}
