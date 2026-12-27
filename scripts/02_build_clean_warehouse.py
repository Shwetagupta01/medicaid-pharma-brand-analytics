"""Step 3: Build clean DuckDB and SQLite tables for Medicaid drug spending (2020 to 2024).

What this script creates:
1. data/processed/medicaid_drug_spending.duckdb
   - drug_spending_wide (18,511 rows, typed columns + helper flags)
   - drug_spending_annual (long format by year, 2020 to 2024)
   - dim_drugs (4,774 unique drug rows from Overall records)
   - dim_manufacturers (983 manufacturers excluding Overall)
2. data/processed/medicaid_drug_spending.sqlite (same 4 tables for SQLite tools)
3. data/processed/powerbi_star_schema/*.csv (5 clean tables ready for Power BI)

Note on product_type:
CMS Medicaid Spending by Drug does not include a separate Brand/Generic column.
This script marks rows as 'Generic / Unbranded' when the cleaned brand name matches
the generic name (case-insensitive), and 'Branded' otherwise.
"""

from pathlib import Path
import sqlite3
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "cms_medicaid_spending_by_drug_2020_2024.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
STAR_DIR = PROCESSED_DIR / "powerbi_star_schema"
DUCKDB_PATH = PROCESSED_DIR / "medicaid_drug_spending.duckdb"
SQLITE_PATH = PROCESSED_DIR / "medicaid_drug_spending.sqlite"


