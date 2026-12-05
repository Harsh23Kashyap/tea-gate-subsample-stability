# Website for the Tea gate study

A static Vite and TypeScript site. `npm ci && npm run build` writes `dist/` with `index.html`, `404.html` and `data.json`; `npm run check` compares every projected field back to `claims.json` and `results/`. `build/project_data.py` refuses to write `public/data.json` unless the validation record passed and every validated input hash still matches.

The draw card that the page downloads is checked with `python3 website/tools/check_export.py <file>` from the package folder. QA: `cd ../../toolkit/qa && node qa.mjs <package folder>`.

Design: `UI-SPEC.md`, `palette.json`, `design-entry.json`; the review of the screenshots is in `UNSLOP_REVIEW.md`.
