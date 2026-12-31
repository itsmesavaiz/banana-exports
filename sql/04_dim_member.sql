-- 04_dim_member.sql
-- Builds: dim_member
-- One row per member code with their village. No names or phone numbers
-- (BRD Annexure A.4): members appear only by code.
CREATE OR REPLACE TABLE dim_member AS
SELECT party_code AS member_code, ANY_VALUE(village) AS village, COUNT(*) AS purchases
FROM clean_transactions
WHERE txn_type = 'Purchase' AND party_code IS NOT NULL
GROUP BY party_code
ORDER BY member_code;
