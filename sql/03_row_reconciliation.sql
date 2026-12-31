-- 03_row_reconciliation.sql
-- Builds: row_reconciliation
-- One row per file: rows in file = loaded + loaded with correction + set aside.
CREATE OR REPLACE TABLE row_reconciliation AS
SELECT
    source_file,
    COUNT(*)                                              AS rows_in_file,
    COUNT(*) FILTER (WHERE status = 'loaded')             AS loaded,
    COUNT(*) FILTER (WHERE status = 'loaded_with_correction') AS loaded_with_correction,
    COUNT(*) FILTER (WHERE status = 'set_aside')          AS set_aside
FROM read_parquet('data/clean/labelled_transactions.parquet')
GROUP BY source_file
ORDER BY source_file;
