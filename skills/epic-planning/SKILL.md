---
name: epic-planning
description: "Shape an EPIC from human seeds, then derive its clarity-gated PLAN (design and tasks), Shape-Up style. Trigger on 'write an EPIC', 'plan this epic', 'derive the plan'. Archive and grooming are spec-stewardship's."
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: methodology
  stage: shape
  maturity: stable
---

# EPIC Planning

Architecture and human intent become **shaped EPICs**, each deriving a gated **PLAN**. The mistake
it corrects: a spec on silent assumptions, or a parallel `EPIC.md`/`PLAN.md` beside the spine. The
artifacts are OpenSpec-native (the `meaningfy` schema): **EPIC ≡ `proposal.md`** (the Shape-Up work
shape), **PLAN ≡ `design.md` + `tasks.md`** (the pair the gate scores).

## Quick Start

Seed: "the lint should flag a skill over 24 KB". Intake reads the seed and `tools/repo_lint`. One
round settles the counted files and the exception list; the answers become `DEC-1`, `DEC-2` and a
`RISK-1` (old skills fail at once), and the round goes to `inputs/`. `proposal.md`: appetite `SMALL`,
no-go "no auto-trimming". The PLAN is derived, attacked and gated: run 1, 8/10, one gap fixed; run 2,
9/10, logged in `evidence/clarity-gate.md`.

## Workflow (maps to the OpenSpec build-tier flow)

**Mark first.** Your first reply holds on its own line `mark: change=<id> phase=shape stage=-` from
seeds, or `phase=plan` from a shaped EPIC; write the `phase=plan` line again at step 6. In the reply,
never in a file (form: `epic-delivery`).

1. **Seed intake** (`/openspec-explore`). Read every seed and supporting input and list what you read.
   Read `references/seed-intake.md` before you start eliciting: it adds the seed sources, the
   elicitation discipline, the layout of `inputs/` and the format of the Q&A record.
2. **Elicit** (`/openspec-explore`). Ask *clarifying questions*, **one concern per question, together in
   rounds**, to settle every ambiguity, conflict and assumption **before** writing the EPIC.
   Never ask what a seed, story file, record row or the person already answers: take it. This holds
   for the interviews below too: state a known check or invariant as taken, with its source and no
   question on it, never "what is wrong or missing?" over a list of known ones, and ask only about a
   new one, by itself. Rounds
   are capped by appetite: `TINY` and `SMALL` two, `MEDIUM` three, `LARGE` and above four; at
   the cap the open gaps become assumptions in the EPIC and no further round is sent.
   Confirm what you understood inside the next round, in the form of `live-conversation`.
   Each message that waits for the person says where the work stands, what comes next and the options. **Include a test-scenario interview**: help the human enumerate what the EPIC must *prove* (assertions,
   scenarios, edge cases; manual checks are `@manual` features, see `bdd-gherkin`) so the design phase
   can author `.feature` coverage.
   **Ask which facts must stay true** (invariants), each stated so a property test could check it, with
   an example of it holding and one of it breaking; "none" is accepted with a reason; the answers go
   in `inputs/qa.md`. **Include a risk question**: what could go wrong in the world around the EPIC,
   how likely, how bad, and what we do about it (mitigate, accept, or cut scope). Each risk gets a
   `RISK-` id; scope traps go to Rabbit-holes, the rest to the PLAN's Risks. Inside a subagent (it
   cannot ask), return the open concerns as one question round to the caller.
3. **Archive the seeds.** Write the seeds and the Q&A record to `changes/<id>/inputs/`, marked
   **secondary** and **never deleted or groomed**; the EPIC is the primary truth.
4. **Shape the EPIC** (`/openspec-propose` → `proposal.md`). Use the `meaningfy` schema's
   `proposal.md` template (`openspec/schemas/meaningfy/templates/proposal.md` in a spine-wired repo):
   why, appetite, **kind** (ask; the kinds table), outline, success measure,
   demo, **key decisions** (each with a citeable `DEC-` id), rabbit-holes,
   **no-gos** (mandatory; one already recorded is cited by its file, not rewritten). Cite the **golden-thread parents** on one line. Read
   `references/golden-thread.md` when you cite a parent or mint an id: it adds the traceability chain,
   the id prefixes and what is enforced today. Read `references/plan-shapes.md` when you write any
   shaped file or log line: it adds the skeletons, the kinds table, the parked-EPIC form and four writing rules. Keep
   it at shaping altitude. The owner commits and pushes `proposal.md` and `inputs/` and
   opens a draft pull request titled with `EPIC` (the planner commits nothing); the Orca bot merges it once the owner marks it ready.
5. **EPIC readiness check.** Before deriving the PLAN, run the lightweight variant of `clarity-gate`
   over the EPIC: it catches bet-level ambiguity (vague problem, missing no-gos, undecided key
   decisions), not the full gate. It fails a shape with no kind, a success measure lacking inputs,
   baseline or what must not be used to reach it, or a demo nobody can see.
