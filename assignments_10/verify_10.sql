-- Query 1: Dates with no enrichment
SELECT r.date
FROM weather_raw AS r
LEFT JOIN weather_enriched AS e
    ON r.date = e.date
WHERE e.date IS NULL
ORDER BY r.date;

-- Before transformation:
-- Total rows: 366
-- Earliest date: 2023-01-01
-- Latest date: 2026-12-13

-- After transformation:
-- Total rows: 0


-- Query 2: Good vs. not good
SELECT good_for_running, COUNT(*) AS total_days
FROM weather_enriched
GROUP BY good_for_running;

-- Result:
-- good_for_running | total_days
-- false            | 266
-- true             | 100


-- Query 1 went from 366 rows to zero, confirming that all records were enriched. Running the pipeline again skipped the existing records. Query 2 also matched my Python results, with 100 days classified as good for running.