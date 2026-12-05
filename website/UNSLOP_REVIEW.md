# Unslop review of the site

Method: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (`SKILL.md` and `references/signs.md`), credited in `THIRD_PARTY_NOTICES.md`. Reviewed 2026-12-01.

## What was looked at

Three images, all from QA run 2 (report kept in `qa/history/`): the top 1,800 px of `desktop-home.png` and contact sheets of `tablet-text-200.png` and `phone-text-250.png`, cut into columns so the text stays legible (`qa/review/`). The three-image limit was used up there, so the screenshots from the final QA run were not opened as images. They were checked by the QA overflow and narrow-text checks and by a script that looked for blank bands of more than 40 px and for repeated tiles (none in either enlarged-text screenshot).

Verdict on the audit: light slop. The direction from `UI-SPEC.md` held, so this was a polish pass with no change of palette, type or layout archetype.

## Signs found and fixed

| Sign | Where | Fix |
|---|---|---|
| Dead empty band on the first screen | Desktop: the saved-example card ended about halfway down the left column | "Three parts of this study" moved under the saved card in the right column |
| Words split by automatic hyphenation | Desktop body text and mono claim labels, for example "pointbiseri-al" and "lo-cal execution" | Hyphenation off for paragraphs, list items and claim labels; headings may still break a long word so they fit at 250% |
| Chart text scaled with the chart, not with the text | Gate rail: labels about 1.5 times body size on desktop and smaller than body text at 200% | The viewBox now equals the drawn width in CSS pixels and every offset and label size is in rem |
| Doubled colon in a value | Evidence table: "Full data: fails: a check is below .05" | "fails, a check below .05" |
| Page too tall for one capture at 250% | Phone: the page was 26,681 px, the capture repeated the top of the page after about 16,400 px and never reached the rail, the table or the footer | Shorter lede and hints, per-check list and provenance note moved into disclosures, the three-part list collapses below 56rem, heading sizes clamp on narrow screens, line height 1.5; the final run measures 15,623 px at 250% and 7,049 px at 200% |
| Heading wider than its column | Phone at 250%: one word of the question ran past the column | Headings wrap long words, and the h1 clamps on narrow screens |
| Labels that would not wrap | Claim id labels set to `nowrap` pushed the phone page to 533 px wide in QA run 1 | Labels wrap |

## Signs checked and absent

No hue gradients, gradient text, glows, colour washes or blobs. No emoji, sparkle icons, badges or pills. No uppercase tracked labels, italic emphasis or weights above 600 (600 appears once, on the selected tutorial's rail label). No exclamation marks, greeting headline or trailing periods on labels and buttons. No entrance animation or looping motion; the only motion is the user-started forty-draw playback, which stops on a hidden tab and is removed under reduced motion. The milk-tea accent appears on the checked tutorial and the primary action, and the rail shading is the one place colour carries meaning. One chart.

## Template check

Swapping in another product's name would not leave a working page: the first screen's saved draw, the gate rail with its .05 cut and the full-data against this-draw table only make sense for Tea's precondition gate.

## Verifier findings fixed for QA run 5

The final verifier opened 3 run 4 screenshots and failed Website quality on two defects. Both are fixed:

| Sign | Where | Fix |
|---|---|---|
| Disclosures with no sign that they open | `summary { display: flex }` removed the marker on all 11 summaries | Summaries are `display: list-item` again, so the browser's open and closed triangle shows (10 of 10 summaries measured as list-item) |
| A heading over an empty band | "Three parts of this study" started closed below 56rem | It is now a plain section with an h2, visible at every width; the script that closed it is gone |
| The chart hid its own cut | At 390 px and at tablet 200% text the rail's first view ended near 10⁻³, the caption was cut mid-word and nothing said the chart scrolls | The rail fits its column down to 18rem (was a 40rem minimum). Under 36rem it labels every other decade, sets the caption on two lines and puts "parametric side" on two lines right of the cut when one line does not fit, measured at render. It redraws when the text size changes. Only where it still overflows (a phone at 200% or 250% text) does the region scroll, and a hint above it says so |
| Page too tall for one capture at 250% | With the three-part list open the phone page measured 17,550 px, past the point near 16,400 px where an earlier capture tiled | Leading eases as text grows (`calc(1.125em + 6px)`: 24 px at 16 px text, 42 px at 32 px, 51 px at 40 px); the page now measures 15,938 px at 250%, 7,272 px at tablet 200% and 4,887 px on a phone |

Checked by script before QA (`private/scratch/measure-rail.mjs`, 8 viewport and text-size pairs): 0 overlapping chart labels and 0 labels outside the chart on 8 of 8. The cut and every F-test tick are in the first view on 6 of 8: phone at default text, tablet at default and 200%, desktop at default, 200% and 250%. On the other 2, a phone at 200% and at 250% text, the region scrolls and the hint shows.

Opened by eye, 3 images, all from QA run 5, as contact sheets in `qa/review/`: `fix-phone-home-sheet.png` (all of `phone-home.png`), `fix-tablet-200-sheet.png` (`tablet-text-200.png` from the three-part list to the last disclosure) and `fix-phone-250-sheet.png` (`phone-text-250.png`, the three-part list and the rail). At 390 px and at tablet 200% the rail shows both side labels, the cut, the 3 rails with the F-test ticks right of the cut, the ".05 cut" label and the two-line caption with no scrolling; the three-part list reads in full; every summary shows its triangle. At phone 250% the three-part list reads in full and the hint sits above the rail, whose first view ends near 10⁻⁴; the cut is reached by scrolling. A drawing about 8rem wide cannot hold the rail names at that size, so this stays a scroll region.

QA run 5: 42 of 42 checks passed, Lighthouse localhost lab 99 and 100 for performance, 100 for accessibility, CLS 0.

## Not verified

A spoken screen-reader session and a usability session with people were not run. Of the 16 run 5 screenshots, 3 were opened by eye (above); the other 13 were checked by the QA runner's overflow, narrow-text, axe and step checks only.
