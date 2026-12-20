> Derives from: `integrity-guard` (EPIC, `proposal.md`)

## Context

`check_contracts.py` (94 lines, stdlib, TC-07 in `tests/test_quality.py`) is the style. The task gate
of a scaffolded project defaults to `make check-all`, which runs `CHECKS` rendered from
`tiers.tsv` (`assurance-profile` D-1, D-2); the registry is installed as
`scripts/quality/assurance-tiers.tsv`. `Makefile.tmpl` has `BASE ?= develop`. Prose left:
`epic-planning` 2 bytes, `project-setup` 72; templates and scripts are not counted.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-7. **Non-Goals:** judging looseness against the tier (`conformance-and-drift`);
the mutation tool's marker (`mutation-on-changed-code` adds it to `SUPPRESSIONS`).

## Decisions

### D-1 What is compared (DEC-3)
`mb = git merge-base HEAD <BASE>`. Changed paths: `git diff --name-only --no-renames <mb>` plus
`git ls-files --others --exclude-standard`. Base text: `git show <mb>:<path>`; tree text: the file.
A rename is a delete and an add. Output sorted by path, then line; base lines for removals. A read
failure stops the run before any rule: exit 2, no finding line.

### D-2 The seven kinds (DEC-4), constants at the top of the script
| Kind | Paths | Finding when | `what` |
|---|---|---|---|
| K1 | `tests/**/test_*.py`, `tests/**/*_test.py` | a `test_*` function (module or `Test*` class) of the base is absent in the tree | `test removed: <qualname>` |
| K2 | same | its count falls: `assert` statements, `with` items calling `raises` or `warns`, calls whose name starts `assert` | `assertions <old> -> <new>: <qualname>` |
| K3 | same | an added line holds `skip`, `skipif`, `xfail` or `quarantine` and no `/issues/<n>` or `#<n>`; `importorskip` and a `skipif` holding `which(` are exempt (rule 14) | `skip without issue link` |
| K4 | `*.feature`, `openspec/specs/**`, `openspec/changes/*/specs/**` | the file is added, changed or deleted | `scenario or spec changed` |
| K5 | `*.py` outside `tests/` | a decorator ending `require`, `ensure`, `invariant`, `model_validator` or `field_validator` of the base, keyed by qualname, name and `ast.unparse` of its arguments, is absent in the tree | `contract removed or changed: <qualname>` |
| K6 | `mypy.ini`, `ruff.toml`, `.coveragerc`, `.importlinter`, `pytest.ini`, `.semgrepignore`, any `conftest.py`, `scripts/quality/**`; `Makefile` | a listed file changed or deleted; in `Makefile`, a target's level falls (`CHECKS` enforced, `ADVISORY` advisory, absent off) or `--cov-fail-under=<n>` falls | `gate config changed` / `gate lowered: <target>` |
| K7 | `quality-profile.toml` | D-4 | `level lowered: <row> <old> -> <new>` |

Suppressions: added lines holding a marker of `SUPPRESSIONS = ("# noqa", "# type: ignore",
"# pragma: no cover", "# nosemgrep")` are counted; when n > 0 the last line is
`suppressions added: <n>`, exit unchanged.

### D-3 Lifting (DEC-5)
Decision lines: `git log --format=%B <mb>..HEAD` and, in the tree, `openspec/changes/*/design.md` and
`openspec/changes/*/evidence/decisions-log.md` outside `archive/`. A finding on `path` is lifted by
the first line, in that source order (commits oldest first, files sorted), matching `\b(DEC|D|ADR)-\d+\b` that contains `path`; it prints
`path:line: what: lifted by <id>` and does not count toward exit 1. One line, one path; never a
blanket id.

