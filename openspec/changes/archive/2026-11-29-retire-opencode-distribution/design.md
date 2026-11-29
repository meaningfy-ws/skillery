> Derives from: EPIC `retire-opencode-distribution` (proposal.md), DEC-1 to DEC-7.

## Context

opencode lives in the installer (`tools/*opencode*`), a catalogue `make bundles` writes, two
`dependencies.yaml` fields, and prose. Three Claude-side checks read `opencode-agent-map.json`:
`gen.agent_frontmatter` and `lint.agent_model_matrix` (model aliases) and `lint.agent_conformance`
(`type:`). Node stays for the mods (DEC-7). Three active changes mention opencode (RISK-2).

## Goals / Non-Goals

**Goals:** P1 to P4 of the EPIC; `make validate` and `make validate-spine` green; one `distribution`
spec that describes the truth.

**Non-Goals:** everything in the EPIC's no-gos; any refactor of `gen.py`'s Claude rendering; any
change to how mods are built.

## Decisions

<a id="d-1"></a>
### D-1 — The vocabularies move into `gen.py` as two constants

`MODEL_ALIASES = ("opus", "sonnet", "haiku")` and `AGENT_TYPES = ("delegated", "lead", "scheduled")`
become module constants in `tools/bundle_gen/gen.py`, read by `agent_frontmatter`,
`agent_conformance` and `agent_model_matrix`; `_agent_map` and `AGENT_MAP` are deleted. Rejected:
a JSON file and a loader for six words.

<a id="d-2"></a>
### D-2 — `gen.render` returns two values

`render()` returns `(market, links)`. `write()` and `gate_errors()` drop `CATALOGUE`, and
`_version_errors` drops the catalogue row. `_sync_package_version` stays (DEC-7). The mod-only-bundle
exclusion (`# mod-only: Claude only (DD-6)`) disappears with the catalogue.

`render()` still calls `agent_frontmatter(repo, a)` per bundled agent, discarding the result: the
catalogue build is today the only bundle-gate alias check (`lint.agent_conformance` skips it,
`tests/test_repo_lint_negative.py:843`). So an unknown alias still fails `make bundles` (g3).

<a id="d-3"></a>
### D-3 — The P3 check is one lint function with a closed allow-list

`lint.opencode_retired(repo)` takes the files `git ls-files` lists and matches the pattern on each
path. It reads the text only of paths that are regular files and not symlinks: a path deleted on
disk but still in the index is skipped, as is a symlink (`bundles/` links to directories and
files whose sources are read once, under `skills/` and `agents/`). It reads each file as UTF-8,
skipping binaries, and reports `<path>:<line>: opencode is retired (docs/environment/opencode-retired.md)`
for every match of the case-insensitive pattern `opencode|dual[- ]cli|both CLIs`. The last two
terms catch the prose that says "two CLIs" without naming opencode (for example
`skills/rule-learner/SKILL.md:39`). The allow-list is one tuple of path prefixes:

```
openspec/                                  # the spine: changes (history, active work) and specs,
                                           # which change only by delta and archive (D-4)
CHANGELOG.md                               # past entries and this change's Removed entry
docs/environment/opencode-retired.md       # the retirement note
docs/rules/                                # P-0007 (superseded) and the rule that supersedes it
tools/repo_lint/lint.py                    # this check's own pattern and message
tests/test_repo_lint_negative.py           # this check's tests
```

The live specs change only by delta and archive, so the D-4b deltas keep them true, not P3; the
three active changes stay untouched (RISK-2).

Worked example. On today's tree, P3 would report, among others:

```
skills/rule-learner/SKILL.md:39: opencode is retired (docs/environment/opencode-retired.md)
.opencode-version:0: opencode is retired (docs/environment/opencode-retired.md)
```

Line `0` marks a match in the path. `openspec/specs/dual-cli-generation/spec.md` is not reported
(`openspec/` is allowed), and neither is `bundles/meaningfy-core/skills/rule-learner`, which is a
symlink.

The two whole-file entries, `lint.py` and its test file, could hide leftover mentions. Task 2.6
lists every match in those two files with `git grep`, and each must belong to P3 itself. This is a
reviewed manual step, not a lint rule.

