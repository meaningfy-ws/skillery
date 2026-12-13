# PLAN tables: agent-runtime

Reference tables of [`design.md`](design.md), part of the PLAN. The decisions are in `design.md`;
this file holds only their rows.

## T-1: The role inventory

Path: `skills/guardrails/assets/role-inventory.json` (D-6). Shape, shortened:

```json
{
  "bundles": ["meaningfy-core", "meaningfy-building"],
  "modes": {"spawn-model": "warn", "sandbox-bypass": "warn"},
  "command_families": {"git-write": ["git add", "git commit", "git push", "git worktree"]},
  "every_subagent": {"deny_commands": [
    {"id": "kill-by-pattern", "match": ["pkill -f", "pkill --full", "killall"],
     "message": "This kills every process that matches, also another session's. Kill the process id you started."}]},
  "roles": {
    "builder": {
      "model": "sonnet", "effort": "medium", "agents": ["implementer"], "played_by": [],
      "spawn": "named", "activity": "coding",
      "tools": {"allow": ["Read", "Edit", "Write", "Glob", "Grep", "Bash", "ToolSearch", "mcp__serena__*", "mcp__ast-grep__*"]},
      "bypass": ["git-write", "env-sync", "test-run", "containers"],
      "deny_commands": []}},
  "activities": [
    {"activity": "Find references", "agents": ["implementer", "code-reviewer"],
     "use": "`mcp__serena__find_referencing_symbols`", "fallback": "`Grep` for the name"}]
}
```

### Keys

| Key | Required | Values |
|---|---|---|
| `bundles` | yes | every bundle name of `bundles.yaml`; the lint compares the two. These are the prefixes D-6 drops |
| `modes.<rule>` | yes, one per rule that exists | `warn` or `deny` |
| `command_families.<id>` | yes | a list of command patterns (*How a command matches*) |
| `every_subagent.deny_commands`, `roles.<id>.deny_commands` | yes, may be empty | entries of `id` (unique in the file), `match` (a list of patterns), `message` (what to do instead) |
| `roles.<id>.model` | yes | a model alias, or `null` when the row fixes none |
| `roles.<id>.effort` | no | `low`, `medium`, `high`, `xhigh`, `max`; absent means the session's |
| `roles.<id>.agents` | yes, may be empty | agent names without plugin prefix; a name stands in one row only |
| `roles.<id>.played_by` | no | agents that also take this role, with this role's model passed at the spawn |
| `roles.<id>.spawn` | yes | `named` (the name is enough), `model` (the spawn passes `model`), `reason` (a fork) |
| `roles.<id>.activity` | no | a rulebook activity; absent means no rules at start |
| `roles.<id>.tools.allow` | for a role with a catalogue agent | tool names or globs: the most an agent may list. `Agent(...)` counts as `Agent` |
| `roles.<id>.bypass` | yes, may be empty | ids of `command_families` |
| `activities[]` | yes | `activity`, `agents`, `use`, `fallback`: the four cells of the rendered table |

An unknown key is an error in the lint and ignored at run time. The EPIC says "tools allowed and denied": a
tool outside `allow` is the denied one, so there is no second list.

### Who a rule applies to

| Call | Role | Kill rule and `deny_commands` | Bypass and spawn rules |
|---|---|---|---|
| no `agent_id`, no `agent_type` | `lead` | not applied | the row `lead` |
| no `agent_id`, `agent_type` set (`--agent ops-watch`, `--agent implementer`) | the agent's row | not applied: it is a main session, not a subagent | that row |
| `agent_id` set, the agent in a row | that row | `every_subagent`, then the row's | that row |
| `agent_id` set, the agent in no row | `unlisted` | `every_subagent` | no family: only `harmless` passes without a warning; its spawns follow the same spawn rule |

Two programs look up a role, `rules-first.mjs` and `role-rules.ts`. Both run the cases of one file,
`tests/fixtures/role-lookup.json`, which holds these rows and the prefix cases of T-6.

### Rows

Models are those of `model-matrix.json`. `test-run`, `git-write`, `env-sync` and `containers` are written
`T`, `G`, `E`, `C` here. "std" is Read, Grep, Glob, Edit, Write, Bash, Skill, Agent, ToolSearch.

