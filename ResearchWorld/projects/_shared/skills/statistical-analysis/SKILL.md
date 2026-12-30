---
name: statistical-analysis
description: "Guided statistical analysis for research data — test selection, assumption checking, effect sizes, multiple-testing corrections, power analysis, and honest reporting. Use when comparing experimental groups, testing significance, checking distributional assumptions, computing effect sizes/CIs, or auditing statistical claims. 统计检验、显著性分析、效应量、多重比较校正、置信区间与功效分析。"
license: MIT
---

# Statistical Analysis

Adapted from K-Dense Scientific Agent Skills (`statistical-analysis` v2.0, [MIT, © 2025 K-Dense Inc.](../../../../../LICENSES/K-Dense-MIT.txt)) for ResearchWorld's local scientific Python stack (`scipy`, `numpy`, `pandas` installed locally; `uv run --with statsmodels` when regression/power helpers are needed).

Conduct statistical analyses honestly: define the estimand and sampling unit first, check assumptions before trusting a p-value, report effect sizes with uncertainty, and never disguise exploratory comparisons as confirmatory proof.

## Core Guardrails

- **Define the sampling unit & independence first**: Distinguish independent runs/seeds from repeated rollouts/prompts sharing the same parent or checkpoint (avoid pseudoreplication).
  For example, 100 rollouts per seed across three independent seeds still give only three seed-level replicates for across-seed inference. Show per-seed estimates; preserve clusters and any pairing when resampling. With very few clusters, qualify uncertainty rather than claiming precision from the rollout count.
- **Separate exploratory from confirmatory tests**: Label post-hoc slices and data-driven subgroups explicitly as exploratory; apply multiple-testing control (Benjamini–Hochberg FDR or Holm–Bonferroni) when screening families of comparisons.
- **Effect size + uncertainty before p-values**: Always report point estimates, sample sizes ($n$), spread (SD/IQR or bootstrap CI), and an interpretable effect size (Cohen's $d$, Hedges' $g$, rank-biserial $r$, Cliff's $\delta$, or $\eta^2$) alongside any p-value.
- **Never p-hack or silently drop outliers**: Inspect raw data, missingness, zero-inflation, and floor/ceiling effects; keep exclusions explicit and justified before testing.
- **Numerical screens do not certify scientific validity**: A statistically significant difference can still reflect a confound, unfair budget, or measurement artifact—hand off mechanistic interpretation to `experiment-diagnosis`.

## Workflow

1. **Inspect raw data & estimand**: Read the primary CSV/JSON directly; verify sample sizes per group, pairing structure (paired vs independent), missing values, and scale (continuous, bounded rate, count, ordinal).
2. **Choose the appropriate test**:
   - *Two independent groups*: choose the estimand before the test. For a difference in means, consider Welch's $t$ interval/test when the sampling distribution supports it. Mann–Whitney U targets rank ordering, not generally a mean or median difference. Permute labels only under a valid randomization or exchangeability argument; respect blocks and clusters. Small or skewed samples alone select none of these.
   - *Paired groups*: identify independent pairs and the target estimand. For a mean difference use paired $t$ inference when appropriate. Wilcoxon signed-rank assumes symmetric differences under the null; sign flips need exchangeability under the null or a valid randomization design. For a directional probability consider a sign test and state how ties/zeros are handled. Non-normality alone selects none of these.
   - *3+ groups*: Welch ANOVA / Kruskal–Wallis (independent) or Friedman / mixed-effects model (repeated measures), followed by Holm or BH post-hoc adjustment.
   - *Proportions / binary outcomes*: Fisher's exact test (small counts), McNemar's test (paired binary outcomes, e.g. same benchmark items), or Wilson/bootstrap CIs.
   - *Correlation / trend*: Pearson $r$ (linear, outlier-checked) vs Spearman $\rho$ / Kendall $\tau$ (monotonic/rank).
3. **Check assumptions & sensitivity**:
   - Inspect normality of residuals/differences (Q–Q / Shapiro–Wilk as diagnostic only, noting low power at small $n$ and oversensitivity at large $n$), variance homogeneity (Levene/Brown–Forsythe), and sensitivity to outliers or alternative specifications (e.g. parametric vs bootstrap/permutation).
4. **Compute & verify in Python**:
   - Check the project interpreter and library signatures first. If SciPy lacks `f_oneway(..., equal_var=False)`, use `statsmodels.stats.oneway.anova_oneway(groups, use_var='unequal')` when available for independent Welch ANOVA. Never silently substitute classical ANOVA or install dependencies.
   - Print exact sample sizes, test statistic, degrees of freedom (if applicable), exact/unadjusted and adjusted p-values, effect size, and 95% CI from the script—never hand-estimate numbers.
5. **Report cleanly**:
   - Lead with the substantive quantitative answer (direction, magnitude, uncertainty), then the test details, assumptions/caveats, and multiple-testing scope. If $n$ is tiny (e.g. 3 seeds), state plainly that formal significance tests have low power and report individual seed values + range rather than overclaiming significance.
