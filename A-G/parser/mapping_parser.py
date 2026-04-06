"""
Excel Mapping Parser
====================
Reads the mapping Excel workbook and extracts:
  1. Mapping sheet(s)  → list[dict]
  2. Build Criteria sheet → list[dict]

No LLM is used here — pure pandas logic.
"""
import pandas as pd
from pathlib import Path
from state import GraphState

# ── Column signatures used to auto-detect sheet type ───────────────────────────
MAPPING_SIGNATURE_COLS = {
    "source table name",
    "target table name",
    "source field name",
    "target column name",
}

BUILD_CRITERIA_SIGNATURE_COLS = {
    "dna object name",
    "mapping alias",
    "build criteria",
}


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip whitespace and lowercase column names for reliable matching."""
    df.columns = [str(c).strip() for c in df.columns]
    return df


def _detect_sheet_type(df: pd.DataFrame) -> str:
    """Return 'mapping', 'build_criteria', or 'unknown'."""
    lower_cols = {c.lower() for c in df.columns}
    if MAPPING_SIGNATURE_COLS.issubset(lower_cols):
        return "mapping"
    if BUILD_CRITERIA_SIGNATURE_COLS.issubset(lower_cols):
        return "build_criteria"
    return "unknown"


def _clean_dataframe(df: pd.DataFrame) -> list[dict]:
    """Convert DataFrame to list of dicts, replacing NaN with empty strings."""
    df = df.fillna("")
    return df.to_dict(orient="records")


def parse_mapping_node(state: GraphState) -> dict:
    """
    LangGraph node: parse the mapping Excel file.

    Reads from state:
        mapping_file_path

    Writes to state:
        parsed_mapping   – list[dict]
        build_criteria   – list[dict]
    """
    file_path = Path(state["mapping_file_path"])
    if not file_path.exists():
        raise FileNotFoundError(f"Mapping file not found: {file_path}")

    print(f"\n{'='*60}")
    print(f"[PARSER] Reading {file_path.name}")
    print(f"{'='*60}")

    xlsx = pd.ExcelFile(file_path, engine="openpyxl")
    all_mapping_rows: list[dict] = []
    build_criteria_rows: list[dict] = []

    for sheet_name in xlsx.sheet_names:
        df = pd.read_excel(xlsx, sheet_name=sheet_name)
        df = _normalise_columns(df)

        # Drop completely empty rows
        df = df.dropna(how="all")

        sheet_type = _detect_sheet_type(df)
        print(f"  [SHEET] '{sheet_name}' -> detected as: {sheet_type}")

        if sheet_type == "mapping":
            all_mapping_rows.extend(_clean_dataframe(df))
        elif sheet_type == "build_criteria":
            build_criteria_rows.extend(_clean_dataframe(df))
        else:
            print(f"     [WARN] Skipping unknown sheet '{sheet_name}'")

    print(f"\n  [OK] Parsed {len(all_mapping_rows)} mapping rows")
    print(f"  [OK] Parsed {len(build_criteria_rows)} build criteria rows")

    return {
        "parsed_mapping": all_mapping_rows,
        "build_criteria": build_criteria_rows,
    }
