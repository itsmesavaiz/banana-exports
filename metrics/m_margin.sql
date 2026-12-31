-- m_margin.sql
-- Measure: margin_per_qtl. Defined here once.
-- margin_per_qtl = average sale price - average purchase price (both Rs/qtl,
-- weighted by quantity), by clean grade and month. Pack house cost is not included
-- here; it is in m_export_vs_local.
CREATE OR REPLACE VIEW m_margin AS
WITH p AS (
    SELECT grade, month, SUM(line_value) / SUM(qty_qtl) AS avg_buy
    FROM transactions_enriched WHERE txn_type = 'Purchase' GROUP BY ALL
), s AS (
    SELECT grade, month, SUM(line_value) / SUM(qty_qtl) AS avg_sell
    FROM transactions_enriched WHERE txn_type = 'Sale' GROUP BY ALL
)
SELECT p.grade, p.month, p.avg_buy AS avg_purchase_per_qtl, s.avg_sell AS avg_sale_per_qtl,
       s.avg_sell - p.avg_buy AS margin_per_qtl
FROM p LEFT JOIN s USING (grade, month)
ORDER BY p.month, p.grade;
