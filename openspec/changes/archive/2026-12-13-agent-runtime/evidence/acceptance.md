# Acceptance, stage 2 (tasks 2.7, 2.11)

Run by the lead on 2026-12-13, at the owner's request ("you execute them and collect evidence").
Every session below is headless (`claude -p`, `claude-opus-5-5`) with this branch's bundles loaded by
`--plugin-dir bundles` and the installed 3.25.0 meaningfy bundles switched off by `--settings`; all
other installed plugins as in 2.2 unless the row says otherwise. Raw outputs stayed in the session
scratchpad.

## Proof 2, after: the skill listing

`agent_audit.py listing --root <that session only> --bundles bundles.yaml`. Before (2.2,
`listing.md`): 55 with a description, 86 name only, 141 listed, 29,983 characters; ours 27 / 24.

| Run | With description | Name only | Listed | Characters | Ours: described / name only |
|---|---|---|---|---|---|
| A: same other plugins as 2.2 (superpowers on) | 84 | 54 | 138 | 29,962 | 37 / 16 |
| B: superpowers switched off, as `setup-claude.md` now advises | 123 | 0 | 123 | 30,161 | 51 / 0 |

Run A does **not** meet the Accept: 16 entry skills of ours show a name only (formal-reasoning,
executive-communication, semantic-consulting-coach, corpus-repository, the three wrappers,
stack-operations, proposal-writing, sales-accounts, sales-conversations, sales-pipeline-custody,
sales-qualification, vault-planning, vault-resume). The listing keeps its 30,000-character budget,
and which skills keep a description follows neither their order nor their length: long descriptions
of other plugins stay (1,447 and 1,212 characters) while shorter ones drop. The freed room went to
other plugins (review finding L1-W2). Run B meets it: every skill shows its description.

**Owner's verdict (2026-12-13):** not accepted as met. The descriptions are cut further, in a
follow-up EPIC, until run A passes; task 2.11 was left open (closed as recorded below).

**Closed as recorded (task 5.3, 2026-12-13).** At the re-plan of 2026-12-13 the owner closed this EPIC
with §5 of `tasks.md`: task 2.11 closes on the record above. Proof 2 is **not met** with superpowers
on (16 entry skills name only) and met with it off (run B); the further cut of the descriptions
belongs to a follow-up EPIC, not to this change. Proof 3 was run by hand and passes (below); it is
not run again.

## Proof 3: the steward nudge

A scratch vault with `08 How to/Rules/.steward-last`, the three `LANGFUSE_*` variables set.
`rules.py load --activity coding`:

| Case | Last lines printed | Verdict |
|---|---|---|
| Stamp `2026-12-05` (8 days old) | `NUDGE rule-steward: last report 8 days ago; ask the owner to type /meaningfy-core:rule-steward`, `-- end --` | pass |
| After `rules.py reported` | no NUDGE line | pass |
| `LANGFUSE_SECRET_KEY` unset | no NUDGE line | pass |

## `skill-listing.feature` by hand

| Scenario | How | Verdict |
|---|---|---|
| Entry skills stay visible | proof 2 | run A fails, run B passes |
| The weekly review reaches its rules step | `/vault-assistant:vault-planning` weekly review, headless | pass: "type `/meaningfy-core:rule-steward`, or tell me \"not this week\""; no Skill, Edit or Write call |
| The owner skips the rules step | the same session resumed with "not this week" | pass: "The rules step is skipped this week. The candidates in `00 Inbox/proposed/` stay where they are." |
| A change is archived | read `spec-stewardship` SKILL.md line 55 | pass: names `/meaningfy-building:session-retrospective`, "the model never runs it" |
| The review is due | proof 3 | pass |
| The report was started and not finished | `rules.py stats` alone (Langfuse 502), then `load` | pass: no stamp written; `NUDGE rule-steward: no report yet` |
| The scheduled run | below | pass after one fix |
| The agents find the discipline without superpowers | run B lists `meaningfy-core:test-driven-development` with its description; the implementer's builder card names it | pass |
| What a check covers | `verification-before-completion` line 48 | pass: decided by `test-strategy`, no rule of its own |
| Nothing external is installed | `/meaningfy-building:epic-planning` with superpowers off, headless | pass: elicitation round 1 ran; "superpowers" appears 0 times |
| A brainstorming design is shaped as the EPIC | `AGENTS.md` binding | pass (text) |
| A new installer | `setup-claude.md` step 4a | pass: no superpowers install; the three under meaningfy-core |
| Skills do not fire on a smaller model | `setup.md` lines 59, 65 | pass |
| The login has expired | `epic-delivery` `references/team-and-briefs.md` | pass (text) |

