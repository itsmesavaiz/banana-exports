-- m_payment_delay.sql
-- Measure: payment_delay_days (R14). Defined here once; nothing else computes it.
-- payment_delay_days = pay_date - purchase date, in calendar days.
-- paid_within_10_days follows rule 6 (member payment is due within 10 days).
-- Purchases with no pay date are kept with a NULL delay and payment_status 'no_pay_date'.
CREATE OR REPLACE VIEW m_payment_delay AS
SELECT
    txn_no,
    party_code AS member_code,
    txn_date,
    STRFTIME(txn_date, '%Y-%m') AS month,
    pay_date,
    DATE_DIFF('day', txn_date, pay_date) AS payment_delay_days,
    CASE
        WHEN pay_date IS NULL THEN 'no_pay_date'
        WHEN pay_date < txn_date THEN 'paid_before_purchase'
        WHEN DATE_DIFF('day', txn_date, pay_date) <= 10 THEN 'within_10_days'
        ELSE 'late'
    END AS payment_status
FROM clean_transactions
WHERE txn_type = 'Purchase';