def main() -> int:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    STAR_DIR.mkdir(parents=True, exist_ok=True)

    if DUCKDB_PATH.exists():
        DUCKDB_PATH.unlink()
    if SQLITE_PATH.exists():
        SQLITE_PATH.unlink()

    con = duckdb.connect(str(DUCKDB_PATH))

    # 1. Load wide table with exact data types and clean helper columns
    year_cols = []
    for yr in range(2020, 2025):
        year_cols.append(
            f"""
            TRY_CAST(NULLIF(TRIM(Tot_Spndng_{yr}), '') AS DECIMAL(18,2)) AS tot_spend_{yr},
            TRY_CAST(NULLIF(TRIM(Tot_Dsg_Unts_{yr}), '') AS DOUBLE) AS tot_dosage_units_{yr},
            TRY_CAST(NULLIF(TRIM(Tot_Clms_{yr}), '') AS BIGINT) AS tot_claims_{yr},
            TRY_CAST(NULLIF(TRIM(Avg_Spnd_Per_Dsg_Unt_Wghtd_{yr}), '') AS DOUBLE) AS avg_spend_per_unit_{yr},
            TRY_CAST(NULLIF(TRIM(Avg_Spnd_Per_Clm_{yr}), '') AS DOUBLE) AS avg_spend_per_claim_{yr},
            COALESCE(TRY_CAST(NULLIF(TRIM(Outlier_Flag_{yr}), '') AS INT), 0) AS outlier_flag_{yr}
            """.strip()
        )
    year_sql = ",\n            ".join(year_cols)

    con.execute(
        f"""
        CREATE TABLE drug_spending_wide AS
        WITH src AS (
            SELECT * FROM read_csv_auto('{RAW_CSV.as_posix()}', all_varchar=true, header=true)
        )
        SELECT
            ROW_NUMBER() OVER (ORDER BY Brnd_Name, Gnrc_Name, Mftr_Name) AS row_id,
            Brnd_Name AS brand_name_raw,
            TRIM(REPLACE(Brnd_Name, '*', '')) AS brand_name_clean,
            Gnrc_Name AS generic_name,
            Mftr_Name AS mftr_name_raw,
            TRIM(REPLACE(Mftr_Name, '*', '')) AS mftr_name_clean,
            (Mftr_Name = 'Overall') AS is_overall,
            TRY_CAST(NULLIF(TRIM(Tot_Mftr), '') AS INT) AS tot_mftr,
            CASE
                WHEN LOWER(TRIM(REPLACE(Brnd_Name, '*', ''))) = LOWER(TRIM(Gnrc_Name))
                    THEN 'Generic / Unbranded'
                ELSE 'Branded'
            END AS product_type,
            CASE
                WHEN TRY_CAST(NULLIF(TRIM(Tot_Mftr), '') AS INT) = 1 THEN '1 Mftr (Single Source)'
                WHEN TRY_CAST(NULLIF(TRIM(Tot_Mftr), '') AS INT) BETWEEN 2 AND 4 THEN '2 to 4 Mftrs'
                WHEN TRY_CAST(NULLIF(TRIM(Tot_Mftr), '') AS INT) BETWEEN 5 AND 10 THEN '5 to 10 Mftrs'
                ELSE '11+ Mftrs'
            END AS competition_group,
            (Brnd_Name LIKE '%*%') AS brand_has_cms_footnote,
            (Mftr_Name LIKE '%*%') AS mftr_has_cms_footnote,
            {year_sql},
            TRY_CAST(NULLIF(TRIM(Chg_Avg_Spnd_Per_Dsg_Unt_23_24), '') AS DOUBLE) AS chg_avg_unit_23_24,
            TRY_CAST(NULLIF(TRIM(CAGR_Avg_Spnd_Per_Dsg_Unt_20_24), '') AS DOUBLE) AS cagr_avg_unit_20_24
        FROM src;
        """
    )

    # 2. Unpivot yearly metrics into a clean long table (one row per drug x mftr x year)
    union_parts = []
    for yr in range(2020, 2025):
        union_parts.append(
            f"""
            SELECT
                brand_name_raw,
                brand_name_clean,
                generic_name,
                mftr_name_raw,
                mftr_name_clean,
                is_overall,
                tot_mftr,
                product_type,
                competition_group,
                {yr} AS year,
                tot_spend_{yr} AS tot_spend,
                tot_dosage_units_{yr} AS tot_dosage_units,
                tot_claims_{yr} AS tot_claims,
                avg_spend_per_unit_{yr} AS avg_spend_per_unit,
                avg_spend_per_claim_{yr} AS avg_spend_per_claim,
                outlier_flag_{yr} AS outlier_flag
            FROM drug_spending_wide
            WHERE tot_spend_{yr} IS NOT NULL OR tot_claims_{yr} IS NOT NULL
            """.strip()
        )
    union_sql = "\nUNION ALL\n".join(union_parts)
    con.execute(f"CREATE TABLE drug_spending_annual AS\n{union_sql};")

    # 3. Dimension tables
    con.execute(
        """
        CREATE TABLE dim_drugs AS
        SELECT
            ROW_NUMBER() OVER (ORDER BY brand_name_raw, generic_name) AS drug_id,
            brand_name_raw,
            brand_name_clean,
            generic_name,
            product_type,
            tot_mftr,
            competition_group,
            brand_has_cms_footnote,
            tot_spend_2020,
            tot_spend_2024,
            tot_claims_2024,
            avg_spend_per_claim_2024,
            chg_avg_unit_23_24,
            cagr_avg_unit_20_24,
            outlier_flag_2024
        FROM drug_spending_wide
        WHERE is_overall = TRUE;
        """
    )

    con.execute(
        """
        CREATE TABLE dim_manufacturers AS
        SELECT
            ROW_NUMBER() OVER (ORDER BY SUM(COALESCE(tot_spend_2024, 0)) DESC, mftr_name_raw) AS mftr_id,
            mftr_name_raw,
            mftr_name_clean,
            COUNT(*) AS product_rows_total,
            SUM(CASE WHEN tot_spend_2024 IS NOT NULL THEN 1 ELSE 0 END) AS active_products_2024,
            ROUND(SUM(COALESCE(tot_spend_2020, 0)), 2) AS total_spend_2020,
            ROUND(SUM(COALESCE(tot_spend_2024, 0)), 2) AS total_spend_2024,
            SUM(COALESCE(tot_claims_2024, 0)) AS total_claims_2024
        FROM drug_spending_wide
        WHERE is_overall = FALSE
        GROUP BY mftr_name_raw, mftr_name_clean;
        """
    )

    # 4. Export Power BI Star Schema CSVs
    con.execute(
        f"COPY dim_drugs TO '{(STAR_DIR / 'dim_drugs.csv').as_posix()}' (HEADER, DELIMITER ',');"
    )
    con.execute(
        f"COPY dim_manufacturers TO '{(STAR_DIR / 'dim_manufacturers.csv').as_posix()}' (HEADER, DELIMITER ',');"
    )
    con.execute(
        f"""
        COPY (
            SELECT year, CAST(year AS VARCHAR) AS year_label
            FROM (VALUES (2020), (2021), (2022), (2023), (2024)) t(year)
        ) TO '{(STAR_DIR / 'dim_year.csv').as_posix()}' (HEADER, DELIMITER ',');
        """
    )
    con.execute(
        f"""
        COPY (
            SELECT
                d.drug_id,
                a.year,
                a.tot_spend,
                a.tot_dosage_units,
                a.tot_claims,
                a.avg_spend_per_unit,
                a.avg_spend_per_claim,
                a.outlier_flag
            FROM drug_spending_annual a
            JOIN dim_drugs d
              ON a.brand_name_raw = d.brand_name_raw
             AND a.generic_name = d.generic_name
            WHERE a.is_overall = TRUE
        ) TO '{(STAR_DIR / 'fact_drug_annual.csv').as_posix()}' (HEADER, DELIMITER ',');
        """
    )
    con.execute(
        f"""
        COPY (
            SELECT
                d.drug_id,
                m.mftr_id,
                a.year,
                a.tot_spend,
                a.tot_dosage_units,
                a.tot_claims,
                a.avg_spend_per_unit,
                a.avg_spend_per_claim,
                a.outlier_flag
            FROM drug_spending_annual a
            JOIN dim_drugs d
              ON a.brand_name_raw = d.brand_name_raw
             AND a.generic_name = d.generic_name
            JOIN dim_manufacturers m
              ON a.mftr_name_raw = m.mftr_name_raw
            WHERE a.is_overall = FALSE
        ) TO '{(STAR_DIR / 'fact_manufacturer_annual.csv').as_posix()}' (HEADER, DELIMITER ',');
        """
    )

    # 5. Copy all 4 clean tables to SQLite
    sq = sqlite3.connect(str(SQLITE_PATH))
    for tbl in ["drug_spending_wide", "drug_spending_annual", "dim_drugs", "dim_manufacturers"]:
        df = con.execute(f"SELECT * FROM {tbl}").df()
        df.to_sql(tbl, sq, if_exists="replace", index=False)
    sq.close()

    # Print verification summary
    print("=== WAREHOUSE BUILD COMPLETE ===")
    for tbl in ["drug_spending_wide", "drug_spending_annual", "dim_drugs", "dim_manufacturers"]:
        cnt = con.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        print(f"  {tbl}: {cnt:,} rows")

    print("\nYearly reconciliation (drug_spending_annual):")
    rows = con.execute(
        """
        SELECT
            year,
            ROUND(SUM(CASE WHEN is_overall THEN tot_spend ELSE 0 END)/1e9, 2) AS ov_spend_b,
            ROUND(SUM(CASE WHEN NOT is_overall THEN tot_spend ELSE 0 END)/1e9, 2) AS mf_spend_b,
            SUM(CASE WHEN is_overall THEN tot_claims ELSE 0 END) AS ov_claims
        FROM drug_spending_annual
        GROUP BY year
        ORDER BY year
        """
    ).fetchall()
    for yr, ov, mf, cl in rows:
        print(f"  {yr}: Overall=${ov:,.2f}B | MftrSum=${mf:,.2f}B | Claims={cl:,}")

    con.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
