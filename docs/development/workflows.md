# Meaningfy spine workflows & profiles

How the Meaningfy build tier drives OpenSpec's workflow skills. This is the
single home for the verb roster — every other doc references this file by anchor
rather than re-listing verbs.

## The canonical OpenSpec verb roster {#verb-roster}

OpenSpec exposes these workflow verbs as `/openspec-…` skills (the core ones: `/openspec-propose`,
`/openspec-explore`, `/openspec-apply-change`, `/openspec-update-change`, `/openspec-sync-specs`,
`/openspec-archive-change`)
(authoritative for the pinned version — see [`openspec-version.txt`](../../openspec/openspec-version.txt)):

| Verb | What it does |
|---|---|
| `propose` | create a change and generate its artifacts in one step |
| `explore` | thinking-partner mode — investigate, clarify, shape before committing |
| `new` | start a change scaffold (granular flow) |
| `continue` | resume an in-flight change |
| `apply` | implement the change's tasks (tracks `tasks.md`) |
| `update` | revise a change's planning artifacts and keep them coherent |
| `ff` | fast-forward through stages |
| `verify` | check a change against its specs |
| `sync` | sync delta specs into main specs without archiving |
| `archive` | finalise a completed change; merge deltas into `openspec/specs/` |
| `bulk-archive` | archive several completed changes |
| `onboard` | guided walkthrough of one change cycle |

- **Core profile** (what `openspec init --profile core` installs): `propose`,
  `explore`, `apply`, `update`, `sync`, `archive`.
- **Expanded set** (adds): `new`, `continue`, `ff`, `verify`, `bulk-archive`,
  `onboard`. Enabled by selecting the non-core workflows via `openspec config`
  (profile becomes `custom`), then `openspec update` to regenerate the skills.

> **Profile decision.** skillery's spine ships on the **core** profile for now
> (6 verbs, deterministic, non-interactive install). The expanded set is opt-in
> per repo via `openspec config` — adopt it when a project's flow needs the
> granular `new`/`continue`/`verify` steps. (This supersedes EPIC-02 R6's
> assumption of an `expanded` preset: the real profile enum is `core | custom`.)

## Named Meaningfy workflow patterns

All patterns use the verbs above verbatim.

### Build-tier (per EPIC) — the spine's main loop
```
propose            → author the EPIC (proposal.md, Shape-Up shape)
  → derive PLAN    → design.md + tasks.md (the clarity-gate target)
  → (bdd)          → .feature acceptance off the spec deltas
  → clarity-gate   → score the PLAN pair ≥9/10 (semantic; not CI)
  → apply          → TDD implementation (test-driven-development + cosmic-python)
  → verify         → change satisfies its specs
  → sync / archive → merge deltas into openspec/specs/ (the durable truth)
```
During `apply`, the lead runs the PLAN stage by stage with a small agent team (prepare, build,
challenge, decide and fix, check, merge), scaled by the EPIC's appetite; when the EPIC delivers or
changes a use case, the acceptance demo comes before `archive`. A stage ends with a hand-over note
committed as its pull request's last commit; each stage runs in a fresh session: after a stage merge the
lead ends the turn and advises starting one from that note. The loop is owned by [`epic-delivery`](../../skills/epic-delivery/SKILL.md).

Worked example, a stage under this flow (repository on `merge-on: local-gates`):

```
$ skills/epic-delivery/scripts/quiet-gate.sh .gates/check-all.log make check-all
PASS make check-all @3f9a1c2 log:.gates/check-all.log
$ sha=$(skills/epic-delivery/scripts/merge-ready.sh local-gates 42 3f9a1c2 my-change) && gh pr merge 42 --match-head-commit "$sha" --admin --merge
ci: pending (advisory)
stage 2 merged; start a fresh session: <Prompt from the hand-over note>
```

The gate prints one verdict line (and at most 20 failure lines on FAIL), the merge checks the gated
commit and the review but not CI, and the lead stops at the advice; the next stage opens in a new session.
The phases navigator shows are in [`navigator.md`](../bundles/meaningfy-navigator/navigator.md); their order is owned by `epic-delivery`.

