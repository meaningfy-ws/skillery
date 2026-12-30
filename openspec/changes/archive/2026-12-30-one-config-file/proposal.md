# EPIC: One settings file, written only when a setting differs

**Parents:** `development-styles` (spec), `assurance-profile` (spec), `test-integrity-guard` (spec); the owner's seed of 2026-12-30
**Starts after:** none
**Extends:** new, because no shared reader exists: `check_style.py`, `check_profile.py`, `check_setup.py`, `check_test_integrity.py`, `progress.py` and `scaffold.sh` each read the settings by themselves

## Why

Every scaffolded repository carries `development-style.toml`, and every product or library also
`quality-profile.toml`. In most repositories both say only the default: of 8 such files in four
repositories read on 2026-12-30, 3 would remain if only what differs were written
(`inputs/failure-case.md`). The owner asked why the style needs its own file, and decided: write a
setting only when it is not the default, in one place, and put every later setting there too.

Six programs read the two files, each with its own code, and they already disagree on a missing
file. A third setting would add a third file and a seventh reader. It matters now because the two
files are six days old: four repositories hold them, and each later one makes the move dearer.

## Appetite

MEDIUM

## Kind

development: one new reader, six programs that use it, the scaffold, and the texts that name the files.

## Solution outline

- A repository's skillery settings live in `skillery-conf.toml` at its root. A key that is absent
  means its default, and a repository where everything is default has no such file.
- One reader, `skillery_conf.py`, gives every program the same answer. It reads the two old files
  when the new one is absent, so a repository needs no action after an update.
- One command moves the old files into the new one and proves the result before it deletes them.
- The style and tier lines of `AGENTS.md` must agree with what the reader finds, so a misnamed or
  lost file is a finding and never a silent default.

## Success measure

Measured: the number of settings files in the four repository shapes of `inputs/failure-case.md`,
rebuilt as test fixtures, after the move; and in a new default product scaffold. Baseline: 8 and 2.
Target: 3 and 0, with the style, the tier and every check level of each fixture the same before and
after. Not allowed to reach it: dropping a gate entry that holds a decision or an approval, dropping
an override, or changing a tier.

## Demo

The owner scaffolds a default product and sees no settings file and a green `make check-all`;
scaffolds one with `--style low-code` and reads a `skillery-conf.toml` of one key and one gate
entry; then runs the move in a copy of an old repository and sees two files become one.

## Key decisions

All taken by recommendation, without a question round, as the task asked (`inputs/qa.md`).

- **DEC-1** The settings need one home that every kind of repository has. It is `skillery-conf.toml` at the repository root. Because: a `--minimal` repository and a repository not scaffolded as Python have no `pyproject.toml`, so that file would give two places and two readers. So: every reader opens one path. Not: a `[tool.skillery]` table of `pyproject.toml`, the owner's other option; its costs are in `design.md`, D-1.
- **DEC-2** A file that restates defaults hides the one line that matters. A key is written only when its value differs from its default: `style` from `engineered`, `tier` from the default tier of the style, `archetype` from `product`. Because: the owner's words, "write only when the development or quality style is not default". So: no file means all defaults, and a reader accepts a written default without a finding.
- **DEC-3** Approvals and overrides must outlive a return to the default. The `[[gate]]` entries and the `[[override]]` tables are kept whatever the keys say; a setup as `engineered` writes no entry. Because: a promotion ends at `engineered` and its entry names two approvals. So: after a promotion the `style` line goes and the entries stay.
- **DEC-4** Six readers with six rules cannot agree. One module, `skillery_conf.py`, reads the settings for three checks, the scaffold and the status script, and stops on a key it does not know. Because: one rule for missing, unreadable and doubled files. So: no other program opens the settings files, except the integrity guard: it runs alone from standard input, so it keeps a small copy of the rule, held equal by one shared table of test cases.
- **DEC-5** An update must not ask an existing repository for anything. The reader reads the two old files when the new one is absent, in every 5.x release; the new file together with an old one stops it. From 6.0.0 an old file without the new one stops it too. Because: defaults must never be the answer to a file that was not read. So: this EPIC ships the fallback; removing it is a later change.
- **DEC-6** Two generations read for ever is the state to leave. One explicit command, `skillery_conf.py move`, writes the new file, checks that it reads the same, and only then deletes the old ones; it refuses while a check script of the repository is older than the reader, and run again after an interruption it finishes. Because: the scaffold deletes nothing today, and a re-run may keep older scripts. So: the scaffold only names the command. Not: a move inside every scaffold re-run.
- **DEC-7** A missing file is valid, so it cannot be an error. The style check and the profile check fail when `AGENTS.md` names another style or tier than the reader gives, or exists and names none while the value is not the default. Because: the scaffold already writes both lines, and an agent reads them first. So: a misnamed file in a low-code or Critical repository fails `make check-all`.
- **DEC-8** `development-progress.toml` is state that the status script writes at every phase. It stays as it is. Because: a setting is chosen once; state changes with the work.
- **DEC-9** The next setting must not start a new file. The rule "a setting of a scaffolded repository is one key of `skillery-conf.toml`, read through `skillery_conf.py`, absent means its default" stands in the reader's key table, in the Maintain section of `AGENTS.md` and in the new spec. Because: an author of a setting meets the first when the reader refuses the unknown key, the second at session start.

