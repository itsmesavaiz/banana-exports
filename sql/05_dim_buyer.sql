-- 05_dim_buyer.sql
-- Builds: dim_buyer
-- One row per buyer code, with whether that buyer took export sales.
CREATE OR REPLACE TABLE dim_buyer AS
SELECT
    party_code AS buyer_code,
    COUNT(*)   AS sales,
    BOOL_OR(type_as_received = 'Export' OR container IS NOT NULL) AS has_export_sales
FROM clean_transactions
WHERE txn_type = 'Sale' AND party_code IS NOT NULL
GROUP BY party_code
ORDER BY buyer_code;
