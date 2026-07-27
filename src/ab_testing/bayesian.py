"""Bayesian A/B comparison under a Beta-Binomial model."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import stats


def bayesian_ab_test(
    successes_a: int,
    n_a: int,
    successes_b: int,
    n_b: int,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
    n_samples: int = 100_000,
    seed: int = 42,
) -> dict[str, Any]:
    """
    Compare two binomial rates with conjugate Beta posteriors.

    Prior: Beta(alpha_prior, beta_prior); default is uniform.
    Returns P(B > A), expected lift, and a 95% credible interval for B - A.
    """
    rng = np.random.default_rng(seed)

    post_a = stats.beta(alpha_prior + successes_a, beta_prior + n_a - successes_a)
    post_b = stats.beta(alpha_prior + successes_b, beta_prior + n_b - successes_b)

    samples_a = post_a.rvs(n_samples, random_state=rng)
    samples_b = post_b.rvs(n_samples, random_state=rng)
    lift = samples_b - samples_a

    return {
        "test": "bayesian_beta_binomial",
        "prob_b_beats_a": float(np.mean(samples_b > samples_a)),
        "expected_lift": float(np.mean(lift)),
        "lift_ci_95": [float(np.percentile(lift, 2.5)), float(np.percentile(lift, 97.5))],
        "mean_rate_a": float(post_a.mean()),
        "mean_rate_b": float(post_b.mean()),
    }
