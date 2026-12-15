"""Scenario grid for comparing charging policies under identical inputs.

Scenarios are built from ``configs/scenario.yaml`` by overriding only
parameters that :class:`src.simulator.DepotSimulator` already supports.
Every sampled scenario is generated once from an explicit seed and then
deep-copied to each policy, so policies never see different inputs.

All values introduced here (fleet sizes, charger counts, power limits,
arrival/departure windows, initial SoC) are **scenario assumptions**,
not UKPN observations. See ``reports/simulation_results.md``.
"""

from copy import deepcopy
from itertools import product

import numpy as np

from src.simulator import DepotSimulator

POLICIES = ("vehicle_id", "edf")

# Episode starts at 12:00 local time; 15-min steps, 96 steps = 24 h.
# EDA (notebook 02): Depot 6 load ramps up from about 13:00 local, so vans
# are assumed to arrive between 12:00 and 15:00 (steps 0-12).
ARRIVAL_WINDOW = (0, 12)
SCHEDULES = {
    # Vans leave again in the evening (18:00-24:00 local): tight deadlines.
    "evening_turnaround": (24, 48),
    # Vans stay overnight and leave 04:00-08:00 local: loose deadlines.
    "overnight": (64, 80),
}
FLEET_SIZES = (2, 4, 6)
CHARGER_LEVELS = ("scarce", "one_per_van")   # max(1, n // 2) or n chargers
POWER_LIMITS_KW = (7.3, 14.6, 21.9)          # 7.3 kW = config assumption
INITIAL_SOC_RANGE = (0.20, 0.50)
TARGET_SOC = 0.80
TOL = 1e-9


def scenario_grid():
    """Return the list of scenario parameter dicts (order is stable)."""
    grid = []
    for schedule, n, chargers, limit in product(
        SCHEDULES, FLEET_SIZES, CHARGER_LEVELS, POWER_LIMITS_KW
    ):
        grid.append({
            "schedule": schedule,
            "number_of_vans": n,
            "charger_level": chargers,
            "number_of_chargers": max(1, n // 2) if chargers == "scarce" else n,
            "power_limit_kw": limit,
        })
    return grid


def scenario_id(params):
    return (f"{params['schedule']}|n{params['number_of_vans']}"
            f"|c{params['number_of_chargers']}|p{params['power_limit_kw']:g}")


def build_config(base_config, params, seed):
    """Sample one scenario: same seed and params always give the same config."""
    rng = np.random.default_rng(seed)
    n = params["number_of_vans"]
    dep_lo, dep_hi = SCHEDULES[params["schedule"]]
    config = deepcopy(base_config)
    config["fleet"]["number_of_vans"] = n
    config["charging"]["number_of_chargers"] = params["number_of_chargers"]
    config["charging"]["ev_charging_power_limit_kw"] = params["power_limit_kw"]
    config["initial_conditions"]["initial_soc"] = [
        round(float(x), 3) for x in rng.uniform(*INITIAL_SOC_RANGE, size=n)
    ]
    config["initial_conditions"]["arrival_step"] = [
        int(x) for x in rng.integers(ARRIVAL_WINDOW[0], ARRIVAL_WINDOW[1] + 1, size=n)
    ]
    config["initial_conditions"]["departure_step"] = [
        int(x) for x in rng.integers(dep_lo, dep_hi + 1, size=n)
    ]
    config["energy_requirement"]["departure_target_soc"] = [TARGET_SOC] * n
    return config


def count_violations(config, result):
    """Count constraint violations from the per-step history.

    Checks per step: aggregate power limit, charger count, charging only
    while present, per-vehicle power within vehicle and charger limits,
    and SoC within [0, 1].
    """
    charging = config["charging"]
    initial = config["initial_conditions"]
    fleet = config["fleet"]
    dt_h = config["simulation"]["step_minutes"] / 60.0
    per_vehicle_cap = min(fleet["max_vehicle_charging_power_kw"], charging["charger_power_kw"])
    capacity = fleet["battery_capacity_kwh"]

    violations = 0
    prev_soc = list(initial["initial_soc"])
    for rec in result["history"]:
        t = rec["step"]
        if rec["charging_power_kw"] > charging["ev_charging_power_limit_kw"] + TOL:
            violations += 1
        if len(rec["charged_vehicle_ids"]) > charging["number_of_chargers"]:
            violations += 1
        for vid in rec["charged_vehicle_ids"]:
            if not initial["arrival_step"][vid] <= t < initial["departure_step"][vid]:
                violations += 1
        for vid, (before, after) in enumerate(zip(prev_soc, rec["soc"])):
            power = (after - before) * capacity / dt_h
            if power > per_vehicle_cap + 1e-6 or after < -TOL or after > 1 + TOL:
                violations += 1
            if power > 1e-9 and vid not in rec["charged_vehicle_ids"]:
                violations += 1
        prev_soc = rec["soc"]
    return violations


def run_policy(config, policy):
    """Run one policy on its own deep copy of ``config`` and return metrics."""
    sim_config = deepcopy(config)
    result = DepotSimulator(sim_config, policy=policy).run()
    departures = result["departures"]
    ready = sum(d["target_met"] for d in departures)
    capacity = config["fleet"]["battery_capacity_kwh"]
    required = sum(
        max(0.0, (target - soc) * capacity)
        for soc, target in zip(config["initial_conditions"]["initial_soc"],
                               config["energy_requirement"]["departure_target_soc"])
    )
    return {
        "policy": policy,
        "required_energy_kwh": round(required, 6),
        "energy_delivered_kwh": round(result["total_energy_delivered_kwh"], 6),
        "shortfall_kwh": round(sum(d["energy_shortfall_kwh"] for d in departures), 6),
        "vans_ready": ready,
        "total_vans": len(departures),
        "readiness_rate": ready / len(departures),
        "peak_kw": round(result["peak_charging_power_kw"], 6),
        "violations": count_violations(config, result),
    }


def run_pair(config):
    """Run every policy on identical copies of one scenario."""
    return [run_policy(config, p) for p in POLICIES]