| Role | Agents (played by) | Model | Effort | Spawn | Activity | Tools allowed | Bypass |
|---|---|---|---|---|---|---|---|
| `lead` | conceptual-modeller, devops-engineer, lawyer, release-manager, system-architect, team-lead, technical-writer | opus | | named | | std, `mcp__gitnexus__*`, `mcp__serena__*`, `mcp__overleaf__*` | T G E C |
| `planner` | epic-planner | opus | | named | | std | T G E |
| `builder` | implementer | sonnet | medium | named | coding | Read, Edit, Write, Glob, Grep, Bash, ToolSearch, `mcp__serena__*`, `mcp__ast-grep__*` | T G E C |
| `fixer` | (implementer) | sonnet | medium | named | coding | | T G E C |
| `reviewer-single` | code-reviewer, infra-reviewer | sonnet | | named | code-review | Read, Grep, Glob, Bash, Skill, ToolSearch, `mcp__serena__*` | T |
| `reviewer-merged` | (code-reviewer, general-purpose) | opus | | named | code-review | | T |
| `checker` | checker | sonnet | low | named | code-review | Read, Grep, Glob, Bash | T |
| `cold-reader` | adversarial-reader | sonnet | | named | | Read, Grep, Glob | |
| `watch` (new) | ops-watch | sonnet | low | named | | Read, Grep, Glob, Bash, Skill | |
| `proposal` (new) | proposal-writer | sonnet | | named | | Read, Grep, Glob, Write, Skill | |
| `sales` (new) | sales-agent | sonnet | | named | | Read, Grep, Glob, Write, Edit, Skill, `mcp__odoo__*`, `mcp__google-workspace__*` | |
| `explorer` | Explore | haiku | | model | | | |
| `attack`, `gate-run-1` | (general-purpose) | opus | | model | | | T |
| `gate-run-2`, `spec-delta` | (general-purpose) | sonnet | | model | | | T |
| `general` (new) | general-purpose, claude, Plan | `null` | | model | | | T G E C |
| `utility` (new) | web-fetch, claude-code-guide, statusline-setup | `null` | | named | | | |
| `fork` (new) | fork | `null` | | reason | | | T G E C |

- A row with the same agent in `agents` and in another row's `played_by` is found by `agents`; a fixer is
  therefore a `builder` to the hooks. INV-1 counts `agents` only.
- `infra-reviewer` has the activity `code-review`; when the rulebook has no rule for a context, the block
  is empty and nothing is given.
- `utility` agents have their own model in Claude Code.
- A fork runs on the parent's model. Its spawn says `subagent_type: fork`; which `agent_type` its own calls
  carry is not known, and task 4.1 records it. When it is not `fork`, the row gets that name.

### Families (start values, data)

| Family | Patterns |
|---|---|
| `harmless` | `cd`, `echo`, `printf`, `true`, `test`, `head`, `tail`, `cut`, `sort`, `uniq`, `wc`, `cat`, `grep`, `ls`; not when the segment redirects output to a file other than `/dev/null` |
| `git-write` | `git add`, `git commit`, `git push`, `git fetch`, `git pull`, `git worktree`, `git status`, `gh` |
| `env-sync` | `uv sync`, `uv lock`, `uv pip`, `uv tool`, `npm install`, `npm ci`, `npx` |
| `test-run` | `pytest`, `make`, `tox`, `npm test`, `node --test` |
| `containers` | `docker`, `podman` |

`harmless` is allowed to every role. Task 4.6 runs the rule over the recorded bypasses and reports which
would have warned; a family is corrected there, before the rule is on.

### How a command matches

1. The call is split into segments at `&&`, `||`, `;`, `|`, `&`, a new line, `(`, `)`, `{`, `}`, `$(` and a
   backtick, and after the keywords `do`, `then`, `else`, `elif`, `if`, `while`, `until`, `!`; a segment
   that is only `done`, `fi` or the head of a `for` is no command. From each segment variable assignments,
   `env`, `command`, `exec`, `nohup`, `time`, `timeout <n>`, `nice`, `sudo` and the binary's path are
   dropped; the argument of `bash -c`, `sh -c` and `zsh -c` is a command of its own. This is E-3, and it is
   the wrapper set of INV-2 for both tools. The engine's D-5 lacks `nice`, `sudo`, `zsh -c`, `&`, the
   brackets and the keywords today; its session agreed to add them (its DD-10, task 2.8), and task 4.5 checks. `no-poll-loops` lacks `env`, `nohup`, `sudo` and
   the `-c` forms; task 4.2 adds them.
