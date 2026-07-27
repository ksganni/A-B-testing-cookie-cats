"""Tests for the deployment recommendation helper."""

from ab_testing.report import recommend


def test_recommend_deploy_treatment():
    text = recommend("retention_7", p_value=0.01, bayes_prob_b_better=0.98, lift=0.02)
    assert "Deploy treatment" in text


def test_recommend_retain_control():
    text = recommend("retention_7", p_value=0.01, bayes_prob_b_better=0.02, lift=-0.02)
    assert "Retain control" in text
    assert "do not deploy" in text


def test_recommend_inconclusive():
    text = recommend("retention_7", p_value=0.40, bayes_prob_b_better=0.55, lift=0.001)
    assert "Inconclusive" in text
