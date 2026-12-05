# src

`teagate.py` holds the precondition gate, reimplemented from `tea/z3_solver/solver.py` in tea-lang commit 9a2e244: Shapiro-Wilk on each group plus Levene, and the gate passes when the smallest p-value is above .05. It also loads the tutorial CSV files (it checks each sha256 and stops on a mismatch), lists the tutorials and the evaluation cohort, and computes exact Clopper-Pearson intervals.

The file is sealed in `PROTOCOL.md`. Do not edit it. A correction goes in an amendment file and a new run.

`scripts/` and `tests/` import it. The validator in `validate/` does not.
