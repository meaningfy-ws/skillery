# Acceptance report: generated views

2026-12-23. This report covers the piece of work (EPIC) called `generated-views`. It was checked on
the combined code of all four stages, commit `4eccd36c`.

## 1. In short

Projects created from our project templates had three gaps: the documentation site did not show the
use cases (the descriptions of what a user needs the system to do); the rules about which parts of
the code may import which were typed twice, by hand, and could disagree without anything failing;
and only one question could be asked of the architecture records (the tables of components,
decisions, risks and so on). Now the site has one page per use case file, the import rules are
generated from the components table and checked, and seven ready-made questions can be asked of the
records. **All three success criteria pass.** This applies to projects created from now on; an
existing project copies the new files by hand, as the changelog describes.

## 2. What was done

| Stage | In plain words | Pull request |
|---|---|---|
| 1 | The import rules are written from the components table, and the architecture check fails when they are out of date. | [#883](https://github.com/meaningfy-ws/skillery/pull/883) |
| 2 | The site build turns each use case file into a page, and fails on a broken link or a missing table. | [#888](https://github.com/meaningfy-ws/skillery/pull/888) |
| 3 | Seven queries over the records, installed into new projects. | [#892](https://github.com/meaningfy-ws/skillery/pull/892) |
| 4 | Documentation, changelog, the two new derived files added to the list of project documents, and fixes from the final review. | [#894](https://github.com/meaningfy-ws/skillery/pull/894) |

## 3. How it was done

A written plan came first, with trials of the site builder and the import checker before any code.
Each task was built test-first. Each stage had its own checks and pull request, and the last one had
a review of the whole piece of work, followed by one round of fixes.

## 4. Decisions to vet

You confirmed the four rules that must always hold, and that the import rules also allow what a
planned component will need. The rest below were taken without you. "Keep" is the recommendation for
every one.

| Decision | Consequence | Recommendation |
|---|---|---|
| The list of seven questions was chosen by the planner; you moved the work here without naming them. | A question you wanted may be missing. | Keep; ask for more as they arise. |
| **D-20** (delivery decision 20): the "which components depend on which" question no longer follows a chain through a component that is only drafted or planned. | A chain of three or more steps is left out when another route between the same two parts goes through an unbuilt one. It can list too little, never too much. | Keep; change it only if a real project hits the gap. |
| **D-21** (delivery decision 21): three small review findings were not fixed: the architecture guide does not say that the first generation needs `OVERWRITE=1`, three text tests sit in the wrong test file, and one sentence of the archiving instructions does not say whose decision line is meant. | A first-time user meets the `OVERWRITE=1` hint only in the error message. | Keep; fix the guide the next time it is edited. |
| Several items handed to this work were left out: typed page headers, a check for facts stated in two places, a reading index, a list of pages owed, drawn diagrams and a trace check. | None of them exists yet; each needs a new piece of work. | Keep them out. |
| Draft components are ignored by the generated import rules. | A drafted package has no rule until it is planned. | Keep. |
| Use case files must not contain links, tables or hidden comments. | Those would show as raw text on the site. | Keep. |
| The publishing workflow of a new project now installs the site builder first. | Without it the use case pages would never be published. | Keep. |
| A new import between components fails the check until the component's row records it; a planned row merged early already allows the import for everyone. | The check is briefly stricter or looser than the finished design. | Keep. |
| Small corrections to the plan during the build (delivery decisions 12 to 19), including rejected minor findings. | No change to behaviour you asked for. | Keep. |

## 5. Demo and assessment

Run on 2026-12-23 on a freshly created product project, using invented sample names. The project's package
runner was replaced by a stand-in that uses this repository's installed tools.

| What was run | What was seen | Result |
|---|---|---|
| Site build with a use case table naming two files | Build succeeded; two pages, one for each file | pass |
| Import check on a correct two-component project | 6 rules kept, 0 broken | pass |
| An import the table forbids | Failed: `shop.orders is not allowed to import shop.billing` | pass |
| A module that no component claims | Failed: `shop.stray` not listed | pass |
| Table changed, rules not regenerated | Failed: `.importlinter: stale; run make architecture-derive` | pass |
| Generated rules edited by hand | Failed with the same "stale" line | pass |
| Project restored | Check passed again | pass |
| "Which decision does no driver shape?" (a driver is a reason behind a decision), with one such decision added | Answered with exactly that decision, ADR-0002 (architecture decision record 2) | pass |

## 6. Measurements

| Criterion | Before | Target | Measured | Verdict |
|---|---|---|---|---|
| (a) use case files named in the table that have a page | 0 | every file | 2 of 2 in the demo; the automated site test on the sample project passes | **pass** |
| (b) wrong states that fail the architecture check with the cause named, while a correct project passes | 0 of 4 | 4 of 4 | 4 of 4, correct project passes | **pass** |
| (c) questions returning exactly what was seeded | 0 of 7 | 7 of 7 | 7 of 7 by the automated tests; one also run in the demo | **pass** |

For (c), "exactly" holds on the seeded cases; the gap under D-20 above is not one of them.

Checks: the full local validation passed (4767 tests passed, 28 skipped, 22 marked as expected to
fail), and so did the specification check. The site, generator and query tests, run with the real
site builder, gave 119 passed and none skipped. The import checker was version 2.16, as planned.
The records tool (LinkML) on this machine was 1.11.1, not the 1.12.1 the plan names.

## 7. Left open

- The publishing workflow has not been run in a real project; the site was built locally.
- The gap in the dependency question (D-20) and the three unfixed findings (D-21).
- The items left out, listed in section 4.
- Whether user documentation pages are owed is decided when you accept, before archiving.

## 8. Your answer

Reply `accept generated-views` or `reject generated-views: <what is wrong>`.
