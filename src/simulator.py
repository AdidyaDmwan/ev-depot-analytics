"""Minimal deterministic simulator for EV depot charging."""

from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass
class Vehicle:
    vehicle_id: int
    battery_capacity_kwh: float
    soc: float
    arrival_step: int
    departure_step: int
    target_soc: float
    max_charging_power_kw: float

    @property
    def energy_kwh(self):
        return self.battery_capacity_kwh * self.soc

    @property
    def target_energy_kwh(self):
        return self.battery_capacity_kwh * self.target_soc

    @property
    def energy_needed_kwh(self):
        return max(0.0, self.target_energy_kwh - self.energy_kwh)


class DepotSimulator:
    def __init__(self, config, policy="vehicle_id"):
        if policy not in ("vehicle_id", "edf"):
            raise ValueError(
                "policy must be 'vehicle_id' or 'edf'"
            )
        self.policy = policy
        sim = config["simulation"]
        fleet = config["fleet"]
        charging = config["charging"]
        initial = config["initial_conditions"]
        requirements = config["energy_requirement"]

        self.step_minutes = sim["step_minutes"]
        self.total_steps = (
            sim["horizon_hours"] * 60 // self.step_minutes
        )
        self.dt_hours = self.step_minutes / 60.0

        self.number_of_chargers = charging["number_of_chargers"]
        self.charger_power_kw = charging["charger_power_kw"]
        self.power_limit_kw = charging["ev_charging_power_limit_kw"]
        self.efficiency = charging["charging_efficiency"]

        n = fleet["number_of_vans"]
        if not all(
            len(values) == n
            for values in (
                initial["initial_soc"],
                initial["arrival_step"],
                initial["departure_step"],
                requirements["departure_target_soc"],
            )
        ):
            raise ValueError("Each vehicle needs its own initial condition.")

        self.vehicles = [
            Vehicle(
                vehicle_id=i,
                battery_capacity_kwh=fleet["battery_capacity_kwh"],
                soc=initial["initial_soc"][i],
                arrival_step=initial["arrival_step"][i],
                departure_step=initial["departure_step"][i],
                target_soc=requirements["departure_target_soc"][i],
                max_charging_power_kw=fleet[
                    "max_vehicle_charging_power_kw"
                ],
            )
            for i in range(n)
        ]

        for v in self.vehicles:
            if not 0 <= v.soc <= 1 or not 0 <= v.target_soc <= 1:
                raise ValueError("SoC values must be between 0 and 1.")
            if not 0 <= v.arrival_step < v.departure_step <= self.total_steps:
                raise ValueError("Invalid vehicle arrival/departure steps.")

        self.current_step = 0
        self.total_energy_delivered_kwh = 0.0
        self.peak_power_kw = 0.0
        self.history = []

    def step(self):
        """Apply deterministic first-available-vehicle charging."""
        t = self.current_step
        if t >= self.total_steps:
            raise StopIteration("Simulation has reached its horizon.")

        active = [
            v for v in self.vehicles
            if v.arrival_step <= t < v.departure_step
            and v.energy_needed_kwh > 1e-9
        ]

        # Select vehicles according to the chosen baseline policy.
        if self.policy == "edf":
            active.sort(key=lambda v: (v.departure_step, v.vehicle_id))

        selected = active[:self.number_of_chargers]
        remaining_power_kw = self.power_limit_kw
        step_energy_kwh = 0.0
        charged_ids = []

        for v in selected:
            power_kw = min(
                v.max_charging_power_kw,
                self.charger_power_kw,
                remaining_power_kw,
            )
            if power_kw <= 0:
                break

            grid_energy_kwh = power_kw * self.dt_hours
            battery_energy_kwh = grid_energy_kwh * self.efficiency
            battery_energy_kwh = min(
                battery_energy_kwh, v.energy_needed_kwh
            )

            v.soc = min(
                1.0,
                v.soc + battery_energy_kwh / v.battery_capacity_kwh,
            )

            # Account for actual grid energy after clipping at the target.
            actual_grid_energy_kwh = (
                battery_energy_kwh / self.efficiency
                if self.efficiency > 0 else 0.0
            )
            actual_power_kw = actual_grid_energy_kwh / self.dt_hours

            remaining_power_kw -= actual_power_kw
            step_energy_kwh += actual_grid_energy_kwh
            charged_ids.append(v.vehicle_id)

        step_power_kw = step_energy_kwh / self.dt_hours
        self.total_energy_delivered_kwh += step_energy_kwh
        self.peak_power_kw = max(self.peak_power_kw, step_power_kw)

        record = {
            "step": t,
            "time_hours": t * self.dt_hours,
            "charged_vehicle_ids": charged_ids,
            "charging_power_kw": step_power_kw,
            "energy_delivered_kwh": step_energy_kwh,
            "soc": [v.soc for v in self.vehicles],
        }
        self.history.append(record)
        self.current_step += 1
        return record

    def run(self):
        while self.current_step < self.total_steps:
            self.step()

        departures = []
        for v in self.vehicles:
            departures.append({
                "vehicle_id": v.vehicle_id,
                "departure_step": v.departure_step,
                "final_soc": v.soc,
                "target_soc": v.target_soc,
                "target_met": v.soc + 1e-9 >= v.target_soc,
                "energy_shortfall_kwh": v.energy_needed_kwh,
            })

        return {
            "total_steps": self.total_steps,
            "total_energy_delivered_kwh": self.total_energy_delivered_kwh,
            "peak_charging_power_kw": self.peak_power_kw,
            "departures": departures,
            "history": self.history,
        }


def load_config(path=None):
    if path is None:
        path = Path(__file__).resolve().parents[1] / "configs" / "scenario.yaml"
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


if __name__ == "__main__":
    simulator = DepotSimulator(load_config())
    results = simulator.run()

    print(f"Simulation steps: {results['total_steps']}")
    print(
        "Total energy delivered: "
        f"{results['total_energy_delivered_kwh']:.3f} kWh"
    )
    print(
        "Peak charging power: "
        f"{results['peak_charging_power_kw']:.3f} kW"
    )
    print("Departure results:")
    for result in results["departures"]:
        print(result)
