# Hypothesis Testing with Python

A practical statistics learning repository for building the foundations of data science and machine learning. Learn to choose a statistical test, formulate hypotheses, calculate the test statistic and p-value, check assumptions, and interpret results using NumPy and SciPy.

**5 active notebooks · 30 automated tests · 28 executed notebook code cells**

The active notebooks are AI-assisted corrections and worked examples built from the original learning exercises, with an additional confidence interval and power notebook. Independently reproduce the examples before presenting them as personal interview work.

## Start with the study design

| Question | Test | Key requirement |
|---|---|---|
| Compare one sample mean with a reference | One-sample z-test | Population standard deviation known |
| Compare one mean, standard deviation estimated | One-sample t-test | Use sample SD, df = n − 1 |
| Compare independent means with known population SDs | Two-sample z-test | Independent groups and known SDs |
| Compare independent means with unknown variances | Welch t-test | Does not assume equal population variances |
| Compare independent means with justified equal variances | Pooled Student t-test | Equal population variances |
| Compare matched before/after measurements | Paired t-test | Analyze differences for matched pairs |
| Compare one proportion with a reference | One-proportion z-test / exact binomial | Binomial model; normal approximation only if justified |
| Compare observed category frequencies to expected | Chi-square goodness-of-fit | Independent counts, appropriate expected frequencies |
| Check association between categorical variables | Chi-square independence | Independent observations, adequate expected counts |
| Compare three or more group means | One-way ANOVA | Classical model: independent groups, equal variance and suitable within-group errors |

## Notebook guide

| Notebook | Topics |
|---|---|
| [01 — Z and t tests](notebooks/01-z-and-t-tests.ipynb) | Left/right/two-tailed p-values; known vs unknown sigma; one/two sample; Welch, pooled and paired tests |
| [02 — Chi-square tests](notebooks/02-chi-square-tests.ipynb) | Goodness-of-fit, independence, expected frequencies, Yates correction and Fisher exact |
| [03 — One-way ANOVA](notebooks/03-one-way-anova.ipynb) | Between/within sums of squares, F-distribution, effect size, summary and raw-data examples |
| [04 — Mixed practice](notebooks/04-mixed-practice.ipynb) | Original mixed exercises, test selection, proportions and SciPy cross-checks |
| [05 — Errors, confidence and power](notebooks/05-errors-confidence-and-power.ipynb) | Type I/II errors, confidence intervals, analytic power and seeded simulation |

## Tail direction and p-values

![Left, two-sided and right-tailed standard normal rejection regions at alpha 0.05](assets/tail-regions.png)

For a symmetric normal or t null distribution, use `cdf(statistic)` for a left-tailed test, `sf(statistic)` for a right-tailed test, and `2 * sf(abs(statistic))` for a two-tailed test. Choose the alternative before viewing the results. The shaded regions above are critical regions, not observed p-value areas.

Decision rule used throughout: reject H0 when p ≤ alpha; otherwise fail to reject H0. A non-significant result does not prove the null hypothesis. A statistically significant result does not establish practical importance or causality.

## Corrected results from the original exercises

| Example | Verified result | Decision at α = 0.05 |
|---|---|---|
| One-sample t, Q6 (two-sided) | t = 2.0000, df = 15, p = 0.06395 | Fail to reject H0 |
| Same data, Q7 (right-sided) | t = 2.0000, df = 15, p = 0.03197 | Reject H0 |
| Pooled t, Q21 | t = 1.8175, df = 43, p = 0.07612 | Fail to reject H0 |
| Welch on Q21's group summaries | df ≈ 42.99884 | Use fractional df; see notebook for p-value |
| Goodness-of-fit, six categories | χ² = 4.6667, df = 5 | Fail to reject H0 |

Read the [formula and interpretation guide](docs/FORMULAS.md) and [correction log](docs/CORRECTIONS.md) for details and assumptions.

## Setup and execution

Python 3.12 was used for verification.

```bash
git clone https://github.com/khandelwalrohit256-ui/HYPOTHESIS-TESTING-PRACTICE-.git
cd HYPOTHESIS-TESTING-PRACTICE-
python -m venv .venv
```

Activate the environment: Windows PowerShell `.venv\Scripts\Activate.ps1`; macOS/Linux `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/check_notebooks.py
```

For interactive use, install JupyterLab separately with `python -m pip install jupyterlab`, run `jupyter lab` and open a notebook. Run cells from top to bottom. All active examples use supplied numerical practice arrays or a seeded simulation; no network dataset download is required.

## Quality checks

- 30 unit tests passed, including independent comparisons against SciPy and error/edge cases.
- All 28 active notebook code cells executed sequentially and saved their actual stdout outputs.
- GitHub Actions runs unit tests, sequential execution and repository checks.
- The saved outputs were produced by Python execution, not a fresh Jupyter kernel/UI session. The legacy notebooks' historical outputs and external data-loading cells remain unverified.

## Repository layout

```text
notebooks/          Five corrected, runnable notebooks
stats_practice.py   Reusable manually implemented test formulas
tests/              Unit and regression tests
scripts/            Notebook/metadata checks and diagram generator
assets/             Reproducible tail-region diagram
docs/               Formula guide and corrections
legacy/             Four unchanged original practice notebooks
.github/            Continuous integration
```

[Original notebook archive](legacy/README.md) · [GitHub profile](https://github.com/khandelwalrohit256-ui)

These exercises teach statistical implementation and reasoning; they are not validated research studies.
