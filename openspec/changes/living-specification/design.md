> Derives from: `living-specification` (proposal.md)

## Records touched

`spec-stewardship` (lifecycle, orientation index), `test-strategy` (Verification and validation),
`clarity-gate` (lightweight check), `conceptual-modelling` (validation step 3,
`references/terminology-management.md`), `live-conversation`, `architecture` (Workflow), `epic-planning`
(`references/seed-intake.md`, the kinds table), `project-setup` (`references/agentic-setup.md`);
specs `epic-shape`, `documentation-workflow`.

## Context

Facts F-2 to F-6 of `inputs/qa.md` hold. No task edits a code symbol, so no `impact` lines apply.

## Decisions

### D-1 The skill's body
`skills/living-specification/SKILL.md`, body at most 6,144 bytes, no `references/`, ordered as
`docs/development/creating-skills.md#the-shape-of-a-body`. Quick Start: D-3 (a). `## Rules`, six blocks:
- *One source*: what the owner reads is the truth; a file nobody reads is a pointer or generated.
- *Homes today*: D-2's table.
- *Lifetimes*, the skill's own definitions: story (`inputs/`, kept, never the truth), shape
  (`proposal.md`, one cycle), change (`changes/<id>/`, until archived), source (permanent).
- *Statuses*, the skill's own vocabulary: draft (derived, not read back), planned (read back; names
  the change that realises it), present (true now); marking planned versus present cites
  `clarity-gate`.
- *Read-back*: DEC-6 and D-3 (b); verify and validate cites `test-strategy`; the draft is shown as
  `live-conversation`'s confirmation.
- *Fit test and ride-along*: DEC-4, DEC-5; run at intake and on each requirement a round brings;
  a project with no drivers, ADRs or C4 views writes `consulted: none`; an architecture or modelling
  answer makes that shape its own EPIC, named in `Starts after:`; question 3 at `MEDIUM` or above
  becomes a modelling shape.

Then Common mistakes (the four anti-patterns), `## Before you hand over`, `## Boundary & Related
Skills` (Delegates: `architecture`, `conceptual-modelling`; Related: `test-strategy`,
`clarity-gate`, `live-conversation`, `epic-planning`, `spec-stewardship`). Facets: `methodology`,
`modelling`, `coding`, `spec-driven`, `design`, `experimental`. Type `methodology`. Description: "Use when deciding where
a fact of a project lives and how it becomes true: one source the owner reads, one home per kind of
fact, draft, planned and present, reading back what an agent derived, and the fit test of a new
requirement. Not for archiving (spec-stewardship) or writing the EPIC (epic-planning)."

### D-2 The table of homes, today
Six rows with their owners: SHALL statements and scenarios, `openspec/specs/` (`spec-stewardship`);
use cases, drivers, ADRs, C4 views, contracts, the catalogue (`architecture`); terms and the model's
invariants, the model (`conceptual-modelling`); work in flight, `openspec/changes/` (`epic-planning`);
risks and a PLAN's invariants, the PLAN (`epic-planning`); orientation, `openspec/config.yaml`
`context:`, a memory file being a pointer index (`spec-stewardship`, `project-setup`). Because:
DEC-3.

### D-3 The two worked examples
(a) "Customers may give a nickname", SMALL. Consulted DR-1 to DR-3, ADR-0001 to ADR-0004, the L2
view, the `customer` schema; questions 1 and 2 no, 3 yes:
`fit: 3 · development, ride-along · consulted: DR-1..3, ADR-0001..0004, L2, customer`; What Changes
reads "`customer` schema: optional `nickname` slot, ride-along". (b) An architect derives UC-W1 to
UC-W3 from the owner's story; no PLAN cites them until `read-back: UC-W1, UC-W2, UC-W3 · the owner ·
2026-12-21` is in the deriving change's `inputs/qa.md`.

### D-4 The cold read
`adversarial-reader`, role "a planner new to the project", answers six questions none of which
copies D-3 or a rule's wording: Q-1 where required behaviour lives and who cares for it; Q-2 where a
term's meaning is stated and which skill owns it; Q-3 may a PLAN cite a context view an agent drew
from yesterday's interview; Q-4 what a SMALL shape adding an optional `loyaltyTier` to Order is and
where it is declared; Q-5 what comes first when a requirement needs a new message broker; Q-6 how
long the story, the shape and the change live. Key: Q-1 D-2 rows 1 and 2; Q-2 the model,
`conceptual-modelling`; Q-3 no, not before a `read-back:` line; Q-4 a development ride-along under
What Changes, no BREAKING; Q-5 an architecture shape as its own EPIC; Q-6 kept and never the truth,
one cycle, until archived. Before: given `spec-stewardship`, `architecture`, `technical-writing`,
`epic-planning`, `seed-intake.md`. After: given only the new skill. One point per answer matching
its key in substance.

### D-5 The three offsets
- `seed-intake.md`: "Enumerate what you read, out loud, so the human can correct the input set
  before you elicit." becomes "List what you read, so the human can correct the input set, then run
  the fit test of `living-specification` and write its `fit:` line to `inputs/qa.md`; then
  elicit."; the bullet "This maps to `/opsx:explore`; reference that command, don't restate it." is
  cut (`SKILL.md` step 1 names it). Net minus 1.
- `architecture`: step 1's "Extract the architectural drivers and have the developer confirm them;
  no modelling starts without them." becomes "Extract the drivers; the developer confirms them before
  any modelling."; after `## Workflow`'s "External skills help here; `skill-orchestration` names them" comes "What you derive is draft until
  read back (`living-specification`)."; " and links each ADR to its change" is cut
  (`technical-writing` states it). Net minus 3.
