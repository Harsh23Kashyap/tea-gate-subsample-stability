# Paper selection

Checked: 2026-12-01. Speed-first shortlist (Harsh, 1 Dec): at most 2 candidates, in order of centrality to her own lab, taking the first that passes the feasibility gate (CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment under 30 minutes, no new participants, no wall-clock timing result). Candidates came from her official papers page, https://schasins.com/papers/, and an arXiv author query. No paper was named or offered by her.


## Candidate 1: Equivalence by Canonicalization for Synthesis-Backed Refactoring

- Venue and year: PLDI 2024 (Proceedings of the ACM on Programming Languages)
- Authors: Justin Lubin, Jeremy Ferguson, Kevin Ye, Jacob Yim, Sarah E. Chasins. Her position: last author of 5. All four co-authors appear on her homepage as her lab members or alums (Lubin PhD, Ferguson and Yim MSc alums, Ye undergraduate). Affiliation: UC Berkeley, per her papers page and homepage.
- Paper URL: https://doi.org/10.1145/3656453 (PDF access not checked in this stage)
- Code: https://github.com/justinlubin/cobbler, commit 67ffc5412711e1d541d3289ec849da8b45f1e86e. License: none found. The repository root has no LICENSE file; raw fetches of LICENSE, LICENSE.md, LICENSE.txt, COPYING and license on branch main all returned 404, and a shallow clone shows no license file.
- Data: evaluation inputs described in `evaluation/README_TheStack.md` (The Stack corpus); size and license not read.
- Feasibility gate:
  - authorship: pass
  - access: not checked
  - artifact: fail. The backend is OCaml installed through opam (`DEPENDENCIES.md`), a compile-from-source toolchain, and the code has no license.
  - data: not checked
  - compute fit: unclear. `ARTIFACT_EVALUATION.md` recommends a VirtualBox VM and estimates 1 to 2 hours for the evaluation.
  - scale: not assessed
  - Result: FAIL.
- Substance scores (judgment, not measured): scientific value 24/30, centrality 23/25, headroom 14/20, scale invariance 9/15, application and fit 6/10. Total 76/100.

## Candidate 2: Tea: A High-level Language and Runtime System for Automating Statistical Analysis

- Venue and year: UIST 2019 (citation in the tea-lang README: Proceedings of the 32nd Annual ACM Symposium on User Interface Software and Technology). Preprint: arXiv 1904.05387v1, 10 Apr 2019. The arXiv PDF's own title ends in "Analyses".
- Authors (arXiv PDF author block): Eunice Jun, Maureen Daum, Jared Roesch (University of Washington); Sarah E. Chasins (University of California, Berkeley); Emery D. Berger (University of Massachusetts Amherst); Rene Just, Katharina Reinecke (University of Washington). Her position: 4th of 7. Her papers page links the paper as `/assets/papers/tea.pdf`.
- Open-access URL: https://arxiv.org/abs/1904.05387v1
- Code: https://github.com/tea-lang-org/tea-lang, commit 9a2e244fa3afa77e7108b943371a067bf9f0eec4. License: Apache License 2.0 (`LICENSE.md` read). Install: `pip install tealang`; `pyproject.toml` requires Python >=3.10,<3.14 with pandas, scipy, statsmodels, scikit-learn and z3-solver, all of which ship wheels.
- Data: the evaluation script names 15 textbook CSV files. 14 of 15 ship in `tests/data/` under the same name, with 20 to 200 data rows each (26 MB for the whole folder, most of it other files). `spiderLong.csv`, used by the paired t tutorial, is missing; `spiderLong_within.csv` is present, but whether it holds the same data is unchecked. The remote copy named in the script may have it (not fetched). `tests/data/README.md` gives their sources: Kabacoff (2011) "R in Action" (R's `state.x77` and MASS `UScrime`) and Field, Miles and Field (2012) "Discovering Statistics Using R" companion data. No data license is stated in the lines read. Use locally; check before copying any file into a public folder.
- Feasibility gate:
  - authorship: pass (author block above)
  - access: pass (arXiv PDF and LaTeX source)
  - artifact: pass, with a caveat. pip code under Apache-2.0, but `evals/test_eval.py` hard-codes paths under `~/.tea/data/`, and the 2026 package (version 0.5.0) may differ from the code used in 2019.
  - data: pass (public textbook data in the repository)
  - compute fit: pass. The primary result (Table 3) is 12 tutorials, each a few statistical tests on a small CSV. The expected runtime is seconds to minutes on a CPU; this is an estimate, unrun. No timing result is part of the claim.
  - scale: full scale fits, no downscaling needed
  - Result: PASS.
- Substance scores (judgment, not measured): scientific value 20/30, centrality 12/25, headroom 16/20, scale invariance 15/15, application and fit 8/10. Total 71/100.

## Chosen paper

Winner: Candidate 2, Tea (arXiv 1904.05387v1, UIST 2019). Candidate 1 scores higher on centrality (last author, her own lab) but fails the gate: it has no license, it needs an OCaml/opam build, and its artifact guide expects a VM and 1 to 2 hours. Tea is the first candidate that passes. It needs only pip, its data ships in the repository, and its main result, test choice on 12 of 12 textbook tutorials, is a deterministic computation that runs at full scale on a laptop. Its weakness for this package is centrality: she is 4th of 7 authors on work from before she joined the Berkeley faculty. Its topic, programming tools for scientists and social scientists, still matches the focus her homepage states.
