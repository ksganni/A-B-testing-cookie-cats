"""Tests for power / sample size helpers."""

import pytest

from ab_testing.power import estimate_sample_size, power_analysis_proportions


def test_sample_size_positive():
    result = estimate_sample_size(baseline_rate=0.20, mde=0.02, alpha=0.05, power=0.8)
    assert result["n_per_group"] > 100
    assert result["n_total"] == result["n_per_group"] * 2


def test_larger_mde_needs_fewer_users():
    small = estimate_sample_size(0.20, mde=0.01)
    large = estimate_sample_size(0.20, mde=0.05)
    assert large["n_per_group"] < small["n_per_group"]


def test_power_increases_with_n():
    low = power_analysis_proportions(0.20, 0.22, n_per_group=500)
    high = power_analysis_proportions(0.20, 0.22, n_per_group=5000)
    assert high["power"] > low["power"]


def test_invalid_rates_raise():
    with pytest.raises(ValueError):
        estimate_sample_size(baseline_rate=0.99, mde=0.05)
