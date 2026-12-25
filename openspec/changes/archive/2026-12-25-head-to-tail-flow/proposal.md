# EPIC: A development flow that holds from head to tail

**Parents:** seed `inputs/seeds/2026-12-24-owner-words.md`; `development-styles` DEC-1, DEC-4, DEC-10, DEC-11
**Starts after:** `prototype-first-workflow` archived, `low-code-realisation` archived

## Why

The owner wants to build a whole application smoothly, from a first story to running software, with
the architecture kept current, clean docs and short feedback, and without repeated steps. The
catalogue now has three development styles, but each EPIC so far proved its own part. No run has gone
from a story through a promotion to a built product.

Reading the skills shows likely breaks, none of them recorded yet (`inputs/analysis-check.md`):

- after a promotion, no rule says which engineered phases discovery has already done;
- the drafted driver rows may stay `draft`, which a PLAN may not cite;
- the platform phases name no owner of the architecture records.

## Appetite

LARGE: one measured walk before and after, and fixes in several skills that already own the steps.

## Kind

general: a change to the method and its assets.

## Solution outline

- One small application is walked from a story to a running product, on one pinned `develop` commit
  that holds both predecessor EPICs. Every break is written down: work repeated, a question asked
  twice, an unclear next step, a record that no longer matches.
- Each recorded break is fixed in the skill that owns the step.
- After the fixes, the person's story carries through the promotion into shaping and build without
  being told again, and the architecture records match what is built after each delivered change.
- The same walk runs again and is compared with the first.

## Success measure

Inputs: one invented application with fixed answers, committed before the first walk. Baseline: the
walk on the pinned commit (DEC-9). Measured: questions that ask again
for something already told, elapsed time, operations (agent tool calls plus the person's messages and
approvals), approved needs, use cases and screens that a promotion neither carries into the EPIC nor
lists as left out, and architecture records that do not match the built product, in either direction.
Passed when repeated questions, lost items and mismatches are none and time and operations are not
higher than the baseline. Not used to reach
it: a case or answers changed after the baseline, or help beyond the skills.

## Demo

The owner tells the story of a small application once, promotes its prototype, and sees it shaped,
built and running without being asked for the same thing again, with the architecture page showing
what was built.

## Key decisions

- **DEC-1** This is one EPIC that records breaks first and fixes only those. Because: no failure is recorded yet. So: the baseline walk is the first task, and with no break the EPIC closes with no change. Not: an initiative planned now; its EPICs would rest on guesses.
- **DEC-2** One walk proves the flow: `prototype-first` through the promotion to a running product. Because: its second half is the `engineered` path. So: `low-code` breaks come from the trial of `low-code-realisation`, not from a second walk.
- **DEC-3** A practice moves from one style to another only where a recorded failure asks for it. Because: the owner's minimum-necessary rule. So: the candidates of `inputs/qa.md` Q3 with no failure are listed at close as not done.
- **DEC-4** Architecture records are current after each delivered change, through the statuses of `living-specification`. Because: the owner asked for incremental upkeep. So: no second record method and no new document.
- **DEC-5** Speed is measured as elapsed time and operations, as `low-code-realisation` measures them. Because: two measures of one thing drift. So: the walk cites that definition.
- **DEC-6** Each fix lands in the skill that owns the step; no new skill or agent. Because: a fact has one home.
- **DEC-7** Three facts stay true along the flow (`inputs/qa.md` Q6): nothing already told is asked again (INV-1), a promotion loses no approved need, use case or screen without listing it (INV-2), and the architecture records match what is built after each delivered change (INV-3). Because: the owner accepted them. So: the PLAN states each as an invariant with a test.
- **DEC-8** A fix that raises the number of operations on the walk is reworked or dropped, and the trial application stays at one data set, a list and a detail screen. Because: a fix must not slow the flow (RISK-3), and the walk must not cost more than the fixes (RISK-1). So: the second walk judges each fix.
- **DEC-9** The baseline walk runs on one `develop` commit, pinned after both predecessors are archived and before any change of this EPIC to a skill, with the bundles installed from it; the commit is recorded in the evidence. Because: the next release comes only after this EPIC, in the owner's words "not yet for a new release, lets wait for head to tail epic first, then release". So: no release is a precondition. Not: a released baseline; the EPIC and the release would wait for each other.

## Rabbit-holes

- **"Pleasant" has no measure of its own.** Repeated questions and unclear next steps stand in for it.
- **One walk is not proof for every application.** It proves the joins between phases.
- **What the predecessors leave.** Their skills are read at the start of delivery, not assumed here.
- **The size of the fixes is unknown until the walk.** If they outgrow `LARGE`, the EPIC is re-shaped.

## No-gos

- No hosting or backups of the platforms, no live data migration, no hand-over of a low-code part to a second repository.
- No engineered realisation running unattended beneath a business user's session.
- No new development style, prototype medium or platform.
- No new skill, agent, record class or document kind.
- No change to a gate's approvals or to the assurance tiers.
- No fix for a break that was not recorded.

---

## What Changes

As delivered (PRs #992, #998, #1001, #1002, #1008):

- Four recorded walks: the baseline, and three after fixes (DEC-1, DEC-2, D-32, D-39).
- Fixes in `product-discovery`, `epic-planning` and `architecture`, and in the architecture page template of `project-setup` (DEC-6). `development-style` and `platform-realisation` needed none: no break was recorded there.
- Not reached: the success measure. `deviations.md` says what is missing and why.

## Capabilities

### New Capabilities

### Modified Capabilities
- `development-styles`: engineered realisation starts from what is recorded or told, a waiting message asks only what is new, and records are current after each delivered change.

## Impact

- Edited files both predecessors edit, so delivery started after them.
- People are asked less again in discovery and shaping; the known limits are on the `meaningfy-building` pages (`evidence/docs-owed.md`).
