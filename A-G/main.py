"""
Main Entry Point
=================
Finds the mapping Excel file in /input, initializes the LangGraph
workflow, and runs the full pipeline.

Usage:
    python main.py
"""
import sys
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from config import INPUT_DIR, ensure_output_dirs
from graph import build_graph


def find_mapping_file() -> Path:
    """Locate the mapping Excel file in the input directory."""
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    xlsx_files = list(INPUT_DIR.glob("*.xlsx"))
    
    if not xlsx_files:
        print(f"\n[ERROR] No .xlsx files found in {INPUT_DIR}")
        print(f"   Please place your mapping Excel file in: {INPUT_DIR}")
        sys.exit(1)
    
    if len(xlsx_files) > 1:
        print(f"[WARN] Multiple .xlsx files found, using: {xlsx_files[0].name}")
    
    return xlsx_files[0]


def main():
    """Execute the full LangGraph multi-agent pipeline."""
    print("\n" + "=" * 60)
    print("  [PIPELINE] LangGraph Multi-Agent Pipeline")
    print("  SQL | JSON | DAG Generator")
    print("=" * 60)

    start_time = time.time()

    # 1. Find input file
    mapping_file = find_mapping_file()
    print(f"\n[INPUT] Input file: {mapping_file.name}")

    # 2. Ensure output directories
    ensure_output_dirs()

    # 3. Build the LangGraph workflow
    print("\n[BUILD] Building LangGraph workflow...")
    app = build_graph()

    # 4. Prepare initial state
    initial_state = {
        "mapping_file_path": str(mapping_file),
    }

    # 5. Execute the graph
    print("\n[RUN] Executing pipeline...\n")
    final_state = app.invoke(initial_state)

    # 6. Print summary
    elapsed = time.time() - start_time
    print("\n" + "=" * 60)
    print("  [COMPLETE] PIPELINE COMPLETE")
    print("=" * 60)
    print(f"\n  Elapsed: {elapsed:.1f}s")
    print(f"\n  Generated Files:")
    
    sql_files = final_state.get("sql_files", [])
    print(f"\n  SQL Files ({len(sql_files)}):")
    for f in sql_files:
        print(f"    → {Path(f).name}")
    
    job_config_path = final_state.get("job_config_path", "")
    if job_config_path:
        print(f"\n  Job Config:")
        print(f"    → {Path(job_config_path).name}")
    
    step_paths = final_state.get("job_step_config_paths", [])
    print(f"\n  Job Step Configs ({len(step_paths)}):")
    for f in step_paths:
        print(f"    → {Path(f).name}")
    
    dag_path = final_state.get("dag_file_path", "")
    if dag_path:
        print(f"\n  DAG File:")
        print(f"    → {Path(dag_path).name}")
    
    print(f"\n{'=' * 60}\n")


if __name__ == "__main__":
    main()