6. **Derive the PLAN** (`design.md` + `tasks.md`) in the skeletons of step 4's reference.
   From the shaped EPIC, produce the design half (algorithm, examples, anti-patterns, error matrix,
   decisions, and the elicited risks as `RISK-<n>`) and the tasks half (ordered breakdown, acceptance,
   roadmap). Each PLAN cites its parent EPIC id; depth follows the appetite. For every test the
   PLAN moves or rewrites, it lists the CI lane that still runs it and what it still proves.
   **Spec deltas** (`changes/<id>/specs/`): at LARGE and above one subagent writes them
   (`guardrails`, *Subagent dispatch*), also on a re-shape; at TINY to MEDIUM you write them inline,
   unless the developer asks for subagents. Inline at LARGE or above is a deviation: a `DEC-`.
   **An oversized task is split at planning time.** Each task changes at most `task_max_files`
   files of `guardrails`' `assets/session-thresholds.json` (generated files aside), carries one
   behaviour (one scenario or one outcome, checked by one acceptance line), and has no HIGH or
   CRITICAL impact where the project has a code index (run `impact` on its symbols). Paste each
   task's `impact` lines into its entry, at most 10 (delivery runs none). Mark a task small enough to
   share a builder with `· small <n>`, `n` its estimated added lines outside tests and docs. Two
   adjacent stages merge only when their lines stay within `small_stage.max_added_lines` of the
   workflow file and neither holds the riskiest task. While writing, run `openspec validate <id> --strict` and
   `make lint`; `make roadmap` after a `tasks.md` change; `make validate` once before pushing.
   The design half also holds an `## Invariants` section: each row addresses all six write-path kinds
   and names a test per path, and the gate checks it; no accepted gap waives that item. Read
   `references/invariants.md` when you write the section: it adds the six kinds, the test rule, the
   empty and unconfirmed cases and a worked example.
7. **Attack the PLAN.** Before the gate, try to break it: at LARGE and above the named
   agent `plan-attacker` attacks (`guardrails`, *Subagent dispatch*), at TINY to MEDIUM you attack it
   inline. Find the input, state or order of events that breaks it, and the assumption that sinks it. Each counterexample becomes an error-matrix row, a `RISK-` entry or a PLAN fix.
   Run `make lint` before gate run 1.
8. **Gate the PLAN** (full `clarity-gate`, ≥9/10; run 1 by the named agent `gate-runner` at LARGE and
   above, inline at TINY to MEDIUM; run 2 always inline; when the developer asks for subagents, they
   attack and run both gate runs at any appetite). Score the `design.md`+`tasks.md` pair; the
   `.feature` scenarios are written before the gate, and nothing goes to implementation until it
   passes. Below 9: list the gaps and **revise the PLAN**,
   never patch code to dodge a gap. The gate runs at most twice, the second run reading only the gaps
   the first listed. Still below 9: the gaps go to the developer as one question round, each with a
   recommendation (fix, accept, re-shape); an accepted gap is a `DEC-` in `design.md`. Each run adds
   a line to `evidence/clarity-gate.md` (`run <n>, <date>, <score>/10, pass|fail`), accepted `DEC-`
   ids below. Scenarios get no sign-off (R-0033).
   **Planning closes with one decision round** holding everything delivery would otherwise ask,
   in `live-conversation`'s question format: (1) the gate's gaps when below 9; (2) each `RISK-` to accept; (3) the merge policy when the repository names none;
   (4) each known external-library choice. After it, delivery asks only a scope change or a breaking
   change to a public interface. Once answered, log `closing round · answered` in `evidence/decisions-log.md`.
   Shaping end: commit, push, release the claim, open the draft PR (`branch-lifecycle.md`).

The PLAN cuts its tasks into stages; delivery after the gate is `epic-delivery`'s.

**One session** shapes and plans at every appetite. At the shape-to-plan boundary and between the
EPICs of an initiative, ask the owner to `/compact` with the line `Focus: <id>: DEC-1..n, open
questions; next: <phase>`, and never compact yourself.

**History leaves the shaped files.** Banners, re-shape notes, superseded DECs and re-gate notes go to
`evidence/decisions-log.md`. A parked EPIC keeps its proposal and drops its PLAN.

The navigator mod reads these phases from [`assets/workflows/epic-shaping.workflow.json`](assets/workflows/epic-shaping.workflow.json).

### The shaping session: from an initiative to a backlog of EPICs

The steps above shape **one** EPIC; an initiative becomes several in this order:

1. **Architect** the initiative: use cases, drivers, decisions, C4 views (`architecture`).
2. **Model** the new concepts at concept level (`conceptual-modelling`).
3. **Validate** before slicing: the walkthrough and spikes (`architecture`), the model validation
   when the model changed. A use case step with no home, or a driver with no decision, goes back to
   step 1.
4. **Sort each need by owner.** What any consumer of one of our libraries would need goes to that
   library, as an issue or its own EPIC there; what only this product needs stays here. In doubt,
   ask the developer with a recommendation (default: the library).