### D-4 Profile lowering (DEC-6)
Parse base and tree profiles with `tomllib`; read levels from the tree's
`scripts/quality/assurance-tiers.tsv`. Effective level of a row: its `[[override]]` `level`, else
its tier column (`off < advisory < enforced`). A row whose level falls is a finding, lifted by its
override's `decision` value or by D-3. A deleted profile is one finding on line 1. A profile added
where none was is clean.

### D-5 Layout inside one file (DEC-3, P-0013)
Sections in order: constants (D-2 tables), pure rules (`findings(path, old, new) -> list`), lift
(`lift(findings, lines)`), git reader (the only `subprocess`), `main`. Rules take text, never paths
on disk, so the tests call them directly.

### D-6 Wiring (DEC-2)
`tiers.tsv` row `integrity-guard make check-integrity off enforced enforced <concept>`; target
`check-integrity: ## Check that no test, scenario, contract or gate was weakened without a decision`
running `python3 scripts/quality/check_test_integrity.py $(BASE)`; `scaffold.sh` renders the script
beside `check_contracts.py`.

### D-7 The checker (DEC-1, DEC-7)
`stage-check` item 1 gains one case: the checker runs the base's copy, so an edited guard cannot
pass itself: `git show origin/<PR base>:scripts/quality/check_test_integrity.py | python3 -
origin/<PR base>`, where that file exists; an
unlifted line is a no; a `lifted by <id>` whose id is in no decision file is a no; a
`suppressions added` count that differs from the PR body's `suppressions: <n>` is a no.
`stage-loop.md`: ledger row `Integrity guard (assurance-profile) | task gate and full gates, in CHECKS
from Standard | builder, lead; the checker runs it | —`; Challenge adds "the PR body states
`suppressions: <n>` from the guard's line".

### D-8 Sign-off text (DEC-1). Byte sums of counted prose
| File | Edit | Bytes |
|---|---|---|
| `epic-planning/SKILL.md` | Quick Start sentence deleted; step 8 "The developer signs off the scenarios here." → "Scenarios get no sign-off (R-0033)."; closing-round item (2) deleted, items renumbered | +36 −113 = −77 |
| `bdd-gherkin/SKILL.md` | the *Sign-off* bullet states R-0033 and what validates instead; Related "(when sign-off and the traceability check run)" → "(when the traceability check runs)" | net ≤ +80, budget 19,433 left |
| `test-strategy` `inventory.md`, `shaping.md` | CHK-68 cell "retired 2026-12-19 (R-0033): CHK-62, CHK-10 and the acceptance demo validate"; `shaping.md` row deleted | core, owner decision 12 |
| `project-setup` prose | none | 0 |
| `assurance-profile/SKILL.md` | one sentence: "The integrity guard's rules are `scripts/quality/check_test_integrity.py`'s constants; lowering a level needs a decision id." | new skill, within the 6 KB cap of `assurance-profile` D-9 |

Templates `agents.adoc` and `testing.adoc` lose "the scenario sign-off" and "Scenario sign-off and"
(uncounted).

## Algorithm / approach