- `technical-writing`: "Clear, concise documentation, explanations, and summaries. Aligns with the
  project's established terminology (read `MEMORY.md` and existing docs first)." becomes "Clear,
  concise documentation, explanations and summaries in the project's terms (read the project's
  glossary and existing docs first)." Net minus 18.

### D-6 The tripwire
`tests/ownership.yaml` tag `living-specification-rules`, owner `living-specification`, `claim_patterns`
`"fit test asks"`, `"ride-along"`, `"draft, planned (and|or) present"`, `"four lifetimes"`; the
skill holds a line matching each. It is advisory and reads `SKILL.md` files only, so INV-1 adds a
grep over references.

## Algorithm / approach

The stages and their order: `tasks.md#roadmap`. Every step is a file edit, safe to redo.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| State a target home ("specs are generated from use cases") | Today's home and its owner (D-2) | RISK-2 |
| Restate verify and validate | Cite `test-strategy` | INV-1 |
| Make room by deleting a rule from a full skill | Cut text another skill or the same skill states (D-5) | DEC-10 |
| Record a read-back as a field in the artefact | One `read-back:` line in `inputs/qa.md` | DEC-6 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | D-6's phrases appear in no `SKILL.md` or `references/` file but `living-specification`'s (scripts out of scope) | holds: `seed-intake.md` names the fit test; breaks: a reference lists the ride-along rule | create: a new skill or reference; update: tasks 2.1 to 2.3, later EPICs; replace, delete, bulk or import, internal: none | task 1.5's grep lists only the skill and the tripwire prints no `living-specification-rules` line (tasks 1.5, 2.3) |
| INV-2 | The skill names no framework part untrue today | holds: D-2's homes; breaks: "the archive merges the use cases" | create: task 1.2; update: later edits; replace, delete, bulk or import, internal: none | task 1.2's grep prints nothing (tasks 1.2, 1.7) |
| INV-3 | `seed-intake.md`, `architecture/SKILL.md`, `technical-writing/SKILL.md` are no larger after | holds: D-5's nets; breaks: a pointer with no cut | update: tasks 2.1 to 2.3; create, replace, delete, bulk or import, internal: none | `wc -c` before and after in each task, `prose_budget` green |

## Error matrix
| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A sibling EPIC changed a line D-5 cuts | rebase conflict, or the line is gone | take theirs, cut other text stated twice, log a D-n; never `over_budget` |
| The before cold read scores 6 of 6 | `evidence/cold-read.md` | stop; the lead decides |
| The after cold read scores below 6 | `evidence/cold-read.md` | fix the rule the wrong answer names, re-read once; still below, the stage stops and the lead decides |
| The fit test answers architecture or modelling | the `fit:` line | that shape becomes its own EPIC in `Starts after:`; this shape waits |
| Question 3 in a `MEDIUM` or larger shape | the appetite beside the `fit:` line | no ride-along: a modelling shape first |
| The description passes 320 characters | `make lint` (`description_caps`) | shorten the clause list, keep both `Not for` neighbours |

## Risks / Trade-offs

- **RISK-1** Concurrent edits to `architecture`, `bundles.yaml`, `tests/trigger_probes.yaml`.
  Likely, low. Accepted: the second to land rebases and offsets its bytes.
- **RISK-2** A later EPIC is cut or re-shaped. Possible, low. Accepted: only today's homes (DEC-3).
- **RISK-3** The skill is not loaded. Possible, medium. Mitigated: two pointers and the probes.
- **RISK-4** No shaping session soon after the merge, so the trial run waits. Possible, low.
  Open, owner to decide; recommended: the archive waits for it.
- **RISK-5** An installer of `meaningfy-architecture` alone lacks the building skills the Related
  line names. Likely, low: Related is unchecked and the rules stand alone. Open, owner to decide; recommended: accept.
