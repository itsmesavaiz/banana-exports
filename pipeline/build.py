"""Step 3 of the pipeline: build the clean tables and measures in DuckDB.

Owner: Savaiz Wajid

Runs every SQL file in sql/ (clean tables) and then metrics/ (measures), in
file-name order, into data/clean/harvestiq.duckdb. Stops with a clear message if
a file fails or if the tables do not reconcile to the labelled rows.
"""
import sys
from pathlib import Path

import duckdb

DB_PATH = Path("data/clean/harvestiq.duckdb")
SQL_DIRS = [Path("sql"), Path("metrics")]


def run(db_path: Path = DB_PATH, sql_dirs=SQL_DIRS) -> dict:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    for folder in sql_dirs:
        for sql_file in sorted(Path(folder).glob("*.sql")):
            try:
                con.execute(sql_file.read_text(encoding="utf-8"))
            except duckdb.Error as e:
                sys.exit(f"STOP: {sql_file} failed: {e}")
            print(f"built  {sql_file}")

    counts = {
        name: con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        for name in ["clean_transactions", "set_aside", "dim_member", "dim_buyer",
                     "dim_calendar", "fact_market_price", "transactions_enriched",
                     "m_payment_delay", "m_price_gap", "m_sale_price", "m_margin",
                     "m_rejection", "m_volume", "m_damage", "m_export_vs_local"]
    }
    labelled = con.execute(
        "SELECT COUNT(*) FROM read_parquet('data/clean/labelled_transactions.parquet')"
    ).fetchone()[0]
    con.close()

    for name, n in counts.items():
        print(f"{name:20s} {n:>6} rows")
    if counts["clean_transactions"] + counts["set_aside"] != labelled:
        sys.exit("STOP: clean_transactions + set_aside does not equal the labelled rows")
    print(f"OK: {labelled} rows = {counts['clean_transactions']} clean + {counts['set_aside']} set aside.")
    return counts


def main() -> None:
    run()


if __name__ == "__main__":
    main()
