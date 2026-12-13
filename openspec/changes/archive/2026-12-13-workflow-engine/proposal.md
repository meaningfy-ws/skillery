# EPIC: A solid workflow engine (refactor the navigator)

> **Golden thread.** Parents: the living specs `session-navigation`, `workflow-definitions` and
> `drift-detection` (modified). Split out of `agent-runtime` on 2026-12-11, where it was stage 1
> ("workflow engine: keep, enforce, harden", that EPIC's DEC-19 to DEC-26); this EPIC supersedes those
> decisions and re-numbers them below (each carried DEC names its old id in brackets). Seeds:
> [`inputs/seed.md`](inputs/seed.md); the engine comparison seed (moved here from `agent-runtime` on
> 2026-12-11) is [`inputs/research-engines.md`](inputs/research-engines.md); the owner's words are in
> `../agent-runtime/inputs/qa.md`, rounds 3 and 4. Q&A: [`inputs/qa.md`](inputs/qa.md).
> Siblings: `agent-runtime`, whose stages 3 and 4 build their guards on this engine (its DEC-25);
> `evidence-scope`, the method text behind DEC-7 (a gate checks a result, not an activity).

**Status:** shaping; round 1 answered (Q-1, Q-3, Q-5, Q-7 here; Q-2, Q-4, Q-8 in `agent-runtime`
round 4); round 2 answered ("as you recommend"). Shaped; readiness check passed 2026-12-11. Round 3
(2026-12-12, from the attack on the PLAN) added DEC-13 to DEC-16.

## Appetite

**LARGE** (owner, Q-3). Several related capabilities of one existing system (gates, state, strict
mode, reporting) are reworked and its 11 workflow files migrate; no new bundle. A hardening list
longer than the cut rule (DEC-10) goes to the owner as a logged re-shape, not silent growth.

## Why

The navigator has the shape of a workflow system (phases, gates, state, 11 workflow files, about
7,800 lines with tests), but it does not hold agents to it: it is loose by default, a broken strict
rule allows, its refusal text tells the model how to switch it off, the model may edit the file that
turns strict on, and several gates pass on a command being typed rather than on its result (see the
seeds). Its display is not visible in the owner's client. The owner does not trust a procedure
written only in Markdown and wants the existing engine refactored, not deleted, into one that moves
agents through states with deterministic checks. Now, because `agent-runtime` stages 3 and 4 put
their guards on this engine.

## Solution outline

The outcome, not the design.

1. **Proof and comparison first.** The engine's state and strict checks are shown to run in an Orca
   session (or the gap is named); the comparison in `research-engines.md` is completed from code,
   not pages; each "we lack" row is confirmed or dropped against our code. Ends in a recorded
   decision: harden ours, or replace it with a named engine (DEC-4).
2. **Gates that check results.** Every gate that matters is a check the engine runs itself at the
   transition, and the move happens only if it passes (DEC-7). The model requests a transition; it
   never writes state or workflow files (DEC-8).
3. **Enforced by default.** Strict everywhere; a person-only opt-out; a broken rule denies, with a
   named escape; no stopping while a gate is open; per-state tool limits where the comparison
   confirms them (DEC-3, DEC-4).
4. **A small progress report** after a phase change, a gate result or a stage end replaces the
   status line and band: an inline card in Orca, a text line elsewhere (DEC-2).
5. **All eleven workflows at once.** Every workflow file moves to the new gates in the same stage,
   each proved by its own test (DEC-9).

## Key decisions

- **DEC-1**: Refactor, keep what exists. The engine (`mods/navigator`), the `meaningfy-navigator`
  bundle, the 11 workflow files, the review sets in `epic-delivery.workflow.json` and the three
  living specs stay and are modified, not removed. Reason: the owner's words ("do not delete what
  exists ... refactoring of the navigator into a solid workflow system"). Rejected: retirement
  (`agent-runtime` DEC-2, DEC-4, DEC-5); a rewrite from scratch. (`agent-runtime` DEC-19.)
- **DEC-2**: The status line and band go; a progress report appears only after a phase transition,
  a gate passed or failed, or a stage end. In Orca one self-contained inline HTML card (a new file
  under 512 KB in `ORCA_CHAT_SCRATCH_DIR`, skill `orca-native-chat:orca-chat-visuals`); elsewhere one
  text line. Content: change, phase, stage n of m, tasks done of total, gates passed, failed and open,
  next step. The engine produces the data; the model renders it (owner, Q-4). Rejected: a
  continuous display; a dashboard. (`agent-runtime` DEC-20.)
- **DEC-3** *(owner, Q-1)*: Strict is the default everywhere. Opt-out: a repository's own
  workflow file naming `"mode": "loose"`, or a person's session command; the refusal text no longer
  names the way out and the model may not write the file. Rejected: no opt-out; loose by command
  only. (`agent-runtime` DEC-21.)
- **DEC-4**: The first task proves the engine runs in Orca and completes the comparison; hardening
  follows only the confirmed gaps (candidates: state outside the model, explicit transitions, guard
  conditions, fail closed, anti-bypass, per-phase tool limits, a Stop-time check, a loop bound). The
  task ends in a DEC: harden ours or replace it, with evidence. Prior: harden ours.
  (`agent-runtime` DEC-22.)
- **DEC-5** *(owner, Q-2)*: A MAJOR version (4.0.0) when this EPIC ships: strict becomes the
  default and the display goes; CHANGELOG names both and the opt-out. `agent-runtime` then needs no
  MAJOR of its own. Rejected: a MINOR with a warn-only release
  first. (`agent-runtime` DEC-23.)
- **DEC-6**: The engine core carries no skillery-specific names, so it can be extracted later. No
  separate package, repository or bundle now. (`agent-runtime` DEC-24.)
- **DEC-7** *(owner, Q-5)*: A gate checks a result, not an activity: the engine runs the check
  itself at the transition (an exit code, a file's content, a state read from git or `gh api`) and
  caches the result per commit; a slow check may instead read a result file written by the check
  itself, never by the model. A gate that matches a typed command is kept only as a trigger to run
  its check, never as the pass. The gates guarding commit, merge, publish and archive change first.
  The workflow file names each check; the `criteria` prose stays as the human-readable statement.
  Rejected: running every check live; result checks on the risky gates only.
- **DEC-8** *(owner, Q-6)*: One writer of state. State stays derived from events and files, never
  written by the model; a transition is checked by the engine before it happens. A transition marked
  human clears only on the person's own prompt. Rejected: an explicit state file.
- **DEC-9** *(owner, Q-7)*: All eleven workflow files migrate to the new gates in one stage, each
  with its own test. The `reviews` block of `epic-delivery.workflow.json` keeps its shape; if the
  migration must change it, `design.md` logs the new shape, because `delivery-economy` stage 2
  edits that block after this migration merges (its DEC-3, DEC-12). Rejected: a release pilot first
  (the shaper's recommendation); epic-delivery first.
- **DEC-10** *(owner, Q-3)*: Cut rule: the hardening takes only gaps the comparison confirms; more
  than six confirmed items go to the owner as a logged re-shape. (`agent-runtime` DEC-26.)
- **DEC-11**: Split from `agent-runtime` (owner, 2026-12-11, that EPIC's Q-30 answered "split").
  `agent-runtime` keeps triggers, the role inventory and subagent enforcement. Order (owner,
  `agent-runtime` Q-32): this EPIC's comparison runs alongside `agent-runtime`'s triggers and
  inventory stages; its enforcement stage waits for this EPIC's harden-or-replace DEC;
  `delivery-economy` stage 2 waits for the migration (DEC-9).
- **DEC-12** *(owner, Q-8)*: Both runtimes. Command hooks over a small engine library do the
  enforcing, so it holds in the CLI, the desktop app, Orca and subagents; the in-app module
  (`register.tsx`) stays as an optional extra. Reason: `mods/navigator/hooks.json` wires the engine
  only as an in-app module, while command-hook mods fire in Orca and in subagents. Rejected: the
  in-app module only.
- **DEC-13** *(owner, Q-9)*: The existing spawn rule moves to the command hook as a denial
  (over-spawn, and an explicit model above the caller's); the silent model rewrite goes. Rejected:
  dropping the rule until `agent-runtime` stages 3 and 4; keeping the rewrite.
- **DEC-14** *(owner, Q-10)*: A command that needs consent (for example `terraform apply`) is a
  guarded action: denied until the person answers the card. Rejected: a warning only.
- **DEC-15** *(owner, Q-11)*: Only ship points are guarded: a pull request that is not a draft, a push
  to a main or develop branch, a merge, a release, an archive. Work in progress passes. Rejected:
  guarding every push.
- **DEC-16** *(owner, Q-12)*: When the engine fails before it knows the mode, guarded actions are
  denied in a repository with `openspec/` or `docs/navigator/` and allowed elsewhere. Rejected:
  always allowing.

*Logged narrowing (2026-12-12):* outline item 3 says "no stopping while a gate is open". The PLAN
(D-10) blocks a stop only when a check failed since the person's last prompt, because an open gate is
normal in conversation.

## Risks

- **RISK-1**: Strict by default refuses a commit or an archive in a repository that ran loose.
  Medium, medium. Mitigate: the opt-out (DEC-3), a refusal naming its reason, MAJOR (DEC-5); the owner
  is the only installer. (`agent-runtime` RISK-8.)
- **RISK-2**: The engine does not run in Orca as assumed; the owner's sense that the workflow is
  followed comes from the skill text. Unknown, high. Mitigate: the proof first (DEC-4); if it does
  not run, say what carries the checks there before hardening anything. (`agent-runtime` RISK-9.)
- **RISK-3**: The comparison finds a clearly better engine and hardening ours is wasted. Low.
  Mitigate: comparison first, harden-or-replace DEC. (`agent-runtime` RISK-10.)
- **RISK-4**: A hook cannot draw into an Orca reply, so the card depends on the model and may be
  skipped. Mitigate: the spike; fallback the text line; the report is advisory.
  (`agent-runtime` RISK-11.)
- **RISK-5**: Migrating all eleven at once (DEC-9) breaks a workflow that works today, and a fault
  shows in many at the same time. Medium, medium. Mitigate: the existing tests in
  `mods/navigator/lib` stay green; one test per workflow file proving its gates pass and refuse; the
  engine's gate changes land and are tested before the files move, inside the same stage.
- **RISK-6**: A gate that runs a check (for example `make validate`) is slow or flaky and stalls the
  session. Mitigate: the per-commit cache and the check-written result file (DEC-7).

## Rabbit-holes

- A generic configuration language, a plug-in API or a package (DEC-6).
- External engines (Temporal, LangGraph and similar): they own the agent loop, Claude Code already
  does; out (seed conversation).
- Modelling every step: states stay coarse, about five to seven per workflow.
- Chasing gaps other engines show but ours does not have (DEC-10).
- A rich display (DEC-2).

## No-gos

- No removal of the engine, the bundle, the workflow files, the review sets or the three specs (DEC-1).
- No change to the review sets' content; that is `delivery-economy`'s (DEC-9 keeps their shape).
- No separate package, repository or bundle for the engine; no extraction work now (DEC-6).
- No status line, band or continuous display (DEC-2).
- No role inventory, and no new spawn-model or sandbox-bypass guards: `agent-runtime` stages 3 and 4
  (DEC-13 only moves the rule that exists).
- No test-economy, review or CI policy work: `delivery-economy`.
- No claim of a security boundary: the engine is a guard rail; CI and review stay the boundary.

## What the EPIC must prove (owner, round 2)

1. In an Orca session the engine reads state and a strict check refuses a transition whose check
   fails, naming the reason, without naming the opt-out.
2. A gate passes only when its check passes: `make validate` typed and failing does not pass
   `validated`.
3. The model cannot move state, clear a human gate or loosen strict mode by editing a file.
4. A broken strict rule denies, and the named escape works.
5. The progress report appears after a phase change, a gate result and a stage end.
6. Each of the eleven workflows passes and refuses under the new gates in its own test; the
   existing tests stay green; `make validate` passes.

---

## What Changes

- **BREAKING**: strict mode is the default; the status line and band are removed (MAJOR).
- Gates become checks the engine runs; the workflow file schema names each check.
- Enforcement moves to command hooks over a small engine library; the in-app module stays optional
  (DEC-12).
- One writer of state; human gates cleared only by the person; per-state tool limits and a Stop-time
  check where confirmed; fail closed with a named escape.
- A progress report after phases, gates and stage ends.
- All eleven workflow files migrated to the new gates in one stage.
- Navigator text in `epic-delivery` `stage-loop.md`, `guardrails`, `spec-stewardship` and
  `test-strategy` updated for strict by default and the report.

## Capabilities

### New Capabilities
- none (the progress report is a requirement of `session-navigation`).

### Modified Capabilities
- `session-navigation`, `workflow-definitions`, `drift-detection`.

## Impact

`mods/navigator` (gates, state, strict mode, display removed), the 11 `*.workflow.json` files in their
host skills, `tools/repo_lint` and `tools/bundle_gen` where they read workflow files, `hooks.yaml`,
`docs/environment/navigator.md`, `docs/development/mods.md`, four skills' navigator text, tests and
`tests/features/`, `CHANGELOG.md`, `VERSION`.

## Reconciliation (as delivered)

| Stage | Delivered | PR |
|---|---|---|
| 1 | Proof and comparison; the decision that the rest runs (DD-1) | #453 |
| 2 | Core: gates that check results | #474 |
| 3 | Command hooks decide; protected paths, per-phase limits, Stop check, progress report; display removed | #489 |
| 4 | The workflow files migrated to check gates (DD-43); docs, features, CHANGELOG; 4.7 added (DD-44) | #494 |

What Changes, Capabilities and Impact hold as delivered, with three differences:
- `VERSION` is not bumped here: the MAJOR goes with the release (`meaningfy-release`).
- Five workflow files keep their gates as triggers that guard nothing (DD-43); the four that guard
  ship, merge, publish or archive are migrated.
- Proofs 1, 4 and 5 were not shown live in Orca: the owner skipped the demo on 2026-12-13
  (`evidence/acceptance.md`). The tests cover them; `PostToolUseFailure`, DD-5 and the 300 ms budget
  stay unconfirmed live.
