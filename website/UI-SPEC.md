# UI spec: Tea's assumption gate under row removal

Written before the site code, 2026-12-01. Revised the same day after the final verifier's review: disclosure markers, the three-part list, the narrow rail layout and the line height at large text.

## Audience and job

Readers: Sarah E. Chasins, a co-author of the Tea paper, and her group, plus an admissions reader with two minutes. The page has one job: show what the Tea paper set out to do, how its test choice works, what this package reproduced, and what happened when 10% of the rows were removed, then let the reader open one real subsample and check it.

## Direction

- Product: a study page about Tea's precondition gate, the step that picks a parametric test or a rank-based one from Shapiro-Wilk and Levene p-values.
- Character: exact, unhurried, a little warm.
- World: a statistics analysis printout and a cup of tea with milk. The neutrals are cool paper grey; the accent is the colour of milk tea.
- Moment: the gate rail, the one chart, where each subsample sits as a tick by its smallest assumption-check p-value.
- Signature: the .05 cut drawn as one ink line across the rail, with the rank-based side shaded milk tea. The shading appears on the rail and on the gate result in the evidence table, nowhere else.

## Type pairing

- Headings: Optima (fallbacks Candara, Segoe UI, Noto Sans, sans-serif), weight 500, sentence case.
- Text: Charter (fallbacks Bitstream Charter, Sitka Text, Cambria, Georgia, serif), weight 400, line height 1.5 at the default size easing to about 1.3 at 200% and 250% text (`calc(1.125em + 6px)`), measure capped at 68ch.
- Figures, p-values, row indices and Tea code: ui-monospace (SF Mono, Menlo, Consolas), tabular figures.
- Sizes in rem: 0.875, 1, 1.125, 1.25, 1.563 and 2, with the h1 and h2 clamping down on narrow screens. No size above 2rem, so 250% text stays readable on a phone.

## Palette with contrast

Measured with `python3 -m prt contrast website/palette.json`; every pair is listed there.

| Role | Light | Dark |
|---|---|---|
| Page | #f5f5f2 | #181a18 |
| Raised surface | #ffffff | #222522 |
| Primary text | #1f211e (14.85 on page) | #ecebe6 (14.66 on page) |
| Secondary text | #474b45 (8.15) | #c4c6bf (10.15) |
| Muted text | #585d55 (6.18) | #a7aaa2 (6.58 on surface) |
| Accent fill, milk tea | #d2baac, primary text on it 8.77 | #d2baac as line and text, 8.38 on surface |
| Steeped ink (selected tick, focus ring) | #6b4632 (7.55 on page) | #e6d6cc |
| Rank-side shading | #ece2db, ticks on it 4.75 | #3b332e, ticks on it 5.25 |
| Hairline that carries meaning (axis) | #8b9086 (3.27 on surface) | #6f736b (3.2) |

The accent is used in two places on a screen: the checked dataset button and the primary action. Everything else is neutral.

## Spacing

A 4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Cards 24 inside, page edges 24, 48 between sections. Equal cards share one padding.

## Layout archetype

Analysis-report split. The first screen puts the question, the result with its denominator, the gate-free control and one action in a left column, and one saved subsample beside it on the right. The single application view follows: dataset and draw controls, the gate rail, a full-data versus this-draw table and the export. The three-part list (replicated, extended and measured, this page's tool) sits under the saved subsample at every width, never collapsed. Disclosures below hold the paper, the extension, the pre-seal check, validation, methods, limits, evidence and sources; each summary keeps the browser's open and closed triangle. Below 56rem everything stacks in reading order.

## Signature visualisation

The gate rail, drawn from the research object. Three rails, one per evaluation tutorial, share a log10 p-value axis. Each of the 402 subsamples is a thin tick at its smallest assumption-check p-value; the full-data value is a taller ink mark; the selected draw is a milk-tea marker with a steeped-ink outline. The .05 cut is one vertical ink line. Ticks left of it mean the gate fails and Tea's rule picks the rank-based test; ticks right of it mean the parametric test runs. The rail fits its column down to 18rem, so at 390 px and at 200% text on a tablet the cut and all 3 rails are in the first view. Under 36rem it labels every other decade and sets the axis caption on two lines, and "parametric side" goes on two lines when one line does not fit right of the cut (measured at render). Below 18rem, a phone at 250% text, the focusable, named region scrolls and a hint above the chart says so. The rail has a text summary.

## Control states

- Dataset buttons (radio group): idle hairline, hover surface step, checked milk-tea fill with primary text, 3px steeped focus ring.
- Draw number input and previous and next buttons: disabled at the ends with the reason in the label.
- "Next draw whose conclusion changed": disabled with a stated reason when a dataset has none.
- Play and pause: user-started, finite (forty draws), pauses on a hidden tab; state text reads playing, paused or done.
- Export: one button that downloads a draw card; the checker is `website/tools/check_export.py`.
- Loading: `aria-busy` status line. Error: plain sentence and a Retry button.

## Motion

Only the playback moves, one draw per 250 ms, and it stops after 40 draws. Hover is a colour step of 120 ms. No entrance animation. Under reduced motion the play button is hidden and a sentence says to step with the draw control.

## Copy tone

Plain and specific, sentence case, no exclamation marks. Every sentence that carries a number is a claims.json sentence, shown with its claim id under a heading that names its setting. The application shows per-draw values projected from `results/extension/run-1/*-draws.jsonl`, which the separate validator recomputed (C9), and says so beside the table.

## References and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), `SKILL.md` and `references/signs.md`: quiet chrome with one rich moment, which made the rail the only coloured element; sentence-case labels; no badges or pills.
2. The /ui skill's design-lead method and its list of AI-default looks: the plan was checked against "cream paper, high-contrast serif and terracotta", so the paper is cool grey, the text face is low-contrast Charter and the accent is a pale fill, not a terracotta ink.
3. Table 3 of the Tea paper (arXiv 1904.05387v1): p-values set in mono with a leading decimal point, and the full-data versus this-draw table laid out like one tutorial's row of that table.
4. `tea/z3_solver/solver.py` in tea-lang commit 9a2e244: the gate passes only when every check is above .05, which set the rail's two sides and the labels "parametric side" and "rank-based side".
