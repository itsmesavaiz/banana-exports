-- m_damage.sql
-- Measure: damaged_qtl (R18). Defined here once.
-- damaged_qtl = quintals bought on rows marked cold injury or wind damage, by month.
CREATE OR REPLACE VIEW m_damage AS
SELECT
    month,
    SUM(qty_qtl) FILTER (WHERE is_cold_injury) AS cold_injury_qtl,
    SUM(qty_qtl) FILTER (WHERE is_wind_damage) AS wind_damage_qtl,
    SUM(qty_qtl) FILTER (WHERE is_cold_injury OR is_wind_damage) AS damaged_qtl
FROM transactions_enriched
WHERE txn_type = 'Purchase'
GROUP BY month
ORDER BY month;
