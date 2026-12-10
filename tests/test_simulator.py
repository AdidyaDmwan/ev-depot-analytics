import unittest

from src.simulator import DepotSimulator, load_config


class TestDepotSimulator(unittest.TestCase):

    def setUp(self):
        self.config = load_config()
        self.simulator = DepotSimulator(self.config)
        self.results = self.simulator.run()

    def test_simulation_has_96_steps(self):
        self.assertEqual(self.results["total_steps"], 96)

    def test_both_vans_meet_departure_targets(self):
        for result in self.results["departures"]:
            self.assertTrue(result["target_met"])
            self.assertAlmostEqual(
                result["energy_shortfall_kwh"], 0.0, places=6
            )

    def test_charging_power_never_exceeds_limit(self):
        limit = self.config["charging"]["ev_charging_power_limit_kw"]

        for record in self.results["history"]:
            self.assertLessEqual(
                record["charging_power_kw"], limit + 1e-9
            )

    def test_battery_soc_stays_within_bounds(self):
        for record in self.results["history"]:
            for soc in record["soc"]:
                self.assertGreaterEqual(soc, -1e-9)
                self.assertLessEqual(soc, 1.0 + 1e-9)

    def test_charger_count_is_respected(self):
        charger_count = self.config["charging"]["number_of_chargers"]

        for record in self.results["history"]:
            self.assertLessEqual(
                len(record["charged_vehicle_ids"]), charger_count
            )

    def test_total_energy_delivered(self):
        self.assertAlmostEqual(
            self.results["total_energy_delivered_kwh"],
            40.0,
            places=6,
        )



    def test_tighter_aggregate_power_limit(self):
        import copy

        config = copy.deepcopy(self.config)
        config["charging"]["ev_charging_power_limit_kw"] = 3.65

        simulator = DepotSimulator(config)
        results = simulator.run()

        self.assertLessEqual(
            results["peak_charging_power_kw"], 3.65 + 1e-9
        )

    def test_vehicle_does_not_charge_before_arrival(self):
        import copy

        config = copy.deepcopy(self.config)
        config["initial_conditions"]["arrival_step"] = [10, 0]

        simulator = DepotSimulator(config)

        for _ in range(10):
            record = simulator.step()

        self.assertNotIn(0, record["charged_vehicle_ids"])

    def test_vehicle_stops_charging_after_target_is_met(self):
        vehicle = self.simulator.vehicles[0]

        target_step = next(
            record["step"]
            for record in self.results["history"]
            if record["soc"][0] >= vehicle.target_soc - 1e-9
        )

        for record in self.results["history"][target_step + 1:]:
            self.assertNotIn(0, record["charged_vehicle_ids"])

if __name__ == "__main__":
    unittest.main()
