# Sources

All accessed 2026-12-01.

## Professor pages
- UC Berkeley EECS faculty page, https://www2.eecs.berkeley.edu/Faculty/Homepages/schasins.html. Used for title (Associate Professor), department, office, research areas, teaching and honors. Page copyright line: "© 2023 UC Regents".
- Personal homepage, https://schasins.com/. Used for the contact instruction, the email address, the lab name and the student and alum list that confirms co-author roles.
- Papers page, https://schasins.com/papers/. Used for the candidate list and author lists.
- arXiv API author query, http://export.arxiv.org/api/query?search_query=au:Chasins (40 results requested, 9 returned). Used to find arXiv versions.

## Chosen paper
- Eunice Jun, Maureen Daum, Jared Roesch, Sarah E. Chasins, Emery D. Berger, Rene Just, Katharina Reinecke. "Tea: A High-level Language and Runtime System for Automating Statistical Analysis." UIST 2019. Preprint arXiv 1904.05387v1.
  - PDF: https://arxiv.org/pdf/1904.05387v1, sha256 167fc0bb3d2dd489ec483841a54f519c8a1712a1b5f9536b3e5869287992668d, 11 pages. Used for page count, author block and float captions.
  - LaTeX source bundle: https://arxiv.org/e-print/1904.05387v1. Used to read the abstract, introduction, algorithm, evaluation, Tables 2 and 3, limitations and discussion.
  - arXiv license for this paper: not checked. Local copies stay in `private/raw/`.

## Code and data
- tea-lang, https://github.com/tea-lang-org/tea-lang, commit 9a2e244fa3afa77e7108b943371a067bf9f0eec4 (shallow clone in `private/third_party/tea-lang`). License: Apache License 2.0 (`LICENSE.md`). Used for the install route (`pyproject.toml`), the evaluation script (`evals/test_eval.py`) and the data.
- Tutorial datasets in `tests/data/` of that repository. Sources per `tests/data/README.md`: Kabacoff (2011), "R in Action", Manning (R `state.x77`, MASS `UScrime`); Field, Miles and Field (2012), "Discovering Statistics Using R", Sage, companion data via https://github.com/jtrain184/Discovering-Statistics-Using-R. No data license is stated in the lines read. The evaluation script also names a remote copy at https://homes.cs.washington.edu/~emjun/tea-lang/datasets/ (not fetched).

## Candidate that failed the gate
- Justin Lubin, Jeremy Ferguson, Kevin Ye, Jacob Yim, Sarah E. Chasins. "Equivalence by Canonicalization for Synthesis-Backed Refactoring." PLDI 2024, https://doi.org/10.1145/3656453. Paper not downloaded.
- cobbler, https://github.com/justinlubin/cobbler, commit 67ffc5412711e1d541d3289ec849da8b45f1e86e (shallow clone in `private/third_party/cobbler`). No license file found. Used only to read `README.md`, `DEPENDENCIES.md` and `ARTIFACT_EVALUATION.md` for the feasibility gate; nothing from it may be copied into public files.
