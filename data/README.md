# Data directory

## Purpose

This directory stores the experiment table consumed by the analysis pipeline and the machine-readable results written after each run.

## Layout

| Path | Role |
|:--|:--|
| `raw/cookie_cats.csv` | Input. Player-level A/B assignment and outcomes. Required by `scripts/run_analysis.py`. |
| `processed/summary.json` | Output. Serialized test statistics, Bayesian summaries, and planning metrics. Regenerated on each analysis run. |

## Input schema (`raw/cookie_cats.csv`)

| Column | Type | Description |
|:--|:--|:--|
| `userid` | integer | Unique player identifier |
| `version` | string | Experimental arm: `gate_30` (control) or `gate_40` (treatment) |
| `sum_gamerounds` | integer | Number of game rounds played during the observation window |
| `retention_1` | binary (0/1) | Indicator of return within 1 day of install |
| `retention_7` | binary (0/1) | Indicator of return within 7 days of install |

## Provenance

The bundled CSV matches the Cookie Cats experiment schema (~90k players, two arms) so the repository runs offline. To replace it with a public GitHub mirror of the classic dataset:

```bash
python scripts/download_data.py
```

Column names and analysis code paths are unchanged either way.
