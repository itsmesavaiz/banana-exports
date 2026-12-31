-- 06_dim_calendar.sql
-- Builds: dim_calendar
-- One row per day from 1 December 2025 to 30 November 2026.
CREATE OR REPLACE TABLE dim_calendar AS
SELECT
    CAST(d AS DATE)               AS cal_date,
    STRFTIME(d, '%Y-%m')          AS month,
    WEEKOFYEAR(d)                 AS week,
    DAYNAME(d)                    AS day_name
FROM RANGE(DATE '2025-12-01', DATE '2026-12-01', INTERVAL 1 DAY) t(d);
