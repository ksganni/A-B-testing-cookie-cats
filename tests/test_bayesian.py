"""Tests for Bayesian Beta-Binomial A/B helper."""

from ab_testing.bayesian import bayesian_ab_test


def test_bayes_prefers_clear_winner():
    result = bayesian_ab_test(20, 100, 80, 100, n_samples=20_000, seed=0)
    assert result["prob_b_beats_a"] > 0.95
    assert result["expected_lift"] > 0


def test_bayes_near_coin_flip_when_equal():
    result = bayesian_ab_test(50, 100, 50, 100, n_samples=20_000, seed=1)
    assert 0.35 < result["prob_b_beats_a"] < 0.65


def test_bayes_returns_ci():
    result = bayesian_ab_test(100, 1000, 120, 1000, n_samples=10_000, seed=2)
    lo, hi = result["lift_ci_95"]
    assert lo < hi