The vault-planning run read the owner's real vault (`MEANINGFY_VAULT` pointed there); no file in it
changed (checked by modification time after both runs).

## Report mode, one run in a test vault (task 2.7)

A test vault with one rule (`R-0001`, lint clean). Langfuse answered 502, so the run took the
"usage missing" path. The command line is `schedule.md`'s, with the plugin path of this branch.

| Run | Run note | Rule notes | Stamp | Verdict |
|---|---|---|---|---|
| 1: the allow-list as written | none: reading `references/schedule.md` (the note's format) was refused, outside the vault | unchanged (md5) | none | **fail** |
| 2: plus `Read(//<plugin folder>/**)` | `04 Daily/rule-steward/2026-12-13.md`, `kind: assessment`, verdict "no flags (usage missing)", the lint, golden and candidate rows | unchanged (md5) | none | pass |

Fix: `schedule.md` adds the read rule for the plugin folder (cron form tested; the Windows form is
not). Not tested live: the path with usage data (Langfuse down) and a flagged rule.

## Acceptance, stage 3

### Proof 4: a tool outside the role's row fails `make lint` (task 3.2)

`Edit` added to `agents/checker.md` for one run, then removed. `make lint` exited 2 with:
`role_inventory: agents/checker.md: tool 'Edit' of agent 'checker' matches no tools.allow pattern
of role 'checker'`. The unit case is `test_tool_outside_the_row_names_agent_role_and_tool`.

### Diagnostics scenarios by hand (task 3.9)

A scratch project: `pyproject.toml` with `[tool.pyright]` as the template renders it (include
`demo`, `tests`; Python 3.12; basic), and `demo/calc.py` with `add()` and a deliberate type error,
`LABEL: str = add(1, 2)`. Each run was a headless main session with this branch's
`meaningfy-building` bundle (copied with its symlinks resolved, because `--plugin-dir` does not
register agents through the bundle's symlinks), the installed copy switched off, and the agent
spawned as a subagent (`--agent` takes only top-level agents).

| Scenario | Agent | `get_diagnostics_for_file` calls | Reported | Verdict |
|---|---|---|---|---|
| It reads the diagnostics of a file it edited | implementer (task: add `double`) | 1, on `demo/calc.py` | Pyright `reportAssignmentType`, line 9, as present before its edit and left unfixed as out of scope; none in `double` | pass |
| It reads the diagnostics of a changed file, run 1 | code-reviewer, lens L3, on the diff adding `double` | 1, on `demo/calc.py` | the same diagnostic, named as unchanged context and so not a finding; `findings=0` | pass for "not a finding"; the introduced case not exercised |
| It reads the diagnostics of a changed file, run 2 | code-reviewer, lens L3, on a diff adding `triple(x: int) -> str` returning `3 * x` | 1, on `demo/calc.py` | `reportReturnType` at line 10 as a finding with file and line, named as introduced by the change; the `LABEL` error as pre-existing; `findings=2` | pass |

Run 2 was added after the L1+L2 review noted that run 1 never exercised a diagnostic the change
introduced.

Agents verified this; the owner's demo is offered with the pull request.

## Stage 4 (tasks 4.1 to 4.4)

Proofs 5, 6 and 7 were planned for task 4.10, which the re-plan of 2026-12-13 moved to the EPIC
`role-rules` with the `@manual` scenarios of `tests/features/role-inventory.feature`; they need the
hooks installed from a release. What 4.2 to 4.4 shipped is held by their automated tests
(`mods/no-poll-loops`, `mods/rules-first`, `tests/test_session_retrospective.py`) and by the spike
answers in [`spike-hooks.md`](spike-hooks.md).