2. For the match alone, `uv run`, `poetry run` and `python -m` are dropped too.
3. The pattern's first word is the segment's first word. Every other word of the pattern stands among the
   segment's words, in any order. A one-letter option also matches inside a cluster: `-f` in `-9f`.
   `pytest --testmon` matches `uv run pytest -q tests/a.py --testmon`.
4. Quoted text that is an argument is one word; it never matches a pattern.

### What a repository may replace

`docs/navigator/role-inventory.json`, optional: `{"roles": {"<id>": {"deny_commands": [...]}}}`. The list given
replaces the shipped list of that role; `delivery-economy` D-10 needs this and nothing more. Any other key
or an unknown role is reported to the calling model and ignored. The engine reads repository settings
from this folder and lets only a person write there in strict mode, so a subagent cannot loosen its own
list; if the engine moves the folder, the file moves with it.

## T-2: The type of each skill (D-2)

| Type | Skills |
|---|---|
| `entry` (43) | architecture, bdd-gherkin, ci-cd-delivery, clarity-gate, conceptual-modelling, contract-practice, corpus-repository, cosmic-python, decision-package, epic-delivery, epic-planning, estimation, executive-communication, explanatory-writing, formal-reasoning, infrastructure-operations, linkml-engineering, meaningfy-code-review, meaningfy-git-workflow, meaningfy-release, project-setup, proposal-writing, rule-learner, rulebook, sales-conversations, sales-operations, sales-qualification, semantic-consulting-coach, service-reliability, skillery-feedback, spec-stewardship, stack-operations, technical-writing, test-strategy, test-suite-care, ui-testing, vault-capture, vault-planning, vault-project, vault-resume; new: systematic-debugging, test-driven-development, verification-before-completion |
| `reference` (9) | guardrails, infrastructure-security, meaningfy-voice, modelling-conventions, sales-accounts, sales-pipeline-custody, stage-check, vault-conventions, writing-antipatterns |
| `procedure` (6) | rule-steward, session-retrospective, vault-daily, vault-promote, vault-setup, vault-tidy |

At the caps the 52 listed entries take about 17,600 characters, so about 4 more `entry` skills fit under
19,000 before another description must shrink.

## T-3: References to superpowers (D-5)

| Where | Change |
|---|---|
| `skills/cosmic-python`, `bdd-gherkin`, `test-strategy` (body, `cross-cutting.md`, `software.md`, `inventory.md`), `project-setup/SKILL.md`, both copies of `schema.yaml` | `superpowers:<name>` becomes `<name>`; "(external)" goes; the owner of CHK-1 and CHK-108 is the wrapper |
| `skills/epic-planning` (step 2, `seed-intake.md`) | `brainstorming` and the offer to install go; the elicitation stands alone |
| `skills/guardrails` (*External neighbours*) | the two harness names stay, marked optional |
| `project-setup`: `AGENTS.md.tmpl`, `scaffold.sh` lines 317 and 574, `SKILL.md` lines 58 and 132 | superpowers leaves the install lines; the sentence on `docs/superpowers/` stays shorter: "artefacts of outside method skills land here" |
| `hooks.yaml` provenance | brainstorm-before-build → `epic-planning`; review-feedback-discipline → `meaningfy-code-review`; skill-first-discipline → `guardrails`; verify-before-complete → `verification-before-completion` |
| `dependencies.yaml` | superpowers: `used_by` is "contributors only (optional): `writing-skills`"; pin 7.0.2; the generated table follows |
| `docs/environment/setup.md`, `setup-claude.md` (step 4a), `global-prompt.md`, `external-dependencies.md`, `navigator.md`; `docs/development/workflows.md`, `governance.md`, `hooks.md`; `README.md`; `AGENTS.md` | the wrapper names; superpowers as optional for contributors; the advice to switch the plugin off, since both name the same skills |
| `THIRD_PARTY_NOTICES.md` | from "mandatory" to the provenance of the three wrappers (MIT, 7.0.2) |
| `.github/ISSUE_TEMPLATE/request.yml`, `skills/meaningfy-code-review/SKILL.md`, `docs/practice/ai-coding/build-lifecycle.md`, `dod-quality-gates.md`, `docs/practice/engineering-standards/coding-prompt.md` | `superpowers:<name>` becomes the wrapper's or the owning skill's name |
| `tools/repo_lint/lint.py` line 48 | a comment with an example name: stays |
| `tests/ownership.yaml` (`tdd-loop`), `test_project_setup_templates.py`, `test_test_strategy*.py`, `test_repo_lint_negative.py`, `test_dep_skills_adversarial.py` | the owner becomes `test-driven-development`; a test that uses a superpowers name only as an example of an external skill stays |
| Not changed | `mods/navigator` with its tests, the workflow files, `agents/implementer.md`: they use the bare names or accept the prefix; every mention of `writing-skills` as the method for writing a skill (`docs/development/README.md`, `creating-skills.md`, the `skill-crafting-method` spec); specs that use superpowers as an example; CHANGELOG, archived and other open changes, `docs/practice` usage reports and the philosophy page |

