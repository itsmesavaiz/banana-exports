"""Step 1 of the pipeline: load the 12 monthly register files as received.

Owner: Savaiz Wajid

What i does:
1. Finds the 12 CSV files in data/raw/
2. Takes a checksum (SHA-256) of each file BEFORE loading
3. Counts the data rows in each file (header not counted)
4. Reads every row as text, exactly as received (no values changed)
5. Marks test rows (party named test entry, TEST or Demo) in is_test_party,
   then removes farmer names and phone numbers (BRD Annexure A.4)
6. Saves all rows to data/clean/raw_transactions.parquet, with the
   file name and line number of every row
7. Takes the checksum again AFTER loading, to prove the files were not changed
8. Writes logs/load_log.csv and stops with an error if any count does not match
"""
import csv
import hashlib
import sys
from pathlib import Path

import polars as pl

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/clean")
LOG_DIR = Path("logs")
EXPECTED_FILES = 12
PERSONAL_COLUMNS = ["PARTY_NAME", "MOBILE"]
TEST_PARTY_NAMES = ["test entry", "test", "demo"]


def file_checksum(path: Path) -> str:
    """SHA-256 fingerprint of a file. Same file = same fingerprint."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def count_data_rows(path: Path) -> int:
    """Count rows in a CSV file, not counting the header or empty lines."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header
        return sum(1 for row in reader if any(cell.strip() for cell in row))


def read_file(path: Path) -> pl.DataFrame:
    """Read one file with every column as text, and add where each row came from."""
    df = pl.read_csv(path, infer_schema=False)
    return df.with_columns(
        pl.lit(path.name).alias("source_file"),
        (pl.int_range(pl.len()) + 2).alias("source_line"),  # line 1 is the header
    )


def run(raw_dir: Path = RAW_DIR, out_dir: Path = OUT_DIR, log_dir: Path = LOG_DIR) -> pl.DataFrame:
    files = sorted(raw_dir.glob("*.csv"))
    if len(files) != EXPECTED_FILES:
        sys.exit(f"STOP: expected {EXPECTED_FILES} files in {raw_dir}, found {len(files)}")

    log_rows, frames = [], []
    for path in files:
        checksum_before = file_checksum(path)
        rows_in_file = count_data_rows(path)
        df = read_file(path)
        frames.append(df)
        log_rows.append({
            "file": path.name,
            "rows_in_file": rows_in_file,
            "rows_loaded": df.height,
            "rows_set_aside": 0,  # filled in by the row-labelling step
            "checksum_before": checksum_before,
        })

    raw = pl.concat(frames, how="vertical")
    raw = raw.with_columns(
        pl.col("PARTY_NAME").fill_null("").str.strip_chars().str.to_lowercase()
        .is_in(TEST_PARTY_NAMES).alias("is_test_party")
    )
    raw = raw.drop([c for c in PERSONAL_COLUMNS if c in raw.columns])

    out_dir.mkdir(parents=True, exist_ok=True)
    raw.write_parquet(out_dir / "raw_transactions.parquet")

    for row, path in zip(log_rows, files):
        row["checksum_after"] = file_checksum(path)
        row["file_unchanged"] = row["checksum_before"] == row["checksum_after"]
        row["difference"] = row["rows_in_file"] - row["rows_loaded"] - row["rows_set_aside"]

    log = pl.DataFrame(log_rows).select(
        "file", "rows_in_file", "rows_loaded", "rows_set_aside", "difference",
        "file_unchanged", "checksum_before", "checksum_after",
    )
    log_dir.mkdir(parents=True, exist_ok=True)
    log.write_csv(log_dir / "load_log.csv")

    print(log.select("file", "rows_in_file", "rows_loaded", "rows_set_aside", "difference", "file_unchanged"))
    print(f"TOTAL rows in files: {log['rows_in_file'].sum()}, loaded: {log['rows_loaded'].sum()}")

    if (log["difference"] != 0).any():
        sys.exit("STOP: row counts do not reconcile; see logs/load_log.csv")
    if not log["file_unchanged"].all():
        sys.exit("STOP: a raw file changed during loading; see logs/load_log.csv")
    print("OK: all 12 files loaded, counts reconcile, raw files unchanged.")
    return log


def main() -> None:
    run()


if __name__ == "__main__":
    main()
