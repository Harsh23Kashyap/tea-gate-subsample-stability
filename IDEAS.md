# Ideas

## Candidates

1. Subsample stability of Tea's precondition gate. Remove 10% of rows at random, 402 times per tutorial, and count how often Tea's parametric-or-not choice differs from its full-data choice. Mechanism: the gate passes when the smallest check p-value exceeds alpha, so a choice made close to the threshold should flip often. Cost: seconds of CPU. Chosen.
2. Alpha coupling sweep. Rerun the gate at alpha .01, .05 and .10 and count the tutorials whose choice changes. Mechanism read in `solver.py`. Deterministic and cheap, but it yields one count out of a handful of tutorials and no precision statement.
3. Gated versus gate-free conclusion stability. On the same subsamples, compare how often the significance conclusion flips when Tea's gate picks the test against always using the rank-based test. Kept as a secondary measure, because on the development slice 0 of 804 subsamples were discordant.
4. Dependent observations in the paired t tutorial. Check whether `spiderLong_within.csv` reproduces the three invalid independent-sample p-values. Blocked: `spiderLong.csv` is missing and the two files are not confirmed to hold the same data.
5. Graded preconditions, the paper's own future work (Section 7). This needs a new selection rule and its own evaluation, beyond this time box.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the Tea paper itself (arXiv 1904.05387v1). Its Section 7 says Tea runs a test only when every precondition holds and that some deviation from normality could be allowed, but the sections read report no measure of how stable a choice is.

## Chosen hypothesis

- Mechanism: Tea's gate for a parametric test passes when p_min, the smallest of its Shapiro-Wilk and Levene p-values, is above alpha = .05. The margin is |log10(p_min / .05)|. A small margin means a small change in the rows can move p_min across .05.
- Hypothesis H1: at least 1 of the 3 evaluation datasets (pointbiserial, F-test and Kruskal-Wallis tutorials) is unstable. Its flip rate over 402 subsamples of 90% of rows has an exact 95% lower bound above .05.
- Mechanism check: the dataset with the smallest full-data margin has the highest flip rate, and every unstable dataset has a smaller margin than every stable one.
- Outcomes told apart: H1 supported (at least 1 unstable), H1 refuted (3 of 3 stable), inconclusive (no unstable dataset and at least 1 unresolved), each with the mechanism check holding or failing.
