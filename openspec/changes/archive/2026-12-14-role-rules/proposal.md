# EPIC: Role rules in the engine, and test control

> **Golden thread.** Parents: the archived changes `agent-runtime` (its D-9, D-10, T-1, T-4, T-6,
> the moved tasks 4.5 to 4.10) and `delivery-economy` (its D-8 to D-11, D-13, T-2, the moved tasks
> 3.1 to 3.8, open O-2 and O-4), both under
> [`../archive/`](../archive/2026-12-13-agent-runtime/design.md); the engine it builds on,
> [`../archive/2026-12-13-workflow-engine/design.md`](../archive/2026-12-13-workflow-engine/design.md)
> (DD-11, DD-12, DD-25). Issues #327, #441, #446 (in part, from `agent-runtime`) and #367. Seed:
> [`inputs/seed.md`](inputs/seed.md); answers: [`inputs/qa.md`](inputs/qa.md).

**Starts after:** `workflow-engine` archived (done: #495, 2026-12-13). Siblings that edit the same
files and start too: `review-restructure` (`epic-delivery` text, the review sets in the workflow
file) and `lead-economy` (`guardrails`, `epic-delivery`). Whichever lands second rebases.

## Appetite

**LARGE** (DEC-1). Several related capabilities change, the role rules, the wait hook, the builder
denials, the test queue profile and three test rules, across two mods, two skills and the scaffold.
No boundary moves between owners: every piece has its home already, and the data file exists.

## Why

The role inventory ships, but nothing reads its rules. A subagent can still kill another session's
processes with `pkill -f`, a spawn can still inherit Opus without anyone noticing, and a builder can
still run the full gate or `uv sync` in a shared tree, which makes parallel sessions wait for each
other and breaks a builder's neighbour. The engine that can enforce rules for subagents is now
archived on `develop` and holds an empty rule list waiting for them.

## Solution outline

Two stages, one pull request each.

1. **Spawn, bypass and kill rules** (the old `agent-runtime` tasks 4.5 to 4.10). The rules are pure
   functions in the navigator mod, given the call and the role inventory, and the engine asks them on
   every call of the lead and of subagents, with or without an active workflow. A pattern kill by a
   subagent is denied at once; a spawn that passes no model where its role asks for one, a fork
   without a stated reason, and a sandbox bypass outside the role's command families only warn, with
   a marker the audit counts. A repository may replace a role's denied commands in its own file. The
   rules run over the recorded spawns and bypasses before they are switched on, so the families are
   corrected from real calls.
2. **Test control** (the old `delivery-economy` tasks 3.1 to 3.8). Builders are denied the heavy
   lanes and `uv sync`, as data in the same inventory. The wait hook denies the three waits built
   from `tail`. The lead seeds at stage start and every builder brief carries one guards line.
   `test-strategy` states three rules that stop a paid run from being repeated. `project-setup`
   gains an opt-in test queue profile in one make file; without the option a scaffold is unchanged.

The outcome: the denials hold in every repository session where the engine runs, the warnings are
counted, and the audit of the next delivered EPIC can decide the switch from warn to deny.

## Key decisions

- **DEC-1**: Appetite LARGE (planner), two stages in the order the owner set: the role mechanism
  first, test control second, because the builder denials are data of that mechanism (owner,
  2026-12-14). Rejected: starting the parts of test control that need no mechanism first (the seed
  allowed it).
- **DEC-2**: The decisions of the source PLANs stand as written: `agent-runtime` D-9, D-10 and the
  T-1 rows, `delivery-economy` D-8 to D-11. This EPIC writes no new rule semantics; it builds them.
  Rejected: re-opening warn against deny for the builder denials (they deny at once: DE D-10).
- **DEC-3**: The engine-facing tasks re-check E-1 to E-5 against the archived engine at stage 1's
  start, with file and line, and no longer wait (seed note). Read on 2026-12-14: E-1 to E-5 are
  present (`hook.ts` asks `ROLE_RULES` before the workflow check; `lib/shell.ts` normalises;
  `hook.mjs` holds the kill patterns; loose turns deny into warn).
- **DEC-4**: Our rules stay outside the engine's core: `lib/role-rules.ts` imports only
  `lib/shell.ts`, and the adapter `hook.ts` hands the list to the engine. Reason: the engine's
  boundary test forbids a core file to import a skillery-specific module (its DD-19, DD-25).
  Rejected: filling `guard.ts`'s `ROLE_RULES` in place.
- **DEC-5**: The switch from warn to deny is not part of this EPIC. It is its own pull request after
  one delivered EPIC's audit (D-10). This EPIC drafts its issue only.
- **DEC-6** (O-2, owner, 2026-12-14): the delivery baseline is not run here. It compares review
  sets, which `review-restructure` delivers and measures; the feature goes to that EPIC as a todo, and
  this EPIC's acceptance records it as not run. Rejected: running it here; retiring it.
- **DEC-7** (O-4, owner, 2026-12-14): every builder brief carries one stop line: after 3 gate runs in
  a row with no new passing test (the fixer's `fixer_max_red_runs`), stop and report what was tried.
  Rejected: a counter in the engine (new engine work); nothing.
- **DEC-8** (owner, 2026-12-14): acceptance by hand tries one headless session with `--plugin-dir` on
  the branch's bundles; if the hook does not load there, each `@manual` scenario is proven by recorded
  hook inputs through the real `hook.mjs`, and the model run is recorded as due after the next
  release. The archive does not wait for it. Rejected: blocking the archive; the real hook only.
- **DEC-9** (owner, 2026-12-14): outside a git repository the engine, and so the role rules, do not
  run. Accepted and documented in `navigator.md`. Rejected: asking the rules before the session lookup.

## Rabbit-holes

- The builder card is at its 2,048-byte cap; the guards line (and a stop line if DEC-7 takes it) are
  paid for by shorter sample values, never by dropping a field.
- Families tuned to every bypass ever seen. The replay corrects them once; the rest is the warn
  period's job.
- A complete shell parser. The normaliser's forms are those of T-1; `pgrep … | xargs kill` stays an
  accepted, documented leak.
- The queue package's code. Skillery pins a tag of `rdf-persistence-test-control` and copies nothing.
- Tuning testmon for non-Python files.

## No-gos

- No switch of `spawn-model` or `sandbox-bypass` to `deny` (DEC-5).
- No change to the engine's core files beyond what wiring the list needs; no second spawn hook.
- No new rule, family or role beyond the source PLANs, except a family correction the replay shows.
- No queue code in skillery; no queue in CI; no change to a scaffold made without `--test-queue`.
- No edit of `guardrails`' waiting text (it stays true; DE D-10). Narrowed after gate run 1 (G-6):
  the subagent-dispatch delta asks one size-neutral sentence on a fork's reason, which has no other
  home.
- No posting of the issue drafts or closing notes without the owner's yes.

---

## What Changes

- `mods/navigator/lib/role-rules.ts` (new): role of a call, command match, the denied commands with a
  built-in kill fallback, the spawn and bypass rules, the repository file.
- `mods/navigator/hook.ts`, `hook-io.ts`: the list handed to the engine; the inventory read from the
  mod's `data/` and from `docs/navigator/role-inventory.json`.
- `tools/bundle_gen/gen.py`: the inventory in `MOD_DATA`; `strict.ts` and `hooks.yaml`: the rule ids.
- `mods/no-poll-loops`: three `tail` shapes.
- `skills/guardrails/assets/role-inventory.json`: the builder's denied commands; family corrections.
- `skills/epic-delivery`: seed order and T1 in `stage-loop.md`, the guards line in `builder-brief.md`.
- `skills/test-strategy/references/software.md`: three rules beside the ladder.
- `skills/guardrails/SKILL.md`: one sentence on a fork's reason; `agent_audit.py`: the switch line
  counts only the spawn and bypass markers.
- `skills/project-setup`: `--test-queue`, `test-control.mk`, lane variables, the lane-check test.
- Docs: `navigator.md`, `hooks.md`, `mods.md`, `testing-setup.md`, CHANGELOG.

## Capabilities

### New Capabilities
- `test-control`: the wait hook's `tail` shapes, builder denials, seed and guards.

### Modified Capabilities
- `role-inventory`: the repository file, denied commands for subagents only, the three role rules.
- `subagent-dispatch`: the `fork-reason:` line; the wait hook's wider denial.
- `test-strategy`: three rules; the ladder's queue name.
- `lean-project-templates`: the opt-in test queue profile.

## Impact

The navigator and no-poll-loops mods, the `meaningfy-core` inventory, `epic-delivery`,
`test-strategy`, `project-setup` and their docs. Installers get new denials for subagents in every
repository session where the navigator bundle runs; the lead is never denied by these rules.

## Delivered

| Part | PR | Merge |
|---|---|---|
| PLAN | #503 | 146fcf09 |
| Stage 1: spawn, bypass and kill rules (tasks 1.1–1.18) | #511 | 1d1f3bf0 |
| Stage 2: test control (tasks 2.1–2.12) | #516 | fd4f9525 |

What Changes, Capabilities and Impact hold as delivered, with three additions (decisions in
`plan-tables.md` T-4): the scaffold's `linkml` pin moved to 1.12.1 so an opted-in project resolves
(D-28); the lane check needs the `or` selection parenthesised, through a `UNIT_OR_FEATURE` lane
variable (D-30); the builder denials also read through `uv run` options and `python -m` (D-30).
Promised and not delivered: the `delivery-baseline.feature` run (DEC-6), left as a todo in the
feature file (D-29). The switch from warn to deny stays out of this EPIC (D-10).
