-- Query 1: Raw table summary

SELECT
    COUNT(*) AS total_rows,
    MAX(loaded_at) AS latest_loaded_at
FROM weather_raw;

-- Results:
-- total_rows: 366
-- latest_loaded_at: 2026-12-13 21:07:47.147087+00

-- Query 2: Enriched table summary

SELECT
    COUNT(*) AS total_rows,
    MAX(enriched_at) AS latest_enriched_at,
    ROUND(
        100.0 * (
            SELECT COUNT(*)
            FROM weather_enriched
            WHERE good_for_running = true
        ) / COUNT(*), 1
    ) AS good_days_percentage
FROM weather_enriched;

-- Results:
-- total_rows: 366
-- latest_enriched_at: 2026-12-14 02:45:19.652123+00
-- good_days_percentage: 27.3


-- Neither timestamp is from today's pipeline run. DEFAULT now() sets the timestamp when a new row is inserted. The raw records already existed, and the transform task skipped all previously enriched records.

-- The percentage of good running days was what I expected. Eagle Pass is extremely hot for most of the year, making outdoor exercise uncomfortable.