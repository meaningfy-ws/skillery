# Comparison of stage 2

The comparison of design.md (the comparison report), run on 2026-12-26 with Python 3.14.3, Ruff
0.17.5 and mypy 1.20.2. Base: 69e58353, the stage's base, in a git worktree made for the run and
removed after it. Head: 4ce32a69 plus the uncommitted files of task 2.5 (this file excepted): the
changelog line, the task ticks of 2.2 to 2.5 and the roadmap page regenerated from them.

| Row | Base | Head | Equal |
|---|---|---|---|
| Lint on the repository | exit 0; text sha256 `7722af66…8a664291`; JSON sha256 `f646f828…8965d698` | exit 0; the same two sums | yes |
| Generators | exit 0; `git status --porcelain` the same before and after | exit 0; `git status --porcelain` the same before and after (the task's own files) | yes, after `make roadmap` (see below) |
| Tests | 6314 collected: 6252 passed, 39 skipped, 23 xfailed | 6318 collected: 6256 passed, 39 skipped, 23 xfailed | yes: 4 tests added, none lost |
| Existing tests changed | none | none | yes |

The 4 added tests are in the new `tests/test_bundle_gen_present.py` (task 2.1).

The Generators row on the head: the first run rewrote `docs/development/roadmap.html` and no other
file. The page is generated from the task ticks of `tasks.md`, and the ticks of stage 2 were
written without `make roadmap`; the page follows the ticks, not the code of the stage. After
`make roadmap` on the tree with the ticks of 2.2 to 2.5, the four generators change nothing
further. `bundles/`, the marketplace file, the setup manifest, the catalogue map and the artefact
overview are unchanged against the base. The test run of the Tests row is the one before the
regeneration; the lint row was run again after it, with the same sums.

## The lists after area 2

Area 2 is `tools/skill_inventory.py`, `tools/bundle_gen/gen.py`, `tools/bundle_gen/__main__.py`,
`tools/artefact_overview.py`, `tools/docs_site/publish.py` and `tools/setup_manifest.py`. Area 1 is
`tools/pr_trace.py` and `tools/spine_ids.py`, with `tools/config_resolver.py` of task 1.5.

- The Ruff list: the keys of `tools/skill_inventory.py` (task 2.2), `tools/bundle_gen/gen.py` and
  `tools/bundle_gen/__main__.py` (task 2.3), `tools/artefact_overview.py` and
  `tools/docs_site/publish.py` (task 2.4) are deleted; `tools/setup_manifest.py` had none. No file
  of area 1 or 2 is left on it.
- The type list: the sections of `tools.skill_inventory`, `tools.bundle_gen.gen`,
  `tools.artefact_overview`, `tools.docs_site.publish` and `tools.setup_manifest` are deleted;
  `tools.bundle_gen.__main__` had none. No file of area 1 or 2 is left on it, so task 2.5 deleted
  and restored none.
- Entries kept (D-9): none.
- Codes added to the section of a listed caller (D-5), both in task 2.3, both for a call into
  stage 4's files:
  - `tools.repo_lint.checks.agents`: `arg-type`. Lines 104, 108 and 221 pass the frontmatter that
    `bundle_gen.agent_frontmatter` returns, now a record type, to parameters typed `dict`.
  - `tools.repo_lint.lint`: `return-value`. Line 111 returns `bundle_gen.load(repo)["bundles"]`,
    now a list of record types, from a function typed `list[dict] | None`; line 2292 returns the
    frontmatter in a tuple typed `dict`.
- A clean caller that failed and was fixed in its task (D-5): `tools/skill_inventory.py` in task
  2.3 (`_metadata` takes `Mapping[str, object]`).
- Added since the base: no key in the Ruff settings (the diff against 69e58353 is the five deleted
  keys); no section in the type settings (the diff is the five deleted sections and the two codes
  above).
- The template's lasting line for `**/config_resolver.py` stays; it is no entry (A-1, A-3).

## Left unchanged

No line with a finding was left unchanged (the report of task 2.1 names none).

## Behaviour notes

- `skill_inventory.collect` wraps a skill's description in `str()`; a description that is no
  string raised `AttributeError` before and is now read as its text. The catalogue map is
  unchanged.
- Record types (`TypedDict`) are used for the returns of `bundle_gen.load` and
  `bundle_gen.agent_frontmatter` and inside `tools/skill_inventory.py`, where the row of D-5 says
  `dict[str, object]`: with `dict[str, object]` the callers would need a check at run time, which
  changes behaviour. The lead confirmed it; the cost is the two codes above.
