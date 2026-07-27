"""Frequentist hypothesis tests for two-arm A/B experiments."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import stats


def proportion_z_test(
    successes_a: int,
    n_a: int,
    successes_b: int,
    n_b: int,
) -> dict[str, Any]:
    """Two-proportion z-test for absolute rate difference (B - A)."""
    p_a = successes_a / n_a
    p_b = successes_b / n_b
    p_pool = (successes_a + successes_b) / (n_a + n_b)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    z = (p_b - p_a) / se if se > 0 else 0.0
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))
    return {
        "test": "two_proportion_z",
        "rate_a": float(p_a),
        "rate_b": float(p_b),
        "lift": float(p_b - p_a),
        "z_stat": float(z),
        "p_value": float(p_value),
    }


def chi_square_test(successes_a: int, n_a: int, successes_b: int, n_b: int) -> dict[str, Any]:
    """Chi-square test of independence on a 2x2 retention contingency table."""
    table = np.array(
        [
            [successes_a, n_a - successes_a],
            [successes_b, n_b - successes_b],
        ]
    )
    chi2, p_value, dof, expected = stats.chi2_contingency(table)
    return {
        "test": "chi_square",
        "chi2": float(chi2),
        "dof": int(dof),
        "p_value": float(p_value),
        "expected": expected.tolist(),
    }


def t_test(group_a: np.ndarray, group_b: np.ndarray, equal_var: bool = False) -> dict[str, Any]:
    """Independent two-sample t-test (Welch by default)."""
    a = np.asarray(group_a, dtype=float)
    b = np.asarray(group_b, dtype=float)
    t_stat, p_value = stats.ttest_ind(a, b, equal_var=equal_var, nan_policy="omit")
    return {
        "test": "welch_t" if not equal_var else "student_t",
        "mean_a": float(np.nanmean(a)),
        "mean_b": float(np.nanmean(b)),
        "lift": float(np.nanmean(b) - np.nanmean(a)),
        "t_stat": float(t_stat),
        "p_value": float(p_value),
    }


def mann_whitney_test(group_a: np.ndarray, group_b: np.ndarray) -> dict[str, Any]:
    """Mann-Whitney U test for non-normal or heavily skewed continuous metrics."""
    a = np.asarray(group_a, dtype=float)
    b = np.asarray(group_b, dtype=float)
    u_stat, p_value = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {
        "test": "mann_whitney_u",
        "median_a": float(np.nanmedian(a)),
        "median_b": float(np.nanmedian(b)),
        "u_stat": float(u_stat),
        "p_value": float(p_value),
    }
