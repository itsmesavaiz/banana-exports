-- m_rejection.sql
-- Measure: rejection_rate (R16). Defined here once.
-- rejection_rate = rejected quintals / quintals bought, on purchases with a known
-- rejection. Purchases with blank rejection are counted apart (rows_unknown).
CREATE OR REPLACE VIEW m_rejection AS
SELECT
    month, variety, village, grade,
    SUM(qty_qtl) AS qty_bought_qtl,
    SUM(reject_qtl) AS reject_qtl,
    SUM(reject_qtl) / NULLIF(SUM(qty_qtl) FILTER (WHERE reject_qtl IS NOT NULL), 0) AS rejection_rate,
    COUNT(*) FILTER (WHERE reject_qtl IS NULL) AS rows_unknown
FROM transactions_enriched
WHERE txn_type = 'Purchase'
GROUP BY ALL;
