"""
Generate a sample mapping.xlsx for testing the POC.
Creates two sheets: Mapping and Build Criteria,
with realistic synthetic data for 2 target tables.
"""
import pandas as pd
from pathlib import Path

OUTPUT_PATH = Path(__file__).parent / "input" / "mapping.xlsx"


def create_mapping_sheet():
    """Create sample mapping data for 2 target tables."""
    rows = [
        # ── Target Table 1: RFDH_OSFI_L3_ACCOUNT_COMMERCIAL_CA ─────────
        {
            "Column Order": 1,
            "Column ID": "COL_001",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_CA",
            "Source Field Name": "ACCT_ID",
            "Source Data Type and Precision": "VARCHAR(50)",
            "Mapping logic to target field (for business)": "Direct mapping of Account ID",
            "Mapping logic to Target Field (for developer)": "DIRECT",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_CA",
            "Target Column Name": "ACCOUNT_ID",
            "Target Logical Column": "Account Identifier",
            "Target Column Short Description": "Unique account identifier",
            "Target Data Type and Precision": "VARCHAR(50)",
            "Primary Key": "Y",
            "Nullable": "N",
            "Format": "",
            "Business Name": "Account ID",
            "Business Description": "Primary account identifier for CA commercial accounts",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_001",
            "DI Element Field Name": "ACCOUNT_ID",
            "DI Element Field Description": "Account ID",
            "Validation/DQ Rule": "NOT NULL",
        },
        {
            "Column Order": 2,
            "Column ID": "COL_002",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_CA",
            "Source Field Name": "ACCT_NM",
            "Source Data Type and Precision": "VARCHAR(200)",
            "Mapping logic to target field (for business)": "Trim and uppercase account name",
            "Mapping logic to Target Field (for developer)": "UPPER(TRIM(a.ACCT_NM))",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_CA",
            "Target Column Name": "ACCOUNT_NAME",
            "Target Logical Column": "Account Name",
            "Target Column Short Description": "Name of the account",
            "Target Data Type and Precision": "VARCHAR(200)",
            "Primary Key": "N",
            "Nullable": "Y",
            "Format": "",
            "Business Name": "Account Name",
            "Business Description": "Full name of the commercial account",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_002",
            "DI Element Field Name": "ACCOUNT_NAME",
            "DI Element Field Description": "Account Name",
            "Validation/DQ Rule": "",
        },
        {
            "Column Order": 3,
            "Column ID": "COL_003",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_CA",
            "Source Field Name": "ACCT_TYPE_CD",
            "Source Data Type and Precision": "VARCHAR(10)",
            "Mapping logic to target field (for business)": "Map account type code",
            "Mapping logic to Target Field (for developer)": "CASE WHEN a.ACCT_TYPE_CD = 'C' THEN 'COMMERCIAL' WHEN a.ACCT_TYPE_CD = 'R' THEN 'RETAIL' ELSE 'OTHER' END",
            "BSA Remark": "Review mappings with business",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_CA",
            "Target Column Name": "ACCOUNT_TYPE",
            "Target Logical Column": "Account Type",
            "Target Column Short Description": "Type of account",
            "Target Data Type and Precision": "VARCHAR(20)",
            "Primary Key": "N",
            "Nullable": "N",
            "Format": "",
            "Business Name": "Account Type",
            "Business Description": "Classification of account type",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_003",
            "DI Element Field Name": "ACCOUNT_TYPE",
            "DI Element Field Description": "Account Type Desc",
            "Validation/DQ Rule": "NOT NULL, IN ('COMMERCIAL','RETAIL','OTHER')",
        },
        {
            "Column Order": 4,
            "Column ID": "COL_004",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_CA",
            "Source Field Name": "BALANCE_AMT",
            "Source Data Type and Precision": "DECIMAL(18,2)",
            "Mapping logic to target field (for business)": "Convert balance to CAD",
            "Mapping logic to Target Field (for developer)": "CAST(a.BALANCE_AMT * fx.EXCHANGE_RATE AS DECIMAL(18,2))",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_CA",
            "Target Column Name": "BALANCE_CAD",
            "Target Logical Column": "Balance in CAD",
            "Target Column Short Description": "Account balance in Canadian dollars",
            "Target Data Type and Precision": "DECIMAL(18,2)",
            "Primary Key": "N",
            "Nullable": "Y",
            "Format": "#,##0.00",
            "Business Name": "Balance CAD",
            "Business Description": "Current account balance converted to CAD",
            "Business Remark": "",
            "Data Gaps/Issues": "FX rate source TBD",
            "DI Element ID": "DI_004",
            "DI Element Field Name": "BALANCE_CAD",
            "DI Element Field Description": "Balance in CAD",
            "Validation/DQ Rule": ">=0",
        },
        {
            "Column Order": 5,
            "Column ID": "COL_005",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_CA",
            "Source Field Name": "OPEN_DT",
            "Source Data Type and Precision": "DATE",
            "Mapping logic to target field (for business)": "Format date to standard",
            "Mapping logic to Target Field (for developer)": "CAST(a.OPEN_DT AS DATE)",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_CA",
            "Target Column Name": "ACCOUNT_OPEN_DATE",
            "Target Logical Column": "Account Open Date",
            "Target Column Short Description": "Date when account was opened",
            "Target Data Type and Precision": "DATE",
            "Primary Key": "N",
            "Nullable": "Y",
            "Format": "YYYY-MM-DD",
            "Business Name": "Open Date",
            "Business Description": "Account opening date",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_005",
            "DI Element Field Name": "ACCOUNT_OPEN_DATE",
            "DI Element Field Description": "Account Open Date",
            "Validation/DQ Rule": "",
        },

        # ── Target Table 2: RFDH_OSFI_L3_ACCOUNT_COMMERCIAL_US ─────────
        {
            "Column Order": 1,
            "Column ID": "COL_006",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_US",
            "Source Field Name": "ACCOUNT_NUM",
            "Source Data Type and Precision": "VARCHAR(50)",
            "Mapping logic to target field (for business)": "Direct mapping of Account Number",
            "Mapping logic to Target Field (for developer)": "DIRECT",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_US",
            "Target Column Name": "ACCOUNT_ID",
            "Target Logical Column": "Account Identifier",
            "Target Column Short Description": "Unique account identifier for US",
            "Target Data Type and Precision": "VARCHAR(50)",
            "Primary Key": "Y",
            "Nullable": "N",
            "Format": "",
            "Business Name": "Account ID",
            "Business Description": "Primary account identifier for US commercial accounts",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_006",
            "DI Element Field Name": "ACCOUNT_ID",
            "DI Element Field Description": "Account ID",
            "Validation/DQ Rule": "NOT NULL",
        },
        {
            "Column Order": 2,
            "Column ID": "COL_007",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_US",
            "Source Field Name": "ACCT_NAME",
            "Source Data Type and Precision": "VARCHAR(200)",
            "Mapping logic to target field (for business)": "Trim and uppercase account name",
            "Mapping logic to Target Field (for developer)": "UPPER(TRIM(b.ACCT_NAME))",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_US",
            "Target Column Name": "ACCOUNT_NAME",
            "Target Logical Column": "Account Name",
            "Target Column Short Description": "Name of the US account",
            "Target Data Type and Precision": "VARCHAR(200)",
            "Primary Key": "N",
            "Nullable": "Y",
            "Format": "",
            "Business Name": "Account Name",
            "Business Description": "Full name of the US commercial account",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_007",
            "DI Element Field Name": "ACCOUNT_NAME",
            "DI Element Field Description": "Account Name",
            "Validation/DQ Rule": "",
        },
        {
            "Column Order": 3,
            "Column ID": "COL_008",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_US",
            "Source Field Name": "ACCOUNT_STATUS",
            "Source Data Type and Precision": "VARCHAR(10)",
            "Mapping logic to target field (for business)": "Map status codes to descriptions",
            "Mapping logic to Target Field (for developer)": "CASE WHEN b.ACCOUNT_STATUS = 'A' THEN 'ACTIVE' WHEN b.ACCOUNT_STATUS = 'I' THEN 'INACTIVE' WHEN b.ACCOUNT_STATUS = 'C' THEN 'CLOSED' ELSE 'UNKNOWN' END",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_US",
            "Target Column Name": "ACCOUNT_STATUS",
            "Target Logical Column": "Account Status",
            "Target Column Short Description": "Current status of the account",
            "Target Data Type and Precision": "VARCHAR(20)",
            "Primary Key": "N",
            "Nullable": "N",
            "Format": "",
            "Business Name": "Account Status",
            "Business Description": "Current account status description",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_008",
            "DI Element Field Name": "ACCOUNT_STATUS",
            "DI Element Field Description": "Account Status",
            "Validation/DQ Rule": "NOT NULL",
        },
        {
            "Column Order": 4,
            "Column ID": "COL_009",
            "Source Schema": "SRC_SCHEMA",
            "Source Table Name": "SRC_ACCOUNT_US",
            "Source Field Name": "BALANCE",
            "Source Data Type and Precision": "DECIMAL(18,2)",
            "Mapping logic to target field (for business)": "Convert balance to USD",
            "Mapping logic to Target Field (for developer)": "CAST(b.BALANCE AS DECIMAL(18,2))",
            "BSA Remark": "",
            "Target Table Schema": "RFDH_OSFI",
            "Target Table Name": "L3_ACCOUNT_COMMERCIAL_US",
            "Target Column Name": "BALANCE_USD",
            "Target Logical Column": "Balance in USD",
            "Target Column Short Description": "Account balance in US dollars",
            "Target Data Type and Precision": "DECIMAL(18,2)",
            "Primary Key": "N",
            "Nullable": "Y",
            "Format": "#,##0.00",
            "Business Name": "Balance USD",
            "Business Description": "Current account balance in USD",
            "Business Remark": "",
            "Data Gaps/Issues": "",
            "DI Element ID": "DI_009",
            "DI Element Field Name": "BALANCE_USD",
            "DI Element Field Description": "Balance in USD",
            "Validation/DQ Rule": ">=0",
        },
    ]
    return pd.DataFrame(rows)