## T-4: What the audit prints (D-12)

`agent_audit.py agents [--days n | --session id ...] [--inventory path] [--json]`; default: the last 7 days.
The skill's text gives the inventory's path: in this repository, or in the installed `meaningfy-core`.
Without it, or when it cannot be read, the last column prints `n/a` and the reason. One row per agent type,
and a total:

| Column | Source in the transcript |
|---|---|
| runs, models | the spawn, and the model of the subagent's first reply |
| writes: Bash, Edit/Write, Serena | tool calls; a Bash call counts as a write when it has `sed -i`, `perl -i`, `tee` or an output redirection to a file. The list stands in the script; it is a count, not a guard |
| bypasses | `dangerouslyDisableSandbox: true` |
| rules: at start, in the brief, none | the `Rules (rules-first):` block; when task 4.1 finds that transcripts do not hold it, the column counts the reports that name a missing block; a `Rules` heading in the prompt |
| warnings per rule | the marker `[role-rule: <id>]` in hook output |
| Opus outside its role | an Opus run, unless the row that has this agent in `agents` names Opus, or the brief's first line is `role: <id>`, that row names Opus and has this agent in `played_by` |

Last line: `warnings <n> of <spawns> spawns (<p> %)`, the number D-10's switch reads. An unknown record
type is counted and named, as the skill's other scripts do. Exit 0 with data, 1 when no transcript matches.

## T-5: Siblings (read 2026-12-13; read again at each stage start)

| Change | State | Overlap | Rule |
|---|---|---|---|
| `workflow-engine` | stage 1's spikes run; it ends in harden, replace or "module only" (its owner's decision) | the `PreToolUse` hook, the normaliser, `hooks.yaml`, `drift-detection` | stage 4 waits for E-1 to E-5. All are in its plan (pull request 453, not merged): E-2 is its DD-11 (tasks 2.10 and 3.2), E-3 its DD-10 (2.8), E-4's kill patterns its DD-12 (3.1), warnings in Orca its 3.2. They assume "harden"; under another outcome task 4.5 asks again. DD-10 does not name `elif`, `done`, `fi` and the head of a `for`: checked in 4.5. Archive guard and over-spawn are its: an explicit model above the caller's is denied there, also when an inventory role asks for it (T-6). No `drift-detection` delta here |
| `delivery-economy` | 0 of 23 | `builder-brief.md`, `team-and-briefs.md`, `hooks.yaml`, `no-poll-loops` (three `tail` shapes), *Long commands are awaited without polling* | its stage 3 comes after stage 4 here and adds entries, no schema change. We put no new denial into `no-poll-loops`, only the wrapper fix, so its requirement text stays true |
| `evidence-scope` | 1 of 10, in a worktree | `guardrails` body (about 700 bytes of prose budget left), `test-strategy`, `implementer` and `checker` features | ADDED deltas only; this EPIC leaves the size of `guardrails` unchanged or smaller; `check-scope.md` is named through `test-strategy` |
| `generic-task-test-profiles` | pull request 442 open | `lawyer`, `proposal-writer`, `sales-agent` frontmatter; *Every subagent returns the base report* | stage 3 starts after it merges, or rebases; its `Agent(...)` lists add `Agent` to the `proposal` and `sales` rows |
| `orchestrate-external-skills` | not started | `dependencies.yaml`, the listing sum | the second to land reconciles (DEC-11): T-3's entry and the 19,000 |
| `evaluate-catalogue` | not started | scores `guardrails`, `epic-planning`, `linkml-engineering`, `implementer` | if its tasks 2.5 to 4.2 are running, stages 2 and 3 wait for them to end |

