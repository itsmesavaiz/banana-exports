"""Tests for pipeline/label_rows.py, using small made-up rows (no client data)."""
import polars as pl

from pipeline.label_rows import label

BASE = {
    "TXN_NO": "T1", "TXN_DATE": "2026-01-05", "TYPE": "Purchase", "PARTY_CODE": "F1",
    "VILLAGE": "Raver", "VARIETY": "G-9", "GRADE": "A", "QTY": "10", "UNIT": "Qtl",
    "RATE": "1500", "AMOUNT": "15000", "MARKET": "Farm gate", "PAY_DATE": "2026-01-09",
    "REMARKS": None, "REJECT_KG": "0", "CONTAINER": None,
    "source_file": "f.csv", "source_line": 2, "is_test_party": False,
}


def frame(*changes):
    rows = []
    for i, change in enumerate(changes):
        row = {**BASE, "source_line": i + 2, **change}
        rows.append(row)
    return pl.DataFrame(rows)


def status_of(df, line):
    return df.filter(pl.col("source_line") == line).row(0, named=True)


def test_clean_row_is_loaded():
    out = label(frame({}))
    assert status_of(out, 2)["status"] == "loaded"


def test_other_date_format_is_corrected():
    out = label(frame({"TXN_DATE": "5-Jan-26"}))
    row = status_of(out, 2)
    assert row["status"] == "loaded_with_correction"
    assert str(row["txn_date_clean"]) == "2026-01-05"


def test_type_word_is_corrected():
    out = label(frame({"TYPE": "Kharedi"}))
    row = status_of(out, 2)
    assert row["status"] == "loaded_with_correction" and row["type_clean"] == "Purchase"


def test_exact_duplicate_second_copy_set_aside():
    out = label(frame({}, {}))
    assert status_of(out, 2)["status"] == "loaded"
    assert status_of(out, 3)["reason_code"] == "DUP_EXACT"


def test_test_row_set_aside():
    out = label(frame({"is_test_party": True, "TXN_NO": "T9"}))
    assert status_of(out, 2)["reason_code"] == "TEST_ROW"


def test_bad_values_set_aside_with_reason():
    out = label(frame(
        {"TXN_NO": "A", "TXN_DATE": "January 5"},
        {"TXN_NO": "B", "QTY": "0"},
        {"TXN_NO": "C", "RATE": "600"},
        {"TXN_NO": "D", "TYPE": "Gift"},
    ))
    assert [status_of(out, n)["reason_code"] for n in (2, 3, 4, 5)] == [
        "DATE_INVALID", "QTY_INVALID", "RATE_UNPLACED", "TYPE_UNKNOWN"]
    assert out.filter(pl.col("status") == "set_aside")["reason"].null_count() == 0


def test_every_row_has_one_status():
    out = label(frame({}, {"TYPE": "PUR", "TXN_NO": "T2"}, {"is_test_party": True, "TXN_NO": "T3"}))
    assert out["status"].null_count() == 0
    assert out.height == 3
