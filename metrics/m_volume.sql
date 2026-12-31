-- m_volume.sql
-- Measure: volume_bought_qtl (R15). Defined here once.
-- volume_bought_qtl = quintals bought, by village and month.
CREATE OR REPLACE VIEW m_volume AS
SELECT village, month, SUM(qty_qtl) AS volume_bought_qtl, COUNT(*) AS purchases
FROM transactions_enriched
WHERE txn_type = 'Purchase'
GROUP BY ALL
ORDER BY month, village;
