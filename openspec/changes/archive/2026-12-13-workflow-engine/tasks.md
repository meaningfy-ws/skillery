> Derives from: EPIC `workflow-engine` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md), tables in [`plan-tables.md`](plan-tables.md).

Four stages. Each task that adds logic is test-first (`make mods`). Scenarios are in
`specs/*/spec.md` of this change. A task that adds, changes or removes a strict rule edits
`STRICT_RULES` (`lib/strict.ts`) and `hooks.yaml` together, so `mod_bindings_match` stays green.
**Read `design.md`, *Delivery decisions* first:** stage 1 changed tasks 2.2 (DD-2, DD-3, DD-8),
2.7 and 3.2 (DD-5), 3.1 (DD-4), 3.3 (DD-6), 3.4 and 4.3 (DD-7) and 3.9 (DD-5, DD-6).

## 1. Proof and comparison (stage 1, DEC-4)

- [x] 1.1 Spike, runtime: in the installed plugin layout `hook.mjs` imports `hook.ts` and `lib/*.ts`; a failed import, a throw and a 26 s run each end in a decision; what Claude Code does on a hook timeout and a non-zero exit; whether `gate.mjs` can write `<store>` from a sandboxed Bash (fallback: the runner runs outside the sandbox, the denial says so). Evidence: `evidence/spikes.md` (`design.md#d-2`, `#d-7`).
- [x] 1.2 Spike, input: save trimmed, redacted transcripts (CLI, Orca, with subagents, resumed) under `mods/navigator/lib/fixtures/`; check each T-3 source against them, that entries are flushed before `PreToolUse`, and what fires `UserPromptSubmit` (typed prompt, slash command, task notice, message from another session). Fallbacks: an unflushed entry is taken from the hook's own stdin; a prompt source that cannot be told from a person's is not logged (`design.md#d-2`, `#d-4`).
- [x] 1.3 Spike, output: in Orca and in a subagent, whether `systemMessage` shows to the person, `additionalContext` reaches the model on each event, and `Stop` carries `stop_hook_active`. Fallbacks: where `systemMessage` does not show, the model's reason says "ask the person; the navigator guide lists the ways"; where `PostToolUse` context does not reach the model, the report goes out at the next `UserPromptSubmit` (`design.md#d-6`, `#d-12`).
- [x] 1.4 Proof: does the in-app module load in an Orca session? Record yes or no (`design.md#d-1`, RISK-2).
- [x] 1.5 Complete `inputs/research-engines.md` from code: Exarchos, Correctless, Contentful `SPEC.md`, forge-editor; confirm or drop each "we lack" row (`design.md#d-11`).
- [x] 1.6 Confirm or change `design.md#d-15` with evidence; a seventh confirmed gap goes to the owner (DEC-10). Replace → stop and re-shape.

## 2. Core: gates that check results (stage 2)

- [x] 2.1 Test lanes: `make mods` runs tests beside `lib/` (`mods/*/*.test.ts`), and `tsconfig.json` includes `hook.ts` and `hook-io.ts` (`design.md#d-1`).
- [x] 2.2 `lib/transcript.ts` per T-3: ids per block and kind, offset at the last newline, unknown entries skipped, repository reads first on a full replay; property tests INV-2 and INV-3 (`design.md#d-2`).
- [x] 2.3 Schema in `workflowError`: kind `check` (`run`, `inline`, `timeout`), `guards`, phase `deny`; each malformed form is reported (`design.md#d-3`, `#d-5`, `#d-9`).
- [x] 2.4 `lib/gate-check.ts`: tree key, result state, placeholders; the `GatePassed` signal in `reduce` and `advanceOn`; tests: release moves from `validate` to `merge`, the next phase (T-2); a commit of only `handover.md` keeps the key (`design.md#d-3`).
- [x] 2.5 `gate.mjs` runner: accepts only `<workflow>/<gate>`, key before and after, kill limit, write by rename, exit passed through (`design.md#d-3`).
- [x] 2.6 `matchesCommand` in `gatesAfterCommand`, `onCommand` and `advanceOn`; tests: `echo make validate`, `grep "terraform apply" notes.md`, `gh pr create --base "develop"` (`design.md#d-3`).
- [x] 2.7 Strict by default, `"mode": "loose"`, malformed file stays strict; a denial returns a reason for the model and a message for the person (`design.md#d-6`).
- [x] 2.8 `lib/guard.ts`: normaliser, recognition and tree per row of T-1, decision by `guards`; the commit rule counts subagent skill loads; the spawn rule denies, no rewrite; property test INV-1; one test per recognised and per bypass form (`bash -c`, `env`, `git --no-pager`, `gh api`, and each form of DD-10) (`design.md#d-5`, `#d-1`, DD-10).
- [x] 2.9 Boundary test: the new core files import no skillery-specific module (`design.md#d-1`).
- [x] 2.10 The list of role rules in `lib/guard.ts`: asked with and without an active workflow, deny becomes warn when loose; tested with a rule of the test's own (DD-11).

