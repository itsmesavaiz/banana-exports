"""Tests for pipeline/ingest.py, using small made-up files (no client data)."""
import polars as pl

from pipeline.ingest import count_data_rows, file_checksum, run

HEADER = "TXN_NO,TXN_DATE,TYPE,PARTY_CODE,PARTY_NAME,MOBILE,QTY\n"


def make_files(folder, rows_per_file=3):
    folder.mkdir(parents=True)
    for m in range(1, 13):
        lines = [f"T{m}{i},2026-01-0{i + 1},Purchase,F{i},Test Name,9999999999,10\n" for i in range(rows_per_file)]
        (folder / f"file_{m:02d}.csv").write_text(HEADER + "".join(lines), encoding="utf-8")


def test_count_skips_header_and_blank_lines(tmp_path):
    f = tmp_path / "a.csv"
    f.write_text(HEADER + "T1,2026-01-01,Purchase,F1,A,1,5\n\n", encoding="utf-8")
    assert count_data_rows(f) == 1


def test_counts_reconcile_and_files_unchanged(tmp_path):
    raw = tmp_path / "raw"
    make_files(raw)
    before = {p.name: file_checksum(p) for p in raw.glob("*.csv")}
    log = run(raw, tmp_path / "clean", tmp_path / "logs")
    assert (log["difference"] == 0).all()
    assert log["file_unchanged"].all()
    assert log["rows_loaded"].sum() == 36
    assert before == {p.name: file_checksum(p) for p in raw.glob("*.csv")}


def test_no_names_or_phones_in_output(tmp_path):
    raw = tmp_path / "raw"
    make_files(raw)
    run(raw, tmp_path / "clean", tmp_path / "logs")
    out = pl.read_parquet(tmp_path / "clean" / "raw_transactions.parquet")
    assert "PARTY_NAME" not in out.columns
    assert "MOBILE" not in out.columns
    assert "source_file" in out.columns and "source_line" in out.columns