def create_build_criteria_sheet():
    """Create sample build criteria data."""
    rows = [
        {
            "DnA Object Name": "L3_ACCOUNT_COMMERCIAL_CA",
            "Mapping Alias": "a",
            "Build Criteria": (
                "FROM SRC_SCHEMA.SRC_ACCOUNT_CA a\n"
                "LEFT JOIN SRC_SCHEMA.FX_RATES fx ON fx.CURRENCY_CD = 'CAD' "
                "AND fx.RATE_DATE = CURRENT_DATE\n"
                "WHERE a.ACCT_TYPE_CD IN ('C', 'R')\n"
                "AND a.ACTIVE_FLAG = 'Y'"
            ),
        },
        {
            "DnA Object Name": "L3_ACCOUNT_COMMERCIAL_US",
            "Mapping Alias": "b",
            "Build Criteria": (
                "FROM SRC_SCHEMA.SRC_ACCOUNT_US b\n"
                "WHERE b.ACCOUNT_STATUS IN ('A', 'I')\n"
                "AND b.COUNTRY_CD = 'US'"
            ),
        },
    ]
    return pd.DataFrame(rows)


def main():
    """Generate the sample mapping.xlsx."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    mapping_df = create_mapping_sheet()
    build_criteria_df = create_build_criteria_sheet()

    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        mapping_df.to_excel(writer, sheet_name="Mapping", index=False)
        build_criteria_df.to_excel(writer, sheet_name="Build Criteria", index=False)

    print(f"[OK] Sample mapping file created: {OUTPUT_PATH}")
    print(f"     Mapping rows:       {len(mapping_df)}")
    print(f"     Build criteria rows: {len(build_criteria_df)}")


if __name__ == "__main__":
    main()
