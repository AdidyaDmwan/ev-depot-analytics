import unittest
from copy import deepcopy
from unittest import mock

from src import policy_grid
from src.policy_grid import (
    POLICIES, build_config, count_violations, run_pair, scenario_grid,
)
from src.simulator import DepotSimulator, load_config


class TestPolicyGrid(unittest.TestCase):

    def setUp(self):
        self.base = load_config()
        self.grid = scenario_grid()

    def test_same_seed_gives_same_scenario(self):
        params = self.grid[0]
        self.assertEqual(build_config(self.base, params, 3), build_config(self.base, params, 3))
        self.assertNotEqual(build_config(self.base, params, 3), build_config(self.base, params, 4))

    def test_base_config_is_not_mutated(self):
        before = deepcopy(self.base)
        build_config(self.base, self.grid[-1], 0)
        self.assertEqual(self.base, before)

    def test_both_policies_receive_identical_inputs(self):
        config = build_config(self.base, self.grid[5], 7)
        seen = []
        real_init = DepotSimulator.__init__

        def spy(sim, cfg, policy="vehicle_id"):
            seen.append((policy, deepcopy(cfg)))
            real_init(sim, cfg, policy)

        with mock.patch.object(DepotSimulator, "__init__", spy):
            run_pair(config)
        self.assertEqual([p for p, _ in seen], list(POLICIES))
        self.assertEqual(seen[0][1], seen[1][1])
        self.assertEqual(seen[0][1], config)

    def test_no_constraint_violations_across_grid(self):
        for params in self.grid:
            for seed in (0, 1):
                for res in run_pair(build_config(self.base, params, seed)):
                    self.assertEqual(res["violations"], 0, (params, seed, res["policy"]))

    def test_violation_checker_detects_power_breach(self):
        config = deepcopy(self.base)
        result = DepotSimulator(deepcopy(config)).run()
        config["charging"]["ev_charging_power_limit_kw"] = 3.0
        self.assertGreater(count_violations(config, result), 0)

    def test_results_are_deterministic_given_seed(self):
        params = self.grid[10]
        first = run_pair(build_config(self.base, params, 11))
        second = run_pair(build_config(self.base, params, 11))
        self.assertEqual(first, second)

    def test_default_config_matches_baseline_comparison(self):
        res = {r["policy"]: r for r in run_pair(self.base)}
        for policy in POLICIES:
            self.assertAlmostEqual(res[policy]["energy_delivered_kwh"], 40.0, places=6)
            self.assertEqual(res[policy]["vans_ready"], 2)

    def test_departures_within_horizon(self):
        steps = self.base["simulation"]["horizon_hours"] * 60 // self.base["simulation"]["step_minutes"]
        for params in self.grid:
            cfg = build_config(self.base, params, 0)
            self.assertLessEqual(max(cfg["initial_conditions"]["departure_step"]), steps)
            self.assertEqual(len(cfg["initial_conditions"]["initial_soc"]), params["number_of_vans"])


if __name__ == "__main__":
    unittest.main()
