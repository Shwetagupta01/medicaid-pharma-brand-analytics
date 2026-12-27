"""Step 2: Inspect raw CMS Medicaid Spending by Drug CSV (2020 to 2024).

Checks:
1. Shape, columns, and split between Overall summary rows and manufacturer rows.
2. Duplicate keys on (Brnd_Name, Gnrc_Name, Mftr_Name).
3. Missing values and special CMS markers (*, **).
4. Yearly spending and claims totals (Overall vs sum of manufacturer rows).
5. Outlier flag counts and manufacturer counts per drug.
6. Top 10 brands and top 10 manufacturers by 2024 spending.
"""

from pathlib import Path
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "cms_medicaid_spending_by_drug_2020_2024.csv"


def main() -> int:
    con = duckdb.connect()
    con.execute(
        f"""
        CREATE VIEW raw_med AS
        SELECT * FROM read_csv_auto('{RAW_CSV.as_posix()}', all_varchar=true, header=true);
        """
    )

    total_rows = con.execute("SELECT COUNT(*) FROM raw_med").fetchone()[0]
    overall_rows = con.execute("SELECT COUNT(*) FROM raw_med WHERE Mftr_Name = 'Overall'").fetchone()[0]
    mftr_rows = con.execute("SELECT COUNT(*) FROM raw_med WHERE Mftr_Name <> 'Overall'").fetchone()[0]
    dup_keys = con.execute(
        """
        SELECT COUNT(*) FROM (
            SELECT Brnd_Name, Gnrc_Name, Mftr_Name, COUNT(*) AS c
            FROM raw_med
            GROUP BY 1, 2, 3
            HAVING c > 1
        )
        """
    ).fetchone()[0]

    print("=== 1. ROW COUNTS & KEY CHECK ===")
    print(f"Total rows: {total_rows:,}")
    print(f"Overall rows: {overall_rows:,}")
    print(f"Manufacturer rows: {mftr_rows:,}")
    print(f"Duplicate (Brnd_Name, Gnrc_Name, Mftr_Name) keys: {dup_keys}")

    print("\n=== 2. UNIQUE COUNTS ===")
    q_unique = con.execute(
        """
        SELECT
            COUNT(DISTINCT CASE WHEN Mftr_Name = 'Overall' THEN Brnd_Name END) AS overall_brands,
            COUNT(DISTINCT CASE WHEN Mftr_Name = 'Overall' THEN Gnrc_Name END) AS overall_generics,
            COUNT(DISTINCT CASE WHEN Mftr_Name = 'Overall' THEN Brnd_Name || '|' || Gnrc_Name END) AS overall_pairs,
            COUNT(DISTINCT CASE WHEN Mftr_Name <> 'Overall' THEN Mftr_Name END) AS manufacturers
        FROM raw_med
        """
    ).fetchone()
    print(f"Unique brand names (Overall): {q_unique[0]:,}")
    print(f"Unique generic names (Overall): {q_unique[1]:,}")
    print(f"Unique brand + generic pairs (Overall): {q_unique[2]:,}")
    print(f"Unique manufacturers (excl Overall): {q_unique[3]:,}")

    print("\n=== 3. SPECIAL MARKERS & BLANKS ===")
    for col in ["Brnd_Name", "Gnrc_Name", "Mftr_Name"]:
        cnt_null = con.execute(
            f"SELECT COUNT(*) FROM raw_med WHERE {col} IS NULL OR TRIM({col}) = ''"
        ).fetchone()[0]
        cnt_star = con.execute(
            f"SELECT COUNT(*) FROM raw_med WHERE TRIM({col}) IN ('*', '**')"
        ).fetchone()[0]
        cnt_has_star = con.execute(
            f"SELECT COUNT(*) FROM raw_med WHERE {col} LIKE '%*%'"
        ).fetchone()[0]
        print(f"  {col}: blank/null={cnt_null}, exact '*'/'**'={cnt_star}, contains '*'={cnt_has_star}")

    print("\n=== 4. YEARLY TOTALS (OVERALL vs SUM OF MANUFACTURERS) ===")
    for yr in range(2020, 2025):
        ov_sp, ov_cl, ov_null = con.execute(
            f"""
            SELECT
                SUM(TRY_CAST(NULLIF(TRIM(Tot_Spndng_{yr}), '') AS DECIMAL(18,2))),
                SUM(TRY_CAST(NULLIF(TRIM(Tot_Clms_{yr}), '') AS BIGINT)),
                COUNT(*) FILTER (WHERE NULLIF(TRIM(Tot_Spndng_{yr}), '') IS NULL)
            FROM raw_med
            WHERE Mftr_Name = 'Overall'
            """
        ).fetchone()
        mf_sp, mf_cl = con.execute(
            f"""
            SELECT
                SUM(TRY_CAST(NULLIF(TRIM(Tot_Spndng_{yr}), '') AS DECIMAL(18,2))),
                SUM(TRY_CAST(NULLIF(TRIM(Tot_Clms_{yr}), '') AS BIGINT))
            FROM raw_med
            WHERE Mftr_Name <> 'Overall'
            """
        ).fetchone()
        diff_sp = float(ov_sp) - float(mf_sp)
        print(
            f"  {yr}: Overall=${float(ov_sp)/1e9:,.2f}B ({ov_cl:,} claims, {ov_null} blank) | "
            f"MftrSum=${float(mf_sp)/1e9:,.2f}B ({mf_cl:,} claims) | Diff=${diff_sp:,.2f}"
        )

    print("\n=== 5. OUTLIER FLAGS & MISSING GROWTH METRICS (OVERALL ROWS) ===")
    for yr in range(2020, 2025):
        flagged = con.execute(
            f"SELECT COUNT(*) FROM raw_med WHERE Mftr_Name = 'Overall' AND TRIM(Outlier_Flag_{yr}) = '1'"
        ).fetchone()[0]
        print(f"  Outlier_Flag_{yr} = 1: {flagged:,}")

    chg_null, cagr_null = con.execute(
        """
        SELECT
            COUNT(*) FILTER (WHERE NULLIF(TRIM(Chg_Avg_Spnd_Per_Dsg_Unt_23_24), '') IS NULL),
            COUNT(*) FILTER (WHERE NULLIF(TRIM(CAGR_Avg_Spnd_Per_Dsg_Unt_20_24), '') IS NULL)
        FROM raw_med
        WHERE Mftr_Name = 'Overall'
        """
    ).fetchone()
    print(f"  Blank Chg_Avg_Spnd_Per_Dsg_Unt_23_24: {chg_null:,}")
    print(f"  Blank CAGR_Avg_Spnd_Per_Dsg_Unt_20_24: {cagr_null:,}")

    print("\n=== 6. SINGLE-SOURCE vs MULTI-SOURCE DRUGS (Tot_Mftr ON OVERALL ROWS) ===")
    dist = con.execute(
        """
        SELECT
            CASE
                WHEN TRY_CAST(Tot_Mftr AS INT) = 1 THEN '1 manufacturer (single source)'
                WHEN TRY_CAST(Tot_Mftr AS INT) BETWEEN 2 AND 4 THEN '2 to 4 manufacturers'
                WHEN TRY_CAST(Tot_Mftr AS INT) BETWEEN 5 AND 10 THEN '5 to 10 manufacturers'
                ELSE '11+ manufacturers'
            END AS bucket,
            COUNT(*) AS drugs,
            ROUND(SUM(TRY_CAST(NULLIF(TRIM(Tot_Spndng_2024), '') AS DOUBLE)) / 1e9, 2) AS spend_2024_b
        FROM raw_med
        WHERE Mftr_Name = 'Overall'
        GROUP BY 1
        ORDER BY 1
        """
    ).fetchall()
    for b, cnt, sp in dist:
        print(f"  {b}: {cnt:,} drugs, ${sp:,.2f}B (2024)")

    print("\n=== 7. TOP 10 BRANDS BY 2024 MEDICAID SPENDING (OVERALL ROWS) ===")
    top_brands = con.execute(
        """
        SELECT
            Brnd_Name,
            Gnrc_Name,
            TRY_CAST(Tot_Mftr AS INT) AS mftr_cnt,
            ROUND(TRY_CAST(NULLIF(TRIM(Tot_Spndng_2024), '') AS DOUBLE) / 1e9, 2) AS spend_b,
            TRY_CAST(NULLIF(TRIM(Tot_Clms_2024), '') AS BIGINT) AS claims
        FROM raw_med
        WHERE Mftr_Name = 'Overall'
        ORDER BY TRY_CAST(NULLIF(TRIM(Tot_Spndng_2024), '') AS DOUBLE) DESC NULLS LAST
        LIMIT 10
        """
    ).fetchall()
    for br, gn, mc, sp, cl in top_brands:
        print(f"  {br} ({gn}) | mftrs={mc} | ${sp:,.2f}B | {cl:,} claims")

    print("\n=== 8. TOP 10 MANUFACTURERS BY 2024 MEDICAID SPENDING ===")
    top_mftrs = con.execute(
        """
        SELECT
            Mftr_Name,
            COUNT(*) AS products,
            ROUND(SUM(TRY_CAST(NULLIF(TRIM(Tot_Spndng_2024), '') AS DOUBLE)) / 1e9, 2) AS spend_b,
            SUM(TRY_CAST(NULLIF(TRIM(Tot_Clms_2024), '') AS BIGINT)) AS claims
        FROM raw_med
        WHERE Mftr_Name <> 'Overall'
        GROUP BY 1
        ORDER BY spend_b DESC NULLS LAST
        LIMIT 10
        """
    ).fetchall()
    for mf, pr, sp, cl in top_mftrs:
        print(f"  {mf} | products={pr} | ${sp:,.2f}B | {cl:,} claims")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
