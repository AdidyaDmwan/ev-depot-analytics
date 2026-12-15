"""Compare vehicle_id and EDF charging policies over a scenario grid.

Every scenario × seed is sampled once and fed, as identical deep copies,
to both policies. The unmodified ``configs/scenario.yaml`` scenario is
included as ``config_default`` (deterministic, seed -1).

Outputs (paths relative to the repository root by default):
    results/policy_grid_raw.csv
    results/policy_grid_summary.csv
    reports/figures/fig7_policy_comparison.png

Usage::

    python scripts/compare_policies_grid.py [--seeds 20] [--outdir .]
"""

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from src.policy_grid import (  # noqa: E402
    POLICIES, build_config, run_pair, scenario_grid, scenario_id,
)
from src.simulator import load_config  # noqa: E402

METRICS = ["readiness_rate", "shortfall_kwh", "energy_delivered_kwh", "peak_kw", "violations"]


def run_all(n_seeds):
    base = load_config()
    rows = []
    for res in run_pair(base):
        rows.append({"scenario": "config_default", "schedule": "config_default",
                     "number_of_vans": base["fleet"]["number_of_vans"],
                     "number_of_chargers": base["charging"]["number_of_chargers"],
                     "power_limit_kw": base["charging"]["ev_charging_power_limit_kw"],
                     "seed": -1, **res})
    for params in scenario_grid():
        for seed in range(n_seeds):
            config = build_config(base, params, seed)
            for res in run_pair(config):
                rows.append({"scenario": scenario_id(params), "schedule": params["schedule"],
                             "number_of_vans": params["number_of_vans"],
                             "number_of_chargers": params["number_of_chargers"],
                             "power_limit_kw": params["power_limit_kw"],
                             "seed": seed, **res})
    return pd.DataFrame(rows)


def summarise(raw):
    keys = ["scenario", "schedule", "number_of_vans", "number_of_chargers", "power_limit_kw", "policy"]
    agg = raw.groupby(keys, sort=False)[METRICS].agg(["mean", "std", "min", "max"])
    agg.columns = [f"{m}_{s}" for m, s in agg.columns]
    agg = agg.reset_index()
    agg.insert(len(keys), "runs", raw.groupby(keys, sort=False).size().to_numpy())

    wide = raw.pivot_table(index=["scenario", "seed"], columns="policy", values="shortfall_kwh")
    diff = (wide["edf"] - wide["vehicle_id"]).groupby("scenario")
    paired = pd.DataFrame({
        "edf_lower_shortfall_runs": diff.apply(lambda d: int((d < -1e-9).sum())),
        "edf_higher_shortfall_runs": diff.apply(lambda d: int((d > 1e-9).sum())),
        "tied_runs": diff.apply(lambda d: int((d.abs() <= 1e-9).sum())),
    }).reset_index()
    return agg.merge(paired, on="scenario", how="left").round(4)


def plot(summary, path):
    s = summary[summary["scenario"] != "config_default"].copy()
    s["label"] = (s["schedule"].str.replace("_", " ") + " | " + s["number_of_vans"].astype(str) + " vans, "
                  + s["number_of_chargers"].astype(str) + " ch, " + s["power_limit_kw"].map("{:g} kW".format))
    piv = s.pivot_table(index="label", columns="policy", values="readiness_rate_mean", sort=False)
    piv = piv.iloc[::-1]
    y = range(len(piv))
    fig, ax = plt.subplots(figsize=(8.5, 0.27 * len(piv) + 1.4))
    ax.hlines(list(y), piv.min(axis=1), piv.max(axis=1), color="0.75", lw=1.2)
    for policy, marker in zip(POLICIES, ("o", "s")):
        ax.plot(piv[policy], list(y), marker, ms=5, label=policy, ls="none")
    ax.set_yticks(list(y), piv.index, fontsize=7.5)
    ax.set_xlim(-0.02, 1.02)
    ax.set_xlabel("mean readiness rate (share of vans at target SoC by departure), 20 seeds")
    ax.set_title("Simulated policy comparison: vehicle_id vs EDF (identical scenarios)")
    ax.legend(loc="upper left", frameon=False)
    ax.grid(axis="x", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Compare policies over a scenario grid.")
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--outdir", type=Path, default=REPO_ROOT,
                        help="Root for results/ and reports/figures/ (default: repository root).")
    args = parser.parse_args()

    raw = run_all(args.seeds)
    summary = summarise(raw)

    results = args.outdir / "results"
    figures = args.outdir / "reports" / "figures"
    results.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    raw.to_csv(results / "policy_grid_raw.csv", index=False, lineterminator="\n")
    summary.to_csv(results / "policy_grid_summary.csv", index=False, lineterminator="\n")
    plot(summary, figures / "fig7_policy_comparison.png")

    print(f"runs: {len(raw)} ({raw['scenario'].nunique()} scenarios x seeds x {len(POLICIES)} policies)")
    print(f"total constraint violations: {int(raw['violations'].sum())}")
    overall = raw[raw["seed"] >= 0].groupby("policy")[["readiness_rate", "shortfall_kwh", "energy_delivered_kwh", "peak_kw"]].mean()
    print("mean over sampled runs:\n" + overall.round(3).to_string())
    print("wrote results/policy_grid_raw.csv, results/policy_grid_summary.csv, "
          "reports/figures/fig7_policy_comparison.png")


if __name__ == "__main__":
    main()
