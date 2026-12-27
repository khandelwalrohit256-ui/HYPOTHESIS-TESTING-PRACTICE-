# Original practice audit and corrections

The four original notebooks are retained unchanged under [legacy](../legacy/README.md). This log describes specific fixes in the active replacements.

| Original issue | Correction |
|---|---|
| One-sample two-tailed t-test Q6 reversed decision branches | p ≈ 0.063945 for t = 2, df = 15 → fail to reject H0 |
| Q11–Q13 reused variables from other sample sizes | Pass each case's sample size independently; derive its own df |
| Pooled Q21 denominator repeated sample A's size | Use nA + nB − 2 = 43; correct pooled statistic ≈ 1.817476 |
| Q21 assigned a misspelled p-value name, then reused an old p-value | Store and interpret the result from the current test |
| Some two-sided p-values computed as 2 × (1 − CDF) | Use 2 × SF(abs(statistic)) for normal and t distributions |
| Several conclusions implied that a failed rejection proved the claim | Use fail to reject H0; no proof of equality, correctness or causality |
| Mixed chi-square code swapped df and expected-count values | Explicitly verify both shapes and return values against SciPy |
| 2×2 chi-square omitted whether Yates correction was used | Name the correction choice and demonstrate the difference |
| ANOVA conclusions did not state model assumptions or what omnibus significance means | Add assumptions, between/within calculations, eta squared and a cautious Tukey example |
| Titanic examples depended on an external Seaborn download | Preserve the original files but use offline practice arrays in active notebooks |

The original numeric practice inputs were retained in the active cases, except external dataset examples that could not be reproduced offline. Original question wording was incomplete for a few examples; tail direction follows the original formulas, and unsupported narrative claims were removed.

The calculations and new reference examples are AI-assisted. Independently check the assumptions and rebuild examples for exam/interview learning. No native Jupyter interface or fresh kernel was available for this review; all active code cells were executed sequentially with actual output captured.
