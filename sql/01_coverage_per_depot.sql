-- Q1. Coverage per depot
-- Question : How many clean records and distinct days does each depot have,
--            and over what time span?
-- Tables   : depot_load (cleaned)
-- Output   : one row per depot (11 rows):
--            depot_id, records, days_with_data, first_ts_utc, last_ts_utc,
--            zero_load_share

SELECT
    depot_id,
    COUNT(*)                                   AS records,
    COUNT(DISTINCT date_utc)                   AS days_with_data,
    MIN(ts_utc)                                AS first_ts_utc,
    MAX(ts_utc)                                AS last_ts_utc,
    ROUND(AVG(ev_load_kw = 0), 3)              AS zero_load_share
FROM depot_load
GROUP BY depot_id
ORDER BY depot_id;
