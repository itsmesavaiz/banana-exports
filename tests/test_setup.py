import sys


def test_python_version():
    assert sys.version_info >= (3, 11)


def test_libraries_import():
    import duckdb, polars, pandas, pandera, streamlit  # noqa: F401


def test_duckdb_reads_polars():
    import duckdb
    import polars as pl

    df = pl.DataFrame({"month": ["Jan", "Feb"], "qtl": [120, 95]})
    assert duckdb.sql("SELECT SUM(qtl) AS s FROM df").fetchall()[0][0] == 215