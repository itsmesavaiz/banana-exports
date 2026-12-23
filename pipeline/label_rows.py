"""Step 2 of the pipeline: give every row one status, with a written reason.

Owner: Savaiz Wajid

Every row from data/clean/raw_transactions.parquet ends with exactly one status:
  - loaded                  used as received
  - loaded_with_correction  used after a rule changed a value (old and new value kept)
  - set_aside               not used, with a reason code and a written reason

Outputs:
  data/clean/labelled_transactions.parquet  every row with its status
  logs/set_aside.csv                        every set-aside row and why (no personal data)
  logs/corrections.csv                      every changed value: old, new, rule
  logs/row_status_log.csv                   per file: loaded + corrected + set aside = rows in file
"""
import sys
from pathlib import Path

import polars as pl

CLEAN_DIR = Path("data/clean")
LOG_DIR = Path("logs")

# Columns that describe the transaction itself (used to find exact duplicates)
DATA_COLUMNS = [
    "TXN_NO", "TXN_DATE", "TYPE", "PARTY_CODE", "VILLAGE", "VARIETY", "GRADE", "QTY",
    "UNIT", "RATE", "AMOUNT", "MARKET", "PAY_DATE", "REMARKS", "REJECT_KG", "CONTAINER",
]

# The four date formats found in the registers, tried in this order
DATE_FORMATS = ["%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y", "%d-%b-%y"]

# Register words for the kind of transaction, mapped to one standard word
TYPE_MAP = {
    "Purchase": "Purchase", "Kharedi": "Purchase", "PUR": "Purchase",
    "Sale": "Sale", "Dispatch": "Sale", "Export": "Sale",
}

# Set-aside reasons, in the order they are checked (first match wins)
REASONS = {
    "TEST_ROW": "Party is named test entry, TEST or Demo",
    "DUP_EXACT": "Exact copy of an earlier row; the first copy is kept",
    "DATE_INVALID": "Transaction date matches none of the four known formats",
    "QTY_INVALID": "Quantity is missing, not a number, or not above zero",
    "RATE_UNPLACED": "Rate is missing, not above zero, or exactly 50 or 600 (rule 2 cannot place it)",
    "TYPE_UNKNOWN": "Transaction type is not a known purchase or sale word",
}


def parse_date(col: str) -> pl.Expr:
    """Try each known format; the first that fits wins. Unknown formats give null."""
    return pl.coalesce([pl.col(col).str.strptime(pl.Date, f, strict=False) for f in DATE_FORMATS])


def label(raw: pl.DataFrame) -> pl.DataFrame:
    df = raw.with_columns(
        parse_date("TXN_DATE").alias("txn_date_clean"),
        parse_date("PAY_DATE").alias("pay_date_clean"),
        pl.col("TYPE").replace_strict(TYPE_MAP, default=None).alias("type_clean"),
        pl.col("QTY").cast(pl.Float64, strict=False).alias("_qty"),
        pl.col("RATE").cast(pl.Float64, strict=False).alias("_rate"),
        pl.struct(DATA_COLUMNS).is_first_distinct().not_().alias("_is_dup"),
    )

    reason = (
        pl.when(pl.col("is_test_party")).then(pl.lit("TEST_ROW"))
        .when(pl.col("_is_dup")).then(pl.lit("DUP_EXACT"))
        .when(pl.col("txn_date_clean").is_null()).then(pl.lit("DATE_INVALID"))
        .when(pl.col("_qty").is_null() | (pl.col("_qty") <= 0)).then(pl.lit("QTY_INVALID"))
        .when(pl.col("_rate").is_null() | (pl.col("_rate") <= 0) | pl.col("_rate").is_in([50.0, 600.0]))
        .then(pl.lit("RATE_UNPLACED"))
        .when(pl.col("type_clean").is_null()).then(pl.lit("TYPE_UNKNOWN"))
        .otherwise(None)
    )
    df = df.with_columns(reason.alias("reason_code"))

    # A value counts as corrected when the clean form differs from what was received
    date_changed = pl.col("txn_date_clean").dt.strftime("%Y-%m-%d") != pl.col("TXN_DATE")
    pay_changed = pl.col("pay_date_clean").is_not_null() & (
        pl.col("pay_date_clean").dt.strftime("%Y-%m-%d") != pl.col("PAY_DATE"))
    type_changed = pl.col("type_clean") != pl.col("TYPE")

    df = df.with_columns(
        pl.when(pl.col("reason_code").is_not_null()).then(pl.lit("set_aside"))
        .when(date_changed | pay_changed | type_changed).then(pl.lit("loaded_with_correction"))
        .otherwise(pl.lit("loaded")).alias("status"),
        pl.col("reason_code").replace_strict(REASONS, default=None).alias("reason"),
    )
    return df.drop("_qty", "_rate", "_is_dup")


