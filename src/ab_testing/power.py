"""Power analysis and sample-size estimation for two-proportion experiments."""

from __future__ import annotations

import math
from typing import Any

from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize


def estimate_sample_size(
    baseline_rate: float,
    mde: float,
    alpha: float = 0.05,
    power: float = 0.80,
    ratio: float = 1.0,
) -> dict[str, Any]:
    """
    Estimate per-arm sample size for a two-proportion test.

    Parameters
    ----------
    baseline_rate:
        Control conversion (or retention) rate.
    mde:
        Minimum detectable effect as an absolute rate change
        (for example, 0.01 denotes a 1 percentage-point difference).
    """
    alt_rate = baseline_rate + mde
    if not (0 < baseline_rate < 1) or not (0 < alt_rate < 1):
        raise ValueError("baseline_rate and baseline_rate + mde must lie in (0, 1)")

    effect = proportion_effectsize(baseline_rate, alt_rate)
    analysis = NormalIndPower()
    n = analysis.solve_power(effect_size=effect, alpha=alpha, power=power, ratio=ratio)
    n_per_group = int(math.ceil(n))
    return {
        "baseline_rate": baseline_rate,
        "mde": mde,
        "alpha": alpha,
        "power": power,
        "n_per_group": n_per_group,
        "n_total": int(n_per_group * (1 + ratio)),
    }


def power_analysis_proportions(
    baseline_rate: float,
    alt_rate: float,
    n_per_group: int,
    alpha: float = 0.05,
    ratio: float = 1.0,
) -> dict[str, Any]:
    """Compute achieved power for stated rates and per-arm sample size."""
    effect = proportion_effectsize(baseline_rate, alt_rate)
    analysis = NormalIndPower()
    achieved = analysis.power(effect_size=effect, nobs1=n_per_group, alpha=alpha, ratio=ratio)
    return {
        "baseline_rate": baseline_rate,
        "alt_rate": alt_rate,
        "n_per_group": n_per_group,
        "alpha": alpha,
        "power": float(achieved),
    }