## No-gos

- No removal of the fallback for the old files; that is a later change, at 6.0.0.
- No move of `development-progress.toml`, and no other file merged into the new one.
- No change to the styles, the tiers, their levels, the gate table or the promotion rules.
- No general settings framework: no schema file, no nested tables, no setting that does not exist today.
- No search for similar file names, and no marker file.
- No edit of a repository other than skillery; the four repositories move at their owners' time.

---

## What Changes

- `skills/project-setup/assets/templates/quality/skillery_conf.py`: new, the reader and the move.
- `check_style.py`, `check_profile.py`, `check_setup.py` (same folder) and `skills/development-style/scripts/progress.py`: read through it; `check_test_integrity.py`: its own copy of the rule.
- `tools/setup_manifest.py`: lists no settings file.
- `skills/project-setup/scripts/scaffold.sh`: reads through it, writes the file only when needed; the templates `development-style.toml.tmpl` and `quality-profile.toml.tmpl` go.
- `skills/development-style`, `skills/assurance-profile`, `skills/epic-planning`, `skills/epic-delivery`, `skills/project-setup`: the texts that name the files.
- `AGENTS.md`, `CHANGELOG.md`, two pages under `docs/`, `quality/setup-manifest.json` (generated).

## Capabilities

### New Capabilities

- `repository-settings`: where a scaffolded repository's skillery settings live, their defaults, the one reader, the old files and the move.

### Modified Capabilities

- `development-styles`: where the style is recorded.
- `assurance-profile`: where the tier, the archetype and the overrides are recorded; the tier line of `AGENTS.md` is checked.
- `test-integrity-guard`: the lowering rule reads the settings of both sides.

## Impact

- Scaffolded repositories: none until they copy the newer `scripts/quality/`; then RISK-3 of `design.md`.
- `tests/test_check_style.py`, `tests/test_conformance.py`, `tests/test_check_test_integrity.py`, `tests/test_progress.py`, `tests/test_project_setup_templates.py`, `tests/test_setup_manifest.py`, `tests/features/`.

## Reconciliation

As delivered, 2026-12-30.

| Promised | Delivered | PR |
|---|---|---|
| EPIC and PLAN | shaped and gated; the questions taken by recommendation | #1190 |
| One reader for three checks, the status script and the scaffold; the guard's own copy | as planned; the scaffold reads through it since stage 2. The reader also stops on a setting written inside a gate or override table (DD-5) | #1192, #1193 |
| The fallback for the old files, and the command `move` | as planned; `move` also refuses a new file that is a link and any table it would leave out (DD-4), and names each comment it leaves out (DD-25) | #1192, #1195 |
| The check of the style and tier lines of `AGENTS.md` | as planned; the scaffold also stops when `AGENTS.md` names a value that no settings file records and no flag gives (DD-13, DD-16, DD-19) | #1192, #1193 |
| The guard compares the settings of both sides | as planned; an old profile that loses its tier is a finding, not exit 2 (DD-25) | #1192, #1195 |
| A settings file only for what differs; the two templates go | as planned; `init` also keeps a decision id given with `engineered` (DD-15) | #1193 |
| The texts that name the files | as planned, and in the docs stage the way from the upgrade page to the move | #1193, #1196 |
| Success measure | met: 8 to 3 files in the four samples, 2 to 0 in a new default product, all values unchanged | #1194 |
| Demo by the owner | run by an agent on throwaway repositories, not by the owner; accepted under the standing instruction (DD-26). Not repeated after #1195 | #1194 |

Not got: no real repository has been moved, which is its owner's to do, and no release is out, so
`make check-setup` in a repository scaffolded from unreleased code still expects the two old files.
The scaffold's stop on a lost setting has tests but no scenario in `openspec/specs/`. The findings left open are in issue #1191.
