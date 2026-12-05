# Gap: Tea (arXiv 1904.05387v1, UIST 2019)

## Demonstrated

- Tea picks statistical tests by checking each candidate test's preconditions on the data and solving for the valid set with Z3. The checks are Shapiro-Wilk for normality and Levene for equal variance. Each passes when its p-value is above the user's alpha, default .05 (`tea/z3_solver/solver.py`, commit 9a2e244).
- Data: 12 tutorials sampled from two R textbooks (Kabacoff 2011; Field, Miles and Field 2012), one fixed sample each (Section 6, Table 3).
- Result: Tea's suggested tests reach the tutorial's conclusion at .05 in 12 of 12 tutorials. Tea suggests the tutorial's own test in 9 of 12. In 2 of 12, candidate tests that are invalid for the data reach a different conclusion.
- Assumptions: the textbook's choice stands in for an expert and the set of all candidate tests for a non-expert. Each choice is judged on the one sample the textbook uses.

## Reproducible here

- The Table 3 candidate p-values and the precondition gate are scipy computations on CSV files that ship in the tea-lang repository. On the development slice (2 of 12 tutorials), 5 of 6 p-values reproduce at the precision Table 3 prints. The 6th, Mann-Whitney U, reproduces after halving, which matches scipy's change of default from one-sided to two-sided. The reimplemented gate gives Tea's reported choice for 2 of 2 tutorials (BASELINE_FIDELITY.md).
- Not reproduced here: Tea's Z3 runtime itself (the gate is reimplemented from its source) and the paired t tutorial, whose `spiderLong.csv` is missing from the repository.

## Weakness

- Tea's choice is a hard threshold on precondition p-values, and those p-values are random. The paper judges each choice on one sample and reports no measure of how stable it is.
- Development-slice evidence: in the Student's t tutorial the smallest check p-value is .0796 (Shapiro-Wilk on the So = 1 group). Removing 10% of rows at random flipped Tea's choice in 100 of 402 subsamples. In the Pearson tutorial the smallest check p-value is .00014, and the choice flipped in 0 of 402.
- The same alpha sets both the hypothesis test and the precondition checks (`solver.py` lines 471, 514 and 578). A user who asks for a stricter alpha therefore gets more lenient precondition checks. This coupling is read from the code, not measured.
- Section 7 of the paper names a related limitation: Tea runs a test only when every precondition holds.

## Prior work

- Not searched (quick depth). Whether the paper or later work measures the stability of Tea's choices under resampling is unknown here.
- The paper itself names the all-or-nothing preconditions as a limitation (Section 7) but measures neither stability nor the alpha coupling in the sections read.

## Outcomes

- Useful: at least 1 of the 3 evaluation datasets is unstable (exact 95% lower bound on its flip rate above .05), and flip rates fall as the full-data gate margin grows. Then Tea's recommendation for that tutorial depends on which rows happen to be in the sample.
- Tie: all 3 evaluation datasets are stable (upper bound below .05). Tea's choices on those tutorials survive a 10% row removal, and the instability seen on the development slice is not general.
- Failure: the reimplemented gate disagrees with the paper's reported Tea choice on an evaluation dataset, or an unstable dataset has a larger margin than a stable one, which would mean the margin mechanism is wrong.
