# Catch: documentation (stage 1, tasks 1.6 and 1.7)

## Sizes

Measured with `_prose_size` in `tools/repo_lint/lint.py` (SKILL.md body without frontmatter, then
bytes of every file under `references/`). Budget 24,576 per skill.

| `technical-writing` | SKILL.md body | references total |
|---|---|---|
| before (2d4eef7) | 5,865 | 0 |
| after tasks 1.6 and 1.7 | 6,402 | 1,261 |

## One line per fill

| Row | Check | Worked example |
|---|---|---|
| `ROB` | Old wording (inventory) | F-documentation-2: the change moved the GitNexus rules to "once per task"; searching the docs and bindings for the old wording "before editing a symbol" lists `hooks.yaml` and `docs/development/hooks.md`, which `make validate` passed and the stage review found. Both go into `docs-owed.md`. |
| `ADQ` | A planted bad page (verify) | F-documentation-1: a scratch page with a relative link into an archived change's `proposal.md` and a stale fact is run through `check-spec` and `check-docs`; both passed the link in issue #414, so the writer reports "the gate passes a broken link" in the PR description. |
| `RSK` | The scrub (publish) | F-documentation-7: reading the changed usage-report page for a client, host, address, person or secret path finds the client project and server names (commit `962e89b`); they become counts before the PR. |
| `CLR` | Vale (verify) | Red-first fixture run, Vale 3.29.0 on `PATH`: red, C-IT-1 failed with `FileNotFoundError` on `quality/vale/vale.ini` (7 failed, 11 passed: six C- tests on the missing files and TC-14 on Vale's pin); green, C-IT-1 passed, `bad.md` flagged exactly by `Google.Acronyms`, `Google.EmDash`, `Google.Passive` and `good.md` silent (17 passed). The bad page holds one case of each of F-documentation-10 to 12. Without Vale the test skips with "vale not on PATH". |
