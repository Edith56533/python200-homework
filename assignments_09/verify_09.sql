-- Query 1: Row count and date range
SELECT
    COUNT(*) AS total_rows,
    MIN(date) AS earliest_date,
    MAX(date) AS latest_date
FROM weather_raw;

-- Result:
-- total_rows | earliest_date | latest_date
-- 366        | 2023-01-01    | 2026-12-13


-- Query 2: Missing values
SELECT COUNT(*) AS missing_rows
FROM weather_raw
WHERE temperature_2m_max IS NULL
   OR temperature_2m_min IS NULL
   OR precipitation_sum IS NULL
   OR wind_speed_10m_max IS NULL;

-- Result:
-- missing_rows
-- 0
-- My SQL results match my Python results. I expected 365 rows for 2023, but there are 366 because of the test record inserted during the warmup. This also explains why the latest date is 2026-12-13 instead of 2023-12-31.