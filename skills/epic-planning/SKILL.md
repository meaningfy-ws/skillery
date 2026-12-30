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
no-go "no auto-trimming". The PLAN is derived, attacked and gated: run 1, 8/10, one gap; the gap check
finds it closed: pass, logged in `evidence/clarity-gate.md`.

## Workflow (maps to the OpenSpec build-tier flow)

**Read the style first.** If the repository's settings (`skillery-conf.toml`, or `development-style.toml`
in a repository not yet moved) say `style = "low-code"`, this method does not apply: say so, start no
EPIC or stage, and follow `development-style` (a change on the platform: `platform-realisation`). Only
an owner's decision recorded in `AGENTS.md` keeps the EPIC method.

**Mark first.** Your first reply holds on its own line `mark: change=<id> phase=shape stage=-` from
seeds, or `phase=plan` from a shaped EPIC; write the `phase=plan` line again at step 6. In the reply,
never in a file (form: `epic-delivery`).

1. **Seed intake** (`/openspec-explore`). Read every seed and supporting input and list what you read.
   Read `references/seed-intake.md` before you start eliciting: it adds the seed sources, the
   elicitation discipline, the layout of `inputs/` and the format of the Q&A record.
2. **Elicit** (`/openspec-explore`). Ask *clarifying questions*, **one concern per question, together in
   rounds**, to settle every ambiguity, conflict and assumption **before** writing the EPIC.
   Never ask what is already answered (`live-conversation`, *A message that waits*). This holds for
   the interviews below too: list the known checks and invariants as taken, with no question on them,
   never "what is wrong or missing?"; beside each list ask one open question, in the same message, for
   what you do not know. Rounds are capped by appetite: `TINY` and `SMALL` two, `MEDIUM` three, `LARGE` and above four; at
   the cap the open gaps become assumptions in the EPIC and no further round is sent.
   Ask, and confirm what you understood inside the next round, in the form of `live-conversation`,
   *A message that waits* included. Each question, also one returned to a caller, follows
   *A question that stands alone*. **Include a test-scenario interview**: help the human enumerate what the EPIC must *prove* (assertions,
   scenarios, edge cases; manual checks are `@manual` features, see `bdd-gherkin`) so the design phase
   can author `.feature` coverage.
   **Ask which facts must stay true** (invariants), each stated so a property test could check it, with
   an example of it holding and one of it breaking; "none" is accepted with a reason; the answers go
   in `inputs/qa.md`. **Include a risk question**: what could go wrong in the world around the EPIC,
   how likely, how bad, and what we do about it (mitigate, accept, or cut scope). Each risk, a scope
   trap included, gets a `RISK-` id and goes to the PLAN's Risks. Inside a subagent (it
   cannot ask), return the open concerns as one round to the caller.
3. **Archive the seeds.** Write the seeds and the Q&A record to `changes/<id>/inputs/`, marked
   **secondary** and **never deleted or groomed**; the EPIC is the primary truth.
4. **Shape the EPIC** (`/openspec-propose` → `proposal.md`). Use the `meaningfy` schema's
   `proposal.md` template (`openspec/schemas/meaningfy/templates/proposal.md` in a spine-wired repo):
   why, appetite, **kind** (ask; the kinds table), outline, success measure,
   demo, **key decisions** (each with a `DEC-` id),
   **no-gos** (mandatory; one already recorded is cited by the change whose story file or No-gos lists it, not rewritten). Cite the **golden-thread parents** on one line. Read
   `references/golden-thread.md` when you cite a parent or mint an id: it adds the traceability chain,
   the id prefixes and what is enforced today. Read `references/plan-shapes.md` when you write any
   shaped file or log line: it adds the skeletons, the kinds table, the parked-EPIC form and five writing rules. Keep
   it at shaping altitude. The owner commits and pushes `proposal.md` and `inputs/` and
   opens a draft pull request titled with `EPIC`. The PLAN joins it; the
   roadmap lead or the owner merges it once gated and marked ready by the owner. The owner merges a
   proposal whose PLAN waits (step 5).
5. **EPIC readiness check.** Before deriving the PLAN, run the lightweight variant of `clarity-gate`
   over the EPIC: it catches bet-level ambiguity (vague problem, missing no-gos, undecided key
   decisions). It fails a shape with no kind, a success measure lacking inputs,
   baseline or what must not be used to reach it, or a demo nobody can see. At `TINY`, skip this
   check (step 8).
   **No PLAN before the EPIC it starts after is archived.** If `Starts after:` names one not in
   `openspec/changes/archive/`, stop here: no `design.md`, `tasks.md` or spec deltas. Set
   `skip_specs: true` in `.openspec.yaml` so that it validates, for the owner to commit, and release
   the claim. Once that EPIC is archived, a new session on a new `feature/<id>` branch removes the
   line and goes on at step 6.
6. **Derive the PLAN** (`design.md` + `tasks.md`) in the skeletons of step 4's reference.
   From the shaped EPIC, produce the design half (algorithm, examples, error matrix, decisions
   with their traps, and the elicited risks as `RISK-<n>`) and the tasks half (ordered breakdown,
   acceptance). Each PLAN cites its parent EPIC id; depth follows the appetite. For every test the
   PLAN moves or rewrites, it lists the lane that still runs it and what it still proves.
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
   The design half also holds an `## Invariants` section, which the gate checks; no accepted gap
   waives that item. Read `references/invariants.md` when you write it: it adds the six write-path
   kinds, the test rule, the empty and unconfirmed cases and a worked example.