5. **Slice** the architecture into EPICs, each one vertical slice that delivers or enables a use
   case and fits one appetite. Shape each with the steps above; keep the evidence of step 3 in the
   change that needs it.
6. **Order** the EPICs: dependencies first (library work before the EPIC that needs it), then
   value, in each EPIC's Rabbit-holes or Why. **EPICs depend on EPICs, never stages on stages.** Each
   proposal names the EPIC it starts after, archived (`Starts after: <id> archived`), or `none`. No
   task or stage names another EPIC's task or stage: split that part off as a later EPIC, or start
   the whole EPIC after the other is archived. Two EPICs that only edit the same files both start;
   the second to land rebases, and its proposal says so. Where the repository keeps
   `openspec/roadmap.yaml`, record each EPIC and its `starts_after` there (`spec-stewardship`,
   *The roadmap*).

**Branch and checks.** The initiative's EPICs are shaped and planned on the initiative's branch
(`meaningfy-git-workflow`), spine files only, in one session the owner compacts between EPICs, or each
in a planner subagent. When planners run as subagents, the main session starts each LARGE PLAN's
`plan-attacker` and `gate-runner`, because a subagent cannot start another. Before the PR, the lead
checks the plans together for a file two EPICs edit (order named in `Starts after:`), a definition
both create (one owns, one cites) and a skill whose summed edits pass its prose budget (both Risks
name it); one log line `cross-check <date>: <n> clashes; fixed in <ids>`. Every change validates
with the pinned OpenSpec, never a global one. The PR merges once every PLAN is gated and the check
is logged.

## Rules

### Appetite — how deep and extensive the solution may be

An EPIC's appetite is one of six named sizes, never a duration: an agent can act only on how far
the solution should go.

| Size | How deep and how extensive the solution may be |
|---|---|
| `TINY` | One concern in one place: sharpen a rule, fix a flaw. No new concept. |
| `SMALL` | One capability touched in a few places; existing structure reused as is. |
| `MEDIUM` | One new capability (a skill section, an agent, a check) with tests and docs; neighbours touched lightly. |
| `LARGE` | Several related capabilities, or a new bundle; boundaries move between owners; existing artifacts migrate. |
| `VERY LARGE` | Cuts across the system or the method; many artifacts migrate; delivered in stages. |
| `HUGE` | Reshapes the system or the method itself. Split into several EPICs before planning. |

The size is a judgement. When the work outgrows its appetite, cut scope or
re-shape the EPIC (below), never let it grow silently.

### When the bet itself is wrong (freeze vs re-shape)

The EPIC **freezes once shaped**. Two kinds of wrongness differ:

- **PLAN-level** (the breakdown is off, the bet holds) → **revise the PLAN**.
- **EPIC-level** (the *bet itself* is invalid) → **re-shape the EPIC as a deliberate,
  logged event**: rewrite the DEC in place and add a line to `evidence/decisions-log.md`, never a
  silent edit.

### What you do NOT do

- Write implementation code or Gherkin step definitions, or commit changes.
- Run the living-spec lifecycle (archive, groom): that is `spec-stewardship`.
- Decide architecture unilaterally: propose options with trade-offs; the developer decides.

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Are the seeds and the Q&A record in `inputs/`? | The shaping is untraceable | Write them (step 3) |
| Does `proposal.md` have no-gos and every key decision as a `DEC-`? | The readiness check fails | Ask, then fill them |
| Does `tasks.md` cite its parent EPIC on its first line? | The schema rule fails | Add the parent id |
| Does a task or stage name another EPIC's stage or task? | Stages wait on stages | Split it off, or set `Starts after:` |
| Is every task within the size limits (step 6)? | A brief runs long | Split it before the gate |
| Does `evidence/clarity-gate.md` log each run? | The PLAN is not gated | Run or record the gate (step 8) |

## Boundary & Related Skills

**Owns:** the **authoring** practice — seed intake, elicitation, EPIC shaping (= `proposal.md`), the
EPIC readiness check, and PLAN derivation (= `design.md` + `tasks.md`).
**Delegates:** PLAN scoring → `clarity-gate`; delivery of the gated PLAN → `epic-delivery`; the
living-spec lifecycle (archive, grooming) → `spec-stewardship`; Gherkin → `bdd-gherkin`; code →
`cosmic-python`; the doc-first build loop → external `stream-coding`; prose texture →
`technical-writing`, `explanatory-writing`, cited, not restated; a review of all open EPICs →
`epic-portfolio-review`.
**Not an EPIC:** a team's Shape Up work shape kept in a personal vault is a `work-shape` note
(`vault-conventions`); it may feed an EPIC but is not one.
**Related:** `clarity-gate`, `epic-delivery`, `spec-stewardship`, `bdd-gherkin`, `architecture`, `technical-writing`, `stream-coding` (external).

Answers `VAL, VER, ADQ, ROB, CLR, RSK` in `test-strategy`'s matrix (`references/shaping.md`).
