# Spike, 2026-12-22: the Mermaid views in a browser

A throwaway page held both Mermaid texts, built from this repository's `openspec/roadmap.yaml` and change
folders (21 EPICs), and was opened from disk in headless Chromium (Playwright build 1260). No code is kept.

## Library

`https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js`, 3,572,661 bytes (980,422 gzipped),
served with `access-control-allow-origin: *`. Its integrity value, computed from the download:

`sha384-EOXBFmc3gx5mb+vn0vPvvGqACToJD24hhacX5Yx+8NUUQrHIle/Qi5Bg9o3zKwW2`

The page of today is 47,082 bytes.

## Results

| Question | Result |
|---|---|
| Do both views draw from a `file://` page, with the integrity check on? | yes |
| Today's Gantt form, `dateFormat X` with starts in seconds | **wrong**: the lengths are right, but every bar starts at the left edge, so the order is lost |
| `dateFormat YYYY-MM-DD`, starts counted in days from 2001-01-01, `axisFormat %-j`, `tickInterval 1day` | right: a dependent starts where its dependency ends, and the axis reads 1, 2, 3 up to 28 |
| The same page in the time zones Europe/Luxembourg and America/New_York | screenshots of the same size, the second one read by eye: aligned |
| No network | nothing is drawn; the Mermaid text stays readable on the page |
| Dark browser, Mermaid's default theme on the dark page | labels unreadable |
| Dark browser, Mermaid's dark theme | readable, but the label beside a short active bar is not |
| The default theme on a white page | all labels readable, so the diagrams get a white card |
| `;`, `#`, `:`, `,`, `'`, `&`, brackets or a tag in an initiative's title | both views draw |

With one unit per stage, the first scale tried, the longest chain takes 27 units.

## Length

Second run, same day, after the owner asked for appetite and stages: length = appetite units + stages, over
the same 21 EPICs.

| Question | Result |
|---|---|
| EPICs with a size, as the generator reads it today | 8 of 21: it reads bold text only |
| EPICs with a size, read without bold | 20 of 21; no size read today changes, and none is also typed in the yaml |
| Longest chain | 61 units (37 with the bold rule) |
| Axis with a tick per unit, page 1000 px wide | the 62 numbers just fit |
| Axis with `tickInterval 1week` and `weekday monday` | 1, 8, 15 up to 57, easy to read |
| Lane titles with Mermaid's default padding | they run over the first bars |
| The same with `gantt: {leftPadding: 240}` | clear of the bars |

## Narrow window and rejected text

Third run, same day, after the plan attack: small sample diagrams in a window 500 px wide.

| Question | Result |
|---|---|
| Default options | the Gantt is drawn 469 px wide, so it shrinks and never scrolls |
| `useMaxWidth: false` on both, `useWidth: 1200` on the Gantt | the Gantt is 1200 px wide and scrolls; the graph keeps its natural size |
| A text Mermaid cannot parse, default options | Mermaid's error graphic; the other diagram is drawn |
| The same with `suppressErrorRendering: true` | an empty box: the text is not kept, so the option is not used |

Examples of a length from this roadmap: `roadmap-dates`, MEDIUM with 3 stages, 6; `template-split`, a LARGE candidate, 5;
`reference-graph`, a candidate without appetite, 1.