7. **Attack the PLAN.** Before the gate, try to break it: at LARGE and above the named
   agent `plan-attacker` attacks (`guardrails`, *Subagent dispatch*), at TINY to MEDIUM you attack it
   inline. Find the input, state or order of events that breaks it, the assumption that sinks it, and an existing implementation or abstraction it missed, or a missing `need:` or `Reuses:` line. Each counterexample becomes an error-matrix row, a `RISK-` entry or a PLAN fix.
   Run `make lint` before gate run 1.
8. **Gate the PLAN** (full `clarity-gate`, ≥9/10; run 1 by the named agent `gate-runner` at LARGE and
   above, inline at TINY to MEDIUM; the gap check always inline; when the developer asks for subagents,
   they attack, score and check at any appetite). At `TINY`, make one unscored pass over the checklist
   instead of the scored run and the gap check (`clarity-gate`, *Scored once*). Score the `design.md`+`tasks.md`
   pair; the `.feature` scenarios are written before the gate, and nothing goes to implementation
   until it passes. Below 9: list the gaps and **revise the PLAN**,
   never patch code to dodge a gap, then run one gap check. `clarity-gate`, *Scored once*, holds it, a
   later revision of a gated PLAN, and the lines for `evidence/clarity-gate.md`.
   Gaps still open go to the developer in one round, each with a recommendation (fix, accept, re-shape); an accepted gap
   is a `DEC-` in `design.md`. Before it and the closing round the owner pushes the PLAN, to link to. Scenarios get no sign-off (R-0033).
   **Planning closes with one decision round** holding everything delivery would otherwise ask,
   in the form of `live-conversation`, *A question that stands alone*: (1) the gate's gaps still open; (2) each `RISK-` to accept; (3) the merge policy when the repository names none;
   (4) each known external-library choice. After it, delivery asks only a scope change or a breaking
   change to a public interface. Then log `closing round · answered` in `evidence/decisions-log.md`.
   The owner pushes the answers; you release the claim (`branch-lifecycle.md`).

**One session** shapes and plans at every appetite. At the shape-to-plan boundary and between the
EPICs of an initiative, ask the owner to `/compact` with the line `Focus: <id>: DEC-1..n, open
questions; next: <phase>`, and never compact yourself.

**History leaves the shaped files.** Banners, re-shape notes, superseded DECs and re-gate notes go to
`evidence/decisions-log.md`.

The navigator mod reads these phases from [`assets/workflows/epic-shaping.workflow.json`](assets/workflows/epic-shaping.workflow.json).

Read `references/initiative.md` when the seeds need several EPICs: it adds the
order, `Starts after:`, the shared branch and its checks.

## Rules

### Appetite

An EPIC's appetite is one of six named sizes, never a duration.

| Size | How deep and extensive the solution may be |
|---|---|
| `TINY` | One concern in one place: sharpen a rule, fix a flaw. No new concept. |
| `SMALL` | One capability touched in a few places; existing structure reused as is. |
| `MEDIUM` | One new capability (a skill section, an agent, a check) with tests and docs; neighbours touched lightly. |
| `LARGE` | Several related capabilities, or a new bundle; boundaries move between owners; existing artifacts migrate. |
| `VERY LARGE` | Cuts across the system or the method; many artifacts migrate; delivered in stages. |
| `HUGE` | Reshapes the system or the method itself. Split into several EPICs before planning. |

When the work outgrows its appetite, cut scope or
re-shape the EPIC (below), never let it grow silently.

### When the bet itself is wrong (freeze vs re-shape)

The EPIC **freezes once shaped**:

- **PLAN-level** (the breakdown is off, the bet holds) → **revise the PLAN**.
- **EPIC-level** (the *bet itself* is invalid) → **re-shape the EPIC as a deliberate,
  logged event**: rewrite the DEC in place and add a line to `evidence/decisions-log.md`, never a
  silent edit.

### What you do NOT do

- Write implementation code or Gherkin step definitions, or commit changes.
- Decide architecture unilaterally: propose options with trade-offs; the developer decides.

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Are the seeds and the Q&A record in `inputs/`? | The shaping is untraceable | Write them (step 3) |
| Does `proposal.md` have no-gos and every key decision as a `DEC-`? | The readiness check fails | Ask, then fill them |
| Does `tasks.md` cite its parent EPIC on its first line? | The schema rule fails | Add the parent id |
| Does a task or stage name another EPIC's stage or task? | Stages wait on stages | Split it off, or set `Starts after:` |
| Is every task within the size limits (step 6)? | A brief runs long | Split it before the gate |
| Does `evidence/clarity-gate.md` log each scoring and check? | The PLAN is not gated | Run or record the gate (step 8) |

## Boundary & Related Skills

**Owns:** the **authoring** practice — seed intake, elicitation, EPIC shaping (= `proposal.md`), the
EPIC readiness check, and PLAN derivation (= `design.md` + `tasks.md`).
**Delegates:** PLAN scoring → `clarity-gate`; delivery of the gated PLAN → `epic-delivery`; the
living-spec lifecycle (archive, grooming) → `spec-stewardship`; Gherkin → `bdd-gherkin`; code →
`cosmic-python`; prose texture →
`technical-writing`, `explanatory-writing`; a review of all open EPICs →
`epic-portfolio-review`.
**Not an EPIC:** a team's `work-shape` note in its vault; it may feed one. For a bug fix, the
*Change path* in the repository's `AGENTS.md` decides.
**Related:** `clarity-gate`, `epic-delivery`, `spec-stewardship`, `bdd-gherkin`, `architecture`, `technical-writing`, `stream-coding` (external).

Answers `VAL, VER, ADQ, ROB, CLR, RSK` in `test-strategy`'s matrix (`references/shaping.md`).
