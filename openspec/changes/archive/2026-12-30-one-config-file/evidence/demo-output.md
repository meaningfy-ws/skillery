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

## Second run, on the merged code

Run on 2026-12-30 at `0f6ffad0e` (`develop` after pull request 1193). Names as above: `<repo>` is the
worktree, `<demo>` the folder of throwaway repositories, "before the EPIC" is `60ec83b3b`, taken with
`git archive`.

| Step | Result | Exit |
|---|---|---|
| 1. Default product: no settings file, `make check-all` | pass | 0 |
| 2. `--style low-code`: one key, one gate entry, `make check-all` | pass | 0 |
| 3. Move of an old repository, two local pull requests | pass with the steps of `modernizing-existing-projects.md`; **fail** with `upgrading-to-5.adoc` alone, which holds no move | 0, 0 |
| 4. Promotion to `engineered`, then `make check-all` | pass | 0 |
| 5. Success measure: move tests, 8 to 3, 2 to 0 | pass | 0 |

Lead's note on step 3: the brief of this run named `upgrading-to-5.adoc` by mistake. The PLAN puts the
steps of the move in `modernizing-existing-projects.md` (task 2.7), and with them the step passes. The
missing link is finding 1.

### 1 and 2. Fresh scaffolds

For each: `git init -b develop`, `bash <repo>/skills/project-setup/scripts/scaffold.sh -p demo -n
"Demo" [--style low-code] --target <dir> --no-lock`, `make lock`, `make install`, `git add -A`,
`git commit`, `make check-all`. Every command exited 0.

1. Default: TOML files at the root are `pyproject.toml` and `ruff.toml`. No settings file. Coverage
   100.00%, 6 tests passed.
2. Low-code: the whole `skillery-conf.toml`:

```toml
# The skillery settings of this repository; an absent key means its default.
style = "low-code"

[[gate]]
outcome = "setup"
to = "low-code"
date = "2026-12-30"
```

### 3. The move of an old repository

Set up as in the first run: `--style low-code:DEC-1 --assurance standard` from before the EPIC, a
second entry `carry-on` (`DEC-2`), the `port-contract-tests` override to `enforced` with its target
moved to `CHECKS`. `make check-all`: exit 0.

**3a. `upgrading-to-5.adoc` alone** (a copy, "From 4.x"): dry run, `--skip-existing`, copy of
`tools.sha256`, `make install`, each exit 0; `check-records`, `check-profile`, `check-semgrep`,
`check-specs`, `check-models`, `check-bindings` exit 0. After the decision lines of step 11 (two new
files, `DEC-3`), `make check-all` exit 0. **Both old files are still there and no
`skillery-conf.toml` exists.** The page never mentions the move and does not link to it.

(The copy first failed `check-features` because its copied `.venv` and `__pycache__` pointed at the
original folder. That was the demo's own fault; it passed once they were removed.)

**3b. "Moving to `skillery-conf.toml`" in `modernizing-existing-projects.md`** (the text the two
pull requests come from):

| Command | Exit |
|---|---|
| PR 1: `cp <repo>/skills/project-setup/assets/templates/quality/*.* scripts/quality/` | 0 |
| `scaffold.sh -p demo -n "Demo" --skip-existing --no-lock` | 0 |
| `make check-all` before decision lines (six "gate config changed" lines, as the text says) | 2 |
| commit with `DEC-4: scripts/quality/<file>` for each of the six, `make check-all` | 0 |
| guard of the base branch, `git show develop:scripts/quality/check_test_integrity.py \| python3 - develop` | 0 |
| `git merge --no-ff` into `develop`; PR 2: `python3 scripts/quality/skillery_conf.py move` | 0, 0 |
| correct `AGENTS.md` lines 68 and 69, commit, `make check-all` | 0 |
| guard of the base branch | 0 |
| second `move` (`no old settings file to move`) | 2 |

Both `AGENTS.md` tier and style lines existed already. PR 2 needed no decision line.

Compared from the raw TOML with a `tomllib` script that does not use the reader (exit 0): style
`low-code`, tier `standard`, archetype `product`, both gate entries, the override and all 25 check
levels are the same before and after.

Where the text alone was not enough:

- `upgrading-to-5.adoc` has none of the move (3a).
- In `modernizing-existing-projects.md`, step 1 does not give the scaffold's `-p` and `-n`, and
  `make check-all` is only in "4. Verify" further down. The decision lines, which the first run
  lacked, were enough as written.

### 4. Promotion to `engineered`

A low-code repository has no `promote` outcome (`gate.tsv`), so a second old repository was used:
scaffolded before the EPIC with `--style prototype-first` (tier `script`), then moved first, as the
skill says, by the two pull requests of 3b (`make check-all` exit 0 after each).

1. Seed: **not run**; there is no prototype, and the seed is `product-discovery`'s work.
2. Appended the `promote` entry (`DEC-4`, placeholder approver names), removed the `style` line, and
   removed the style line of `AGENTS.md`.
3. No `tier` line was written; the tier line of `AGENTS.md` now says `standard`.
4. `scaffold.sh -p demo -n "Demo" --skip-existing --no-lock`, exit 0. Applied its warning (`CHECKS`
   and `ADVISORY`). `make check-integrity`, exit 2, six files (`.importlinter`,
   `architecture/model/.gitkeep`, `architecture/model/schema.yaml`,
   `architecture/use-cases/.gitkeep`, `openspec/specs/README.md`, `tests/feature/example.feature`).
   Committed with one `DEC-4:` line each.

**`make check-all`: exit 0** (8 tests passed, coverage 100.00%). Guard of the base branch: exit 0.

### 5. Success measure

- `.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_skillery_conf.py -k move`: exit 0,
  40 passed, 69 deselected.
- `test_move_leaves_three_files_where_eight_were` passed: 8 settings files to 3 over four fixtures.
- New default product: 2 settings files before the EPIC (scaffolded and `check-all` green, exit 0),
  0 now.

### Findings

1. **`upgrading-to-5.adoc` does not lead to the move.** See 3a. Its "end state" table says only that a
   later 5.x release records the profile in `skillery-conf.toml`.
2. **`make check-setup` exits 2 on every repository, a new default product included, until a
   release.** It reads the manifest of the `releases` branch, which predates the EPIC, and reports
   `development-style.toml` and `quality-profile.toml` as `files: missing` and five files of
   `scripts/quality/` as differing from 5.5.2. With `SETUP_MANIFEST_URL=file://<repo>/quality/setup-manifest.json` (new
   product and promoted repository) only the conduct-address line is left, which also exits 2. So
   these lines should go once the release publishes this manifest; that was not tried.
3. **The scaffold's Makefile warning still ignores overrides** (first run, finding 2): the lists it
   printed in 3a and in PR 1 leave `check-port-contracts` advisory.
4. **Minor, unchanged.** Help texts in the old `Makefile` still name the old files after the move.

Not run: a real pull request or CI, the seed of step 4, `critical` tier, library and doc-only
archetypes outside the test fixtures, and the full test suite of the worktree.
