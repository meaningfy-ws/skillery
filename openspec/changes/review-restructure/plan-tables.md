# PLAN tables: review-restructure

Reference tables of [`design.md`](design.md), part of the PLAN. The decisions are in `design.md`;
this file holds only their rows.

## T-1: Files per stage

| Stage | Files |
|---|---|
| 1 | `skills/session-retrospective/scripts/epic_report.py`, `session_digest.py` (`RESULT_RE` only), `SKILL.md` (*Review cost*); `tests/test_session_retrospective.py`; `skills/epic-delivery/references/team-and-briefs.md` (the result-line block: `critical=`, `role=late`, evidence files) |
| 2 | `skills/epic-delivery/assets/workflows/epic-delivery.workflow.json` (`reviews`, the `apply` criteria); `mods/navigator/types.d.ts`, `io.ts` (`smallAdded`), `lib/state.ts` (the `PlanRead` signal and state), `register.tsx` (the caller, as `workflow-engine` leaves it), `lib/workflow.ts`, `lib/dispatch.ts` and their tests; `skills/epic-delivery/SKILL.md` (*Review sets*); `references/stage-loop.md` (Prepare: tester condition, security-surface line, small-stage count; floor, one fix pass, the LARGE example); `references/team-and-briefs.md` (line 17: lens-to-role rule; line 57: one result line per lens; tester brief with the security checklist; epic-end input); `skills/meaningfy-code-review/SKILL.md`; `agents/code-reviewer.md`; `skills/stage-check/SKILL.md` (*Read* adds the PR body; the security-surface and late-line items); `tests/features/review-sets.feature`, `review-report-cap.feature`, `epic-delivery.feature`, `agents/code-reviewer.feature`, `agents/checker.feature`; lens mentions only: `skills/test-strategy/references/architecture.md`, `software.md`, `documentation.md`, `inventory.md`, `use-cases/UC-W18-programming-team-lead.md`, `skills/writing-antipatterns/references/inversion-matrix.md`, `README.md`, `docs/development/README.md`, `workflows.md`, `docs/environment/navigator.md` (with the `head-runs` example); `tests/trigger_probes.yaml` |
| Close | `evidence/review-cost.md`, `evidence/acceptance.md` of this change |

Every stage also: `CHANGELOG.md`, `make bundles`, `make skill-inventory`. Each stage runs `git grep`
for the files above again at its start: a sibling may have moved a line. `supply-chain.md`'s
"SLSA L2" is a level and stays.

## T-2: Tests written, moved or rewritten

| Test | Lane that runs it | What it proves after the change |
|---|---|---|
| `tests/test_session_retrospective.py` (*Review cost*) | `make test`, CI | from a fixture digest: `review-cost.tsv` rows per epic, stage, role, lens; tokens and cost from the worker's agent; `critical` read as accepted when absent; the `risk` column from a `risk=recorded` mark; recall per lens; `RECALL MISS` for a late `design` Critical, none for a late `security` one; an evidence line counted without a transcript twin and dropped with one, a fenced one ignored, an archived folder's date prefix stripped; old `lens=L1+L2` lines reported as `security` and `correctness`; `role=late` lines parsed by `session_digest.py`, two with equal counts and different sources kept apart; `SKIP MISS` for a late Critical in a skipped stage; a missing evidence file exits 2 naming it |
| `mods/navigator/lib/workflow.test.ts` (review sets as data) | `make mods`, CI | the new sets; `epic_end` accepted, a malformed one reported; an old id reported with the D-4 map; `small_stage` with 0 reviewers and `exclude` accepted, absent `exclude` accepted, a non-list `exclude` or an entry not matching `^[^/]+/$` reported; `LENSES` equals the ids of `meaningfy-code-review`'s table (INV-1) |
| `mods/navigator/io.test.ts` or the plan-signal test beside it | `make mods`, CI | the small-stage count leaves out lines under the listed folders and keeps Markdown elsewhere: 1,044 lines in `skills/x/SKILL.md` count 1,044; 300 lines in `tests/` count 0; 2,500 lines count 2,500, uncapped; a binary file counts 0; plan drift still reads the capped diff |
| `mods/navigator/lib/dispatch.test.ts`, `lean.test.ts` (quota, over-spawn) | `make mods`, CI | ceiling 1 at TINY and SMALL, 2 at every stage from MEDIUM up (RISK-11), 3 on a risk from LARGE; the small-stage allowance shows 0 reviewers from `smallAdded`; the old `small_stage` cases move to a fixture |
| `mods/navigator/lib/epic-delivery-adversarial.test.ts` (set counts) | `make mods`, CI | the same cases on the new counts |
| `tests/features/agents/code-reviewer.feature` | feature lint in `make validate` | three lenses, accepted groups, refusal text, the D-4 answer to an old id, the deep review as three runs, a five-lens request refused, the cap |
| `tests/features/agents/checker.feature` | feature lint in `make validate` | a wrong security-surface line, a "yes" with no tester line and a late Critical with no line are unmet items |
| `tests/features/epic-delivery.feature` (*Challenge and check scale…*) | feature lint in `make validate` | the rows of T-4, the small-stage skip and its count, the tester on a security surface; the stale five-lens MEDIUM row goes |
| `tests/trigger_probes.yaml` (the two review probes) | `make test`, CI | same triggers, new wording |

