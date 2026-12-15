-- Q6. Load under the two capacity regimes, Depot 6
-- Question : Is mean and peak 15-min load different when a profiled
--            (< 250 kVA) capacity is recorded versus the 250 kVA connection?
-- Tables   : depot_load (cleaned)
-- Output   : 2-3 rows: regime, bins, mean_load_kw, max_load_kw,
--            median_capacity_kva (approximate: middle bin by capacity)
-- Notes    : a bin's regime uses the minimum valid capacity in that bin
--            (capacity 0 was set to NULL during cleaning; MIN ignores NULL).
--            Observational only: profiled periods are mostly Jan-Jun 2022.

WITH bins AS (
    SELECT
        substr(ts_utc, 1, 14)
          || printf('%02d', (CAST(substr(ts_utc, 15, 2) AS INTEGER) / 15) * 15) AS bin_utc,
        AVG(ev_load_kw)   AS load_kw,
        MIN(capacity_kva) AS capacity_kva
    FROM depot_load
    WHERE depot_id = 6
    GROUP BY bin_utc
),
labelled AS (
    SELECT *,
           CASE WHEN capacity_kva = 250 THEN '250 kVA'
                WHEN capacity_kva < 250 THEN 'profiled'
                ELSE 'unknown' END AS regime
    FROM bins
),
ordered AS (
    SELECT regime, capacity_kva,
           ROW_NUMBER() OVER (PARTITION BY regime ORDER BY capacity_kva) AS pos,
           COUNT(*)     OVER (PARTITION BY regime)                      AS n
    FROM labelled
)
SELECT
    l.regime,
    COUNT(*)                   AS bins,
    ROUND(AVG(l.load_kw), 2)   AS mean_load_kw,
    ROUND(MAX(l.load_kw), 2)   AS max_load_kw,
    (SELECT o.capacity_kva FROM ordered AS o
      WHERE o.regime = l.regime AND o.pos = (o.n + 1) / 2) AS median_capacity_kva
FROM labelled AS l
GROUP BY l.regime
ORDER BY l.regime;
