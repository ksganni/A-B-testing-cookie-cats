#!/usr/bin/env python3
"""End-to-end Cookie Cats analysis: inference, figures, and analytical report."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# Non-interactive backend for headless execution (local, Docker, CI)
os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ab_testing.bayesian import bayesian_ab_test
from ab_testing.power import estimate_sample_size, power_analysis_proportions
from ab_testing.report import recommend, write_report
from ab_testing.stats import chi_square_test, mann_whitney_test, proportion_z_test, t_test

DATA = ROOT / "data" / "raw" / "cookie_cats.csv"
PROCESSED = ROOT / "data" / "processed" / "summary.json"
ARTIFACTS = ROOT / "artifacts"


def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"userid", "version", "sum_gamerounds", "retention_1", "retention_7"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df


def group_counts(df: pd.DataFrame, metric: str) -> tuple[int, int, int, int]:
    a = df[df["version"] == "gate_30"]
    b = df[df["version"] == "gate_40"]
    return int(a[metric].sum()), len(a), int(b[metric].sum()), len(b)


def plot_retention(df: pd.DataFrame, out: Path) -> None:
    rates = (
        df.groupby("version")[["retention_1", "retention_7"]]
        .mean()
        .reset_index()
        .melt(id_vars="version", var_name="metric", value_name="rate")
    )
    plt.figure(figsize=(8, 4.5))
    sns.barplot(data=rates, x="metric", y="rate", hue="version")
    plt.title("Retention rates by experimental variant")
    plt.ylabel("Retention rate")
    plt.tight_layout()
    plt.savefig(out, dpi=120)
    plt.close()


def plot_gamerounds(df: pd.DataFrame, out: Path) -> None:
    # Clip at the 99th percentile so extreme outliers do not dominate the scale
    clipped = df[df["sum_gamerounds"] <= df["sum_gamerounds"].quantile(0.99)].copy()
    plt.figure(figsize=(8, 4.5))
    sns.boxplot(data=clipped, x="version", y="sum_gamerounds")
    plt.title("Game rounds by variant (clipped at 99th percentile)")
    plt.tight_layout()
    plt.savefig(out, dpi=120)
    plt.close()


def main() -> int:
    if not DATA.exists():
        print(f"Data not found: {DATA}")
        print("Run: python scripts/download_data.py")
        return 1

    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    df = load_data(DATA)
    print(f"Loaded {len(df):,} players")

    results: dict = {"n_players": int(len(df)), "metrics": {}}

    # --- Sample size / power (planning) ---
    baseline = float(df.loc[df["version"] == "gate_30", "retention_7"].mean())
    sample_size = estimate_sample_size(baseline_rate=baseline, mde=0.01, alpha=0.05, power=0.8)
    n_obs = int((df["version"] == "gate_30").sum())
    power = power_analysis_proportions(
        baseline_rate=baseline,
        alt_rate=baseline - 0.01,
        n_per_group=n_obs,
        alpha=0.05,
    )
    results["planning"] = {"sample_size": sample_size, "power_for_1pp": power}

    sections = []
    overall_bits = []

    for metric in ("retention_1", "retention_7"):
        sa, na, sb, nb = group_counts(df, metric)
        z = proportion_z_test(sa, na, sb, nb)
        chi = chi_square_test(sa, na, sb, nb)
        bayes = bayesian_ab_test(sa, na, sb, nb, n_samples=50_000)
        rec = recommend(metric, z["p_value"], bayes["prob_b_beats_a"], z["lift"])
        results["metrics"][metric] = {"z_test": z, "chi_square": chi, "bayesian": bayes}
        sections.append(
            {
                "title": metric,
                "bullets": {
                    "Control rate (gate_30)": f"{z['rate_a']:.4f}",
                    "Treatment rate (gate_40)": f"{z['rate_b']:.4f}",
                    "Lift (B - A)": f"{z['lift']:.4f}",
                    "Z-test p-value": f"{z['p_value']:.4f}",
                    "Chi-square p-value": f"{chi['p_value']:.4f}",
                    "P(B > A) Bayesian": f"{bayes['prob_b_beats_a']:.3f}",
                    "Bayesian lift 95% CI": (
                        f"[{bayes['lift_ci_95'][0]:.4f}, {bayes['lift_ci_95'][1]:.4f}]"
                    ),
                },
                "recommendation": rec,
            }
        )
        overall_bits.append(rec)
        print(f"\n{metric}: rate_a={z['rate_a']:.4f} rate_b={z['rate_b']:.4f} "
              f"p={z['p_value']:.4f} P(B>A)={bayes['prob_b_beats_a']:.3f}")

    # Continuous metric: game rounds
    a_rounds = df.loc[df["version"] == "gate_30", "sum_gamerounds"].to_numpy()
    b_rounds = df.loc[df["version"] == "gate_40", "sum_gamerounds"].to_numpy()
    t = t_test(a_rounds, b_rounds)
    mw = mann_whitney_test(a_rounds, b_rounds)
    results["metrics"]["sum_gamerounds"] = {"t_test": t, "mann_whitney": mw}
    print(f"\nsum_gamerounds: mean_a={t['mean_a']:.2f} mean_b={t['mean_b']:.2f} "
          f"t_p={t['p_value']:.4f} mw_p={mw['p_value']:.4f}")

    sections.append(
        {
            "title": "sum_gamerounds (engagement)",
            "bullets": {
                "Mean gate_30": f"{t['mean_a']:.2f}",
                "Mean gate_40": f"{t['mean_b']:.2f}",
                "Welch t-test p-value": f"{t['p_value']:.4f}",
                "Mann-Whitney p-value": f"{mw['p_value']:.4f}",
                "Median gate_30": f"{mw['median_a']:.1f}",
                "Median gate_40": f"{mw['median_b']:.1f}",
            },
            "recommendation": (
                "Prefer Mann-Whitney U for this right-skewed engagement metric; "
                "do not base the deployment decision on game rounds alone."
            ),
        }
    )

    # Primary endpoint: 7-day retention
    r7 = results["metrics"]["retention_7"]
    overall = recommend(
        "retention_7 (primary endpoint)",
        r7["z_test"]["p_value"],
        r7["bayesian"]["prob_b_beats_a"],
        r7["z_test"]["lift"],
    )
    overall += (
        f"\n\nPower note: detecting a 1 percentage-point change in 7-day retention "
        f"at 80% power requires approximately {sample_size['n_per_group']:,} players "
        f"per arm. The observed allocation is approximately {n_obs:,} per arm "
        f"(achieved power for a 1pp absolute difference ~ {power['power']:.2f})."
    )

    plot_retention(df, ARTIFACTS / "retention_rates.png")
    plot_gamerounds(df, ARTIFACTS / "gamerounds_boxplot.png")
    write_report(ARTIFACTS / "business_report.md", sections, overall)

    PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    PROCESSED.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print(f"\nWrote {ARTIFACTS / 'business_report.md'}")
    print(f"Wrote {ARTIFACTS / 'retention_rates.png'}")
    print(f"Wrote {ARTIFACTS / 'gamerounds_boxplot.png'}")
    print(f"Wrote {PROCESSED}")
    print("\n" + overall.split('\n\n')[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
