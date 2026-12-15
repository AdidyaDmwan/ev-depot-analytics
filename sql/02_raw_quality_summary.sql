-- Q2. Missing and duplicate records in the raw table
-- Question : Per depot, how many raw rows lack a timestamp, how many
--            (depot, timestamp) keys are repeated, and how many surplus rows
--            does deduplication remove?
-- Tables   : depot_load_raw (as published)
-- Output   : one row per depot (11 rows):
--            depot_id, raw_rows, blank_timestamp, duplicated_keys, surplus_rows

WITH key_counts AS (
    SELECT depot_id, ev_load_timestamp, COUNT(*) AS n
    FROM depot_load_raw
    WHERE ev_load_timestamp IS NOT NULL
    GROUP BY depot_id, ev_load_timestamp
),
dups AS (
    SELECT depot_id,
           SUM(n > 1)                        AS duplicated_keys,
           SUM(CASE WHEN n > 1 THEN n - 1 END) AS surplus_rows
    FROM key_counts
    GROUP BY depot_id
)
SELECT
    r.depot_id,
    COUNT(*)                                      AS raw_rows,
    SUM(r.ev_load_timestamp IS NULL)              AS blank_timestamp,
    COALESCE(d.duplicated_keys, 0)                AS duplicated_keys,
    COALESCE(d.surplus_rows, 0)                   AS surplus_rows
FROM depot_load_raw AS r
LEFT JOIN dups AS d USING (depot_id)
GROUP BY r.depot_id
ORDER BY r.depot_id;
