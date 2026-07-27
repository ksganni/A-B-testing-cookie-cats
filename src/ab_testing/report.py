"""Assemble the analytical report and deployment recommendation."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def recommend(
    metric_name: str,
    p_value: float,
    bayes_prob_b_better: float,
    lift: float,
    alpha: float = 0.05,
    bayes_threshold: float = 0.95,
) -> str:
    """
    Map frequentist and Bayesian evidence to a deployment decision.

    Deploy treatment only when the two-sided test is significant at `alpha`,
    the point estimate of lift is positive, and P(B > A) meets `bayes_threshold`.
    Significant negative evidence yields retain-control. Otherwise inconclusive.
    """
    sig = p_value < alpha
    strong_bayes = bayes_prob_b_better >= bayes_threshold
    strong_bayes_a = (1 - bayes_prob_b_better) >= bayes_threshold

    if sig and lift < 0 and strong_bayes_a:
        return (
            f"Retain control for {metric_name}; do not deploy treatment "
            f"(p={p_value:.4f}, P(B>A)={bayes_prob_b_better:.3f})."
        )
    if sig and lift > 0 and strong_bayes:
        return (
            f"Deploy treatment for {metric_name} "
            f"(p={p_value:.4f}, P(B>A)={bayes_prob_b_better:.3f})."
        )
    return (
        f"Inconclusive for {metric_name}; retain control pending further study "
        f"(p={p_value:.4f}, P(B>A)={bayes_prob_b_better:.3f})."
    )


def write_report(path: Path, sections: list[dict[str, Any]], overall: str) -> None:
    lines = [
        "# Cookie Cats A/B Test - Analytical Report",
        "",
        "## Experiment design",
        "- **Control (A):** gate at level 30 (`gate_30`)",
        "- **Treatment (B):** gate at level 40 (`gate_40`)",
        "- **Primary question:** Does relocating the gate from level 30 to level 40 improve player retention?",
        "",
        "## Results",
        "",
    ]
    for s in sections:
        lines.append(f"### {s['title']}")
        for k, v in s["bullets"].items():
            lines.append(f"- **{k}:** {v}")
        lines.append(f"- **Recommendation:** {s['recommendation']}")
        lines.append("")

    lines.extend(["## Overall decision", "", overall, ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
