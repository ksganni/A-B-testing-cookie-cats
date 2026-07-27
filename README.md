# A/B Testing and Experimentation Analysis Framework

Reusable Python framework for analyzing randomized A/B experiments, applied to the Cookie Cats mobile-game gate placement study. The pipeline estimates retention lift, runs frequentist and Bayesian inference, checks power, and produces a retain-control or deploy-treatment recommendation.

| Attribute | Detail |
|:--|:--|
| Domain | Product analytics / digital experimentation |
| Product | Cookie Cats (mobile puzzle game) |
| Experiment | Gate at level 30 (control) vs gate at level 40 (treatment) |
| Primary endpoint | 7-day retention (`retention_7`) |
| Secondary endpoints | 1-day retention (`retention_1`), game rounds (`sum_gamerounds`) |
| Methods | Two-proportion z-test, chi-square, Welch t-test, Mann-Whitney U, power/sample-size analysis, Beta-Binomial Bayesian inference |
| Reproducibility | `pytest`, Docker, GitHub Actions CI |

**Key links**

| Resource | Path |
|:--|:--|
| Workflow diagram | [`docs/workflow.png`](docs/workflow.png) |
| Analytical report | [`artifacts/business_report.md`](artifacts/business_report.md) |
| Data dictionary | [`data/README.md`](data/README.md) |
| Artifact notes | [`artifacts/README.md`](artifacts/README.md) |

---

## 1. Problem

Cookie Cats inserts a progress gate that forces players to wait or purchase before continuing. The experiment compares:

- **Control (`gate_30`):** gate at level 30
- **Treatment (`gate_40`):** gate at level 40

Competing product hypotheses: a later gate may increase early enjoyment; an earlier gate may reinforce return habits. The analysis decides using measured retention.

| Metric | Definition | Role |
|:--|:--|:--|
| `retention_1` | Returned within 1 day of install | Secondary |
| `retention_7` | Returned within 7 days of install | Primary |
| `sum_gamerounds` | Rounds played in the observation window | Secondary (engagement) |

**Primary question:** Does relocating the gate from level 30 to level 40 improve 7-day retention enough to deploy `gate_40`?

---

## 2. Experiment design

Players are randomly assigned to one of two arms. Outcomes are compared with hypothesis tests, power analysis, and a Bayesian probability of treatment superiority. The decision rule maps that evidence to retain control, deploy treatment, or inconclusive.

```text
                    random assignment
                           |
            +--------------+--------------+
            |                             |
            v                             v
     Control (gate_30)             Treatment (gate_40)
            |                             |
            v                             v
     measure retention             measure retention
            |
            +--------------+--------------+
                           |
                           v
              statistical + Bayesian comparison
                           |
                           v
           retain control  OR  deploy treatment
```

---

## 3. Workflow

![End-to-end A/B testing workflow](docs/workflow.png)

| Stage | Component | Role |
|:--|:--|:--|
| 1. Input | `data/raw/cookie_cats.csv` | Player-level assignment and outcomes (~90k rows) |
| 2. Orchestrator | `scripts/run_analysis.py` | Loads data, calls framework modules, writes outputs |
| 3a. Frequentist tests | `src/ab_testing/stats.py` | z-test, chi-square, Welch t-test, Mann-Whitney U |
| 3b. Power analysis | `src/ab_testing/power.py` | Required sample size and achieved power |
| 3c. Bayesian A/B | `src/ab_testing/bayesian.py` | P(B > A) and lift 95% credible interval |
| 3d. Decision rule | `src/ab_testing/report.py` | Retain / deploy / inconclusive |
| 4. Outputs | `artifacts/`, `data/processed/` | Report, figures, JSON summary |

Flow: experiment CSV -> analysis script -> stats / power / Bayesian / report modules -> [`artifacts/business_report.md`](artifacts/business_report.md) and figures.

---

## 4. Input

**File:** [`data/raw/cookie_cats.csv`](data/raw/cookie_cats.csv)  
Schema: [`data/README.md`](data/README.md)

| Column | Type | Description |
|:--|:--|:--|
| `userid` | integer | Player identifier |
| `version` | string | `gate_30` or `gate_40` |
| `sum_gamerounds` | integer | Rounds played |
| `retention_1` | binary | 1-day return indicator |
| `retention_7` | binary | 7-day return indicator |

Optional public CSV refresh:

```bash
python scripts/download_data.py
```

---

## 5. Computations

**Binary retention (`retention_1`, `retention_7`)**

