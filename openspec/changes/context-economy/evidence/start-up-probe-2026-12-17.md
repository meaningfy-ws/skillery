# Start-up probe: invariants after stage 3 (INV-1 to INV-3)

Stage 4 (task 4.1) adds the four probe totals, the two differences and *Not proven* to this file.

## INV-1 to INV-3 against `5d3bd8a1` (task 3.22)

Command: a Python script run from the worktree root with the repository's venv (`.venv/bin/python`),
not committed (D-6). It reads every `skills/*/SKILL.md` and `agents/*.md`, takes `git show
5d3bd8a1:<file>` as the base, and checks:

- INV-1: the set of files equals the base's; each `name` and `disable-model-invocation` equals the base's.
- INV-2: each model-invocable skill and each agent has a description of 1 to 250 characters (YAML-parsed),
  and has `Not for` where the base's has it.
- INV-3: each model-invocable skill has a probe in `tests/trigger_probes.yaml`; `vault-planning` has a near-miss.

Output after `make bundles` and `make skill-inventory`:

```
INV-1 file set equal: True 77
INV-2 checked 71 listed descriptions
INV-3 skills 53 with probe 53 with near-miss 37
vault-planning near-miss: True
differences: 0
```

Before the edits the same INV-2 count listed 62 files over 250 characters (44 skills, 18 agents).

Notes:

- 71 listed = 53 model-invocable skills + 18 agents; 6 skills set `disable-model-invocation` and keep their
  descriptions. The 44 skills edited are the ones over 250 characters.
- D-4 says each of the 44 edited skills has a positive and 43 a near-miss. At `5d3bd8a1` 30 of the 44
  have a near-miss; the 14 without are `contract-practice`, `corpus-repository`,
  `infrastructure-operations`, `sales-operations`, `sales-qualification`, `service-reliability`,
  `skill-orchestration`, `spec-stewardship`, `stack-operations`, `systematic-debugging`,
  `test-driven-development`, `vault-planning` (added in 3.9), `vault-resume`,
  `verification-before-completion`. The other 13 are still without one: logged as D-7 in
  `decisions-log.md` for the owner.
