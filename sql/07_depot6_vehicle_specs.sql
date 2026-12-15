-- Q7. Depot 6 vehicles and their EV type specifications
-- Question : Which vehicles are mapped to Depot 6, and what battery size and
--            charge-rate limits does their EV type specify?
-- Tables   : evehicles (Table 14 export), evtypes (Table 13 export),
--            depots (Table 10 exports, latest event per depot)
-- Output   : one row per Depot 6 vehicle in the export (2 rows expected):
--            vehicle_id, depot_id, ev_type_id, battery_kwh, max_kw, min_kw,
--            depot_connection_kva, depot_buffer_kw
-- Notes    : the export is not a complete fleet list; see data/dataset_audit.md.

WITH latest_depot AS (
    SELECT id, ConnectionPointKVA, BufferKW,
           ROW_NUMBER() OVER (PARTITION BY id ORDER BY kafka_ts_utc DESC) AS rn
    FROM depots
)
SELECT
    v.id                       AS vehicle_id,
    v.DepotId                  AS depot_id,
    v.ElectricVehicleTypeId    AS ev_type_id,
    t.BatteryCapacityKWh       AS battery_kwh,
    t.MaxChargeRateKW          AS max_kw,
    t.MinChargeRateKW          AS min_kw,
    d.ConnectionPointKVA       AS depot_connection_kva,
    d.BufferKW                 AS depot_buffer_kw
FROM evehicles AS v
JOIN evtypes AS t
  ON t.id = v.ElectricVehicleTypeId
LEFT JOIN latest_depot AS d
  ON d.id = v.DepotId AND d.rn = 1
WHERE v.DepotId = 6
ORDER BY v.id;