def corrections_table(df: pl.DataFrame) -> pl.DataFrame:
    """One row per changed value, for rows that are kept."""
    kept = df.filter(pl.col("status") == "loaded_with_correction")
    parts = [
        kept.filter(pl.col("txn_date_clean").dt.strftime("%Y-%m-%d") != pl.col("TXN_DATE")).select(
            "source_file", "source_line", "TXN_NO", pl.lit("TXN_DATE").alias("column"),
            pl.col("TXN_DATE").alias("old_value"),
            pl.col("txn_date_clean").dt.strftime("%Y-%m-%d").alias("new_value"),
            pl.lit("DATE_FORMAT").alias("rule")),
        kept.filter(pl.col("pay_date_clean").is_not_null()
                    & (pl.col("pay_date_clean").dt.strftime("%Y-%m-%d") != pl.col("PAY_DATE"))).select(
            "source_file", "source_line", "TXN_NO", pl.lit("PAY_DATE").alias("column"),
            pl.col("PAY_DATE").alias("old_value"),
            pl.col("pay_date_clean").dt.strftime("%Y-%m-%d").alias("new_value"),
            pl.lit("DATE_FORMAT").alias("rule")),
        kept.filter(pl.col("type_clean") != pl.col("TYPE")).select(
            "source_file", "source_line", "TXN_NO", pl.lit("TYPE").alias("column"),
            pl.col("TYPE").alias("old_value"), pl.col("type_clean").alias("new_value"),
            pl.lit("TYPE_LABEL").alias("rule")),
    ]
    return pl.concat(parts).sort("source_file", "source_line")


def run(clean_dir: Path = CLEAN_DIR, log_dir: Path = LOG_DIR) -> pl.DataFrame:
    raw = pl.read_parquet(clean_dir / "raw_transactions.parquet")
    df = label(raw)

    status_log = (
        df.group_by("source_file").agg(
            pl.len().cast(pl.Int64).alias("rows_in_file"),
            (pl.col("status") == "loaded").sum().cast(pl.Int64).alias("loaded"),
            (pl.col("status") == "loaded_with_correction").sum().cast(pl.Int64).alias("loaded_with_correction"),
            (pl.col("status") == "set_aside").sum().cast(pl.Int64).alias("set_aside"),
        ).sort("source_file")
        .with_columns((pl.col("rows_in_file") - pl.col("loaded") - pl.col("loaded_with_correction")
                       - pl.col("set_aside")).alias("difference"))
    )

    log_dir.mkdir(parents=True, exist_ok=True)
    df.write_parquet(clean_dir / "labelled_transactions.parquet")
    df.filter(pl.col("status") == "set_aside").select(
        "source_file", "source_line", "TXN_NO", "reason_code", "reason"
    ).write_csv(log_dir / "set_aside.csv")
    corrections_table(df).write_csv(log_dir / "corrections.csv")
    status_log.write_csv(log_dir / "row_status_log.csv")

    print(status_log)
    print("Set aside by reason:")
    print(df.filter(pl.col("status") == "set_aside")["reason_code"].value_counts().sort("reason_code"))
    totals = status_log.select(pl.exclude("source_file").sum())
    print(totals)

    if (status_log["difference"] != 0).any():
        sys.exit("STOP: statuses do not add up to the rows in each file; see logs/row_status_log.csv")
    if df["status"].is_null().any():
        sys.exit("STOP: a row has no status")
    print("OK: every row has exactly one status, and every file reconciles.")
    return status_log


def main() -> None:
    run()


if __name__ == "__main__":
    main()
