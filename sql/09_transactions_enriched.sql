-- 09_transactions_enriched.sql
-- Builds: transactions_enriched
-- clean_transactions plus clean grade and variety, the rejection in quintals,
-- the line value (qty_qtl x rate_per_qtl) and damage flags from remarks.
-- Rejection rule (open point 2): '5%' = 5 per cent of the quantity; a plain number
-- = kg; blank = unknown (NULL, not zero). Counted on purchases only.
CREATE OR REPLACE TABLE transactions_enriched AS
SELECT
    t.*,
    g.grade,
    v.variety,
    STRFTIME(t.txn_date, '%Y-%m') AS month,
    t.qty_qtl * t.rate_per_qtl AS line_value,
    CASE
        WHEN t.txn_type <> 'Purchase' OR t.reject_as_received IS NULL THEN NULL
        WHEN t.reject_as_received LIKE '%\%%' ESCAPE '\'
            THEN t.qty_qtl * CAST(REPLACE(t.reject_as_received, '%', '') AS DOUBLE) / 100
        ELSE TRY_CAST(t.reject_as_received AS DOUBLE) / 100
    END AS reject_qtl,
    t.remarks = 'cold injury' AS is_cold_injury,
    t.remarks = 'wind damage' AS is_wind_damage
FROM clean_transactions t
LEFT JOIN dim_grade g USING (grade_raw)
LEFT JOIN dim_variety v USING (variety_raw);
