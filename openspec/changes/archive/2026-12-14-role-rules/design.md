> Derives from: EPIC `role-rules` ([`proposal.md`](proposal.md)), DEC-1 to DEC-9.
> Source decisions it builds and does not restate: `agent-runtime` D-6, D-9, D-10, T-1, T-4, T-6
> ([archived design](../archive/2026-12-13-agent-runtime/design.md),
> [tables](../archive/2026-12-13-agent-runtime/plan-tables.md)); `delivery-economy` D-8 to D-11
> ([archived design](../archive/2026-12-13-delivery-economy/design.md)).

## Context

Read on `develop` at `a938371f`, 2026-12-14:

- **The engine is archived** (#495). `mods/navigator/hook.ts` line 136 asks the role rules on every
  `PreToolUse` with a session, after D-8 and D-9 and before the workflow decision, with or without an
  active workflow; `askRoleRules` (`lib/guard.ts` line 534) joins the verdicts, a deny wins, loose
  turns a deny into a warn, a rule that throws becomes a note. `ROLE_RULES` (`lib/guard.ts` line 524)
  is empty. A warn reaches the model as `additionalContext`; a deny is a `permissionDecision: deny`.
- **The normaliser** is `lib/shell.ts` (`normalise`, `Command.words`, `Command.writes`), the engine's
  DD-25. **The launcher** `hook.mjs` line 38 denies `pkill -f`, `pkill --full` and `killall` for a call
  with `agent_id` when the engine throws or passes its deadline, in a spine repository (DD-12).
- **The inventory** `skills/guardrails/assets/role-inventory.json` has every row of T-1, `modes`
  (both `warn`), the five families and the `kill-by-pattern` entry. `hook-io.ts` `readInventory`
  (line 210) reads it from `<plugin root>/skills/guardrails/assets/`, a path that exists in this
  repository only: the navigator bundle ships no inventory (`MOD_DATA`, `tools/bundle_gen/gen.py`
  line 36, holds the workflows and the thresholds). A broken file reads as `{}`.
- **Outside a git repository** `sessionOf` returns nothing and the hook answers nothing (DEC-9).
- **The role lookup** of `rules-first.mjs` (`roleOf`) runs `tests/fixtures/role-lookup.json`; ours
  must give the same answers.
- **The wait hook** `mods/no-poll-loops/no-poll-loops.mjs` has its own tokeniser and denies sleep
  loops, bare and wrapped; it knows no `tail` shape yet. `tests/features/wait-hook.feature` exists.
- **The builder card** `epic-delivery/assets/templates/builder-brief.md` is 2,048 bytes, its cap.
- **Features that exist:** `role-inventory.feature`, `implementer.feature`, `wait-hook.feature`,
  `builder-heavy-lanes.feature`, `test-queue-for-parallel-sessions.feature`,
  `delivery-baseline.feature`. No scenario is written new; R-0033 skips the sign-off.

## Goals / Non-Goals

**Goals:** the scenarios of the five deltas in `specs/`, in two stages and a close, one pull request
each.

**Non-Goals:** the EPIC's no-gos; the switch to deny (DEC-5); the baseline (DEC-6).

## Decisions

### D-1: Where the code goes (DEC-4)

`mods/navigator/lib/role-rules.ts` holds every rule and imports only `./shell.ts`. It exports
`ROLE_RULES` (four entries, D-5) and the pure helpers its tests need. `hook.ts` imports `ROLE_RULES`
from it instead of from `guard.ts`, and `guard.ts` drops its empty `ROLE_RULES`; `RoleRule`,
`roleCall` and `askRoleRules` stay. `boundary.test.ts`'s `FORBIDDEN` list does not hold
`role-rules` today, so task 1.11 adds it; then no core file may import `role-rules.ts`. Rejected:
filling `guard.ts`'s list (a core file would import skillery data).

`answer()` in `hook.ts` (lines 185 to 210) puts only the deny texts in a deny reason and outputs a
rule's notes nowhere. Task 1.10 changes both: on a deny the role warnings and notes are joined after
the deny text; otherwise notes join the warnings in `additionalContext`.

### D-2: The inventory the rules receive

The hook hands the rules one value, `RoleInput = {shipped, repo}`, each either `{ok: true, value}`,
`{ok: false, reason}` or `null` (no file):

- `shipped`: `<plugin root>/data/role-inventory.json`, else `<plugin root>/skills/guardrails/assets/role-inventory.json`
  (this repository's own sessions). `MOD_DATA` gains `("", "guardrails/assets/role-inventory.json")`.
- `repo`: `<repository root>/docs/navigator/role-inventory.json`, the session's root (`session.root.path`),
  which is the followed root when a session follows another worktree; that is intended: the rules of
  the repository being worked on apply.

`effective(input)` in `role-rules.ts` merges them by T-1 *What a repository may replace*: only
`roles.<id>.deny_commands` of a known role is taken from `repo`; any other key, an unknown role or an
unreadable `repo` becomes a note. With `shipped` not `ok`, the effective inventory is the built-in
copy of `kill-by-pattern` alone, and a note names the file and why. The result is computed once per
call (a `WeakMap` on the input object).

### D-3: Role of a call

As `agent-runtime` D-6 and T-1 *Who a rule applies to*; `roleOf(agentId, agentType, inventory)`
passes every row of `tests/fixtures/role-lookup.json`, the file `rules-first` runs.

### D-4: How a command matches

T-1 *How a command matches* steps 2 to 4, applied to `shell.ts` `Command.words` (step 1 is the
normaliser's). `uv run`, `poetry run` and `python -m` are dropped for the match; the pattern's first
word is the command's first word; each other word is among the command's words in any order; a
one-letter option matches inside a cluster (`-f` in `-9f`); a quoted word never matches.

### D-5: The four rules, in this order

| Rule | Asked for | Verdict | Text ends in |
|---|---|---|---|
| `inventory-notes` | every call | warn with the notes of D-2, when there are any | `[role-rule: inventory]` |
| `denied-commands` | `Bash` with `agentId` | deny on the first command that matches an entry of `every_subagent`, then of the caller's row; the text is the entry's `message`, then the notes of D-2 when there are any | `[role-rule: <entry id>]` |
| `spawn-model` | `Agent`, `Task` | as `agent-runtime` D-10 and the role-inventory delta; `subagent_type` missing is `general-purpose`, `model: inherit` is no model; `modes["spawn-model"]` absent or unknown is `warn` | `[role-rule: spawn-model]` |
| `sandbox-bypass` | `Bash` with `dangerouslyDisableSandbox: true` | warn, naming the first command that is neither `harmless` (with no `writes` other than `/dev/null`) nor in a family of the caller's `bypass`; `unlisted` has no family | `[role-rule: sandbox-bypass]` |

`denied-commands` never applies without `agentId` (INV-2). In loose mode the engine turns its deny
into a warn; that is the engine's, not ours (E-5). The notes ride in the deny text because a deny
reason is the one text the model surely sees.

`denied-commands` calls `shell.ts`'s `readCommand`, not `normalise`, to see `complete`. When the
reading is not complete (past depth 8 or the work bound), it also matches every entry against the
raw text split on blanks and shell operators, so a nested kill is still denied; this is the only
place the raw text is read.

### D-6: The replay before the rules are on

`evidence/role-rules-replay.mjs` (Node, kept with the evidence, not shipped) reads the main and
subagent transcripts of the last 600 sessions under `~/.claude/projects/`, feeds each `Agent`,
`Task` and bypassed `Bash` call through `ROLE_RULES` with the shipped inventory, and prints counts per
rule and per agent type, and for each bypass warning only the first word of the command named. No
prompt or command text beyond that first word is written. A family is corrected in the inventory
when a first word recurs among warnings and belongs to the role's work; each correction is a line of
`evidence/role-rules-replay.md` with its count.

### D-7: Rule ids

`STRICT_RULES` (`lib/strict.ts`) and `hooks.yaml` gain `navigator-role-spawn-model`,
`navigator-role-sandbox-bypass` and `navigator-role-denied-commands`, with intents that say warn or
deny and who is held, so `mod_bindings_match` stays green (engine DD-26).

### D-8: Builder denials are entries (DE D-10)

`roles.builder.deny_commands` gains two entries, data only:

- `heavy-lane`: `make test`, `make test-fast`, `make test-seed`, `make check-all`, `make validate`,
  `make generate`, `pytest --testmon`; message: "This lane belongs to the lead. Run your task gate,
  `make test-changed`, and report."
- `env-sync`: `uv sync`; message: "This changes the shared environment. Report the missing
  dependency to the lead."

`make test-changed` matches neither (its word is `test-changed`, not `test`). A fixer is played by
`implementer`, so it is a builder to the rules (T-1).

### D-9: The wait hook's `tail` shapes (DE D-9)

As written in `delivery-economy` D-9, in `no-poll-loops.mjs`'s own tokeniser; each shape is also
checked under every wrapper the hook already reads (INV-1).

### D-10: Texts (DE D-8, D-10; DEC-7)

- `test-strategy` `references/software.md`, *The gate ladder*: the three rules as three bullets, and
  `rdf_persistence.testkit.run_queue` becomes `rdf_persistence_test_control.run_queue`.
- `epic-delivery` `references/stage-loop.md`: Prepare orders re-index, seed in the background, then
  briefs, seeding only where a builder will run the selection and again after a sync; T1 names a
  builder's report that shows a heavy lane or a denied wait.
- `builder-brief.md`: one **Guards** line beside **Gate** and one **Stop** line (DEC-7), paid for by
  shorter sample values, so the card stays at most 2,048 bytes and keeps every field.
- `guardrails` *Subagent dispatch* (`SKILL.md` section 5, line 80 names the fork): one sentence that
  a fork's prompt holds a `fork-reason:` line naming the nuance it needs (the subagent-dispatch
  delta), paid for by a cut in the same section so the skill's size does not grow. Its waiting text stays as it is (DE D-10).

### D-11: The queue profile (DE D-11)

As written in `delivery-economy` D-11. Task 2.9 first reads the newest tag of the package's
repository (`gh api`, read only); a missing package or tag stops the task, and the stage hands over
(RISK-6).

### D-12: Acceptance by hand (DEC-8)

One headless session: `claude -p --plugin-dir bundles/meaningfy-navigator …` from the worktree, with
a prompt that spawns `general-purpose` without a model, and an `implementer` that runs
`timeout 5 bash -c 'pkill -f no-such-process'`. If the hook does not load (no `[role-rule:` in the
transcript), each `@manual` scenario is run by piping its recorded hook input into the built
`bundles/meaningfy-navigator/mods/navigator/hook.mjs`, and `evidence/acceptance.md` records the model
run as due after the next release.

### D-13: Siblings

`review-restructure` and `lead-economy` edit `epic-delivery` and `guardrails`. Each stage start runs
`git fetch` and `git log origin/develop --since=<this PLAN's merge> -- <the stage's files>`; a sibling
edit there is rebased onto, never overwritten. Neither sibling changes the inventory's rules
(`review-restructure` design D-3 says it does not change the file).

### D-14: The audit counts what can switch (AR D-10)

`agent_audit.py`'s last line (line 289 sums every marker of `MARKER_RE`, line 113) counts only
`spawn-model` and `sandbox-bypass` markers, the two rules the switch to deny is measured on; other
markers (`inventory`, entry ids) are listed per agent but not counted, since a note repeats on every
call.

## Algorithm / approach

**A call in stage 1:** hook input → session (none outside git: nothing) → D-8, D-9 of the engine →
`askRoleRules(ROLE_RULES, roleCall(...), {shipped, repo})` → `inventory-notes`, `denied-commands`,
`spawn-model`, `sandbox-bypass`, each pure → the engine joins: a deny wins, warnings are joined.

**Example 1.** An `implementer` (agent id `a1`) runs `timeout 60 bash -c 'pkill -f pytest'`.
`normalise` gives one command, words `pkill -f pytest`. Role `builder`. `every_subagent` holds
`kill-by-pattern` with `pkill -f` → deny: "This kills every process that matches, also another
session's. Kill the process id you started. [role-rule: kill-by-pattern]". The lead's same call: no
`agentId`, `denied-commands` is not asked, nothing else matches → allow.

**Example 2.** The inventory file is cut in half. `shipped` is `{ok: false, reason: "Unexpected end of
JSON input"}`. A subagent runs `killall node`: the built-in `kill-by-pattern` denies, and the deny
text of `denied-commands` itself also holds the note "the role inventory cannot be read (…): only the kill rule holds
[role-rule: inventory]".

**Example 3.** Stage 2: a builder runs `uv run make check-all`. `uv run` is dropped for the match;
`make check-all` matches `heavy-lane` → deny, naming `make test-changed`. It runs `make
test-changed`: no entry matches → allow; inside the target make may fall back to `make test-fast`,
which the hook never sees.

**Example 4.** A repository holds `docs/navigator/role-inventory.json` =
`{"roles": {"builder": {"deny_commands": []}}, "modes": {"spawn-model": "deny"}}`. The builder's list
is empty; `kill-by-pattern` still holds (it is `every_subagent`'s); `modes` is ignored and the note
"`modes` may not be set by a repository; ignored" is warned once per call.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Import `role-rules.ts` from a core file | Hand the list in from `hook.ts` (D-1) | The boundary test fails, once task 1.11 lists it |
| Re-split commands in `role-rules.ts` | Read `shell.ts`'s `Command.words` | One reading of a command (DD-25) |
| Put a deny in `spawn-model` or `sandbox-bypass` while the mode is `warn` | Read `modes` | DEC-5 |
| Print prompt or command text from the replay | Counts and first words (D-6) | Transcripts are private |
| Drop a field of the builder card to fit a line | Shorten sample values | The card's fields are the contract |
| Copy queue code into a template | Pin the tag (D-11) | No queue code in skillery |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | A denied command stays denied under every wrapper | holds: `pkill -f x` and `timeout 5 bash -c 'pkill -f x'` both denied; breaks: the second runs | create, update: a rule, `shell.ts`, the wait hook's tokeniser; replace, delete, bulk, internal: none | property over denied commands × the wrappers of AR T-1 step 1, in `role-rules.test.ts`; in `no-poll-loops.test.mjs` without `timeout`, which is itself one of the wait hook's shapes (`timeout … tail -f`) |
| INV-2 | No call without `agentId` is denied by `denied-commands` | holds: the lead's `make check-all` runs; breaks: denied | create, update: `denied-commands`, an entry, the repository file; replace: the inventory; delete, bulk, internal: none | property over random inventories and calls, `role-rules.test.ts` |
| INV-3 | The kill rule denies a subagent's pattern kill whatever the inventory holds | holds: broken, missing, or a repository list `[]`; breaks: any of them lets it run | create, update, replace, delete: the inventory or the repository file; bulk, internal: none | property over inventories (valid, broken, missing, repository lists), `role-rules.test.ts` |
| INV-4 | A scaffold without `--test-queue` makes the same `make -n` output for every lane as before this EPIC | holds: `make -n test-fast` unchanged; breaks: `$(PYTEST)` expands differently | create, update: `Makefile.tmpl`, `scaffold.sh`; replace, delete, bulk, internal: none | `tests/test_project_setup_templates.py`, every lane compared with a recorded expectation |

## Error matrix

In [T-1](plan-tables.md#t-1-error-matrix): twelve rows, among them a partial reading, notes that the
engine drops today, and loose mode for the builder denials.

## Risks / Trade-offs

RISK-1 to RISK-8 in [T-2](plan-tables.md#t-2-risks); task sizes in
[T-3](plan-tables.md#t-3-task-size).

## Open Questions

None. O-2 and O-4 are answered (DEC-6, DEC-7); `inputs/qa.md`.

## Delivery decisions

Kept in `plan-tables.md` T-4, so this file stays inside its budget; D-15 onwards, each with who
decided and its undo.
