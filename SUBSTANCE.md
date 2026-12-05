# Substance

## What an expert learns

On 3 Table 3 tutorials Tea's normality and equal-variance gate never changed its test choice when 10% of the rows were removed (0 of 402 subsamples each, with margins of .84 to 2.77 orders of magnitude between the smallest precondition p-value and .05), while the Kruskal-Wallis tutorial's .05 conclusion changed on 181 of 402 subsamples in both arms, so on these data the sensitive step is the final p-value, not the test choice.

## Strongest objection

The cohort decides the answer. All 3 evaluation datasets have a smallest precondition p-value far from .05, and the one dataset studied here that was near the cut, the Student's t tutorial (p_min .0796, margin .20), was in the development slice and changed the gate's choice on 100 of 402 subsamples before the seal (exact 95% interval .207 to .294). So the result shows that these 3 tutorials are far from the threshold. It does not show that the gate is stable in general. The cohort rule was fixed before the run and excluded the development slice, so the evaluation data were not analysed before the seal, but the rule also left the one known unstable case out. Further limits: the gate is a reimplementation of Tea's scipy checks rather than Tea's Z3 runtime, the cohort is 3 of 12 tutorials, and on the pointbiserial tutorial the fallback here is Mann-Whitney U where Tea used the bootstrap. A cohort chosen for p_min near .05, at more than one alpha, would test the boundary directly.

## Auditor verdict

Accept. The study is small and its answer is negative, but an expert learns something specific and checkable: on these 3 tutorials the test choice is stable under 10% row removal, and the instability sits in the final p-value (181 of 402 Kruskal-Wallis conclusions changed in both arms). The hypothesis was sealed before the run, its refutation is stated plainly, the vacuous mechanism check is called vacuous, and the strongest objection above (a cohort far from the cut, with the one near-cut case left in the development slice) is the right one and is stated next to the claim it limits. A separate validator (67 of 67 checks, 11 of 11 planted corruptions rejected) and a clean rerun (72 of 72 fields and files matched) back the numbers. Auditor, 2026-12-01.
