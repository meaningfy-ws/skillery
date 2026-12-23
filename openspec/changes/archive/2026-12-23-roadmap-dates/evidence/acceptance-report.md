# Acceptance report: one roadmap page (`roadmap-dates`), 23 December 2026

`roadmap-dates` is the name of this piece of work (an "EPIC"). Despite the name, it ends without any dates.

## 1. In short

The roadmap was two generated pages, and neither showed everything: the dependency graph and the Gantt chart
(one bar per EPIC) were only in the Markdown page, the progress and the archive log only in the web page. The
Gantt also sized a bar by appetite (how much effort an EPIC is allowed) alone. There is now one page,
`docs/development/roadmap.html`, with all of it. A bar is as long as the appetite plus the number of stages
(delivery steps), and starts when the EPICs it waits for end.

## 2. What was done

- **Stage 1**, [PR #884](https://github.com/meaningfy-ws/skillery/pull/884): the web page gained the dependency
  graph, the Gantt, each EPIC's branch, readable notes, and summaries on narrow screens. A size written without
  bold type is now read.
- **Stage 2**, [PR #890](https://github.com/meaningfy-ws/skillery/pull/890): the Markdown page and the
  `--format` command option are gone, and the merge checks handle one page. This breaks compatibility; the
  change log says what to do.
- **Stage 3**, [PR #895](https://github.com/meaningfy-ws/skillery/pull/895): a planned EPIC shows the title of
  its proposal, so a typed summary is needed only for one not yet planned.

## 3. How it was done

Tests were written first. Each stage passed the full local checks and a review, and only critical findings
were fixed. The page is still built from the files in the repository alone. The one new dependency is Mermaid,
the diagram library, which your browser loads at a fixed version and checks for tampering.

## 4. Decisions to vet

Taken by the planner or the lead, not yet confirmed by you. My recommendation for each is **keep**.

- **Bar length** is appetite units (TINY 1, SMALL 2, MEDIUM 3, LARGE 5, VERY LARGE 8, HUGE 13, none 1) plus
  stages; changing the scale changes every bar.
- **Notes** are a closed fold under each initiative (group of EPICs), so they can be read on a touch screen.
- **Sizes without bold** count; without this, 12 of 21 bars ignored the appetite when measured.
- **The name, the success measure and the demo** were the planner's proposals; accepting confirms them.
- **Stage 1 was built by one agent in one commit**, not six, so its tasks cannot be reverted one by one.
- **Findings below "critical" were not fixed**; they are listed in
  [issue #885](https://github.com/meaningfy-ws/skillery/issues/885).
- **An internal import was made relative** after the installed package failed three tests; no visible effect.
- **No separate security test was run** for stages 2 and 3, judged to open no new way in.

## 5. Demo and assessment

Run on 23 December 2026 in a headless (no window) Chromium browser, on the branch with `develop` merged in.
The tick-and-reload step used a throwaway copy and another EPIC, `generated-views`, because this one has no
open task left.

| What was run | What was seen | Result |
|---|---|---|
| Open the page with a network | Dependency graph and Gantt drawn, no error graphic | Pass |
| Read the Gantt axis | Numbers (1, 8, 15 …), no calendar date | Pass |
| Tick the last task of a stage, rebuild, reopen | Stage shown done (4/4 tasks), bar still 9 units | Pass |
| Success measure: all 8 features of the plan on the page | 8 of 8 (the initiative's typed branch has no data today; tests cover it) | Pass |
| Success measure: one roadmap page left | Only `roadmap.html` | Pass |
| Dark colour scheme | Diagrams on white cards, labels readable | Pass |
| Window 500 pixels wide | Diagram text keeps its size and scrolls sideways; summaries shown | Pass |
| Network blocked | Both diagrams shown as text, with the reason | Pass |
| Fold buttons with the network blocked | Not clicked | Not checked |

One thing you will notice: the dependency graph is much wider than the window, so you scroll to see all of it.

The local full checks (`make validate` and `make validate-spine`): **pass**.

## 6. Measurements

| Target | Before | Now |
|---|---|---|
| Features of the plan missing from the web page, or only in a tooltip | 4 of 8 | 0 of 8 |
| Roadmap pages | 2 | 1 |

No other measure is defined.

## 7. Left open

- **Yours:** run the four manual scenarios in `tests/manual/roadmap-page.feature` in your own browser (listed
  as open task OT-2). My headless run above does not replace it.
- **Yours:** confirm the assumptions in section 4 (open task OT-1); your acceptance does this.
- GitHub shows an HTML file as source code, so the diagrams are no longer visible there. Accepted by you.
- Other repositories using the old option or page must update both the generator and the skills.
- Each older open branch meets one merge conflict on the removed page; the change log gives the command.
- Work with no dependency is drawn from the start, beside archived history: bars show order, not time.
- A later change to the diagrams or the Mermaid version needs the browser check again; no automated test draws them.
- Minor review findings remain in issue #885.

## 8. Your answer

Reply `accept roadmap-dates` or `reject roadmap-dates: <what is wrong>`.