<a id="d-4"></a>
### D-4 — Sorting the 26 requirements (15 + 11)

The new spec is `openspec/specs/distribution/spec.md`; the delta files hold every requirement's
full text. Fates (`K` keep minus the opencode words, `R` rewrite, `X` remove, `A` added):

- **K (11):** d2 AGENTS.md canonical, d8 bodies CLI-agnostic (audit scenario dropped), d10 one
  manifest, d11 installed from single source, d12 a bundle loads exactly itself, d13 strict YAML
  (reason: any strict loader), d14 only released items, g1 single-source generation, g4 bundle
  grouping, g7 drift gate, g9 make targets.
- **R (9):** d1 *Single version source* (absorbs g5, g8: `marketplace.json`, every `plugin.json`,
  `package.json`, the `Makefile.tmpl` pin); d3 *MCP setup is documented, never committed*; d4
  *External dependencies are registered once* (`claude_install`; no status, no baseline packs);
  d5 *Claude install runbook*; d7 *Hook intent inventory* (no per-CLI wording); d9 *Single-home
  authoring rule* (`AGENTS.md`: Claude Code target + DEC-2 habits); d15 *Mods ship in their
  bundle*; g3 *Agent vocabulary is checked* (D-1, D-2); g10 *Committed renderings*.
- **X (6):** d6 tool-native registration, g2 parity coverage, g5 and g8 (merged into d1), g6 pinned
  opencode version, g11 agent type per CLI (its vocabulary is kept by g3).
- **A (1):** *opencode is retired* (D-3; `opencode-retired.md` names the revival release).

Deltas: `specs/distribution/spec.md` (ADDED, 21 requirements: 11 K, 9 R, 1 new);
`specs/dual-cli-distribution/spec.md` and `specs/dual-cli-generation/spec.md` (REMOVED, every
requirement, each with **Reason** and **Migration** pointing at the row above); and
`specs/rules-first-routing/spec.md` (REMOVED *opencode is handled by the policy and a recorded
gap*). A delta cannot change a Purpose, so the opencode sentence in its Purpose, like the two
emptied spec folders, is handled at archive time by `spec-stewardship` (tasks.md *Archive notes*).

<a id="d-4b"></a>
### D-4b — MODIFIED deltas for the other live specs

Eight further specs mention opencode (found by the attack), and each gets a MODIFIED delta. The
delta copies the requirement and removes only the opencode wording. A requirement that is
opencode-only is REMOVED instead.

