> Derives from: EPIC `agent-runtime` ([`proposal.md`](proposal.md)), DEC-1 to DEC-27.
> Tables T-1 to T-8 are in [`plan-tables.md`](plan-tables.md), part of this PLAN.

## Context

Read in the code, the Claude Code documentation and local transcripts, 2026-12-13:

- **Listing.** The skill listing holds about 30,000 characters on Opus 5.5 and Sonnet 5.5, main
  thread and subagents alike (475 transcripts); the documentation says 1 % of the context. Every name
  is listed; when the text does not fit, descriptions are dropped, least used skills first. In a full
  install 51 of ours take 19,190 characters and 23 of them show a name only; 77 others take 10,652.
- **Hidden skills.** `disable-model-invocation: true` takes a skill out of the listing. The model
  can then neither invoke nor preload it; only a person's typed command starts it.
- **Spawns.** In the last 600 transcripts, 232 of 805 spawns named neither a catalogue agent nor a
  model. The sandbox bypass was used in 28 of 24,110 Bash calls.
- **Hooks** (checked spikes of `workflow-engine`, `evidence/spikes.md`). Inside a subagent the hook input
  has `agent_id` and `agent_type`, and a denial holds. `SubagentStart` text reaches the subagent's
  model. A subagent's `systemMessage` does not reach the person. Exit 1 and a time-out let a call
  through. Unknown: whether `dangerouslyDisableSandbox` reaches a hook.
- **Licence.** superpowers 7.0.2 is MIT, so DEC-10's check is answered: wrapping is allowed.
- **Siblings.** None has merged. State and overlaps are in T-5.

## Goals / Non-Goals

**Goals:** proofs 2 to 7 of the EPIC, in three pull requests, one per stage.

**Non-Goals:** the EPIC's no-gos; the archive guard (CHK-137), which `workflow-engine` T-1 covers in
full; the switch from warn to deny, which needs an EPIC delivered after this one (D-10).

## Decisions

### D-1: Caps come from the measured listing (DEC-7)

30,000 less the 10,652 that others use today leaves 19,348 for ours. With 52 listed skills (T-2):

- an `entry` description has at most 320 characters, a `reference` at most 200;
- all listed entries together, each `- <bundle>:<name>: <description>`, have at most 19,000.

The three numbers are constants in `tools/repo_lint/lint.py`; they replace the 600-character note.
Every description over its cap is cut to what it is for and the words that should fire it. A model with a
200,000-token context lists about a fifth of this; the setup guide names the setting
(`skillListingBudgetFraction`). Rejected: raising the setting instead; each installer would have to.

### D-2: Skill type is `metadata.invocation` (DEC-8)

Its value is `entry` (a person's words or the start of an activity fires it), `reference` (another
skill or agent names it) or `procedure` (a person types it). It is not called `type`, because agents
have a `type` with other values. The three values stand in the lint, not in `facets.yaml`, whose facets
bind agents too (`catalogue-model`). The lint holds `procedure` and
`disable-model-invocation: true` to each other, both ways, and refuses an agent that preloads a
procedure. T-2 lists every skill. `rule-learner` and `vault-planning` are `entry`: both fire from
what the owner says in conversation.

### D-3: A hidden procedure is started by a person, so its callers say so

`vault-planning`'s weekly step runs `rule-steward` today; the model no longer can. The step now asks the
owner to type `/meaningfy-core:rule-steward` and goes on after it. **This narrows DEC-18 (owner, 2026-12-13):**
the audit (D-12) is in another bundle, so `rule-steward`'s report names the command to type
and does not call the script. Rejected: a path into a bundle that may be absent.

### D-4: Nudge and schedule (DEC-9)

- **Stamp.** `rules.py reported`, which the steward runs when its report is shown or written (step 6),
  writes today's date to `.steward-last` in the vault's rules folder.
- **Nudge.** `rules.py load` without `--brief` prints one line before its end line when a vault is found,
  the three `LANGFUSE_*` variables are set, and the stamp is missing, unreadable or over 7 days old:
  `NUDGE rule-steward: last report <n> days ago; ask the owner to type /meaningfy-core:rule-steward`
  (`no report yet` without a stamp).
