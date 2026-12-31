-- 02_set_aside.sql
-- Builds: set_aside
-- One row per register row that is not used, with its reason code and reason.
CREATE OR REPLACE TABLE set_aside AS
SELECT TXN_NO AS txn_no, source_file, source_line, reason_code, reason
FROM read_parquet('data/clean/labelled_transactions.parquet')
WHERE status = 'set_aside';
