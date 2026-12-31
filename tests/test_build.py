"""Tests for the SQL build: each measure defined once, and the build reconciles."""
import re
from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parents[1]
MEASURES = ["payment_delay_days", "price_gap_per_qtl", "avg_sale_price_per_qtl", "margin_per_qtl",
            "rejection_rate", "volume_bought_qtl", "damaged_qtl", "export_advantage_per_qtl"]


def test_each_measure_defined_once():
    """A measure is 'defined' where it is given a name with AS. Exactly one place each."""
    sql_text = {p: p.read_text() for p in list((ROOT / "sql").glob("*.sql")) + list((ROOT / "metrics").glob("*.sql"))}
    for measure in MEASURES:
        hits = [p.name for p, text in sql_text.items() if re.search(rf"\bAS\s+{measure}\b", text)]
        assert len(hits) == 1, f"{measure} defined in {hits}"


def test_every_sql_file_has_header_comment():
    for p in list((ROOT / "sql").glob("*.sql")) + list((ROOT / "metrics").glob("*.sql")):
        first = p.read_text().splitlines()[0]
        assert first.startswith("--"), f"{p.name} has no header comment"


def test_build_reconciles(tmp_path, monkeypatch):
    from pipeline.build import run

    clean = tmp_path / "data" / "clean"
    clean.mkdir(parents=True)
    base = {"TXN_NO": "T1", "TXN_DATE": "2026-01-05", "TYPE": "Purchase", "PARTY_CODE": "F1",
            "VILLAGE": "Raver", "VARIETY": "G-9", "GRADE": "A", "QTY": "10", "UNIT": "Qtl",
            "RATE": "1500", "AMOUNT": "15000", "MARKET": "Farm gate", "PAY_DATE": "2026-01-09",
            "REMARKS": None, "REJECT_KG": "0", "CONTAINER": None, "source_file": "f.csv",
            "is_test_party": False, "type_clean": "Purchase", "reason_code": None, "reason": None}
    rows = [
        {**base, "source_line": 2, "status": "loaded"},
        {**base, "source_line": 3, "TXN_NO": "T2", "QTY": "130", "UNIT": "Kg", "RATE": "15",
         "status": "loaded_with_correction"},
        {**base, "source_line": 4, "TXN_NO": "T3", "status": "set_aside", "reason_code": "TEST_ROW",
         "reason": "test"},
    ]
    df = pl.DataFrame(rows).with_columns(
        pl.col("TXN_DATE").str.to_date().alias("txn_date_clean"),
        pl.col("PAY_DATE").str.to_date().alias("pay_date_clean"),
        pl.col("source_line").cast(pl.Int64),
    )
    df.write_parquet(clean / "labelled_transactions.parquet")
    monkeypatch.chdir(tmp_path)
    counts = run(clean / "test.duckdb", [ROOT / "sql", ROOT / "metrics"])
    assert counts["clean_transactions"] == 2 and counts["set_aside"] == 1

    import duckdb
    con = duckdb.connect(str(clean / "test.duckdb"))
    qty, rate = con.execute("SELECT qty_qtl, rate_per_qtl FROM clean_transactions WHERE txn_no='T2'").fetchone()
    assert abs(qty - 1.3) < 1e-9 and rate == 1500  # 130 kg = 1.3 qtl; Rs 15/kg = Rs 1500/qtl
    assert con.execute("SELECT payment_delay_days FROM m_payment_delay WHERE txn_no='T1'").fetchone()[0] == 4
