"""Tests for frequentist stats helpers."""

import numpy as np
import pytest

from ab_testing.stats import chi_square_test, mann_whitney_test, proportion_z_test, t_test


def test_proportion_z_identical_groups_not_significant():
    result = proportion_z_test(50, 100, 50, 100)
    assert result["p_value"] > 0.05
    assert result["lift"] == pytest.approx(0.0)


def test_proportion_z_detects_large_difference():
    result = proportion_z_test(20, 100, 80, 100)
    assert result["p_value"] < 0.01
    assert result["lift"] > 0


def test_chi_square_matches_direction():
    result = chi_square_test(20, 100, 80, 100)
    assert result["p_value"] < 0.01


def test_t_test_mean_shift():
    rng = np.random.default_rng(0)
    a = rng.normal(0, 1, 200)
    b = rng.normal(0.5, 1, 200)
    result = t_test(a, b)
    assert result["lift"] > 0
    assert result["p_value"] < 0.05


def test_mann_whitney_skewed():
    rng = np.random.default_rng(1)
    a = rng.exponential(1.0, 300)
    b = rng.exponential(1.4, 300)
    result = mann_whitney_test(a, b)
    assert "p_value" in result
    assert result["median_b"] >= result["median_a"] - 1e-9