### Work shaping (seed → gated PLAN)
```
explore  → elicit from seed inputs (changes/<id>/inputs/)
  → propose → shape the EPIC, derive the PLAN
  → (bdd) → .feature acceptance off the spec deltas
  → clarity-gate
```
The flow ends at the clarity gate; delivery is the next session. The steps are owned by
[`epic-planning`](../../skills/epic-planning/SKILL.md).

An initiative's EPICs are shaped and planned together on one branch, checked against each other,
and merged once. Each EPIC is then delivered on its own branch
([`epic-delivery`](../../skills/epic-delivery/SKILL.md)); the branch names are owned by
[`meaningfy-git-workflow`](../../skills/meaningfy-git-workflow/SKILL.md).

### Brownfield change (delta-only)
```
propose (delta-only)  → apply  → archive (merge into specs/)
```

### Workflow files

The phases of these patterns, and of the other Meaningfy activities, are also data: one workflow
file per activity, kept in the skill that owns it. The [navigator](../bundles/meaningfy-navigator/navigator.md) mod
reads them to show the phase and to warn when a step is skipped. A skill that hosts one is an
*activity skill* ([`creating-skills.md`](creating-skills.md#activity-skills)).

**One lead per workflow.** Each default workflow has exactly one lead worker: the agent whose
primary skill is the workflow's host skill (its `owner`) and whose type is `lead`, or `scheduled`
when its **Input** offers a `human session` (as `sales-agent` does). The workflow file has no field
of its own for the lead: it follows from the agent's type and primary skill, and the workflow's
top-level `activate.agents` lists it. The lead may delegate parts of the work
([`agent-template.md` § *Workers*](agent-template.md#workers)). The `workflow_lead` check of
`make validate` holds both rules; the *Lead* column below is a summary kept by hand.

**The phase contract.** Each phase of a default workflow also states what it loads, who proposes
(`proponent`) and who attacks (`opponent`), the model tier and what triggers the next phase (`next`);
each file states `decisions.escalate`, what waits for the owner. Five blocking checks of `make lint`
(`workflow_phase_contract`, `workflow_phase_roles`, `workflow_phase_model`,
`workflow_decision_policy`, `workflow_refs_resolve`) hold it in the default files; a repository's
own file may omit it. Keys are listed in [`mods.md`](mods.md#workflow-files).

**The opponent field.** In the release, documentation, devops, architecting and modelling files
every phase names a real opponent: `{human: developer}`, or `{role: cold-reader}` where the
adversarial reader reads. One read covers the phases before it: it runs once, at the exit of the
latest phase it covers, and the skill states that placement on one line. A methodology skill may
place such a phase read for the `adversarial-reader` agent; the brief is §7 of
[`adversarial-reader.md`](../../skills/guardrails/references/adversarial-reader.md). The map of
phases to opponents is in the files, not here.

**The reach rule.** A phase loads only what its bundle installs: a skill of the workflow's own
bundle, of `meaningfy-core`, of a bundle the first requires, or an external of `dependencies.yaml`
in one of those. Installing a bundle installs core and the bundles it requires, so every skill a
phase loads is there. The rule is the spec `workflow-definitions`; the install side is
`catalogue-governance`.

**Criteria on every phase.** Each phase of a default workflow says how it succeeds and how it fails,
in one line each (`criteria`, schema in [`mods.md`](mods.md#workflow-files)). The
`workflow_criteria` check of `make validate`, beside `workflow_lead`, requires it in the default
files. A line names the evidence and stays neutral to the repository ("the version file is bumped",
not a file only skillery has). A repository's own file may add criteria and need not.

| Workflow | File | Lead | Variants |
|---|---|---|---|
| EPIC shaping | [`epic-planning`](../../skills/epic-planning/assets/workflows/epic-shaping.workflow.json) | `epic-planner` | — |
| EPIC delivery | [`epic-delivery`](../../skills/epic-delivery/assets/workflows/epic-delivery.workflow.json) | `team-lead` | brownfield |
| Architecture | [`architecture`](../../skills/architecture/assets/workflows/architecting.workflow.json) | `system-architect` | — |
| Conceptual modelling | [`conceptual-modelling`](../../skills/conceptual-modelling/assets/workflows/modelling.workflow.json) | `conceptual-modeller` | — |
| Release | [`meaningfy-release`](../../skills/meaningfy-release/assets/workflows/release.workflow.json) | `release-manager` | — |
| DevOps | [`infrastructure-operations`](../../skills/infrastructure-operations/assets/workflows/devops.workflow.json) | `devops-engineer` | intervention, incident, check-up, unattended |
| Sales (simple) | [`sales-operations`](../../skills/sales-operations/assets/workflows/sales.workflow.json) | `sales-agent` | — |
| Contract (provisional, no gates) | [`contract-practice`](../../skills/contract-practice/assets/workflows/contract.workflow.json) | `lawyer` | — |
| Documentation | [`technical-writing`](../../skills/technical-writing/assets/workflows/documentation.workflow.json) | `technical-writer` | — |

A *workflow bundle* is something else: a bundle that serves one personal routine
(`vault-assistant`), unrelated to these workflow files.

A repository can change them with its own files in `docs/navigator/*.workflow.json`. A file with
the name of a default replaces it; a file with `"extends": "<name>"` replaces only the fields it
gives; a file with a new name adds a workflow. The smallest one declares the repository strict,
so navigator blocks a skipped step (what strict refuses is in
[`navigator.md`](../bundles/meaningfy-navigator/navigator.md#loose-and-strict)):

```json
{ "name": "epic-delivery", "extends": "epic-delivery", "mode": "strict" }
```

`extends` merges one level: a field you give replaces the default's whole field. The default gates
are the targets `project-setup` scaffolds, `full-gates` = `make check-all` (epic-delivery) and
`docs-gate` = `make build-docs` (documentation). A repository whose checks have other names gives the
whole `gates` object, with its own command in the gate it changes and the others copied. This
repository does so with `make validate`: see
[`docs/navigator/epic-delivery.workflow.json`](../navigator/epic-delivery.workflow.json) and
[`documentation.workflow.json`](../navigator/documentation.workflow.json).

```json
{ "name": "epic-delivery", "extends": "epic-delivery",
  "gates": {
    "full-gates": { "kind": "command", "match": "\\bmake validate(?![\\w-])", "run": "make validate" }
  } }
```

This shows the changed gate only. Because `gates` is replaced whole, the real file
[`docs/navigator/epic-delivery.workflow.json`](../navigator/epic-delivery.workflow.json) restates the
other gates too.

The schema is described in [`mods.md`](mods.md#workflow-files).

#### Activation by command

A workflow can start from a command as well as from a skill or an agent: `activate.commands` is a
list of regular expressions, and a Bash command that ran ok and matches one at the start of a shell
segment (quoted text ignored) activates the workflow, then passes through its gates, so the session
lands in the phase that command completes. The release workflow uses it for a `release/` or
`hotfix/` branch created, `gh release create v<major>.<minor>…` and a `git push` carrying a version
tag ([`release.workflow.json`](../../skills/meaningfy-release/assets/workflows/release.workflow.json)).
A command that activates a workflow whose owner skill has not loaded raises a warning naming that
skill. A repository changes the patterns through `extends`, giving the whole `activate` object.

#### Review sets

The `reviews` of [`epic-delivery.workflow.json`](../../skills/epic-delivery/assets/workflows/epic-delivery.workflow.json)
give, per appetite, the reviewers, lenses, check and tester of a stage. From MEDIUM up the tester
runs on its condition, stated once in `epic-delivery`'s stage loop (Prepare), which includes a
stage that touches a security surface. Each stage gets one `correctness`+`design` run, and
`reviewers` is the ceiling a turn may spawn. From MEDIUM up the last stage's run gives way to the
epic-end set. From LARGE up the deep review, three runs (`correctness`, `design`, `security`), runs
when the lead's mark records a risk for the stage (`risk_reviewers`), and each entry from LARGE up
also has a `small_stage`:

```json
"small_stage": { "max_added_lines": 150, "reviewers": 0, "lenses": [], "exclude": ["tests/", "docs/"] }
```

It marks a stage whose added lines, outside the excluded folders, are at or under the limit: no
review run, and the PR body says `review: skipped (small stage)`. When the lead may use it, and what it records, are owned by
[`epic-delivery`](../../skills/epic-delivery/SKILL.md) (*The loop of a stage*); navigator shows the
small figure beside the full set and checks the over-spawn against the full set; at MEDIUM there is
no small figure to show. A repository can
change the limit or the lenses in its own `docs/navigator/epic-delivery.workflow.json`; as with
`gates`, it then gives the whole `reviews` object.

#### Delivery decisions

Delivery decisions are recorded under `## Delivery decisions` in the change's
`evidence/decisions-log.md`, a file Navigator does not hash, so recording one does not mark the
clarity gate stale, while an edit to `design.md` does. A
clarity-gate run after the last `design.md` edit, even in the same turn, is not marked stale either. What gets
recorded there, and when, is owned by [`epic-delivery`](../../skills/epic-delivery/SKILL.md).

## Command → driving Meaningfy discipline

Which skill owns each verb. This is the concrete
"how is it used", and the single-owner map EPIC-05 builds the methodology on
(so no behaviour is owned twice — RISK-4).

| OpenSpec verb | Driven by |
|---|---|
| `explore` | [`epic-planning`](../../skills/epic-planning) elicitation |
| `propose` | [`epic-planning`](../../skills/epic-planning) (shapes the EPIC = proposal.md) |
| derive PLAN | [`epic-planning`](../../skills/epic-planning) (design.md + tasks.md) + [`bdd-gherkin`](../../skills/bdd-gherkin) authors `.feature` coverage as a **design-phase** PLAN artifact off the SHALL+GWT |
| clarity gate | [`clarity-gate`](../../skills/clarity-gate) (semantic ≥9/10 on the PLAN **incl. scenario coverage**) |
| `apply` | `test-driven-development` (step definitions + code) + [`cosmic-python`](../../skills/cosmic-python) (incl. `PR-SURVEY-FIRST`) |
| `verify` | [`meaningfy-code-review`](../../skills/meaningfy-code-review) + `verification-before-completion` |
| `sync` / `archive` | spine convention (deterministic; kept out of the LLM path) |

> The clarity gate (PLAN, semantic) and `openspec validate --strict` (structure,
> CI) are complementary — see [`README.md`](spine.md#two-gates-two-natures).

## superpowers ↔ spine

`superpowers` is optional, for contributors (`writing-skills`). It provides **disciplines**, **not** a
parallel spec system. In a spine repo the artefacts of outside method skills land in
`openspec/changes/<id>/`, never a `docs/superpowers/` tree (a Binding in the repo `CLAUDE.md`
enforces this). Three of its skills ship here as wrappers in `meaningfy-core`
(`test-driven-development`, `systematic-debugging`, `verification-before-completion`); both ship the
same names, so switch the `superpowers` plugin off unless you need `writing-skills`. Map:

| superpowers | role here | lands as |
|---|---|---|
| `brainstorming` | thinking method during `explore` / shaping | feeds the **EPIC** (`proposal.md`) — not a separate `docs/superpowers/specs/` design |
| `writing-plans` | **superseded** inside a spine repo | the **PLAN** (`design.md` + `tasks.md`), derived by [`epic-planning`](../../skills/epic-planning/SKILL.md) and gated by [`clarity-gate`](../../skills/clarity-gate/SKILL.md) |
| `subagent-driven-development` / `executing-plans` | execution harness | runs `tasks.md`, tracked via `/openspec-apply-change` |

The three skills that ship here as `meaningfy-core` wrappers keep their names and roles:

| `meaningfy-core` skill | role here | lands as |
|---|---|---|
| [`test-driven-development`](../../skills/test-driven-development/SKILL.md) | the build discipline | `apply`: TDD inside [`cosmic-python`](../../skills/cosmic-python/SKILL.md) layers |
| [`systematic-debugging`](../../skills/systematic-debugging/SKILL.md), [`verification-before-completion`](../../skills/verification-before-completion/SKILL.md) | quality disciplines | used during `apply` / `verify` |

**Why:** one durable, traceable spec system (the spine), not two. The lifecycle (archive, grooming,
the orientation index) is owned by [`spec-stewardship`](../../skills/spec-stewardship/SKILL.md). Why the
three are owned here, and not forked as a fallback, is decision D-5 of the `agent-runtime` change.