| Spec | Lines |
|---|---|
| `activity-tools` | 29 |
| `external-dependency-register` | 26 |
| `subagent-dispatch` | 138, 185 (the opencode plugin's sleep-loop deny is REMOVED) |
| `catalogue-governance` | 76 |
| `linkml-engineering` | 165 |
| `modelling-conventions` | 60 |
| `session-navigation` | 139 |
| `skill-crafting-method` | 101 |

The builder re-checks this list with `git grep -ilE 'opencode|dual[- ]cli|both CLIs' openspec/specs`,
because the wider pattern may find more. When a match is only in a Purpose, it goes to the archive
notes in `tasks.md`.

Worked example (`activity-tools`, line 29). The delta file is
`specs/activity-tools/spec.md`, under `## MODIFIED Requirements`. It holds the requirement's header,
its full text and every scenario, copied from `openspec/specs/activity-tools/spec.md`. The one
difference is the sentence naming the opencode column, which is reworded to name only the Claude
Code and Fallback columns. That matches task 2.3, which drops the column.

<a id="d-5"></a>
### D-5 — The docs moves (DEC-5)

| From `docs/environment/dual-cli/` | To |
|---|---|
| `setup-claude.md` | `docs/environment/setup-claude.md` |
| `mcp-setup.md` | `docs/environment/mcp-setup.md`, Claude template only |
| `compatibility.md` | `docs/environment/external-dependencies.md`. Its `<!-- GENERATED:dependencies:* -->` blocks are rendered by `make skill-inventory` and move with their markers. The opencode prose (lines 4-28, the status legend and the pinned-version note) is deleted, and `DEPENDENCY_DOCS` points at the new path |
| `context-commands.md` | `docs/environment/context-commands.md`, keeping the Claude Code column and the `guardrails` link, and dropping the opencode column and its doc links |
| `README.md`, `mapping.md`, `body-agnosticism-audit.md`, `setup-opencode.md` | deleted |

Every inbound link is fixed; `make lint` (broken links) proves it. `tools/skill_inventory.py` line
48's list of setup pages is updated to the new paths.

<a id="d-6"></a>
### D-6 — The P1 evidence

Before the first code edit, the lead records
`openspec/changes/retire-opencode-distribution/evidence/p1-before.txt`. The command runs from the
repo root:

```
( find .claude-plugin bundles -type l -printf 'L %p -> %l\n'
  find .claude-plugin bundles -type f -exec sha256sum {} + ) | sort \
  > openspec/changes/retire-opencode-distribution/evidence/p1-before.txt
```

`find -type f` does not follow symlinks, so each link is listed once, by its target, and each real
file (the `plugin.json` files, `marketplace.json` and the mod copies) once, by its hash.

The command hashes what is on disk, not the git index. A run of `make bundles` that has not been
staged is therefore still seen, and there is no false pass. After stage 1, the same command, run
after `make bundles` and diffed against the file, must be empty. After stage 2, the diff may hold
only the copied mod files under `bundles/*/mods/` whose `mods/` sources stage 2 edited (the
header comments of task 2.3). The drift gate already proves each copy equals its source. The
schema copy lives at the repo root (`openspec/schemas/`), outside P1, and the drift gate checks it
too. Any added or removed path, any changed link, and any changed `marketplace.json` or
`plugin.json` fails P1.

<a id="stages"></a>
## Algorithm / approach

Two stages, in this order: the lint and generator first, then the doc sweep, with P3 switched on
last (EPIC rabbit-hole *Order*).

- **Stage 1 — tooling.** D-1 and D-2. Delete the opencode files. Strip `package.json` (DEC-7). Edit
  `Makefile`, `validate.yml`, `releases.yml`'s comment and `.gitignore`. Drop the two fields from
  `dependencies.yaml` and their lint, inventory and test code. Rewrite the tests listed below.
  Check: P1 empty, `make validate` green.
- **Stage 2 — spine, docs, skills, rule.** Write the spec deltas (already in this change), the docs
  moves (D-5), `opencode-retired.md`, the edits to `AGENTS.md`, `CLAUDE.md`, `README.md`,
  `docs/development/*` and `hooks.yaml`, and the skills sweep (the EPIC's list). Include
  `rules.py`'s opencode routing path and its tests, and the `activity-tools.md` opencode column with
  its lint and test. Then supersede P-0007 (DEC-6) and write the CHANGELOG *Removed* line (DEC-3).
  Last, D-3 (P3) and its tests, then `make skill-inventory` and `make bundles`. Check: P1 (stage-2
  form), P3 green on the tree, `make validate` and `make validate-spine` green.

Every step is idempotent: deletions and regenerations can be re-run, and `make bundles` is
deterministic (g7).

<a id="tests"></a>
### Tests this PLAN moves or rewrites

All of them stay in the CI `validate` job (`pytest tests/`) unless the table says deleted.

| Test | Change | What still proves the behaviour |
|---|---|---|
| `tests/opencode-bundle-installer.test.mjs` | deleted, with its CI job | nothing is needed; it tested deleted code. The mods' `check` stays covered by `make mods` in the `validate` job |
| `test_bundle_gen.py`: catalogue stale and catalogue version, `test_tc24_catalogue` (line 240) | deleted | the marketplace and `plugin.json` stale and version tests stay |
| `test_bundle_gen.py`: `test_tc01` and `test_tc02` (they unpack three values), `_snapshot` (line 90, reads `gen.CATALOGUE`) | rewritten for two values and no catalogue | the same lane |
| `test_bundle_gen.py`: new, an unknown model alias fails `gate_errors` | added (D-2) | g3 and P4 |
| `test_bundle_gen.py`: the three mod-only or skill-plus-mod catalogue tests | rewritten to assert the marketplace and `bundles/` only | the same lane |
| `test_bundle_gen.py` and `test_repo_lint_budget.py` fixtures | stop writing `opencode-agent-map.json` | — |
| `test_repo_lint_negative.py`: `_agent_map` fixture, `test_agent_map_without_agent_modes_is_reported_once` | the fixture is removed; the test is deleted (D-1) | the unknown-`type:` and unknown-alias tests stay, against the constants (P4) |
| `test_repo_lint_negative.py`: the activity-tools opencode-cell test | rewritten for the table without its opencode column | the same lane |
| `test_repo_lint_negative.py`: the dependency-field tests | `opencode_*` dropped; `claude_install` required | the same lane |
| `test_skill_inventory.py`, `test_external_skills_adversarial.py` | opencode tables and parametrize cases deleted; `_COMPAT` (line 69) points at the moved page (D-5) | the Claude table tests stay |
| `test_rulebook.py`: the `~/.config/opencode/AGENTS.md` routing cases | deleted with the path in `rules.py` | the Claude routing-policy cases stay |
| new: `test_repo_lint_negative.py` P3 cases | added | P3: a hit outside the allow-list fails, a hit inside passes |

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Spell the word as `"open" + "code"` to dodge P3 | allow-list the file (D-3) | clever is what someone decodes at 3am |
| Edit `bundles/`, `marketplace.json` or `docs/skill-inventory.md` by hand | `make bundles`, `make skill-inventory` | the drift gate fails |
| Rewrite a skill to use Claude-only features while removing a sentence | delete or neutralise the sentence only | DEC-2, EPIC no-go |
| Edit the P-0007 note by hand | `rules.py` via `rule-learner` | only `rules.py` writes rules |

## Error matrix

| Failure mode | How it is detected | Expected handling | Fallback |
|---|---|---|---|
| A Claude rendering changes (RISK-1) | P1 diff not empty after stage 1 | stop; find the shared code path; revert it before going on | revert stage 1 to the last green commit and re-split the task |
| A hidden reader of the catalogue or the map | `make validate` or pytest fails with a missing-file error | point the reader at the D-1 constants, or delete it if it is opencode-only | ask the developer when the reader is outside `tools/` and `tests/` |
| A missed link to a moved doc | `make lint` broken-links | fix the link | — |
| A missed opencode mention | P3 names `path:line` | delete or neutralise it | widen the allow-list only by a new `DEC-` the developer approves |
| `openspec validate` rejects a delta | `make validate-spine` | fix the delta format (Reason and Migration per REMOVED requirement; full copy per MODIFIED) | — |
| An active change merges first and adds opencode text outside `openspec/` | P3 fails after rebase | fix the mention in this branch | — |
| An unknown model alias stops failing `make bundles` once the catalogue is gone | the new `test_bundle_gen.py` alias test | `render()` keeps its `agent_frontmatter` call (D-2) | — |
| `skill_inventory.render_dependencies` raises a KeyError for a removed table whose marker is still in a doc | `make skill-inventory` or pytest traceback | remove the marker with the table, in the same task (1.3) | — |
| P3 meets a tracked path that is deleted on disk, a directory, or a symlink (`bundles/*/skills/<s>` links to directories) | it would crash with `IsADirectoryError`, or report every hit twice through the link | match the pattern on the path itself, but read the text only of regular, non-symlink files (D-3); tests cover all three | — |
| A hand-made diagram (`catalogue-architecture.svg`) still says opencode | P3 | edit the `.puml` source and the `.svg` together by hand, because there is no generator in the repo | delete the diagram's opencode element |
| An opencode user re-installs | out of band | they pin the release in `opencode-retired.md` (accepted) | — |

## Risks / Trade-offs

- **RISK-1** (EPIC): mitigated by D-6.
- **RISK-2 — parallel changes collide** (`orchestrate-external-skills`, `harden-checks-and-tests`,
  `generic-task-test-profiles`). Likelihood medium, impact low. Mitigation: D-3 allows `openspec/`;
  the rebase row of the error matrix.
- **RISK-3 — a deleted file has a hidden reader.** Likelihood low, impact medium. Mitigation:
  task 0.1 (GitNexus `impact`, `git grep` per deleted path).
- **Trade-off:** P3 is a small permanent check, accepted because it alone stops opencode creeping
  back into the authoring docs; it goes when opencode is revived.

## Open Questions

None.
