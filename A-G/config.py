"""
Centralized configuration for the LangGraph Multi-Agent POC.
"""
import os
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).parent.resolve()
INPUT_DIR = PROJECT_ROOT / "input"
OUTPUT_DIR = PROJECT_ROOT / "output"
SQL_OUTPUT_DIR = OUTPUT_DIR / "sql"
JSON_OUTPUT_DIR = OUTPUT_DIR / "json"
DAG_OUTPUT_DIR = OUTPUT_DIR / "dag"

# ── Gemini / LLM ──────────────────────────────────────────────────────────────
# Models to try in order (first available wins)
GEMINI_MODEL_PRIORITY = [
    "gemini-2.0-flash-lite",   # Best free-tier availability
    "gemini-2.0-flash",        # Standard model
]
GEMINI_MODEL = GEMINI_MODEL_PRIORITY[0]  # Default
GEMINI_TEMPERATURE = 0.2          # Low temperature for deterministic code gen

# ── Retry config (for rate-limit / quota errors) ──────────────────────────────
MAX_RETRIES = 3
RETRY_BASE_DELAY = 10             # seconds – first wait
RETRY_BACKOFF_FACTOR = 2          # exponential backoff multiplier

# ── Default User Inputs (placeholders – overridden at runtime from SQL names) ─
DEFAULT_USER_INPUTS = {
    "project_name": "RFDH_OSFI",
    "module_name": "L3_ACCOUNT",
    "lob": "OSFI",
    "sub_lob": "Regulatory",
    "release_version": "1.0.0",
    "source_db": "SOURCE_DB",
    "source_schema": "SOURCE_SCHEMA",
    "target_db": "TARGET_DB",
    "target_schema": "TARGET_SCHEMA",
    "target_db_connection_ssm": "/ssm/target/db/connection",
}


def ensure_output_dirs():
    """Create output directories if they don't exist."""
    for d in [SQL_OUTPUT_DIR, JSON_OUTPUT_DIR, DAG_OUTPUT_DIR]:
        d.mkdir(parents=True, exist_ok=True)