Worked example: a stage deletes `test_total` from `tests/unit/test_order.py` and the lead's
decisions-log has `D-3 · tests/unit/test_order.py: merged into test_totals`. Output:
`tests/unit/test_order.py:12: test removed: test_total: lifted by D-3`, exit 0. Without the line:
`...: test removed: test_total: no decision line names this path`, exit 1. The guard reads only,
so a re-run is safe.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Lift on any decision id in the diff | Require the path on the same line | one id would lift everything (RISK-2) |
| Judge whether a config change loosens | Fail any change of a K6 file | looseness is `check_profile.py`'s (EPIC 9) |
| Hard-code `pragma: no mutate` | Leave the marker to EPIC 8's `SUPPRESSIONS` entry | the spike pins the tool (owner decision 16) |
| Copy tier levels into the script | Read `assurance-tiers.tsv` | one source (`assurance-profile` DEC-4) |
| Count assertions by regex | `ast` | strings and comments hold `assert` |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | A K1 to K7 change with no decision line naming its path never exits 0 | holds: deleted test → 1; breaks: the same test removed by renaming its file → 0 | create: new untracked `.feature`; update: assertion removed; replace: test file renamed; delete: test file deleted; bulk or import: several commits since the merge base; internal: none | `test_untracked_feature_is_found`, `test_removed_assertion_is_found`, `test_renamed_file_removes_its_tests`, `test_deleted_file_lists_each_test`, `test_all_commits_since_merge_base_count` |
| INV-2 | A diff that only adds tests or assertions, or raises a level, exits 0 with no finding line | holds: one new test → no output; breaks: a new test reported as changed | create: new test file; update: assertion added; replace: none; delete: none; bulk or import: none; internal: none | property `test_strengthening_is_clean` over generated test bodies |
| INV-3 | A profile finding exists exactly when some row's effective level falls | holds: standard → critical clean; breaks: a reason-only edit reported | create: profile added; update: tier or override edited; replace: profile rewritten by `scaffold.sh --force`; delete: profile deleted; bulk or import: none; internal: none | property `test_profile_finding_iff_a_level_falls` over generated tier and override pairs (create, update, replace); `test_deleted_profile_is_a_finding` |
| INV-4 | A decision line lifts only findings on the path it names | holds: `D-3 tests/a.py` leaves `tests/b.py` failing; breaks: it lifts both | create: decision line added; update: commit message amended; replace: none; delete: decision line removed (the finding returns); bulk or import: none; internal: none | property `test_lift_is_per_path` over generated paths and lines |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Not a git repository, or `git` missing | `git rev-parse` fails | exit 2, `cannot read: not a git repository` on stderr |
| `BASE` unknown, no merge base (shallow clone) | `git merge-base` fails | exit 2, naming `BASE`; the user passes another |
| Local `develop` behind `origin/develop` | findings on files the stage never touched | the guard cannot tell; the lead re-runs with `BASE=origin/develop` |
| The builder edits the guard or the registry to pass | K6 on `scripts/quality/**`, seen by the base copy | the checker's run (D-7) fails item 1 |
| A test or source `.py` does not parse (base or tree) | `SyntaxError` | exit 2, `path:line: cannot parse` |
| A file is not UTF-8 or binary | `UnicodeDecodeError` | skipped unless its path is K4 or K6, which compare bytes |
| Profile unparsable, or `tomllib` missing (Python < 3.11) | `TOMLDecodeError`, `ImportError` | exit 2, `quality-profile.toml: cannot parse` |
| Profile present, registry copy missing | path check | exit 2, `MISSING: scripts/quality/assurance-tiers.tsv` |
| The archive merges deltas into `openspec/specs/` | K4 on the archive commit | none needed: the archive follows the last full gates; the next branch's merge base is past it |
| Decision id on a heading, path on the next line | no line holds both | the finding stays; the message says "no decision line names this path" |

## Risks / Trade-offs

- **RISK-1** The guard blocks legitimate test refactors. High, low impact. The lead writes the
  decision line in Prepare, before the brief.
- **RISK-2** A builder writes its own decision line. Medium, high. Lifted lines are printed; the
  checker verifies each id (D-7).
- **RISK-3** An assertion moved into a helper counts as a fall. Medium, low. Accept; a decision lifts.
- **RISK-4** `Makefile.tmpl`, `tiers.tsv` and `stage-loop.md` are edited by other EPICs. High, low.
  The second to land rebases.
- **RISK-5** The `bdd-gherkin` heading still says "Scenario sign-off" and CHK-10 cites it. Certain,
  low. Accepted (owner decision 12).
- **RISK-6** `epic-planning` has 2 bytes left. Certain. D-8 nets −77; task 3.1 measures it.
- **RISK-7** A test kept with its asserts but an early `return` passes the guard. Medium, medium.
  Accept: meaning is a no-go; the `correctness` lens reads tests.

## Open Questions

None.