- **Schedule.** `rule-steward/references/schedule.md` gives the weekly cron line for
  `claude -p "/meaningfy-core:rule-steward report"`, after the pattern of `vault-setup`'s
  `scheduler.md`. `report` mode runs the skill's steps 1 to 6, writes the table as an agent's run note,
  `04 Daily/rule-steward/<date>.md`, and applies nothing. The owner enables it.
- **Retrospective.** The archive procedure of `spec-stewardship` closes with one line that asks the
  person to type `/meaningfy-building:session-retrospective`.

### D-5: Three wrappers replace superpowers, under the same names (DEC-10)

`test-driven-development`, `systematic-debugging` and `verification-before-completion` in
`meaningfy-core`: type `entry`, body at most 80 lines, in our words, with a provenance note (source,
7.0.2, MIT, date). The upstream names stay because the navigator and the workflow files match a skill
by its name without the prefix; so nothing of the engine changes, with or without superpowers.
`verification-before-completion` names `test-strategy` for what a check covers and restates nothing.
T-3 lists each reference that changes. superpowers stays in `dependencies.yaml` as optional, for
contributors who use `writing-skills`. `brainstorming` gives way to `epic-planning`'s elicitation.

### D-6: The inventory, and how a role is found (DEC-12)

Path: `skills/guardrails/assets/role-inventory.json`; `model-matrix.json` is deleted. T-1 holds the
schema with an example, the rows, how a command matches and what a repository may replace.

- **Role of a call.** No `agent_id` and no `agent_type` → `lead`. Otherwise `agent_type`, without the
  prefix of one of our bundles, looked up in the rows' `agents`; not found, or another plugin's prefix
  → `unlisted`.
- **A builder is a call with an `agent_id` whose role is `builder`.** This is what `delivery-economy`
  D-10 reads. It adds its list as entries of `roles.builder.deny_commands`. An entry of any
  `deny_commands` is always a denial; only the rules under `modes` can warn.

### D-7: The lint holds our agents to their row; tables are rendered (DEC-12, DEC-13)

The check `role_inventory` replaces `agent_model_matrix`. It fails when the file breaks the schema, or
when an agent's `metadata.role`, `model`, `effort` or `tools` disagrees with its row (`tools.allow` is a
ceiling). `make skill-inventory` renders the activity table inside `activity-tools.md`, between
markers, and the role table into `docs/development/agent-roles.md`, because `guardrails` has no prose
budget for it. A difference fails `make validate`. Models keep the matrix's values. Effort: `low` for
`checker` and `watch`, `medium` for `builder` and `fixer`. `ops-watch`, `proposal-writer` and
`sales-agent` leave the `builder` row, since they must not share its effort and denials.
An agent with no `tools` key inherits every tool, so where its row has `tools.allow` the lint
fails it (stage 3 review, L1; promoted to Critical by the lead).

### D-8: Serena diagnostics (DEC-15)

`implementer` and `code-reviewer` get `mcp__serena__get_diagnostics_for_file`, and the activity row
names them. `project-setup`'s `pyproject.toml.tmpl` gets a `[tool.pyright]` table (`include` the
package and tests, the scaffold's Python version, `typeCheckingMode = "basic"`). The `serena_repl`
sentence is marked "not verified". The pull request lists the lines for the owner's global routing file.

### D-9: Stage 4 needs five things from the engine, whichever it is (DEC-25)

| Need | What |
|---|---|
| E-1 | one `PreToolUse` hook (command or module) that sees `Agent`/`Task` and `Bash` calls of the lead and of subagents, with `agent_id`, `agent_type` and `tool_input`, and whose denial holds |
| E-2 | a list of pure rules in it, each `(call, inventory) → allow, warn(text) or deny(text)`, asked whether or not a workflow is active |
| E-3 | a normaliser that covers the forms of T-1 |
| E-4 | `warn` and the reason of a `deny` reach the calling model; the kill patterns stand in the engine's built-in list, denied on a throw or at its deadline (T-6) |
| E-5 | in the engine's loose mode a `deny` becomes a `warn`; its switch-off stops these rules |

