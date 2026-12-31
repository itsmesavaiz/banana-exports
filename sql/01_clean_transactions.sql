-- 01_clean_transactions.sql
-- Builds: clean_transactions
-- One row per kept register row (status loaded or loaded_with_correction).
-- Converts quantity to quintals (rule 1: a carton is 13 kg) and rate to Rs per
-- quintal (rule 2: under 50 per kg, 50 to 600 per carton, over 600 per quintal).
-- Keeps source_file and source_line so every row traces back to the register.
CREATE OR REPLACE TABLE clean_transactions AS
SELECT
    TXN_NO                                   AS txn_no,
    txn_date_clean                           AS txn_date,
    type_clean                               AS txn_type,
    TYPE                                     AS type_as_received,
    NULLIF(TRIM(PARTY_CODE), '')             AS party_code,
    NULLIF(TRIM(VILLAGE), '')                AS village,
    TRIM(VARIETY)                            AS variety_raw,
    TRIM(GRADE)                              AS grade_raw,
    TRIM(MARKET)                             AS market_raw,
    CAST(QTY AS DOUBLE)                      AS qty_as_received,
    UNIT                                     AS unit_as_received,
    CASE UNIT
        WHEN 'Qtl'     THEN CAST(QTY AS DOUBLE)
        WHEN 'Kg'      THEN CAST(QTY AS DOUBLE) / 100
        WHEN 'Cartons' THEN CAST(QTY AS DOUBLE) * 13 / 100
    END                                      AS qty_qtl,
    CAST(RATE AS DOUBLE)                     AS rate_as_received,
    CASE
        WHEN CAST(RATE AS DOUBLE) < 50   THEN 'per_kg'
        WHEN CAST(RATE AS DOUBLE) <= 600 THEN 'per_carton'
        ELSE 'per_quintal'
    END                                      AS rate_unit_rule2,
    CASE
        WHEN CAST(RATE AS DOUBLE) < 50   THEN CAST(RATE AS DOUBLE) * 100
        WHEN CAST(RATE AS DOUBLE) <= 600 THEN CAST(RATE AS DOUBLE) * 100 / 13
        ELSE CAST(RATE AS DOUBLE)
    END                                      AS rate_per_qtl,
    TRY_CAST(AMOUNT AS DOUBLE)               AS amount,
    pay_date_clean                           AS pay_date,
    NULLIF(TRIM(REJECT_KG), '')              AS reject_as_received,
    NULLIF(TRIM(REMARKS), '')                AS remarks,
    NULLIF(TRIM(CONTAINER), '')              AS container,
    status,
    source_file,
    source_line
FROM read_parquet('data/clean/labelled_transactions.parquet')
WHERE status <> 'set_aside';
