---
name: epic-portfolio-review
description: 'Review all open EPICs of a spine repo together against a facts report, group them into clusters, and apply the owner decision on merges and deferrals. Trigger on "review all the open EPICs", "find overlaps and stale status". Not one EPIC (epic-planning), not archiving (spec-stewardship).'
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: methodology
  stage: shape
  maturity: stable
---

# EPIC Portfolio Review

Open EPICs drift: a header says "not yet gated" over a passed gate, delivered code sits in an EPIC
the roadmap calls shaped, a proposal waits on changes archived days ago. A review that reads
proposals first inherits every wrong status line. This skill reviews **all open EPICs together**,
starting from facts that no status text can contradict, and ends at the owner's applied decision.

## Quick Start

"Review all the open EPICs for overlaps and stale status."

1. **Facts.** Run `python skills/epic-portfolio-review/scripts/portfolio_facts.py --repo .` before
   reading any proposal. It prints the changes and the flags (PF-1 to PF-8), each with a file and
   line or a commit, and lists every check it skipped with the reason. `--json` holds all rows.
2. **Diagnose.** Read what the report names. Group the EPICs into clusters; name each overlap by its
   kind. Read [`references/overlap-taxonomy.md`](references/overlap-taxonomy.md) when you name an
   overlap: it adds the nine kinds, how each is found and how it is resolved.
3. **Decide.** One round with the owner: per cluster the main EPIC, what it absorbs, what is deferred;
   the status corrections.
4. **Apply.** Corrections, deferral notes, roadmap moves, one hand-over note per cluster. The review
   ends here.

## The phases

| Phase | Does | Leaves |
|---|---|---|
| Facts | Runs the script, reads the report, no proposal yet | The report |
| Diagnose | Clusters the EPICs the report lists; names each overlap | One line per cluster |
| Decide | One owner round, options and a recommendation per cluster | The owner's words and date |
| Apply | Status corrections, deferral notes, roadmap moves, hand-over notes | Files in the spine |

**Fan-out (a branch of apply).** Only when the owner asks for subagents: per cluster a shaping
subagent re-shapes the main EPIC, then, after its report, a fresh planning subagent plans it. Each
owns its cluster's folders only and commits nothing. The lead keeps `openspec/roadmap.yaml` and
`CHANGELOG.md`, renames ids across folders after the owner subagent finished, runs `make roadmap` and
`make validate`, and advises the one commit. Without that request, each re-shape is its own shaping
session. Read [`assets/templates/cluster-brief.md`](assets/templates/cluster-brief.md) when you
brief a cluster subagent: it adds the fields every brief carries.

## Rules

- **A merge is a cut, not a union.** The main EPIC absorbs only what reads its contract and fits its
  appetite.
- **A merge, a deferral or a re-shape is the owner's decision**, recorded with date and words. Status
  corrections are applied and listed. With the owner away, a merge is recorded and not applied.
- **The deferral note** reads "DEFERRED <date> by owner decision: merged into <main>; what moved,
  what stays, what resumes it"; its todos go in the deferred EPIC's `tasks.md`. Read
  [`assets/templates/deferral-note.md`](assets/templates/deferral-note.md) when you defer an EPIC:
  it adds the decision line and the todos.
- **A re-shape cites DEC and task ids**, never line numbers.
- **The script never writes**, and the report is the arbiter of status: where a header and a fact
  differ, the fact wins and the owner reads both.
- The record of each cluster goes into its main EPIC's `inputs/`; housekeeping becomes roadmap
  tickets or archive requests to `spec-stewardship`. Read
  [`assets/templates/cluster-record.md`](assets/templates/cluster-record.md) when you record a
  cluster: it adds the fields and one decision row per move.

## Boundary & Related Skills

**Owns:** the review of all open EPICs together: the facts report, the clusters, the owner round and
the applied decision.

**Delegates:** shaping one EPIC and deriving its PLAN → `epic-planning`; archiving and grooming the
living specs → `spec-stewardship`; the PLAN gate → `clarity-gate`; delivery → `epic-delivery`.

**Related:** `epic-planning`, `spec-stewardship`, `epic-delivery`, `clarity-gate`.
