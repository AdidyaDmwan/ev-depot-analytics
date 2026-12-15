-- Q8. 7-day rolling daily peak, Depot 6
-- Question : How does Depot 6's daily peak load trend once day-to-day noise is
--            smoothed with a 7-day window?
-- Tables   : depot_load (cleaned)
-- Output   : one row per UTC day with data (about 420 rows): date_utc,
--            peak_kw, rolling_7d_avg_peak_kw, rolling_7d_max_peak_kw,
--            profiled_share (share of records with capacity < 250 kVA)
-- Notes    : the window is over the previous 6 rows (days with data), so it
--            spans more than 7 calendar days where days are missing.

WITH daily AS (
    SELECT date_utc,
           MAX(ev_load_kw)                        AS peak_kw,
           AVG(capacity_kva < 250)                AS profiled_share
    FROM depot_load
    WHERE depot_id = 6
    GROUP BY date_utc
)
SELECT
    date_utc,
    ROUND(peak_kw, 2) AS peak_kw,
    ROUND(AVG(peak_kw) OVER w, 2) AS rolling_7d_avg_peak_kw,
    ROUND(MAX(peak_kw) OVER w, 2) AS rolling_7d_max_peak_kw,
    ROUND(profiled_share, 3)      AS profiled_share
FROM daily
WINDOW w AS (ORDER BY date_utc ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
ORDER BY date_utc;