We write rules only, in `lib/role-rules.ts`, with no import from the engine. Harden, replace or "module
only" changes where the list is, not the rules. **E-2 carries the stage:** without it the rules sleep in
every session with no active workflow. A need the engine does not meet goes to `workflow-engine`;
tasks 4.6 and 4.7 do not start before it is met. No second spawn hook.

Two parts need no engine and stay in the mods that own the fault. **This narrows DEC-25 (owner, 2026-12-13):**
the wrapper fix in `no-poll-loops`, where the miss is, and rules at start in
`rules-first`, because a mod reads only skills of its own bundle and `rulebook` is not in the engine's.

### D-10: Spawn and bypass rules warn, kill rules deny (DEC-14, DEC-17)

- **`spawn-model`:** a spawn without `model` whose agent's row says `spawn: model`, or whose agent is
  unlisted → warn. A fork without a `fork-reason:` line in its prompt → warn. A brief for a role that is
  not the agent's own row starts with `role: <id>`; only then does the audit excuse Opus.
- **`sandbox-bypass`:** a Bash call with `dangerouslyDisableSandbox: true` in which a segment matches
  neither the family `harmless` nor one of the role's `bypass` → warn, naming the segment.
- **`kill-by-pattern`:** denied at once in every subagent, also an unlisted one. The no-go "no deny
  hook without a measured warn period" is read with DEC-14's scope note: it covers the two rules
  above. Proof 5 says "stopped". The lead is not denied.
- **Marker.** Each warning ends in `[role-rule: <id>]`, so the transcript holds the count.
- **Switch.** `modes.<id>` becomes `deny` in its own pull request, with the audit of one delivered EPIC:
  the warnings of both rules under 5 % of its spawns, and at least 20 spawns (this PLAN's number, so
  one warning does not decide). Task 4.9 drafts the issue.

### D-11: Rules at a subagent's start (DEC-16)

`rules-first` gets a `SubagentStart` hook. It finds the role as in D-6, takes its `activity`, runs
`rules.py load --brief --activity <a>` in the subagent's folder and returns the output as
`additionalContext` under `Rules (rules-first):`, naming the activity. No activity, an error or 10 s →
nothing. The builder card's Rules line becomes: "given at your start (no `Rules (rules-first)` block:
say so); extra: <rules of another activity or context, else none>". For agents without an activity the
lead pastes the rules, as today. The spike said yes, so DEC-16's other branch, a check on the brief, is
not built. The bodies of `implementer`, `code-reviewer` and `checker` say the same (stage 4 review,
spec lens; promoted to Critical by the lead: they contradicted the signed-off scenario).

### D-12: One audit script (DEC-18)

`session-retrospective/scripts/agent_audit.py`, standard library only, reads transcripts and prints
counts, never text. `listing` shows which skills have a description in the newest main session (stage 2,
proof 2). `agents` shows what T-4 lists (stage 4); the inventory is in another bundle, so its path is an
argument.

### D-13: What is taken from `evidence-scope`

Taken: the pointer in D-5; a fault that stops all delegation, such as an expired login, stops the run
and goes to the person once (one line in `team-and-briefs.md`). Refused: counting `Substituted:` lines
before the line ships; environment facts in the instruction file, as no case of ours shows the loss.

## Algorithm / approach

**A stage 4 call:** hook input → role (D-6) → inventory, then the repository's file → for `Agent`, the
spawn rule; for `Bash`, normalise, then the `deny_commands` of `every_subagent` and of the role, then the
bypass rule → the first deny wins, else all warnings joined.

**Idempotency:** rules hold no state. The stamp is replaced by rename. `SubagentStart` also fires on a
resume; the same rules are given again, which is harmless.

**Example 1.** An `implementer` runs `timeout 60 bash -c 'pkill -f pytest'`. `agent_type` gives
`builder`; the normaliser gives `pkill -f pytest`; `kill-by-pattern` denies it. The lead's same
command runs.

