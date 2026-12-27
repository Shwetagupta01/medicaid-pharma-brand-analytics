"""Step 4: Run all SQL analysis queries and export CSV results.

Reads sql/*.sql, splits queries marked with `-- qXX_name`, executes them on
data/processed/medicaid_drug_spending.duckdb, and saves each output to
data/processed/sql_outputs/<query_name>.csv.
"""

from pathlib import Path
import re
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DUCKDB_PATH = PROJECT_ROOT / "data" / "processed" / "medicaid_drug_spending.duckdb"
SQL_DIR = PROJECT_ROOT / "sql"
OUT_DIR = PROJECT_ROOT / "data" / "processed" / "sql_outputs"


def parse_named_queries(sql_text: str) -> list[tuple[str, str]]:
    """Extract (query_name, sql_statement) pairs from a SQL file."""
    pattern = re.compile(r"^--\s*(q\d+_[a-z0-9_]+)\s*$", re.MULTILINE)
    matches = list(pattern.finditer(sql_text))
    results = []
    for idx, m in enumerate(matches):
        name = m.group(1)
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(sql_text)
        stmt = sql_text[start:end].strip().rstrip(";").strip()
        if stmt:
            results.append((name, stmt))
    return results


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)

    sql_files = sorted(SQL_DIR.glob("*.sql"))
    total_queries = 0

    for sql_file in sql_files:
        text = sql_file.read_text(encoding="utf-8")
        queries = parse_named_queries(text)
        print(f"Running {sql_file.name} ({len(queries)} queries)...")
        for name, stmt in queries:
            out_csv = OUT_DIR / f"{name}.csv"
            df = con.execute(stmt).df()
            df.to_csv(out_csv, index=False)
            print(f"  [OK] {name}.csv ({len(df)} rows)")
            total_queries += 1

    print(f"\nDone. Exported {total_queries} CSV files to {OUT_DIR}")

    # Print key headline tables
    print("\n--- Yearly Market Summary ---")
    print(con.execute("SELECT * FROM read_csv_auto('" + (OUT_DIR / "q01_yearly_market_summary.csv").as_posix() + "')").df().to_string(index=False))

    print("\n--- Brand vs Generic (2024) ---")
    print(con.execute("SELECT * FROM read_csv_auto('" + (OUT_DIR / "q02_brand_vs_generic_2024.csv").as_posix() + "')").df().to_string(index=False))

    print("\n--- Competition Structure (2024) ---")
    print(con.execute("SELECT * FROM read_csv_auto('" + (OUT_DIR / "q04_competition_structure_2024.csv").as_posix() + "')").df().to_string(index=False))

    print("\n--- Manufacturer Concentration (2024) ---")
    print(con.execute("SELECT * FROM read_csv_auto('" + (OUT_DIR / "q07_manufacturer_concentration_2024.csv").as_posix() + "')").df().to_string(index=False))

    print("\n--- Outlier Flags by Year ---")
    print(con.execute("SELECT * FROM read_csv_auto('" + (OUT_DIR / "q12_outlier_flags_by_year.csv").as_posix() + "')").df().to_string(index=False))

    con.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
