# Third-party notices

## Unslop (design review method)

The website's design review follows Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop): `skills/unslop/SKILL.md` and `skills/unslop/references/signs.md` at commit 620163e. Unslop is licensed under the Creative Commons Attribution 4.0 International license (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). The review in `website/UNSLOP_REVIEW.md` applies its checklist in this package's own words; no Unslop text or code ships in the site.

## tea-lang (paper code and tutorial data)

`src/teagate.py` reimplements the precondition checks in `tea/z3_solver/solver.py` of tea-lang (https://github.com/tea-lang-org/tea-lang), commit 9a2e244, which is licensed under the Apache License 2.0. No tea-lang source file is copied into this package's public files. The tutorial CSV files are read in place from a local clone under `private/` and are not redistributed, because no data license is stated for them; the website shows row indices and test results only.

## Python environment

Installed from `environment/uv.lock` and not shipped as files: numpy 2.2.6, pandas 2.2.3 and scipy 1.15.3 (BSD 3-Clause) and pytest 8.3.5 (MIT). The numpy and scipy wheels bundle further libraries under their own licenses, listed in each wheel's license files.

## Build tools for the website

Development dependencies, not shipped as files: Vite 7.3.8 (MIT), Rollup 4.69.2 (MIT), esbuild 0.28.2 (MIT) and TypeScript 5.9.3 (Apache License 2.0). The built `website/dist/` bundle includes Vite's small module preload helper (MIT).
