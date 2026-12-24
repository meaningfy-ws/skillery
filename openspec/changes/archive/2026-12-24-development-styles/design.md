> Derives from: the EPIC `development-styles` (`proposal.md`, DEC-1..DEC-12)

## Records touched

The change's four spec deltas, rule P-0013, `tests/features/development-styles.feature`.

## Context

`scaffold.sh` copies tier data from the sibling skill `assurance-profile`; nothing records a lifecycle.

## Goals / Non-Goals

**Goals:** the deltas. **Non-Goals:** the No-gos.

## Decisions

### D-1 The record is `development-style.toml` at the repository root
Keys: `style`, and `[[gate]]` entries `outcome`, `to`, `date`, `decision` and, for `promote`,
`content_approved_by`, `promotion_approved_by` (non-empty; one person may hold both roles). The
first entry has outcome `setup`; `style` equals the last `to`. No file reads as `engineered`.
Because: every archetype can hold it. So: the scaffold writes it once. Not: a key in
`quality-profile.toml`, which doc-only and `--minimal` repositories lack.

### D-2 The new skill's facts are four TSV files in `skills/development-style/assets/`

| File | Columns | Content |
|---|---|---|
| `styles.tsv` | style, path, default_tier | `engineered`: `setup,engineered`, `standard`. `prototype-first`: `setup,discovery,fate`, `script`. `low-code`: `setup,discovery,platform,reassessment`, `script` |
| `phases.tsv` | block, n, phase, owner | the table below; `owner` is one skill name or `planned` |
| `questions.tsv` | n, question, style_if_yes, rank | DEC-6's three: live → `prototype-first`, rank 2; learn → `prototype-first`, 2; platform → `low-code`, 1. The yes of lowest rank wins; all no gives `engineered` |
| `gate.tsv` | style, outcome, style_after | `prototype-first`: `discard`, `drop` → itself, `promote` → `engineered`. `low-code`: `harden`, `hand-over`, `carry-on` → itself |

| Block | Phases → owner |
|---|---|
| setup | project setup → `project-setup` |
| discovery | story → `product-discovery`; use cases → `architecture`; model and examples → `conceptual-modelling`; screens → `product-discovery`; workflow prototype → planned |
| engineered | requirements and architecture → `architecture`; schema → `linkml-engineering`; shape and plan → `epic-planning`; build → `epic-delivery` |
| platform | platform setup → planned; build → planned; end-to-end checks → `ui-testing`; operation → planned |
| fate, reassessment | the gate → `development-style` |

Because: DEC-4. So: `low-code` hands a part over to a second repository (DEC-10).

### D-3 One flag, `--style <name>[:<decision-id>]`
Without it the scaffold keeps an existing record, else writes `engineered`. It exits 2, writing
nothing, on: an unknown style; a style other than the recorded one, where a repository with
`openspec/` or `quality-profile.toml` and no record counts as `engineered`; a `critical` tier with a
lighter style and no decision id. The record is never overwritten, `--force` included. `--minimal` writes it
only when `--style` is given. A lighter style adds the `AGENTS.md` line
`- **Development style:** <style> (development-style.toml) → **development-style**`; `engineered`
adds none. Because: DEC-3; `engineered` scaffolds as today, apart from
the record and its check. So: follow the `ASSURANCE_LINE` handling.

### D-4 Default tiers, and which assurance questions are asked
Without `--assurance` and without a profile, the tier is the style's `default_tier`. The interview
asks `engineered` all five assurance questions, as today; for a lighter style only those whose
`if_yes` is `critical`, and a yes proposes `engineered`. The Script tier's flag refusals apply.
Because: DEC-7, one choice; Standard's checks need code a lighter style does not keep. So: no
`standard` default for `low-code`.

### D-5 A stdlib check, `scripts/quality/check_style.py`, outside the tiers
It exits 0 silent, 1 with one `file: what: reason` line per finding, 2 when an input cannot be read.
It reads the record, `scripts/quality/style-gate.tsv` (a copy of `gate.tsv`), `quality-profile.toml`
and `AGENTS.md`. `check-all` has `check-style` as a prerequisite, both CI templates run it, and every
non-minimal scaffold installs it. Because: no tier may switch DEC-10 off, and no tier's level changes
(No-gos). So: no `tiers.tsv` row; `CHECKS` is untouched.

Findings: (a) unknown style, or `style` differs from the last `to`; (b) a first entry that is not
`setup`, or a later one without a decision id; (c) a transition absent from the gate table; (d)
`promote` missing an approval; (e) `critical` tier, lighter style, no decision id on the last entry;
(f) `AGENTS.md` names a style the record does not hold; (g) `prototype-first` with a live
`openspec/changes/<id>/tasks.md`; (h) a `.py`, `.ts`, `.tsx` or `.js` file outside `prototype/`
whose import resolves into the root `prototype/` (dot folders and `node_modules` skipped).

