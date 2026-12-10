import argparse
import csv
from copy import deepcopy
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.simulator import DepotSimulator, load_config


DEFAULT_OUTPUT = Path("results/baseline_comparison.csv")

parser = argparse.ArgumentParser(
    description="Compare rule-based charging baselines."
)
parser.add_argument(
    "--output",
    type=Path,
    default=DEFAULT_OUTPUT,
    help="CSV path to write (default: results/baseline_comparison.csv,"
         " relative to the current directory).",
)
OUTPUT = parser.parse_args().output

scenarios = {
    "default_schedule": [48, 64],
    "urgent_van_first": [64, 12],
}

rows = []

for scenario_name, departure_steps in scenarios.items():
    base_config = load_config()
    base_config["initial_conditions"]["departure_step"] = departure_steps

    for policy in ("vehicle_id", "edf"):
        simulator = DepotSimulator(deepcopy(base_config), policy=policy)
        result = simulator.run()

        departures = result["departures"]
        vans_meeting_target = sum(
            van["target_met"] for van in departures
        )

        rows.append({
            "scenario": scenario_name,
            "departure_steps": str(departure_steps),
            "policy": policy,
            "total_energy_delivered_kwh":
                round(result["total_energy_delivered_kwh"], 3),
            "peak_charging_power_kw":
                round(result["peak_charging_power_kw"], 3),
            "vans_meeting_target": vans_meeting_target,
            "total_vans": len(departures),
            "total_energy_shortfall_kwh": round(
                sum(van["energy_shortfall_kwh"] for van in departures),
                3,
            ),
        })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

for row in rows:
    print(
        f"{row['scenario']:20} "
        f"{row['policy']:10} "
        f"energy={row['total_energy_delivered_kwh']:6.3f} kWh, "
        f"ready={row['vans_meeting_target']}/{row['total_vans']}, "
        f"shortfall={row['total_energy_shortfall_kwh']:6.3f} kWh"
    )

print(f"\nSaved: {OUTPUT}")
