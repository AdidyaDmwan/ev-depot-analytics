-- Q3. Daily peak and mean load per depot
-- Question : For each depot, what is the typical and the highest daily peak
--            EV load, and on which (UTC) day did the highest peak occur?
-- Tables   : depot_load (cleaned)
-- Output   : one row per depot (11 rows):
--            depot_id, days, avg_daily_peak_kw, max_daily_peak_kw,
--            max_peak_date_utc, avg_daily_mean_kw
-- Notes    : daily mean here is the mean of raw records (irregular sampling);
--            notebook 02 uses 15-min bin means, so daily means can differ slightly.
--            RANK() picks the day of the highest peak per depot.

WITH daily AS (
    SELECT depot_id,
           date_utc,
           MAX(ev_load_kw) AS peak_kw,
           AVG(ev_load_kw) AS mean_kw
    FROM depot_load
    GROUP BY depot_id, date_utc
),
ranked AS (
    SELECT *,
           RANK() OVER (PARTITION BY depot_id ORDER BY peak_kw DESC, date_utc) AS peak_rank
    FROM daily
)
SELECT
    depot_id,
    COUNT(*)                                             AS days,
    ROUND(AVG(peak_kw), 2)                               AS avg_daily_peak_kw,
    ROUND(MAX(peak_kw), 3)                               AS max_daily_peak_kw,
    MAX(CASE WHEN peak_rank = 1 THEN date_utc END)       AS max_peak_date_utc,
    ROUND(AVG(mean_kw), 2)                               AS avg_daily_mean_kw
FROM ranked
GROUP BY depot_id
ORDER BY depot_id;