### D-6 `product-discovery` ends in the fate decision, in every style
After the records are approved, one question: `discard` (delete `prototype/`, keep the story),
`promote` or `drop` (delete `prototype/`, record why, no shaping). The answer goes to the change's
`evidence/decisions-log.md` with a `DEC-` id. Only `promote` sets rows to `planned`, commits the
prototype and writes the seed, whose new section `## Fate decision` holds the outcome, the decision
id, both approvals and the kept part of `prototype/` (or "none"). With an approval missing nothing is
promoted. A `prototype-first` repository also appends the gate entry, sets `style`, removes the
`AGENTS.md` style line, raises the profile's tier, re-runs the scaffold with `--skip-existing` and
applies its kept-file warnings. Because:
DEC-8, DEC-11, DEC-12. So: the question replaces "delete or keep".

### D-7 P-0013 keeps its `do` and states where it applies
`when: writing or changing a script or code in engineered realisation; a thrown-away prototype and
low-code platform configuration are exempt`. Because: DEC-9. So: `rules.py update`.

### D-8 The success measure is run by hand in fresh sessions
Three prompts, none naming a style, are committed before the skill, run on 5.1.0 and again after
stage 3; the low-code one says only what F-3 records. Because: the paid scenario runner adds nothing
to three reads. So: no `tests/scenarios/` entry.

## Algorithm / approach

Interview: identity → style → yes → archetype → assurance (D-4). Scaffold and check re-run safely.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Restate a phase's rules in the new skill | name the owner | DEC-8 |
| Improvise a planned phase | say no skill owns it, and stop | RISK-3 |
| Rewrite an old `[[gate]]` entry | append one | the record is the history |

Fewer rows: D-5, D-6 hold the rest.

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test (`tests/test_check_style.py`, else named) |
|---|---|---|---|---|---|---|
| INV-1 | A repository has one style, the last gate entry's `to` | state | one `style`; two keys, or a value no entry gave | create: scaffold; update: hand edit; replace: scaffold `--style` or `--force`; delete: record removed; bulk or import: none; internal: none | `check_style.py` | create: `test_style_is_recorded` (templates); update: `test_style_edited_without_entry`, `test_two_style_keys`; replace: `test_existing_record_not_overwritten` (templates); delete: `test_record_removed_agents_line_remains` |
| INV-2 | A style changes only by a gate entry with a decision id, a promotion with both approvals | history | `promote`, `DEC-4`, two names; one name | create: new entry; update: entry edited; replace: record rewritten; delete: entry removed, `style` kept; bulk or import: none; internal: none | `check_style.py` | create: `test_promotion_with_one_approval`, `test_transition_not_in_gate_table`; update: `test_entry_without_decision`; replace: `test_existing_record_not_overwritten` (templates); delete: `test_style_edited_without_entry` |
| INV-3 | No prototype code enters engineered realisation without a promotion | state | promoted, then planned; a PLAN under `prototype-first` | create: new PLAN or import; update: import added; replace: none; delete: none; bulk or import: files copied out of `prototype/` (import found, copy not: RISK-4); internal: none | `check_style.py` | create: `test_plan_before_fate_decision`; update: `test_import_from_prototype`; bulk: `test_import_from_prototype` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Unreadable input | D-5 | exit 2, one line |
| Refused `--style` | D-3 | exit 2, nothing written |
| `development-style` not installed beside `project-setup` | data file missing | exit 1 naming `meaningfy-building` |
| Build asked before the fate decision | `AGENTS.md` line, finding (g) | ask for it, build nothing |
| Kept `Makefile` without `check-style` | scaffold warning | name the line |

## Overlap with `architecture-as-docs` (PR 941)

The second to land rebases.

| Shared file | Stage here | There |
|---|---|---|
| `bundles.yaml`, `tests/ownership.yaml` | 1 | audience key, moved skill, paths |
| `project-setup`: `scaffold.sh`, `SKILL.md`, `interview.md`, `AGENTS.md.tmpl` | 2 | OpenSpec 2.4.2, command names, links |
| `assurance-profile`, `product-discovery` folders | 3 | nothing |
| `build-lifecycle.md`, `README.md`, `CHANGELOG.md` | 3 | the page moves to `docs/modules/ROOT/pages/practice/ai-coding/build-lifecycle.adoc` |
| the three modified specs | deltas | shortened, paths repointed |
| `roadmap.yaml`, generated files | all | regenerate, never hand-merge |

If it lands first: re-base the `MODIFIED` deltas, use the `.adoc` path, validate on the new pin and
write `/openspec-…` command names.

## Risks / Trade-offs

- **RISK-1..3** (`inputs/qa.md`, round 3): axes mitigated by D-4; dodging by the questions, the gate
  and D-5; early `low-code` accepted.
- **RISK-4** prototype code copied by hand is not detected (medium, medium): held by the fate
  decision and code review.
- **RISK-5** shared files with `architecture-as-docs` (likely, low): the table above.

## Open Questions

None.
