# Acceptance demo of `one-config-file`

Run on 2026-12-30 with the worktree at `705243d09`. "Before the EPIC" is `60ec83b3b`, the merge base
of pull request 1190, taken with `git archive`. All repositories were throwaway ones under `<demo>`;
`<repo>` is the worktree.

| Step | Result |
|---|---|
| 1. Default product: no settings file, `make check-all` | pass |
| 2. `--style low-code`: one key, one gate entry | pass |
| 3. Move of an old repository | pass for the move; the upgrade steps miss one thing (finding 1) |
| 4. Success measure | pass: 40 tests, 8 to 3; new default product 2 to 0 |

## 1. Default product

```
git init -b develop <demo>/new
bash <repo>/skills/project-setup/scripts/scaffold.sh -p demo -n "Demo" --target <demo>/new --no-lock
make lock; make install; git add -A; git commit; make check-all
```

Exit 0 each; the gate ends with `6 passed`, `Total coverage: 100.00%`, `Full verification suite passed`.

TOML files at the root: `pyproject.toml`, `ruff.toml`. No settings file. The product scaffolded before
the EPIC has the same two plus `development-style.toml` and `quality-profile.toml`; its `check-all` is
also green (exit 0). No check is red in either.

## 2. `--style low-code`

```
bash <repo>/.../scaffold.sh -p demo -n "Demo" --style low-code --target <demo>/low --no-lock
```

Exit 0; no decision id was asked for. The whole `skillery-conf.toml`:

```toml
# The skillery settings of this repository; an absent key means its default.
style = "low-code"

[[gate]]
outcome = "setup"
to = "low-code"
date = "2026-12-30"
```

`make lock`, `make install` and `make check-all` there: exit 0 each.

## 3. The move of an old repository

Scaffolded before the EPIC with `--style low-code:DEC-1 --assurance standard` (the default tier of
low-code is script). Added by hand: a second gate entry `carry-on` with `DEC-2`, and an override that
raises `port-contract-tests` to `enforced`, with its target moved to `CHECKS`. `make check-all`: exit 0.

Before: `development-style.toml` held `style = "low-code"` and the two `[[gate]]` tables;
`quality-profile.toml` held `archetype = "product"`, `tier = "standard"` and the `[[override]]` table.
The three tables read the same as in the file after the move, below.

### Upgrade step 1: the first pull request

`cp <repo>/skills/project-setup/assets/templates/quality/*.* scripts/quality/` changed four checks and
added `skillery_conf.py`. The scaffold with `--skip-existing` exited 0 and added
`development-styles.tsv`. Both `AGENTS.md` lines existed already. Then `make check-all`: **exit 2**.

```
scripts/quality/check_profile.py:6: gate config changed: no decision line names this path
(the same for check_setup.py, check_style.py, check_test_integrity.py, development-styles.tsv, skillery_conf.py)
make[1]: *** [Makefile:345: check-integrity] Error 1
```

The base branch's guard, as `stage-check` runs it, reports the same six lines. In a copy, the commit
message got one line per file (`DEC-3: scripts/quality/<file> takes the 5.x template`): `check-all`
exit 0, base guard exit 0, six lines `lifted by DEC-3`.

### Upgrade step 2: the second pull request

After merging the first locally (still without decision lines):

```
$ python3 scripts/quality/skillery_conf.py move        # exit 0
written: skillery-conf.toml
deleted: development-style.toml
deleted: quality-profile.toml
AGENTS.md:68: name skillery-conf.toml here: - **Assurance tier:** standard (`quality-profile.toml`); ...
AGENTS.md:69: name skillery-conf.toml here: - **Development style:** low-code (development-style.toml): ...
```

After, the whole file:

```toml
# The skillery settings of this repository; an absent key means its default.
style = "low-code"
tier = "standard"

[[gate]]
outcome = "setup"
to = "low-code"
date = "2026-12-30"
decision = "DEC-1"

[[gate]]
outcome = "carry-on"
to = "low-code"
date = "2026-12-30"
decision = "DEC-2"

[[override]]
check = "port-contract-tests"
level = "enforced"
reason = "the payment adapter is the riskiest port"
```

Style, tier, archetype, both gate entries, the override and all 25 check levels were computed from the
raw TOML before and after, without the reader: `diff` is empty. With the two `AGENTS.md` lines
corrected, `make check-all` and the base guard both exit 0. A second `move` exits 2:
`no old settings file to move`.

Move in the same pull request as the scripts (tried in a copy): the base guard adds
`quality-profile.toml:1: level lowered: profile deleted`, as the upgrade steps say.

Also tried: the default old product. The move deletes both files, writes none; style, tier and levels
are the same; `check_style` and `check_profile` exit 0.

## 4. Success measure

```
$ .venv/bin/python -m pytest -q tests/test_skillery_conf.py -k move
40 passed, 69 deselected in 5.20s
```

`test_move_leaves_three_files_where_eight_were` holds the 8 to 3 over the four fixtures. Counted in the
scaffolded products: 2 before the EPIC, 0 now.

## Findings

1. **The upgrade steps omit the decision lines.** Followed word for word, the first pull request is red
   on `check-integrity`, and the older guard fails it in `stage-check` too. The text warns only about the
   profile, which reads as if the first pull request passes.
2. **The scaffold's Makefile warning ignores overrides.** The re-run prints "move their targets by hand"
   and then `WARNING: ... set CHECKS = ... and ADVISORY = check-port-contracts check-fit`, the lists without
   the override. Following the warning gives `check_profile` exit 1: `port-contract-tests:
   check-port-contracts is enforced (override) but not in CHECKS`. The warning is older than this EPIC.
3. **Minor.** Step 1 does not say where the templates are (`project-setup`'s `assets/templates/quality/`).
4. **Minor.** Four help texts in the old `Makefile` still name the old files after the move; neither the
   steps nor the move mention them.

Not run: a real pull request or CI, the `script` and `critical` tiers in a full upgrade, library and
doc-only archetypes outside the test fixtures, and the full test suite of the worktree.
