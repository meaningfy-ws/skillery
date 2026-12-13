# Attack and clarity gate, run 1: workflow-engine PLAN

Scope: `design.md` + `tasks.md` as of 2026-12-11, checked against `mods/navigator` (register.tsx,
io.ts, hooks.json, lib/workflow.ts, strict.ts, process-drift.ts, state.ts, phase.ts),
`tools/bundle_gen/gen.py`, `tools/repo_lint/lint.py`, `Makefile`, `hooks.yaml`,
`docs/development/mods.md` and the eleven workflow files (9 defaults under
`bundles/meaningfy-navigator/data/workflows/`, symlinks into `skills/*/assets/workflows/`, and
2 `extends` overrides in `docs/navigator/`). `specs/` was not read (being written in parallel).

Claude Code hook facts marked **(unverified)** are from memory, not checked in this run. One fact
is verified in this session: a `PreToolUse` command hook's `additionalContext` reaches the model
(the `quiet-tools` hook injected it into this run).

## Counterexamples (ranked)

Severity: **Critical** = a guarded action is let through, or a workflow deadlocks for good;
**High** = wrong decision in a common case, or a load-bearing assumption with no fallback;
**Medium** = wrong in an edge case, or a task that cannot be done as written; **Low** = cosmetic or
cheap.

### Critical

**C1. A guarded action that needs a gate only it can pass.** D-5: ship, merge, publish and archive
need "every gate of every phase up to and including the current one". Release phase `publish`
holds gate `published`, which matches `gh release create` / `git tag v…` (the publish action
itself); phase `back-merge` holds `back` (`gh pr create --base develop`, a ship); documentation
phase `publish` holds `published` (`gh pr create`, a ship). Each action is denied because its own
gate is not yet `ok`; nothing else can make it `ok`. The worked example's `merged` check
(`reviewDecision`) avoids this only because it was redefined.
*Fix (PLAN change):* define the required gates per action, not per phase: the gates of earlier
phases, plus the current phase's gates that the action does not itself trigger. Put the
per-action gate list in `design.md` now (see C7); do not leave it to task 4.1.

**C2. Check gates stop phases from advancing.** Release, documentation, modelling and
architecting phases have an empty `enter`; they move only through `advanceOn`
(`lib/phase.ts:76-92`), which fires on a `command`, `consent` or `file` gate match. Turning
`validated`, `merged`, `published` or `docs-gate` into `check` gates means no command advances
release past `validate`. The D-5 worked example assumes the workflow reached `merge`, but no
path gets it there.
*Fix (PLAN change):* say how a `check` result advances a phase (for example a `CheckPassed`
signal when a result for the current key turns `ok`, fed to `advanceOn`). Add it to D-3 and to a
task (2.3 or 2.6), with a test that release reaches `publish`.