No test is removed without a replacement in this table.

## T-3: Proof of the scenarios

All feature files are in `tests/features/`. A scenario proven by hand carries the `@manual` tag
(`bdd-gherkin`). The developer signs them off at the gate.

| No. | Proof | How it is proven | Task |
|---|---|---|---|
| 1 | `review-sets.feature`: three lenses, the small-stage skip with Markdown counted, the scoped epic end, the tester on a security surface, the D-4 answer | navigator tests for the sets and the count; the reviewer's and the lead's answers by hand | 2.2, 2.9 |
| 2 | `review-report-cap.feature` | by hand, one review of a diff with planted findings | 2.9 |
| 3 | `agents/checker.feature`, the security-surface line | by hand, one checker run on a PR whose line says "no" on a parser change | 2.9 |
| 4 | the review-cost record, recall and `RECALL MISS` | `tests/test_session_retrospective.py`; the first real record is this EPIC's own (task 3.1) | 1.2, 3.1 |

## T-4: The review sets

`reviews` in `epic-delivery.workflow.json` (D-3). `ux`, `check` and `checker` do not change;
`tester` keeps its text, its condition in `stage-loop.md` gains the security surface (DEC-6).
`challenge` says the sets in words: the small-stage skip, the scoped epic end, security with the
tester, and the deep review.

| Appetite | `reviewers`, `lenses` | `small_stage` | `epic_end` | `risk_reviewers` |
|---|---|---|---|---|
| TINY, SMALL | 1, `["correctness","design"]` | none | none | none |
| MEDIUM | 1, `["correctness","design"]` | none | `[["correctness"],["design"]]` | none |
| LARGE, VERY LARGE, HUGE | 1, `["correctness","design"]` | `{max_added_lines: 150, reviewers: 0, lenses: [], exclude: ["tests/","docs/"]}` | the same | 3 (`correctness`, `design`, `security`) |

`matrix` and `skills/guardrails/assets/role-inventory.json` do not change: model roles are keyed on
roles (D-3).

## T-5: Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Add the epic-end set on top of the last stage's run | run it in its place | pays twice for the same lenses |
| Feed the epic end the whole EPIC's diff | the scoped input of DEC-5 | re-reads code a stage run already passed |
| Skip a small stage's review and its checker | skip the review only | the four-eyes pass is the checker |
| Leave Markdown out of the count | count every file outside `exclude` | a skill stage of 1,044 lines counted 15 (DEC-4) |
| Write the counted folders in the skill text | point to `small_stage.exclude` | the navigator and the lead must count alike (D-2) |
| Rename every `L[1-5]` match | rename lens mentions; list each kept level in the PR body | `architecture`'s and `test-strategy`'s levels are not lenses |
| Rename lens keys in the model matrix | keep it keyed on roles | the matrix has no lens keys |
| Count a Critical twice, from the PR body and from an evidence file | an evidence line counts only without a transcript twin (D-5) | inflates recall |
| Put finding text in `evidence/review-cost.md` | counts only | the digest's private-text rule |
| Change the default to two runs inside the EPIC that saw a miss | a `D-n` for that EPIC's stages; a later EPIC reads the records (D-6) | a default changes for every repository |

