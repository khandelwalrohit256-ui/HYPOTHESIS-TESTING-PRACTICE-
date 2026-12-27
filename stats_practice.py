"""Educational hypothesis tests with explicit formulas and validated inputs.

These helpers assume the sampling design and model assumptions are justified.
They cannot determine whether an observational dataset supports causal inference.
"""
from dataclasses import dataclass
import math
from numbers import Integral

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class TestResult:
    statistic: float
    p_value: float
    df: float | tuple[int, int] | None = None
    alternative: str = "two-sided"
    standard_error: float | None = None

    def decision(self, alpha: float = 0.05) -> str:
        if not math.isfinite(alpha) or not 0 < alpha < 1:
            raise ValueError("alpha must be between zero and one")
        return "Reject H0" if self.p_value <= alpha else "Fail to reject H0"


def _finite(*values):
    if not all(math.isfinite(value) for value in values):
        raise ValueError("Inputs must be finite")


def _size(n, minimum=1):
    if isinstance(n, bool) or not isinstance(n, Integral) or n < minimum:
        raise ValueError(f"Sample size must be an integer >= {minimum}")


def _positive(value):
    _finite(value)
    if value <= 0:
        raise ValueError("Standard error or deviation must be positive")


def tail_p_value(statistic, distribution, alternative="two-sided"):
    """For a symmetric continuous null distribution, use the specified tail."""
    _finite(statistic)
    if alternative == "two-sided":
        return float(2 * distribution.sf(abs(statistic)))
    if alternative == "less":
        return float(distribution.cdf(statistic))
    if alternative == "greater":
        return float(distribution.sf(statistic))
    raise ValueError("alternative must be two-sided, less or greater")


def one_sample_z(mean, mu0, sigma, n, alternative="two-sided"):
    _finite(mean, mu0)
    _positive(sigma)
    _size(n)
    se = sigma / math.sqrt(n)
    z = (mean - mu0) / se
    return TestResult(z, tail_p_value(z, stats.norm, alternative), alternative=alternative,
                      standard_error=se)


def two_sample_z(mean_a, mean_b, sigma_a, sigma_b, n_a, n_b, alternative="two-sided"):
    _finite(mean_a, mean_b)
    _positive(sigma_a)
    _positive(sigma_b)
    _size(n_a)
    _size(n_b)
    se = math.sqrt(sigma_a**2 / n_a + sigma_b**2 / n_b)
    z = (mean_a - mean_b) / se
    return TestResult(z, tail_p_value(z, stats.norm, alternative), alternative=alternative,
                      standard_error=se)


def one_sample_t(mean, mu0, sample_std, n, alternative="two-sided"):
    _finite(mean, mu0)
    _positive(sample_std)
    _size(n, 2)
    se = sample_std / math.sqrt(n)
    t = (mean - mu0) / se
    df = n - 1
    return TestResult(t, tail_p_value(t, stats.t(df), alternative), df, alternative, se)


def independent_t(mean_a, mean_b, std_a, std_b, n_a, n_b, *,
                  equal_var=False, alternative="two-sided"):
    """Independent two-sample t test; Welch by default, pooled if justified."""
    _finite(mean_a, mean_b, std_a, std_b)
    _size(n_a, 2)
    _size(n_b, 2)
    if std_a < 0 or std_b < 0:
        raise ValueError("Sample standard deviations cannot be negative")
    if equal_var:
        df = n_a + n_b - 2
        pooled_variance = ((n_a - 1) * std_a**2 + (n_b - 1) * std_b**2) / df
        se = math.sqrt(pooled_variance * (1 / n_a + 1 / n_b))
    else:
        a, b = std_a**2 / n_a, std_b**2 / n_b
        se = math.sqrt(a + b)
        _positive(se)
        df = (a + b)**2 / (a**2 / (n_a - 1) + b**2 / (n_b - 1))
    _positive(se)
    t = (mean_a - mean_b) / se
    return TestResult(t, tail_p_value(t, stats.t(df), alternative), df, alternative, se)


def paired_t(before, after, alternative="two-sided"):
    """Use after - before consistently; paired observations must align."""
    before, after = np.asarray(before, dtype=float), np.asarray(after, dtype=float)
    if before.ndim != 1 or before.shape != after.shape or before.size < 2:
        raise ValueError("Provide equally sized one-dimensional paired samples")
    if not np.isfinite(before).all() or not np.isfinite(after).all():
        raise ValueError("Missing or non-finite paired observations")
    differences = after - before
    return one_sample_t(float(differences.mean()), 0,
                        float(differences.std(ddof=1)), len(differences), alternative)


