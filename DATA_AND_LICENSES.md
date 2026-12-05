# Data and licenses

## Code and text written for this study

MIT (`LICENSE`, copyright 2026 Harsh Kashyap). This covers `src/`, `scripts/`, `tests/`, `validate/`, the website source, the `environment/` files, the result records in `results/` and the documents.

## Paper

"Tea: A High-level Language and Runtime System for Automating Statistical Analysis", UIST 2019, arXiv 1904.05387v1. The PDF is read locally and is not redistributed. Public files cite the paper and report some Table 3 p-values with the table named. The arXiv license of the paper was not checked (fetch command in `FINDINGS.md`, Unrun).

## tea-lang code

https://github.com/tea-lang-org/tea-lang, commit 9a2e244, Apache License 2.0. `src/teagate.py` reimplements the precondition checks of `tea/z3_solver/solver.py`. No tea-lang file is copied into public files.

## Tutorial data

| Tutorial | File | Rows | Role |
|---|---|---|---|
| Pearson | `statex77.csv` | 50 | development slice |
| Student's t | `UScrime.csv` | 47 | development slice |
| Pointbiserial | `pbcorr.csv` | 60 | evaluation |
| F-test | `cholesterol.csv` | 50 | evaluation |
| Kruskal-Wallis | `soya.csv` | 80 | evaluation |

The files come from tea-lang `tests/data/` at commit 9a2e244, and their sha256 values are in `FEASIBILITY.md`. No data license is stated for them, so they are read in place from a local clone and not redistributed. Public result files and the website hold row indices, p-values and hashes, and no data rows.

## Python environment

Installed from `environment/uv.lock` and not redistributed: numpy 2.2.6 (BSD 3-Clause), pandas 2.2.3 (BSD 3-Clause), scipy 1.15.3 (BSD 3-Clause) and pytest 8.3.5 (MIT). The numpy and scipy wheels bundle further libraries under their own licenses, listed in each wheel's license files.

## Website build tools and design method

Listed in `THIRD_PARTY_NOTICES.md`: Vite, Rollup and esbuild (MIT) and TypeScript (Apache License 2.0) as development dependencies, and the Unslop review method (CC BY 4.0).