**Example 2.** The lead spawns `general-purpose` with no model. Its row says `spawn: model` → the spawn
runs, and the lead reads "pass `model`, or name a catalogue agent [role-rule: spawn-model]".

**Example 3.** A builder bypasses the sandbox for `cd /w && uv run pytest tests/a.py && rm -rf build`.
`cd` is harmless, `pytest` is in `test-run`, `rm` in no family → warn, naming `rm -rf build`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Copy a role's model into a brief or a workflow | Name the role | The inventory is the one source |
| Tell the model to run a procedure skill | Ask the person to type it (D-3) | The model cannot start it |
| Add a second `Agent` hook | Add a rule to the engine's list (D-9) | Two hooks disagree |
| Cut a description by dropping its trigger words | Cut the method text | The words make it fire |
| Edit a rendered table by hand | Edit the inventory and render | The drift check fails |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | An agent type has one role or is `unlisted` | holds: `implementer` in `builder` only; breaks: also in `fixer.agents` | create, update, replace: the inventory, an agent file; delete: a row; bulk, internal: none | lint, and a property over random inventories |
| INV-2 | A command gets the same verdict bare and wrapped | holds: `pkill -f x` and `timeout 5 bash -c 'pkill -f x'` denied; breaks: the second runs | create, update: a rule or the normaliser; replace, delete, bulk, internal: none | property: commands × wrappers, for `role-rules.ts` and `no-poll-loops` |
| INV-3 | Listed entries stay within the caps of D-1 | holds: 52 entries, 17,537; breaks: one `entry` of 321 | create, update: a description; replace: a merge of two branches; bulk: adopted skills; delete, internal: none | lint on the merged tree, in CI |

Stage 4 review, safety lens: `bash -o pipefail -c`, `bash -c -- …` and `sudo --user x …` broke INV-2
in `no-poll-loops`; promoted to Critical by the lead and fixed. `sudo -i`, `sudo -s` and
`timeout -s KILL` stay outside it.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Inventory missing or broken at run time | parse or schema error | A built-in copy of the kill patterns still denies; the spawn and bypass rules warn the calling model, naming the file |
| Repository file broken | same | Reported to the model; the shipped inventory holds |
| Project agent with no role | `unlisted` | The spawn rule asks for `model`; the kill rule holds; no lint, no rules at start |
| Run with no lead (`--agent ops-watch`, cron) | no `agent_id`, `agent_type` set | Its own row; warnings go to the model; no nudge |
| `dangerouslyDisableSandbox` absent from the hook input | spike 4.1 | No bypass rule, mode or requirement (4.1 removes them); the audit counts bypasses |
| `rules.py` slow, or no store | timeout, exit 3 | Nothing given; the builder reports the missing block |
| Kill in an unknown form (`pgrep … \| xargs kill`) | not detected | Accepted, documented |

Smaller cases are in T-6.

## Risks / Trade-offs

| Risk | Likelihood, impact | Handling |
|---|---|---|
| RISK-1 the platform changes the listing budget | medium, medium | D-1's numbers are three constants; `listing` measures again |
| RISK-2 a deny blocks real work | low, high | only the kill rule denies; the rest warns (D-10) |
| RISK-4 rules cannot be given at start | low, low | spike answered yes; the report names a missing block |
| RISK-5 the wrappers fall behind upstream | medium, low | accepted; the version is cited |
| RISK-6 siblings change the same files | high, medium | T-5 is read again at each stage start |
| RISK-7 one file feeds every guard | low, high | lint, the built-in kill patterns, error matrix row 1 |
| RISK-12 a shorter description fires less well | medium, medium | trigger words kept; a positive and a near-miss probe each; `evaluate-catalogue` measures |
| RISK-13 the engine is late, or ships without E-2 | medium, high | D-9; tasks 4.2 to 4.4 ship alone; 4.5 checks E-2 first |
| RISK-14 warnings never fall under 5 % | medium, low | the rule stays in `warn`; the audit names the agents to fix |

## Open Questions

The owner confirmed the readings in D-3, D-9 and D-10 (2026-12-13, `inputs/qa.md`). E-2 is
granted: `workflow-engine` DD-11. None is open.