## T-6: Smaller failure cases

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `Agent` input without `subagent_type` | field missing | treated as `general-purpose` |
| A spawn passes `model: inherit` | value | counts as no model |
| A lead on a mid model spawns a role that asks for Opus | the engine denies a model above the caller's | the engine's denial wins; the lead tells the person to start the session on Opus, as the row `lead` says |
| A merged review is spawned without its model | `role: reviewer-merged` in the brief, a run on the mid model | the audit lists a run whose model is not the one its `role:` names |
| Another plugin's agent has one of our names (`x:code-reviewer`) | the prefix is not one of our bundles | `unlisted` |
| A task outside the role's activity, such as docs work by an `implementer` | the lead knows the task | the card's `extra:` line carries the other rules (D-11) |
| Stamp in the future, or not a date | parse, compare | treated as missing |
| Vault read-only or syncing | write error on the stamp | `reported` prints one warning and exits 0 |
| Langfuse variables set, server down | `stats` exit 3, the steward stops | no report, no stamp; the nudge stays |
| Rules over 10,000 characters (3,747 for coding today) | length | whole lines that fit are given, then "more rules: ask the lead" |
| `rules-first` and the lead both give the rules | both blocks present | harmless; the builder card no longer asks for the paste |
| Engine bundle not installed, or its mode is loose | the rules do not run, or only warn | stated in `docs/environment/navigator.md`; `no-poll-loops` and rules at start still work |
| A rule throws, or the engine reaches its deadline | the engine | in a repository with `openspec/` or `docs/navigator/` the engine denies its built-in list, which must hold the kill patterns for subagents (E-4); elsewhere the call passes, an accepted leak. The spawn and bypass rules pass everywhere: accepted while they only warn, decided again in the switch to deny |
| Warnings do not stand in a subagent's transcript in Orca | task 4.1 | the audit prints `n/a` for warnings of Orca sessions, and the switch is measured on an EPIC whose sessions hold them |
| An agent in Orca sets the loose mode with `orca agent send`, which looks like a person's prompt | not detectable (`workflow-engine` spikes) | accepted: the kill rule then only warns. No rule here takes a typed prompt as proof of a person |
| Other plugins fill the listing | `agent_audit.py listing` | the setup guide names the setting; our lint cannot see other plugins |
| superpowers installed beside the wrappers | two skills with one bare name | either serves; the setup guide advises to switch the plugin off |
| A person types a procedure's name in words ("run the rule steward") | the model has no such skill | the nudge and the callers print the exact command |
| An Opus-rate agent asked for by the owner for a session | the owner's override | the audit counts it; no rule refuses it |

## T-7: Tests and deltas

### Tests written, moved or rewritten

All run in `make validate` locally and in CI unless the row says otherwise.