## 3. Hook adapter and hardening (stage 3)

- [x] 3.1 `hook.mjs` launcher: deadline, catch, the built-in pattern list, `NAVIGATOR_DISABLE`; tests: throw, hang and failed import, each in a spine repository, outside one, and loose; no denial on an event other than `PreToolUse` (`design.md#d-7`, DD-4). The list also holds `pkill -f`, `pkill --full` and `killall` for calls with an `agent_id`, with a test (DD-12).
- [x] 3.2 `hook.ts`, `hook-io.ts`: store, cache, replay, guarded actions and role rules (DD-11) end to end, a warn's text reaching the calling model also in a subagent in Orca; measure a full replay of a 10 MB transcript under 2 s and other calls under 300 ms at p95 (`design.md#d-2`, `#d-5`).
- [x] 3.3 `UserPromptSubmit`: acts log, mode, accept, consent answer; `deviations.md` written once per key (`design.md#d-4`).
- [x] 3.4 `lib/protect.ts`: protected paths for the four tools, `hook.mjs` denied, `gate.mjs` allowed, lifted when loose; a `Bash` command that sends `navigator:` or `/navigator` to a session is denied, with a test (`design.md#d-8`, DD-7).
- [x] 3.5 Phase limits in `PreToolUse`; `epic-shaping` is not activated by a re-gate once a task is ticked (`design.md#d-9`).
- [x] 3.6 `Stop` check: failed since the last prompt, lead only, `stop_hook_active` (`design.md#d-10`).
- [x] 3.7 Reminder from `SessionStart` and `UserPromptSubmit`, naming runner commands; remove `prompt.compose` (`design.md#d-14`).
- [x] 3.8 `lib/progress.ts` and the report from `PostToolUse` (`design.md#d-12`).
- [x] 3.9 `hooks.json` declares the events of D-1 beside `modules`; `tools/bundle_gen` accepts a mod with both and leaves `lib/fixtures/` out of the bundle, with a test; `register.tsx` stops deciding; the display goes (`design.md#d-1`, `#d-13`).

## 4. Migrate the eleven workflows and document (stage 4, DEC-9)

- [x] 4.1 Migrate the nine defaults and the two `docs/navigator/` files per T-2 (that session runs loose); the `reviews` block keeps its shape; `make bundles` (`design.md#d-3`, `#d-5`).
- [x] 4.2 One test per file, with the refused and allowed cases of T-2 (`design.md#d-5`, RISK-5).
- [x] 4.3 Docs: `docs/environment/navigator.md` (strict default, the person's verbs, overriding a check, known leaks), `docs/development/mods.md` (both runtimes, working on the engine, the number of mods), navigator text in `epic-delivery`, `guardrails`, `spec-stewardship`, `test-strategy` (`design.md#d-4`, `#d-6`).
- [x] 4.4 `tests/features/`: rewrite the band scenarios; add `workflow-engine.feature` for guarded actions, and an `@manual` feature for the Orca demo of the six proofs (`design.md#d-12`, `#d-5`).
- [x] 4.5 CHANGELOG `Unreleased`: **BREAKING** strict by default, display removed, the opt-out (DEC-5, `design.md#d-6`, `#d-13`).
- [x] 4.7 No Fresh-session offer at a stage merge inside an open EPIC (an open change whose `tasks.md` has an unticked build box); a merged PR after the archive still offers it: `session-thresholds.json` `task_boundary`, `docs/environment/navigator.md` (compaction after a stage merge), a `hygiene.test.ts` test, `navigator.md` out of `EXEMPT` in `tests/test_flow_delivery_text.py` (session-boundary-navigator seed, scope added by the owner 2026-12-13, DD-44).
- [x] 4.6 (demo skipped by the owner, `evidence/acceptance.md`) `make validate` green; run the `@manual` feature in Orca and record it in `evidence/acceptance.md` (`design.md#goals--non-goals`).

## Roadmap

Stage 1 decided that the rest runs (1.6, DD-1). Stage 2 needs 2.1 first; 2.8 needs 2.2 to 2.4 and 2.6;
2.10 needs 2.8. Stage 3
needs stage 2; 3.1 and 3.2 first, 3.9 last. Stage 4 needs stage 3; 4.1 before 4.2, 4.6 last.

- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6
- [x] 2.1 · [x] 2.2 · [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6 · [x] 2.7 · [x] 2.8 · [x] 2.9 · [x] 2.10
- [x] 3.1 · [x] 3.2 · [x] 3.3 · [x] 3.4 · [x] 3.5 · [x] 3.6 · [x] 3.7 · [x] 3.8 · [x] 3.9
- [x] 4.1 · [x] 4.2 · [x] 4.3 · [x] 4.4 · [x] 4.5 · [x] 4.7 · [x] 4.6

## Verification

`make mods`, `make validate` and `openspec validate workflow-engine` pass, and the `@manual` demo
shows the six proofs in Orca.
