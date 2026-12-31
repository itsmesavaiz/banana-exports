-- m_export_vs_local.sql
-- Measure: export_advantage_per_qtl (R17), the board's main question. Defined here once.
-- Per month, per quintal of export-grade fruit bought (Q), with R = rejected quintals:
--   export_net_per_qtl = ((Q - R) x export price + R x Local B price - 300 x (Q - R)) / Q
--     packed fruit (Q - R) sells at the month's average export sale price
--     rejects (R) sell at the Local B price (rule 4)
--     300 = pack house cost, Rs 3 per kg = Rs 300 per quintal, on fruit packed (rule 5)
--   all_local_per_qtl  = what the same fruit would earn sold locally
--   export_advantage_per_qtl = export_net_per_qtl - all_local_per_qtl (positive = export paid more)
-- Average prices are used (not the month's sales value) because fruit bought in one
-- month can be sold in the next.
-- Interim prices until the client answers open points 4 and 5 and Raver data arrives:
--   Local B price = society's own average Local B sale price that month
--   all-local price = society's own average Local A sale price that month
CREATE OR REPLACE VIEW m_export_vs_local AS
WITH bought AS (
    SELECT month, SUM(qty_qtl) AS q_bought, COALESCE(SUM(reject_qtl), 0) AS r_rejected
    FROM transactions_enriched WHERE txn_type = 'Purchase' AND grade = 'Export' GROUP BY month
), prices AS (
    SELECT month,
           SUM(line_value) FILTER (WHERE grade = 'Export')  / SUM(qty_qtl) FILTER (WHERE grade = 'Export')  AS export_price,
           SUM(line_value) FILTER (WHERE grade = 'Local A') / SUM(qty_qtl) FILTER (WHERE grade = 'Local A') AS local_a_price,
           SUM(line_value) FILTER (WHERE grade = 'Local B') / SUM(qty_qtl) FILTER (WHERE grade = 'Local B') AS local_b_price
    FROM transactions_enriched WHERE txn_type = 'Sale' GROUP BY month
), calc AS (
    SELECT b.*, p.export_price, p.local_a_price, p.local_b_price,
           ((b.q_bought - b.r_rejected) * p.export_price
            + b.r_rejected * p.local_b_price
            - 300 * (b.q_bought - b.r_rejected)) / b.q_bought AS export_net_per_qtl
    FROM bought b JOIN prices p USING (month)
)
SELECT
    month, q_bought, r_rejected,
    r_rejected / q_bought AS rejection_share,
    export_price, local_a_price, local_b_price,
    export_net_per_qtl,
    local_a_price AS all_local_per_qtl,
    export_net_per_qtl - local_a_price AS export_advantage_per_qtl
FROM calc
ORDER BY month;
