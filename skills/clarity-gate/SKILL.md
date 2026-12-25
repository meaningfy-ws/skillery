---
name: clarity-gate
description: "Quality gate for specifications before they drive implementation. Use to score a spec or EPIC against a checklist (it must reach 9/10). Trigger on 'score this spec', 'is this spec ready', 'run the clarity gate'."
license: Apache 2.0
metadata:
  purpose: software-development
  area: cross-cutting
  subject: generic
  type: practice
  stage: shape
  maturity: stable
---

# Clarity Gate

An *epistemic* check run **before** a specification (EPIC, design, requirements) drives code. The
mistake it corrects: passing a spec that *reads* fine but smuggles unstated assumptions, which
compound into defects downstream. The gate verifies that every claim is grounded, every assumption
visible, and every requirement specific enough to generate unambiguous output.

## Quick Start

A PLAN's `design.md` says "retry the upload a few times, then fail gracefully"; `tasks.md` says
"handle errors as usual".

1. Read the spec to be gated.
2. Apply the checklist. Item 1 (Actionable) and item 12 (References) fail: "a few", "gracefully"
   and "as usual" decide nothing. Read `references/clarity-gate-checklist.md` whenever you run the
   full gate: it adds the items (item 14 asks whether each part is necessary), the rows by
   appetite, the weighted 6-criterion rubric, the score reading and the failure-recovery table.
3. Score against the 6 criteria: actionability, specificity, consistency, structure,
   disambiguation, reference clarity. Result: 7/10.
4. Return the specific gaps: "a few → 3 retries, 2 s back-off"; "gracefully → which error, to whom";
   "as usual → name the error matrix row". The PLAN is revised and each gap is checked: 3 of 3
   closed, pass.

The spec must score **≥ 9/10** to proceed. Below 9: list the specific gaps, revise, then check the
gaps (*Scored once*). The one exception: a gap the developer explicitly accepts, recorded as a
decision (`epic-planning` says when that is offered; not checklist item 10's invariants clause).

## Rules

### Full vs. lightweight

- **Full gate (specs/EPICs):** the complete checklist + scoring; gate at ≥9/10.
  Used before an EPIC proceeds to implementation.
- **Lightweight check (routine docs):** actionable? current (not aspirational)? specific
  references (no vague "see elsewhere")? planned-vs-present clearly marked? single source
  (link, don't copy)? Use for docstrings, READMEs, summaries — no numeric score required.

### Scored once, then checked

A PLAN above `TINY` is scored once, by gate run 1. Everything after it is a check you run inline, with no new score:

- **Gap check**, once, after the revision that answers the run: read only the listed gaps and say of
  each whether it is closed. All closed is a pass; one still open is a fail and goes to the developer.
  When their answer is to fix it, check that gap again after the fix and log the new count.
- **Change check**, after a later revision of a gated PLAN: read only the changed parts against the
  checklist. A part with a gap is a fail, and that gap is handled as one still open after a gap check.
- **A large revision** gets a fresh gate run 1 of the whole PLAN instead, by the same reader. A revision is **large** when
  it adds, drops or changes a `DEC-` of `proposal.md`; the later runs of archived PLANs found new
  gaps after exactly such changes.

Each adds one line to `evidence/clarity-gate.md`. A fresh run takes the next `<n>`; a check repeats the
`<n>` and the score of the run it follows, because the roadmap reads the last line:

- run: `run <n>, <date>, <score>/10, pass|fail`
- gap check: `run <n>, <date>, gap check of <score>/10: <closed> of <listed> gaps closed, pass|fail`
- change check: `run <n>, <date>, change check of <score>/10: <sound> of <changed> parts sound, pass|fail`

When the developer accepts the open gaps, the last line stays `fail` and `Accepted gaps: <gap> (DEC-<n>)`
goes below it; the roadmap then reads the PLAN as gated.

**A `TINY` PLAN is not scored.** It gets one unscored pass over the checklist, inline, which also judges
what the EPIC readiness check judges (`epic-planning`): the kind, the success measure and the demo. An
item that does not hold is fixed and read again; all 14 and those three holding is a pass, and it
stands wherever a text asks for 9/10. Its line: `run 1, <date>, unscored: <held> of 14 items hold, pass|fail`;
a later change check writes `change check of unscored` in place of the score.

### Scoring honestly

- A 9/10 that hides one critical assumption is a failed gate, not a pass.
- A failed spec gets the *specific* missing items back, never a vague "needs work".
- Apply **MECE** as a completeness lens: roles, permissions, states, and edge cases should be
  **mutually exclusive** (no overlap) and **collectively exhaustive** (no gaps). Overlaps hide
  conflicting rules; gaps are the unstated cases that become defects.

## Boundary & Related Skills

**Owns:** the readiness check for specs/docs — the checklist, the scoring, the ≥9/10 bar. It
measures spec readiness, not downstream correctness; tests and review remain.

**Does NOT own:** producing the spec (that is `epic-planning` + the external `stream-coding`
method), writing code (`cosmic-python`), or writing the docs themselves (`technical-writing`).
The gate *judges*; it does not author.

**Related:** `epic-planning` (produces the EPIC the gate scores), `bdd-gherkin` (authors the
design-phase `.feature` coverage the gate scores), `spec-stewardship` (lifecycle after gating),
`guardrails` (behaviour gate alongside this content gate), `stream-coding` (the doc-first method this
gate sits inside), `technical-writing` (applies the lightweight check).

Answers `VER, CLR` in `test-strategy`'s matrix (`references/documentation.md`, `references/shaping.md`).