## T-6: Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The last build stage was not known in advance | the EPIC stops early | run the epic-end set before the demo (spec) |
| The epic-end input is too large for one run | the reviewer names files it did not read | split that run by folder, record a `D-n` |
| An old navigator reads a file with `epic_end` or `exclude` | file reported invalid | both ship in one release; stage 2's PR changes both |
| A repository's workflow override still names L1 to L5 | the navigator reports it invalid, with the D-4 map | the repository renames; nothing runs on old ids |
| A brief to `code-reviewer` names L1 to L5 | the agent's contract | it answers with the D-4 map and the accepted groups |
| `small_stage.exclude` is not a list, or an entry is not one top-level folder ending in `/` | `reviewError` | file reported invalid; absent or empty means every line counts |
| A small stage's count is disputed (generated code, a moved file) | the lead's count in the PR body | the checker may ask for the run; one run, recorded as a `D-n` |
| The navigator's allowance and the lead's count differ (another base branch) | the band shows a skip the PR body does not, or the reverse | the lead's count in the PR body rules; the navigator only shows (D-2) |
| A tester or CI Critical is accepted after the checker ran | the checker cannot see it | the lead writes the `role=late` line when accepting; task 3.1 reads all lines at the archive |
| A late Critical falls in a stage whose review was skipped | `SKIP MISS` | the lead records a `D-n`: no small-stage skip for the remaining stages (D-6) |
| "security surface: no" is wrong | the checker tests the line against the diff | unmet item; the tester runs before the merge |
| "security surface: yes" with no tester result line | the checker | unmet item; the tester runs before the merge |
| A late Critical is accepted but no `role=late` line is written | the checker reads the Results block against the accepted findings it saw | unmet item; the lead adds the line |
| An evidence line and a PR-body line describe the same round | same epic, stage, role, lens and, for `late`, source | the transcript round wins; the evidence line is dropped |
| An evidence file named on the command line is missing | the script | exit 2 naming the file; nothing written |
| A worker round has no matching agent record | no agent id on the line's event | tokens and cost `-`, the row kept, counted in the report's warnings |
| Recall with no Critical at all | denominator 0 | recall `-`, not 100 % |
| `critical=` above `accepted=` | the script | the row is kept with `critical` capped at `accepted`, counted in the warnings |
| A late Critical in a region a combined run covered | `RECALL MISS` | the lead records a `D-n` for the EPIC's remaining stages (D-6) |

## T-7: Risks

| Risk | Likelihood, impact | Handling |
|---|---|---|
| RISK-1 the lighter set misses a defect; a security flaw may sit on `develop` until the epic end | medium, high | the tester attacks every security surface at its own stage; the checker checks the line; deep review on a recorded risk; DEC-8 record |
| RISK-2 one `design` run loses focus over three former regions | medium, medium | it reports per catalogue id; the deep review keeps `design` alone; recall per lens shows it |
| RISK-3 a diff-driven run misses what the walk caught | medium, medium | static checks skip the mechanical entries; recall per lens; the investigation's baseline |
| RISK-4 a skipped small stage hides a defect until the epic end | low, medium | the checker still runs; the epic end reads skipped stages in full; Markdown now counts |
| RISK-5 other repositories break on the renamed ids | medium, low | BREAKING line with the map; the navigator names the map in its error |
| RISK-6 the cap hides a real Warning | medium, low | the count of left-out Warnings; the follow-up issue; the lift |
| RISK-7 late Criticals go unrecorded, so recall reads too high | medium, medium | the checker's item on the Results block; `after-merge` finds before the archive only, stated in the record |
| RISK-8 at TINY and SMALL a security surface gets neither the tester nor a `security` run | low, high | accepted, as `delivery-economy` decided; the standalone review adds `security` on a named surface; the record shows it |
| RISK-9 a sibling edits the same lines: `flow-delivery` `stage-loop.md`, `evidence-scope` `stage-check` and `epic-delivery` | high, low | whichever lands second rebases; tasks 1.1 and 2.1 re-read the files |
| RISK-10 this EPIC is reviewed under the old sets, since the new text lands with stage 2 | certain, low | accepted; its old-id rounds are reported in the new ids (D-5), and stage 2's record is still read as the first measure (task 3.1) |
| RISK-11 the navigator's ceiling is 2 at every stage from MEDIUM up, so a second reviewer at a middle stage is not flagged as over-spawn | high, low | accepted, as `delivery-economy` RISK-14; the checker sees the PR's Results block and the record counts the runs |

## T-8: Reviewer runs, worked example

A LARGE EPIC of three build stages, no risk; stage 1 parses uploads (a security surface), stage 2
adds 90 lines of code and 400 of tests. Today 2 + 2 + 2 = 6 reviewer runs, each walking its whole
region. New: 1 + 0 + 2 = 3, plus the tester on stage 1 with the security checklist. The two
epic-end runs read stage 3's own diff, stage 2's full diff (skipped) and the files listed by at
least two of the three PRs. Had stage 2 added 900 lines of skill Markdown instead, it would count
900 and get its run: 1 + 1 + 2 = 4. One MEDIUM stage: 2 against 2 over the whole diff; only the
procedure and the cap save.
