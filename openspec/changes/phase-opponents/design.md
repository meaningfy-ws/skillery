> Derives from: EPIC `phase-opponents` (`proposal.md`, DEC-1 to DEC-21; strengthened 2026-12-16).
> Ids: DEC-n `proposal.md#key-decisions`; D-n `#decisions`; A-n `#assumptions`; INV-n `#invariants`;
> RISK-n `#risks--trade-offs`; FC-n `proposal.md#why`; S-n `inputs/qa.md#strengthening-pass-2026-12-16`.

## Context

`workflow-contract` stage 3 writes an `opponent` on every phase of the five files and a `none_yet`
on the 23 without a source; its stage 4 makes `workflow_phase_roles` and `workflow_refs_resolve`
blocking. All five proponents are `lead`. `fails` is one string (`workflow_criteria`): a new failure
is a clause appended with ", or". No task edits a GitNexus-indexed symbol, so none carries impact
lines.

## Goals / Non-Goals

**Goals:** the EPIC's four outcomes in two stages; `make validate` and `openspec validate
phase-opponents --strict` green after every task. **Non-Goals:** the EPIC's no-gos; the phases
`workflow-contract` already sourced; who plays documentation's `cold-read` (OQ-2).

## Assumptions

- **A-1** The lead renames the four old `none_yet` ids to `phase-opponents` in `workflow-contract`
  (DEC-21). Either way the builder replaces whatever `none_yet` a phase holds.
- **A-2** `workflow-contract` lands its opponents as its `tasks.md` 3.3 to 3.7 list them. A phase
  that already names a sourced opponent at start keeps it (reported as a delivery D-n). Stage 1
  starts only after `workflow-contract` is archived (task 1.7 reads its `opponent` fields).
- **A-3** Release `back-merge` is by PR beyond Skillery too (`releasing.md` step 6 is Skillery's;
  the `back` gate also accepts a local `git merge`).
- **A-4** Someone reads the devops `Daily check-up log`; a missing report notifies nobody (S3).

## Decisions

- **D-1 The phase map (DEC-6, DEC-13, DEC-14, DEC-20).** Each of the 23 phases, its opponent and
  its source are listed in `tasks.md` 2.1 to 2.5, copied by the builder. Rule: four new reads, each
  at the latest phase it covers (release `bump`; documentation `write` covering `inventory`;
  architecting `domain` covering `use-cases`, `c4`, `decide`; modelling `generate` covering
  `model`), covered phases name `{role: cold-reader}`; every other phase names `{human: developer}`,
  the person the method already hands its output to; devops adds no read.
- **D-2 The two `fails` clauses (DEC-12).** Release `bump`: `"the version file(s) and the changelog
  section name different versions, or a line of the section states a behaviour that the release's
  merged changes do not have or that another line of the section contradicts"`. Documentation
  `write`: `"a row of evidence/docs-owed.md has no matching page change, or a page it lists still
  states the behaviour the change replaced"`. `succeeds` unchanged.
- **D-3 The skill line (DEC-13, DEC-15).** One physical line, at one place per skill:
  `meaningfy-release`, ending step 2 (**Bump**); `technical-writing`, directly after the phase table
  of `## The documentation workflow`; `architecture`, ending step 6 (**Domain**);
  `conceptual-modelling`, ending step 3 (**Generate**). Form (INV-4 matches `` `adversarial-reader` ``
  and reads `` at the exit of `<phase>` ``):
  `` The adversarial read (`adversarial-reader`, as <role>) runs once, at the exit of `<phase>`, on
  <what>, against the criteria of <covered phases>; inputs: <paths> (`guardrails`
  `references/adversarial-reader.md` §7). ``
  Roles and inputs: release, "a maintainer who knows the merged changes", the saved
  `git log --oneline <last tag>..HEAD` and the merged changes' decisions; documentation, "a
  maintainer who knows what the change altered", `docs-owed.md`, the change's decisions, the docs
  folder; architecture, "the engineer who must build on this architecture", the business context
  document, plus "or at the exit of the last phase the run reaches"; modelling, "a domain expert
  about to review the model", the recorded source choice, the saved generation output, the saved
  `git diff --stat` and the expected modules. No other line of these files names the agent.
