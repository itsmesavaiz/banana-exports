-- m_price_gap.sql
-- Measure: price_gap_per_qtl (R12). Defined here once; nothing else computes it.
-- price_gap_per_qtl = society's purchase rate (Rs/qtl) - Raver APMC modal price
-- on the same day. Negative means the member was paid below Raver.
-- Rows with no Raver price that day keep a NULL gap and has_market_price = false.
CREATE OR REPLACE VIEW m_price_gap AS
SELECT
    t.txn_no,
    t.party_code AS member_code,
    t.txn_date,
    STRFTIME(t.txn_date, '%Y-%m') AS month,
    t.variety_raw,
    t.qty_qtl,
    t.rate_per_qtl,
    p.modal_price AS raver_modal_per_qtl,
    t.rate_per_qtl - p.modal_price AS price_gap_per_qtl,
    p.modal_price IS NOT NULL AS has_market_price
FROM clean_transactions t
LEFT JOIN (
    SELECT price_date, AVG(modal_price) AS modal_price
    FROM fact_market_price
    WHERE market ILIKE 'Raver%'
    GROUP BY price_date
) p ON p.price_date = t.txn_date
WHERE t.txn_type = 'Purchase';