**C3. The runner and the hook use different cache folders.** D-2: `<cache>` is
`$CLAUDE_PLUGIN_DATA/navigator` when set, else `~/.cache/meaningfy-navigator`. The hook runs with
the plugin environment. `node bin/gate.ts` runs from the model's Bash, which most likely has no
`CLAUDE_PLUGIN_DATA` **(unverified)**. The runner then writes to `~/.cache/…` while the hook reads
`$CLAUDE_PLUGIN_DATA/…`, so the result is never found and every check gate stays `open` for good.
Also, with the Bash sandbox on, a write outside the working folder may be refused **(unverified)**,
so the runner cannot write at all.
*Fix (PLAN change + error row):* use one location both sides compute the same way (from the
script's own path via `import.meta.url`, or a fixed path). Add a spike for sandboxed writes, and an
error-matrix row "runner cannot write its result".

**C4. The default `timeout` of 20 s kills every slow check, in the runner too.** D-3 uses one field
both as the kill limit and as the inline threshold. A gate with no `timeout` (every migrated
`make validate` / `make check-all`) gets 20 s. The runner kills it at 20 s and records `fail
timeout`, so the gate can never pass, and D-10 then blocks `Stop`.
*Fix (PLAN change):* split the field in two: `inline` (true only when the check is fast enough to
run in the hook, ≤ 20 s) and `timeout` (the runner's kill limit, default for example 900 s). The
migration table sets both per gate.

**C5. A slow or crashing hook fails open.** In Claude Code, a hook that times out, crashes or
exits non-zero (other than 2) is a non-blocking error, and the tool call proceeds
**(unverified, but the design's own error row assumes it)**. Ways it happens:
- several inline checks of up to 20 s each, plus the replay, the git reads and the tree key, add
  up to more than the 30 s hook timeout;
- `node` is missing (exit 127);
- the process crashes before the `.mjs` launcher prints JSON.

D-7 ("fail closed") does not hold in any of these cases.
*Fix (PLAN change + error rows):* give the hook its own deadline (for example 25 s of the 30 s):
run inline checks only while budget remains, otherwise deny and name the runner. The launcher
wraps the whole run, not only the import. Add rows for "total inline time exceeds the budget" and
"node not found".

### High

**H1. One transcript entry gives several signals, but they all get one id.** D-2: "the signal id
is the entry's `uuid`". One tool-use entry maps to `SkillCallStarted`, `ToolRan`, `FileTouched`,
`ToolUsed` and `AgentCalled`, and one assistant entry can hold several `tool_use` blocks.
`reduce` drops any repeated id (`lib/state.ts:154`), so it keeps only the first signal. Also,
`seen` is capped at `SEEN_MAX = 200` (`state.ts:63`), so "replay twice gives the same state"
(INV-3) is false past 200 signals.
*Fix:* id = `uuid:blockIndex:kind`. Restate INV-3 as "incremental from the cached offset", or raise
or remove the cap for replay.

**H2. INV-3 is false for state that depends on file and git reads.** An incremental replay applies
`ChangeRead`, `AcceptedRead` and `PlanRead` at each hook call. A full replay (lost cache) applies
them once, at the end. So `phaseAt` becomes "now", every skill loaded earlier has
`at < phaseAt`, `missingExpect` (`lib/process-drift.ts:33`) reports them missing, and
`decideCommit` denies every commit in `apply` after a cache loss. The property test in task 2.1
replays transcripts only, so it cannot catch this.
*Fix:* name which state depends on reads. On a full replay, mark the placement as "placed" with
skills counted from session start (or date `phaseAt` from the transcript). Add a test that
interleaves file reads.

**H3. No signal-coverage table.** D-2 says entries map "to the existing `Signal` kinds" but not
which, and many come from module-only sources: `Started` settings, `SkillLoaded` (`skill.prompt`),
`UserPrompted` (origin `composer`/`bridge`), `SubagentSpawned` model and agent id,
`SubagentFinished` tokens, `TurnEnded` context and cost, `PrMerged` (via `gh`), `AnswerShown`,
`Compacted`, plus root following (`RootFollowed` from edits in another worktree, `AgentRooted`).
Task 2.1 cannot be specified or tested without the table.
*Fix (PLAN change):* add a table with one row per `Signal` kind: its source (transcript field, file
or git read at hook time, or dropped) and its consequence.

**H4. The strict-spawn rule disappears without a decision.** D-1 removes register.tsx's strict
calls, which include `decideSpawn` and the model rewrite (`register.tsx:94-102`). The hook adapter
has no `Agent`/`Task` handling, and the EPIC's no-go gives spawn guards to `agent-runtime` stages
3–4. Result: spawns go unguarded until then. `hooks.yaml` `navigator-strict-spawn` and
`mod_bindings_match` (`tools/repo_lint/lint.py:1304`) must change with it. → owner question.

**H5. A merge or push is checked against the wrong code.**
- `gh pr merge 412` merges PR 412's head commit, but the result is keyed to the local tree.
- The `merged` check `gh pr view` reads the current branch's PR, not 412.
- `git push origin other-branch`, `git -C /x push` and `cd /x && git push` are checked against
  the `cwd` repository's key.

INV-1 holds in form and fails in meaning.
*Fix:* for merge, compare the PR's `headRefOid` with the result key's HEAD. Pass the PR number
parsed from the action to the check as data, never as a command. Deny when the action names
another folder or branch.

**H6. The tree key has the wrong shape.** `HEAD` + hash of `git diff HEAD` + the untracked file
*list*:
- (a) a check run on a dirty tree (key K1) goes stale at the commit (key K2), so every push needs
  `make validate` again;
- (b) the content of untracked files is not hashed, so editing a new file after a pass keeps the
  pass;
- (c) a check that rewrites files while it runs (formatters, generators) leaves a key that no
  longer matches the tree.

*Fix:* key = the content tree hash (temporary index, `git add -A`, `git write-tree`), which
equals `HEAD^{tree}` after a commit. The runner computes the key before and after the run and
records `fail: tree changed` if they differ. Add an error row.

**H7. The archive and back-merge phases deadlock.** The epic-delivery `openspec` gate runs
`openspec validate {change} --strict`. After the archive the change folder is gone, so the check
fails and every later push in phase `archive` (the archive commit) is denied. The runner takes only
a gate id, with no state, so it cannot fill in `{change}` at all. In release `back-merge`, the
`merged` check reads the PR of `develop`.
*Fix:* follow C1 (gates per action). Define how the runner fills in `{change}` (it reads the
change from the branch the same way `readChange` does). Add a row: placeholder cannot be resolved
→ gate `open`, deny names it.

**H8. Gates kept per session become hard denies after `/clear`.** `file` gates pass on a touch in
this session (`process-drift.ts:142-146`), and the replay covers one `session_id`. After `/clear`
or in a new session, `acceptance` is `open`, so a ship or archive is denied until the file is
touched again. Skill gates behave the same. DEC-7 says a gate checks "a file's content".
*Fix:* a `file` gate that guards an action becomes an existence check (file exists and is
non-empty at the tree key). Define how a skill gate's pass persists.

**H9. Fail closed depends on the engine that just broke.** D-7 denies only "in strict mode with an
active workflow", but when the replay throws, the mode and the workflow are unknown.
*Fix:* add a row. On an error before state is known, deny a guarded action when the repository
has `openspec/` or `docs/navigator/`, and allow it otherwise.

**H10. The person-prompt test can be forged.** In a subagent's or teammate's transcript, the lead
model writes `user`-type entries: the Agent `prompt`, and SendMessage. The `navigator:` fallback
makes this trivial. INV-2 breaks.
*Fix:* count only main-session, non-sidechain entries. Better: record human acts from the
`UserPromptSubmit` stdin `prompt`, which fires only when a prompt is submitted **(unverified for
subagents and Orca)**, and use the transcript as a cross-check. Widen spike 1.2.

**H11. Protected paths miss the switches that matter.**
- Not listed: `.claude/settings*.json` and `~/.claude/settings*.json` (`disableAllHooks`,
  `env.NAVIGATOR_DISABLE`, `enabledPlugins`) and `~/.claude/plugins/**`. Whether a settings edit
  takes effect mid-session is **(unverified)**.
- `git worktree add ../wt`, then a write to `../wt/docs/navigator/x.workflow.json` with
  `"mode":"loose"`, then `cd ../wt`: the hook takes the root from `cwd`, so the repo is loose.
- In skillery, with the plugin loaded through `--plugin-dir`, the defaults are symlinks into
  `skills/*/assets/workflows/` (`gen.py:221-227`), which can be edited.

*Fix:* extend the list. Match `**/docs/navigator/**`. Read the mode from the main worktree of the
common dir.

**H12. Guarded-action recognition is easy to bypass.**
- `bash -c 'git push'`: `unquote` blanks the quoted text (`lib/workflow.ts:328`), so it does not
  match.
- `env git push`, `command git push`, `git --no-pager push`, `/usr/bin/git push`, git aliases.
- `gh api -X PUT repos/…/pulls/N/merge`, an MCP GitHub merge or release tool, a make target or a
  script.

D-8 unwraps `bash -c` for paths; D-5 does not unwrap it for actions.
*Fix:* share D-8's unwrapping. Add `gh api …/merge|releases` patterns and a matcher for MCP
merge/release tools. Add an error row "guarded action through an unknown indirection: accepted
leak, documented".

**H13. The progress report cannot appear where proof 5 needs it.** No `PostToolUse` hook is
declared, so a gate result shows only at the next tool call. A `Stop` hook cannot add model
context without blocking. "Stage n of m" has no defined source.
*Fix:* add `PostToolUse` (Bash). At `Stop`, give a `systemMessage` text line. Derive the stage from
the `tasks.md` `## n.` headings.

**H14. D-9 names phases that do not exist.** It says "shape and plan", but epic-shaping's phases
are `explore`, `variants`, `decide`, `propose`, `design` and `revise`. Also, loading `clarity-gate`
(an epic-shaping activate skill) during delivery switches the active workflow, because a trigger
beats the current one (`phase.ts:39`), and D-9 then denies code edits.
*Fix:* name the phases. Keep a delivery from switching to epic-shaping on a re-gate.

### Medium

| Id | Scenario | Why it breaks | Fix |
|---|---|---|---|
| M1 | `grep "terraform apply" notes.md` | `onCommand` (`process-drift.ts:119`) and `advanceOn` (`phase.ts:84`) still use the raw regex; it uses up the person's consent and advances phases; task 2.4 fixes only `gatesAfterCommand` | use `matchesCommand` in all three; extend task 2.4 |
| M2 | `gh pr create --base "develop"`, `gh release create "v1.2.0"` | `unquote` blanks the quoted arguments that kept gate regexes (`back`, `published`) look at | test each kept regex under `matchesCommand` in 4.2 |
| M3 | hook reads while Claude Code is appending | the half-written last line is skipped and the offset passes it, so the entry is lost on the incremental path | advance the offset only to the last `\n`; error row |
| M4 | subagent hook with a different `transcript_path` but the same `session_id` **(unverified)** | the cache offset from one file is applied to another; "another file" is detected only by size | key the cache by a hash of `transcript_path` and store inode + first-line hash |
| M5 | every Read/Grep call | replay, change read and plan-drift `git diff` on each `PreToolUse`; no matcher, no budget | matcher `Bash|Edit|Write|NotebookEdit` (+ `PostToolUse` Bash); git reads only for guarded actions; p95 budget (e.g. 300 ms) |
| M6 | stage 3 commit | `mod_bindings_match` reads rule ids only from `mods/*/lib/strict.ts` (`lint.py:1318`); tasks 3.3–3.6 add rules but `hooks.yaml` waits until 4.3, so `make validate` is red; rules in `guard.ts`/`protect.ts` are invisible to the lint | each rule task updates `STRICT_RULES` + `hooks.yaml` together, or the lint is extended (EPIC Impact names `tools/repo_lint`; no task touches it) |
| M7 | `hook.ts`, `hook-io.ts`, `bin/gate.ts` | `make mods` runs `mods/*/lib/*.test.ts` and `mods/*/*.test.mjs` (`Makefile:30-33`); `tsconfig.json` includes `lib/**` only, so these files are neither tested nor type-checked | a task to widen the globs and `include` |
| M8 | `/navigator approve <gate>` | DEC-8 "a transition marked human" has no schema field, no task, and no workflow uses it | add the field to D-3/task 2.2, or drop the verb |
| M9 | `terraform apply` with no consent card in strict mode | consent gates are not a guarded action, so strict by default still allows it | owner question |
| M10 | `git push` of a WIP feature branch | a push is a ship, so it needs `full-gates` to pass at the exact tree, and a draft PR is blocked | owner question; RISK row |
| M11 | a read-only reviewer subagent ends while a check is `fail` | `SubagentStop` blocks it, and it cannot fix the check; `Stop` also blocks once on every turn while the check stays `fail` | block only the agent that ran the check, or only the lead |
| M12 | developing this EPIC with the plugin installed | D-8 does not say whether loose mode lifts path protection, and task 4.2 must edit `docs/navigator/` | state it in D-8 |
| M13 | `/opsx:archive` | D-5 recognises it "on a `Bash` call", but it is a slash command, or a Skill/SlashCommand tool call | `PreToolUse` on the `Skill` tool |
| M14 | model edits the Makefile `validate:` target to `true`, then runs the runner | the check is repository code; the key changes but the check passes | RISK row (guard rail, not a boundary) |
| M15 | `node bin/gate.ts published` | gate ids repeat across workflows (`published` in documentation and release); the results file is per gate id | runner takes `<workflow>/<gate>`; results path includes the workflow |
| M16 | task 4.2 for contract, sales (no gates), architecting, epic-shaping, modelling | no `check` gate guards an action there, so "refused on a failing check, allowed on a passing one" cannot be written | per-file test statement in the migration table (what each file proves) |

### Low

| Id | Point | Fix |
|---|---|---|
| L1 | the `.mjs` launcher is only spiked (1.1); no task builds it | add it to task 3.1 |
| L2 | `node <plugin root>/…/gate.ts x > out.txt` names a protected path next to a redirection, so D-8 may deny the runner | exempt the runner command |
| L3 | `docs/development/mods.md:12` says skillery has two mods; there are six | fix in 4.3 |
| L4 | `CLAUDE_PLUGIN_DATA` is assumed **(unverified)**; no spike | add to 1.1 (moot if C3 is fixed) |
| L5 | `node <root>/bin/gate.ts`: the mod is copied to `<plugin root>/mods/navigator/` (`gen.py:303-307`), so the path is ambiguous | write the full path in D-3 |

**Unverified hook facts this PLAN relies on** (to go into the spikes):
- a timeout or a non-zero exit (other than 2) lets the tool call proceed;
- `PreToolUse` input carries `agent_id` inside a subagent;
- which `transcript_path` a subagent's hook receives;
- whether the transcript is flushed before `PreToolUse` fires;
- `CLAUDE_PLUGIN_DATA`;
- whether `UserPromptSubmit` fires for slash commands and in Orca;
- Bash `tool_result.is_error` on a non-zero exit;
- whether `--resume` keeps the entry uuids;
- whether settings edits take effect mid-session.

## Gate run 1

Appetite LARGE. Minimums: anti-pattern rows 5, error-matrix rows 5, worked examples 3. Design
budget 16,384 bytes.

| # | Item | Result | Note |
|---|---|---|---|
| 1 | Actionable | **fail** | load-bearing choices deferred: migration table (task 4.1), signal coverage (H3), how a check advances a phase (C2), human-gate schema (M8), `{change}` in the runner (H7) |
| 2 | Current | pass | Context checked against the code (verified: `hooks.json`, the atom, `GATE_FIELDS`, raw regex at `process-drift.ts:137`, `denyText` at `strict.ts:22`, `.catch → next` throughout register.tsx, loose default at `workflow.ts:277`) |
| 3 | Single source | pass | DECs cited, not restated |
| 4 | Decision, not wish | pass (minor) | "Stage 1's comparison may add a gap"; D-15 is a placeholder owned by task 1.6 |
| 5 | Prompt-ready | **fail** | D-2 and D-5 cannot go into a brief without H3 and C1 |
| 6 | No future state | pass (minor) | D-9 "other workflows adopt it later" |
| 7 | No fluff | pass | |
| 8 | Type identified | pass | |
| 9 | Anti-patterns placed | pass | 7 rows ≥ 5 |
| 10 | Test cases placed | **fail** | the Orca acceptance demo (4.6) and spikes 1.3/1.4 are manual checks with no `@manual` Gherkin feature; only 4.4 touches `tests/features/` |
| 11 | Error handling placed | pass with gaps | 13 rows ≥ 5, but rows missing: C3, C5, H6c, H7, H9, M3 |
| 12 | Deep links | **fail** | tasks 1.4, 4.3, 4.4, 4.5, 4.6 have no `design.md#d-n` anchor |
| 13 | No duplication | pass | |

Further misses:
- Worked examples: 1 (D-5) of the 3 required.
- `design.md` is 19,831 bytes, over the LARGE budget of 16,384 by 21%.
- Consistency breaks:
  - D-10 ("an open gate never blocks a stop") against the EPIC outline item 3 ("no stopping
    while a gate is open"), not logged;
  - D-9 names phases that do not exist (H14);
  - INV-3 does not hold as stated (H1, H2);
  - D-5 puts `/opsx:archive` on a Bash call (M13).

| Criterion | Weight | Score | Why |
|---|---|---|---|
| Actionability | 0.25 | 7.0 | item 1 gaps |
| Specificity | 0.20 | 7.5 | good numbers (20 s, 30 s, 2 s, 10 MB); missing per-call latency, hook matchers, runner kill limit vs inline, cache location, gate-id namespace |
| Consistency | 0.15 | 7.0 | the four breaks above |
| Structure | 0.15 | 8.5 | strong tables; over budget |
| Disambiguation | 0.15 | 6.5 | the cases in C1–C5 and H1–H14 are not covered; per-action gate sets not mutually exclusive or complete |
| Reference clarity | 0.10 | 8.0 | five tasks without anchors |

**Score: 7.35 / 10. Fail** (reading: 7 to under 8.8, revise and re-score).

## Gaps to fix

| # | Section | Missing | Fix |
|---|---|---|---|
| G1 | D-5 | per-action gate sets; actions self-gated (C1, H7) | table action → required gates, excluding the gates the action itself passes |
| G2 | D-3 | check → phase advance (C2); `inline` vs kill `timeout` (C4); tree key = content tree hash, key before and after the run (H6); `{change}` filled in; gate ids qualified by workflow (M15); full runner path (L5) | rewrite D-3 |
| G3 | D-2 | cache location shared with the runner (C3); signal-coverage table (H3); ids per block and kind (H1); INV-3 scope (H2); partial lines (M3); cache keyed by transcript path (M4) | add a table and rows |
| G4 | D-7 | own deadline and budget (C5); deny when state is unknown in a spine repo (H9); launcher wraps everything | rewrite D-7; error rows |
| G5 | D-4 | forgery through subagent/teammate prompts (H10); `UserPromptSubmit` stdin as the source; human-gate schema or drop `approve` (M8) | revise D-4, task 2.2 |
| G6 | D-8 | settings files, `~/.claude/plugins/**`, `**/docs/navigator/**`, mode from the main worktree (H11); does loose lift it (M12); runner exemption (L2) | extend the list |
| G7 | D-5 recognition | wrappers, `gh api`, MCP tools, `/opsx:archive` through the Skill tool (H12, M13); merge checks the PR head, not the local tree (H5) | extend D-5 |
| G8 | D-12 | `PostToolUse`; Stop through `systemMessage`; source of "stage n of m" (H13) | revise D-12; hooks.json matchers |
| G9 | D-9 | real phase names; workflow switch on a re-gate (H14) | fix D-9 |
| G10 | D-1 / Non-Goals | what happens to strict-spawn and the model rewrite (H4) | owner decision, then a line in D-1 and `hooks.yaml` |
| G11 | file and skill gates | persistence across sessions (H8) | existence checks keyed to the tree |
| G12 | Error matrix | rows for C3, C5 (budget, node missing), H6c, H7, H9, M3, H12 leak | add |
| G13 | Risks | M14 (check is repository code), M10 (push of WIP), RISK-1 widened to every spine repo with an open change | add |
| G14 | Worked examples | 2 more (for example a full replay after a cache loss; a ship in epic-delivery `accept` after `/clear`) | add |
| G15 | Budget | 19,831 > 16,384 bytes | move the invariants or the tests table to a reference file, or tighten the prose |
| G16 | EPIC consistency | D-10 against EPIC outline 3, not logged | log the deviation, or align |
| G17 | tasks.md | anchors on 1.4, 4.3–4.6; launcher build (L1); tests and type-check outside `lib/` (M7); rule ids + `hooks.yaml` + lint in the same task as each rule (M6); migration table moved into the PLAN before stage 2; per-file test statements (M16); `@manual` feature for the Orca demo and spikes; spikes for the unverified hook facts list | revise tasks |
| G18 | Consistency | raw regex in `onCommand` and `advanceOn` (M1); quoted-argument regressions (M2) | extend task 2.4 |