def proportion_z(successes, n, p0, alternative="two-sided"):
    _size(n)
    if isinstance(successes, bool) or not isinstance(successes, Integral) or not 0 <= successes <= n:
        raise ValueError("Success count must be an integer from zero to n")
    _finite(p0)
    if not 0 < p0 < 1:
        raise ValueError("Null proportion must be between zero and one")
    if min(n * p0, n * (1 - p0)) < 10 - 1e-12:
        raise ValueError("Normal approximation rule of thumb not met; use an exact binomial test")
    se = math.sqrt(p0 * (1 - p0) / n)
    z = (successes / n - p0) / se
    return TestResult(z, tail_p_value(z, stats.norm, alternative), alternative=alternative,
                      standard_error=se)


def _counts(values, ndim):
    array = np.asarray(values, dtype=float)
    if array.ndim != ndim or array.size == 0 or not np.isfinite(array).all():
        raise ValueError("Expected a finite count array")
    if np.any(array < 0) or np.any(array != np.floor(array)) or array.sum() <= 0:
        raise ValueError("Observed counts must be non-negative integers with positive total")
    return array


def chi_square_gof(observed, expected=None):
    obs = _counts(observed, 1)
    if obs.size < 2:
        raise ValueError("At least two categories are required")
    exp = np.full(obs.shape, obs.mean()) if expected is None else np.asarray(expected, dtype=float)
    if exp.shape != obs.shape or not np.isfinite(exp).all() or np.any(exp <= 0):
        raise ValueError("Expected frequencies must be positive and match shape")
    if not np.isclose(exp.sum(), obs.sum(), rtol=1e-12, atol=1e-12):
        raise ValueError("Observed and expected totals must match")
    df = obs.size - 1
    chi2 = float(np.sum((obs - exp)**2 / exp))
    return TestResult(chi2, float(stats.chi2.sf(chi2, df)), df, "upper-tail"), exp


def chi_square_independence(observed, *, correction=False):
    obs = _counts(observed, 2)
    if min(obs.shape) < 2 or np.any(obs.sum(axis=0) == 0) or np.any(obs.sum(axis=1) == 0):
        raise ValueError("Require at least 2x2 with positive row and column totals")
    exp = np.outer(obs.sum(axis=1), obs.sum(axis=0)) / obs.sum()
    deviation = abs(obs - exp)
    if correction and obs.shape == (2, 2):
        deviation = np.maximum(0, deviation - 0.5)
    df = (obs.shape[0] - 1) * (obs.shape[1] - 1)
    chi2 = float(np.sum(deviation**2 / exp))
    return TestResult(chi2, float(stats.chi2.sf(chi2, df)), df, "upper-tail"), exp


def one_way_anova_summary(sizes, means, stds):
    """Classical equal-variance one-way ANOVA from sample summaries."""
    sizes = tuple(sizes)
    if len(sizes) < 2:
        raise ValueError("At least two groups are required")
    for n in sizes:
        _size(n, 2)
    n = np.asarray(sizes, dtype=float)
    means, stds = np.asarray(means, dtype=float), np.asarray(stds, dtype=float)
    if means.shape != n.shape or stds.shape != n.shape:
        raise ValueError("Group summaries must match in length")
    if not np.isfinite(means).all() or not np.isfinite(stds).all() or np.any(stds < 0):
        raise ValueError("Group summaries must be finite and standard deviations non-negative")
    grand_mean = np.dot(n, means) / n.sum()
    ss_between = float(np.sum(n * (means - grand_mean)**2))
    ss_within = float(np.sum((n - 1) * stds**2))
    if ss_within <= 0:
        raise ValueError("Within-group variation must be positive")
    df_b, df_w = len(n) - 1, int(n.sum()) - len(n)
    f = (ss_between / df_b) / (ss_within / df_w)
    test = TestResult(f, float(stats.f.sf(f, df_b, df_w)), (df_b, df_w), "upper-tail")
    return test, {"grand_mean": float(grand_mean), "ss_between": ss_between,
                  "ss_within": ss_within, "ms_between": ss_between / df_b,
                  "ms_within": ss_within / df_w, "eta_squared": ss_between/(ss_between+ss_within)}