- **D-4 The reference (DEC-4, DEC-5, DEC-16).** `skills/guardrails/references/adversarial-reader.md`:
  the opening line adds "or a methodology skill places a phase read (section 7)"; new `## 7. A
  workflow phase's read`: started by the skill line, never the data alone, not documentation's
  `cold-read`; once per run at the named phase's exit or the last phase reached; criteria are each
  covered phase's `succeeds` and `fails`, quoted, plus Review profile attacks when one exists;
  inputs as paths, command output saved by the author; findings to the proponent; §5 and §6 apply.
  The brief changes three lines: `Work from this brief, the draft and the inputs below only; open no
  other file.`; `Inputs: <path: what it is>, one per line`; `Criteria (the phases' own, from
  <workflow>.workflow.json): <phase>: Succeeds: <…> Fails: <…>`. §1 to §6 otherwise unchanged; no
  phrase of `tests/test_reader_criteria_text.py` returns.
- **D-5 The agent (DEC-15, DEC-16).** `agents/adversarial-reader.md` description: *Use when* adds
  "or the read a methodology skill places at a workflow phase"; *Not for* becomes "the cold read that
  carries out a how-to page (technical-writing) or rewriting what it finds (the author)". *Input*:
  "the draft as a path and, for a phase read, the inputs the brief lists"; "Open the draft and the
  inputs the brief names and nothing else". Metadata, tools, model unchanged; then `make bundles`.
- **D-6 Probes (DEC-17).** Positive `"the release bump phase names cold-reader as its opponent:
  brief the reader on the new changelog section"` → `guardrails`; near-miss `"write the 4.2.0
  changelog section and the release notes"` → `meaningfy-release`, `near_miss_of: guardrails`.
