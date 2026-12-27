# Formula and interpretation reference

This is an educational decision guide, not an automatic test-selection algorithm. Check independence, sampling design, measurement scale, distributions and relevant assumptions using the original question.

## P-value tails

For a standard normal or Student t null distribution:

| Alternative | Example | Code |
|---|---|---|
| Less | μ < μ₀ | `dist.cdf(statistic)` |
| Greater | μ > μ₀ | `dist.sf(statistic)` |
| Two-sided | μ ≠ μ₀ | `2 * dist.sf(abs(statistic))` |

For chi-square and F statistics, the usual rejection region lies in the upper tail. Do not double these p-values. A one-sided mean test is evaluated at the equality boundary of its composite null. `sf` avoids cancellation from subtracting a CDF value near one.

## Mean tests

- One-sample z: z = (x̄ − μ₀) / (σ / √n); population σ known.
- One-sample t: t = (x̄ − μ₀) / (s / √n), df = n − 1. The sample standard deviation is computed with `ddof=1`.
- Two-sample z: SE = √(σA²/nA + σB²/nB); z = (x̄A − x̄B)/SE for zero null difference.
- Welch independent t: a = sA²/nA, b = sB²/nB, SE = √(a + b), df = (a + b)² / [a²/(nA − 1) + b²/(nB − 1)].
- Pooled independent t: Sp² = [(nA − 1)sA² + (nB − 1)sB²]/(nA + nB − 2); SE = Sp × √(1/nA + 1/nB); df = nA + nB − 2.
- Paired t: choose a consistent subtraction direction and apply the one-sample t-statistic to paired differences. df = number of pairs − 1.

Welch is generally a sensible default for independent means when population variances are not known to be equal. For summaries provided in a question, explain any pooled variance assumption explicitly. Do not use sample-size cutoffs alone to select z vs t.

## Categorical tests

- One-proportion z: p̂ = successes/n; SE under H0 = √[p₀(1 − p₀)/n]. A common normal-approximation rule is n p₀ ≥ 10 and n(1 − p₀) ≥ 10; otherwise use an exact binomial test or another justified method.
- Pearson chi-square goodness-of-fit: χ² = Σ(O − E)²/E; df = k − 1 when no distribution parameters are estimated from the data.
- Independence: Eᵢⱼ = row total × column total / grand total; df = (r − 1)(c − 1). Use adequately large expected counts and independent observations; consider Fisher exact for sparse 2×2 tables. Yates correction is a distinct 2×2 approximation; state whether it is applied.
- A categorical association does not prove causality.

## ANOVA

Grand mean = Σ(nᵢ × meanᵢ)/N. Between-group SS = Σ nᵢ(meanᵢ − grand mean)²; within-group SS = Σ(nᵢ − 1)sᵢ². df between = k − 1; df within = N − k. Divide each SS by its df to obtain MS; F = MS between / MS within. Eta squared = SS between / (SS between + SS within).

The omnibus F-test cannot identify which groups differ; appropriate post-hoc procedures and multiple-comparison control are required. Effect sizes and intervals matter alongside p-values.

## Interpret carefully

- Reject H0: evidence against the specified null under the sampling assumptions.
- Fail to reject H0: insufficient evidence against the null; not a proof of equality.
- Type I error: rejecting a true H0. Alpha is the specified error rate under a calibrated null.
- Type II error: failing to reject at a particular alternative. Power = 1 − beta.
- A 95% confidence procedure has 95% repeated-sampling coverage under its model, not a 95% probability that a fixed parameter lies in a particular realized interval.

Return to the [notebook index](../README.md#notebook-guide).
