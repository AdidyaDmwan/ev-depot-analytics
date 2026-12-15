-- Q4. Hour-of-day load profile, Depot 6 (UK local time)
-- Question : At which local hours does Depot 6 charge, on weekdays vs weekends?
-- Tables   : depot_load (cleaned)
-- Output   : 24 rows: hour_local, weekday_mean_kw, weekend_mean_kw,
--            all_days_mean_kw, bins
-- Notes    : records are first averaged into 15-min UTC bins (as in notebook 02),
--            then bins are averaged by local hour. SQLite has no time zones, so
--            hour_local / is_weekend_local were computed in Python
--            (Europe/London) by scripts/build_sqlite.py. UK offsets are whole
--            hours, so every record in a 15-min bin shares the same local hour.

WITH bins AS (
    SELECT
        substr(ts_utc, 1, 14)
          || printf('%02d', (CAST(substr(ts_utc, 15, 2) AS INTEGER) / 15) * 15) AS bin_utc,
        MIN(hour_local)        AS hour_local,
        MIN(is_weekend_local)  AS is_weekend_local,
        AVG(ev_load_kw)        AS load_kw
    FROM depot_load
    WHERE depot_id = 6
    GROUP BY bin_utc
)
SELECT
    hour_local,
    ROUND(AVG(CASE WHEN is_weekend_local = 0 THEN load_kw END), 2) AS weekday_mean_kw,
    ROUND(AVG(CASE WHEN is_weekend_local = 1 THEN load_kw END), 2) AS weekend_mean_kw,
    ROUND(AVG(load_kw), 2)                                          AS all_days_mean_kw,
    COUNT(*)                                                        AS bins
FROM bins
GROUP BY hour_local
ORDER BY hour_local;