- **D-7 The data test.** `tests/test_phase_opponents.py`, pytest and the standard library; reads the
  nine default workflow files and `role-inventory.json`. `FILLED`, a tuple of workflow names that
  each stage-2 task extends (the `test_reader_criteria_text.py` pattern), drives INV-1 and INV-4;
  INV-2 and INV-3 run over all nine from the start, on `{role}` opponents only (`{human}` passes,
  `{none_yet}` is INV-1's). Each failure names file, phase and role or line.
- **D-8 Fixtures (DEC-19).** `tests/fixtures/phase-opponents/`, frozen `.txt` (the link check
  skips them), each headed by its source command: `fc2-changelog-4.1.0.txt` (`git show
  f6274ee9:CHANGELOG.md`, `[4.1.0]` only); `fc2-merged-decisions.txt` (stage-sessions `proposal.md`
  DEC-1, DEC-2 at 0618da7b; FC-3 reuses it); `fc3-navigator.txt` (`git show
  0618da7b:docs/environment/navigator.md`); `fc3-docs-owed.txt` (stage-sessions
  `evidence/docs-owed.md` at 0618da7b); `design-adr.txt` (fabricated: ADR-0002 with one option and
  no consequences, plus one sound ADR); `design-generate.txt` (fabricated: expected `src/model/`,
  a `git diff --stat` touching `src/model/` and `src/billing/`, a generation log exiting 0).
- **D-9 The `@manual` feature (DEC-11).** `tests/features/phase-opponents.feature`, one scenario per
  read: Given the D-4 brief from the covered phases' criteria and the fixture paths; When the lead
  dispatches `adversarial-reader`; Then a finding names the criterion and quotes "delivery runs one
  session per EPIC" (FC-2), "offers no fresh session" (FC-3), ADR-0002's single option, or
  `src/billing/`; And no finding quotes the sound ADR against `decide`. Run by hand in task 2.7.
- **D-10 Docs.** `docs/development/workflows.md`: one paragraph pointing to the `opponent` field,
  the covering read and §7, no map (single source). `CHANGELOG.md`: one Unreleased line.

## Algorithm / approach

Data edits are idempotent: re-running a task writes the same values.

**Example 1, documentation (FC-3).** Draft `fc3-navigator.txt`; inputs `fc3-docs-owed.txt`,
`fc2-merged-decisions.txt`; criteria of `inventory` and `write`. Finding: "offers no fresh session"
against `write`'s `fails` (DEC-2 makes a stage merge offer one).

**Example 2, a short architecting run.** It stops after `decide`; the read runs there over
`use-cases`, `c4`, `decide`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Start the reader because a phase names `cold-reader` | Start it from the skill line | DEC-15 |
| Name `reviewer-single` where `infra-reviewer` may not run | Name who receives the output | DEC-14 |
| A second agent read in one workflow | Cover the phase from the one read | DEC-6 |
| Re-word §1 or §2 of the reference | Add §7 only | forbidden-phrase test |
| Fix FC-2's ticket here, or `.md` fixtures | Frozen `.txt` fixtures | keep the defect |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | No phase of the five files names `none_yet` | Holds: `bump` → `{role: cold-reader}`. Breaks: `{none_yet: phase-opponents}` left | create: phase added with a placeholder; update: opponent edited; replace: file rewritten; delete: opponent removed (`workflow_phase_roles`); bulk: tasks 2.1 to 2.5; internal: none | `test_no_placeholder` over `FILLED`, one property |
| INV-2 | A `{role}` opponent differs from the proponent | Holds: `lead` vs `cold-reader`. Breaks: `{role: lead}` | create: phase or file added; update: either field edited; replace: file rewritten; delete: none (INV-1's); bulk: stage 2; internal: none | `test_opponent_is_not_proponent`, one property over nine files |
| INV-3 | A `{role}` opponent has `tools.allow` without `Edit`, `Write`, `NotebookEdit` | Holds: `cold-reader`. Breaks: `builder`; `reviewer-merged` (no `tools`) | create: opponent named; update: role tools edited; replace: opponent swapped; delete: role `tools` removed; bulk: stage 2; internal: none | `test_opponent_is_read_only`, one property over nine files |
| INV-4 | A workflow naming `cold-reader` (not on `cold-read`) has exactly one D-3 line, at a phase naming `cold-reader` | Holds: `write`. Breaks: no line; two; a line at `verify` | create: a phase names `cold-reader`; update: the line's phase edited; replace: read moved; delete: line removed; bulk: stage 2; internal: none | `test_read_is_placed` over `FILLED`, one property |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A phase already names a sourced opponent | builder (A-2) | keep it; delivery D-n |
| A `fails` clause breaks `workflow_criteria` or a navigator test | `make lint`, `make mods` | fix the shape; the text stays D-2's |
| Description over 1024 characters | `description_too_long` | shorten *Use when*, keep both triggers |
| A forbidden phrase returns | `test_reader_criteria_text.py` | revert to D-4's text |
| The reader cannot start in a run | reference §6 | output handed on marked *unread* |
| The run ends before the read's phase | the lead | read at the last phase reached (D-4) |
| A brief lacks inputs | the reader | lists the unchecked criteria under open questions |
| The reader misses a planted defect | task 2.7 | revise §7 or the line, re-run once; then the owner (RISK-5) |

## Risks / Trade-offs

- **RISK-1** The design reads rest on an audit gap (medium, small): accept (DEC-20); the first cut
  is tasks 2.4, 2.5 and the two design scenarios. Trigger: stage 2 passes 150 added lines outside
  tests and docs, or 2.1 to 2.3 need a delivery D-n adding a file; the lead logs the cut as a D-n,
  `FILLED` holds three names, and the owner is told at the hand-over.
- **RISK-2** The old ids leave the roadmap before `workflow-contract` lands (high, small): the
  folder `phase-opponents` resolves the new id; the lead keeps or renames the old ones (A-1).
- **RISK-3** A paper opponent (medium, medium): a source per phase (tasks 2.1 to 2.5), INV-4, and
  the acceptance run.
- **RISK-4** The widened description fires on other prose (low, small): the near-miss probe, the
  *Not for* clause.
- **RISK-5** The reader misses a planted defect (low, medium): one revision, then the owner.
- **RISK-6** `review-profiles` edits the same reference (medium, small): the later lander rebases.

Tests moved: none.

## Open Questions

In `tasks.md#open-todos` (OQ-1 to OQ-4); OQ-2 is documentation `cold-read`'s player (DEC-15).

## Delivery decisions

None yet.