| Test | Stage | Change | It proves |
|---|---|---|---|
| `tests/test_repo_lint.py`, `test_repo_lint_negative.py` | 2 | new cases; the 600-character note's case is rewritten | caps at 320/321, 200/201, 19,000/19,001; `procedure` against the flag both ways; a preloaded procedure |
| `tests/trigger_probes.yaml` | 2 | a positive and a near-miss probe per changed description; the probes of `procedure` skills go, and the coverage note leaves those skills out | each `expect` is a real skill that is listed |
| `tests/test_rulebook.py` | 2 | new: 7 and 8 days, missing, broken and future stamp, no Langfuse settings, `--brief`, read-only folder; changed: `test_load_minus_playbook_equals_brief_for_random_rule_sets` runs without the `LANGFUSE_*` variables | the nudge and the stamp; the changed test proves what it proved |
| `tests/test_session_retrospective.py` | 2, 4 | new: `listing`; later `agents` on a small made transcript | D-12 |
| `tests/test_repo_lint_budget.py` | 3 | its `agent_model_matrix` cases are rewritten for `role_inventory`, none dropped | schema, model, effort, tools, role; INV-1 as a property |
| `tests/test_skill_inventory.py` | 3 | new: the two rendered tables | drift fails |
| `tests/test_project_setup_templates.py` | 2, 3 | names of T-3; `[tool.pyright]` parses | the template |
| `mods/no-poll-loops/no-poll-loops.test.mjs` | 4 | new: each denied shape under every wrapper of T-1 step 1, also nested (`timeout … bash -c`) | INV-2 for polls |
| `mods/rules-first/rules-first.test.mjs` | 4 | new: role with, without activity, unlisted, time-out, broken inventory, over 10,000 | D-11 |
| `mods/navigator/lib/role-rules.test.ts` | 4 | new: every row of D-10, T-6, the repository file, INV-2 as a property; a broken inventory still denies `pkill -f` | the rules |
| one test of the engine's hook entry | 4 | new: one warn and one deny through the real hook, with no active workflow | E-1, E-2, E-4 |
| `tests/features/agents/implementer.feature`, `code-reviewer.feature`; `role-inventory.feature`, `skill-listing.feature` (new) | 2 to 4 | scenarios of the deltas, tagged `@manual`, written by tasks 2.1, 3.1 and 4.1; run by hand on a model, result in `evidence/acceptance.md`. Stage 4 replaces *The rules arrive in the brief* in both agent files | proofs 2, 3, 5, 6 |

### Deltas

| Capability | Delta |
|---|---|
| `skill-listing-budget` (new) | type, caps, procedures |
| `role-inventory` (new) | the file, the role of a call, the lint and tables, the repository file, the three role rules, the audit |
| `activity-tools` | MODIFIED *One table recommends the Claude Code tools for each activity* |
| `subagent-dispatch` | MODIFIED *The subagent's agent and model are the cheapest that fit* and *A subagent starts fresh from a brief* (no sibling modifies either) |
| `rules-first-routing` | MODIFIED *Rules reach a subagent through its brief* (its scenario *The lead briefs a builder* is replaced by two: a builder starts, the lead briefs an agent without an activity); ADDED the nudge and the schedule |
| `catalogue-governance` | MODIFIED *Skill frontmatter follows the Agent Skills specification* and *External method skills land in the spine*; ADDED the wrappers |
| `distribution` | ADDED the recommended install |
| `vault-planning` | MODIFIED *The weekly review includes rule stewardship* |
| `epic-delivery` | ADDED the retrospective line and the fault that stops delegation |

The EPIC also named `catalogue-architecture` and `drift-detection`. Neither changes: the first has no
requirement this touches, and the role rules stand in `role-inventory`. `vault-planning` was not named
and is added (D-3).

## T-8: If the owner says no

Not used: the owner confirmed all three readings on 2026-12-13. Kept for a later change of mind.

| Reading | What changes |
|---|---|
| D-3: `rule-steward` names the audit's command | it calls `agent_audit.py` when `meaningfy-building` is installed, and names the command otherwise; task 4.4 |
| D-9: the wrapper fix and the rules at start stay in their own mods | both become rules of the engine's list and wait for task 4.5; the `rulebook` script is linked into the engine's `data/`; tasks 4.2 and 4.3 |
| D-10: the kill rule denies at once | `modes` gets the key `kill-by-pattern: warn`, its requirement says "warned", and proof 5 is met only after the switch; tasks 4.6 and 4.10 |

## T-9: Stage 2 review decisions (D-14; `design.md` is at its byte budget)

The lead raised four review findings to the floor because each breaks a SHALL of the deltas or a
task's Accept; the other findings stay under the floor (PR 458).

| Finding | Decision |
|---|---|
| A prefixed name passes `procedure_preload` | compare the name after the bundle prefix |
| Probes expect procedures (T-7) | remove them; `trigger_probe_report` flags a procedure `expect` |
| The scheduled run applies nothing only by its prompt | Manual mode, `--permission-prompts none`, an allow-list of the read-only `rules.py` calls and `Edit(./04 Daily/rule-steward/**)`; the stamp only after the run note; with no Langfuse, report mode writes a partial note and does not stamp |
| `workflows.md` still lists the three disciplines as superpowers (2.9) | point them to `meaningfy-core` and D-5 |