1. Arm rates and absolute lift (treatment - control)
2. Two-proportion z-test and chi-square test
3. Beta-Binomial Bayesian comparison: P(B > A) and 95% lift credible interval
4. Decision string via the rule in Section 6

**Continuous engagement (`sum_gamerounds`)**

1. Welch t-test on means
2. Mann-Whitney U on ranks (skewed distribution)
3. Secondary check only; not the deployment trigger

**Planning**

1. Per-arm sample size for a 1 percentage-point effect on 7-day retention (alpha = 0.05, power = 0.80)
2. Achieved power at the observed sample size

---

## 6. Decision rule

Applied to primary endpoint `retention_7` in [`src/ab_testing/report.py`](src/ab_testing/report.py):

| Condition | Decision |
|:--|:--|
| p < 0.05, lift > 0, P(B > A) >= 0.95 | Deploy treatment (`gate_40`) |
| p < 0.05, lift < 0, P(B > A) <= 0.05 | Retain control (`gate_30`) |
| Otherwise | Inconclusive; retain control by default |

Frequentist significance and Bayesian superiority are both required to reduce over-confident deployment on weak evidence.

---

## 7. Outputs

| File | Contents |
|:--|:--|
| [`artifacts/business_report.md`](artifacts/business_report.md) | Rates, p-values, Bayesian summaries, recommendation |
| [`artifacts/retention_rates.png`](artifacts/retention_rates.png) | 1-day and 7-day retention by arm |
| [`artifacts/gamerounds_boxplot.png`](artifacts/gamerounds_boxplot.png) | Game-rounds distribution by arm |
| [`data/processed/summary.json`](data/processed/summary.json) | Full numeric payload |

**Latest primary-endpoint result:** retain control (`gate_30`); do not deploy treatment. Details: [`artifacts/business_report.md`](artifacts/business_report.md).

---

## 8. Repository structure

```text
ab-testing-cookie-cats/
├── README.md
├── docs/workflow.png
├── requirements.txt
├── pytest.ini
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .github/workflows/ci.yml
├── data/
│   ├── README.md
│   ├── raw/cookie_cats.csv
│   └── processed/summary.json
├── src/ab_testing/
│   ├── __init__.py
│   ├── stats.py
│   ├── power.py
│   ├── bayesian.py
│   └── report.py
├── scripts/
│   ├── run_analysis.py
│   └── download_data.py
├── tests/
└── artifacts/
    └── README.md
```

| Path | Responsibility |
|:--|:--|
| `stats.py` | Frequentist hypothesis tests |
| `power.py` | Sample-size and power calculations |
| `bayesian.py` | Beta-Binomial posterior comparison |
| `report.py` | Decision rule and Markdown report writer |
| `run_analysis.py` | End-to-end Cookie Cats case study |
| `download_data.py` | Optional public CSV download |
| `tests/` | Unit tests for core helpers |
| `Dockerfile` / CI | Reproducible execution and automated verification |

---

## 9. Statistical methods

1. **Two-proportion z-test** - absolute retention-rate difference between arms
2. **Chi-square test of independence** - 2x2 retained vs not retained by version
3. **Welch t-test** - mean game-rounds difference under unequal variances
4. **Mann-Whitney U** - rank comparison for skewed `sum_gamerounds`
5. **NormalIndPower** (`statsmodels`) - sample size / achieved power for a 1pp MDE at alpha = 0.05, power = 0.80
6. **Bayesian Beta-Binomial** - uniform Beta(1,1) prior; Monte Carlo P(B > A) and 95% lift credible interval

---

## 10. Setup and execution

```bash
cd ~/Projects/ab-testing-cookie-cats
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_analysis.py
pytest -q
```

Outputs: [`artifacts/business_report.md`](artifacts/business_report.md), retention and gamerounds figures.

**Docker**

```bash
docker build -t cookie-cats-ab .
docker run --rm -v "$(pwd)/artifacts:/app/artifacts" cookie-cats-ab
docker run --rm cookie-cats-ab pytest -q
```

---

## 11. Troubleshooting

| Issue | Resolution |
|:--|:--|
| `python3` or `pip` not found | Install Python 3.11+; use `python3 -m pip install -r requirements.txt` |
| `Data not found` | Confirm `data/raw/cookie_cats.csv`, or run `python scripts/download_data.py` |
| `ModuleNotFoundError: ab_testing` | Run from repository root (`pytest.ini` sets `pythonpath = src`) |
| Docker failures | Ensure Docker Desktop (or equivalent) is running |
| Workflow image missing | Confirm [`docs/workflow.png`](docs/workflow.png) |
