-- Q5. Top 10 peak days, Depot 6
-- Question : When did Depot 6 record its highest loads (one event per day),
--            and what capacity was recorded at that moment?
-- Tables   : depot_load (cleaned)
-- Output   : 10 rows: rank, date_utc, ts_utc, hour_local, ev_load_kw,
--            capacity_kva, final_headroom_kva
-- Notes    : ROW_NUMBER keeps the single highest record per UTC day.
--            final_headroom_kva is shown for reference; its formula is unresolved.

WITH per_day AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY date_utc ORDER BY ev_load_kw DESC, ts_utc) AS rn
    FROM depot_load
    WHERE depot_id = 6
)
SELECT
    ROW_NUMBER() OVER (ORDER BY ev_load_kw DESC) AS rank,
    date_utc,
    ts_utc,
    hour_local,
    ev_load_kw,
    capacity_kva,
    final_headroom_kva
FROM per_day
WHERE rn = 1
ORDER BY ev_load_kw DESC
LIMIT 10;
