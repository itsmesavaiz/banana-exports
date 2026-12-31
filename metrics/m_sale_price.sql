-- m_sale_price.sql
-- Measure: avg_sale_price_per_qtl (R13). Defined here once.
-- avg_sale_price_per_qtl = sum(line value) / sum(quintals), weighted by quantity,
-- by buyer code, clean grade and month.
CREATE OR REPLACE VIEW m_sale_price AS
SELECT
    party_code AS buyer_code,
    grade,
    month,
    SUM(qty_qtl) AS qty_sold_qtl,
    SUM(line_value) / SUM(qty_qtl) AS avg_sale_price_per_qtl
FROM transactions_enriched
WHERE txn_type = 'Sale'
GROUP BY ALL;
