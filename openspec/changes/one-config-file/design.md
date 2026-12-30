# Design: one-config-file

## Records touched

Reads `skills/development-style/assets/styles.tsv` (the default tier per style). Replaces D-1 of the
archived `development-styles` design ("the record is `development-style.toml`"). No architecture
record changes.

## Context

Terms. The **settings** of a repository are its style, tier, archetype, gate entries and overrides.
The **new file** is `skillery-conf.toml`; the **old files** are `development-style.toml` and
`quality-profile.toml`. The **reader** is `skillery_conf.py`. The **style table** is
`scripts/quality/development-styles.tsv`, a copy of `styles.tsv`. The **registry** is
`scripts/quality/assurance-tiers.tsv`; it exists exactly where a tier applies (products and
libraries, never doc-only or `--minimal`). The **guard** is `check_test_integrity.py`.

Two facts bound the design. The check scripts are copies in each repository's `scripts/quality/`,
renewed only when its owner copies them, so old scripts meet new skills and the reverse. And
`stage-check` runs the guard of the pull request's base from standard input, so the guard has no
folder to import from, and a test holds it to the standard library.

## Decisions

### D-1 The file is `skillery-conf.toml` at the root (DEC-1)

The owner allowed `pyproject.toml` too, so the choice was attacked. For `pyproject.toml`: one file
fewer, and it is the usual home of tool settings; the scaffold writes one for every archetype.
Against it:

- A `--minimal` repository has none, and neither has the low-code repository read on 2026-12-30:
  two homes and two readers, or a `pyproject.toml` that makes tools see a Python project.
- The guard gives each path one rule; `pyproject.toml` has the tool-table rule (`K6_SHARED`). The
  lowering rule of D-6 would have to live inside that rule, for one table.
- The gate history grows by one table per gate in a file that people and tools rewrite, and the
  move of D-8 would edit that file in place, where it now writes a new one.

No strong reason to change was found. So: one path, in every repository.

### D-2 The keys are those of the two old files, flat (DEC-2, DEC-3)

| Key | Absent means | Written when |
|---|---|---|
| `style` | `engineered` | the style is `prototype-first` or `low-code` |
| `tier` | the `default_tier` of the style in the style table | it differs from that |
| `archetype` | `product` | it is `library` (doc-only stays the Makefile's `ARCHETYPE = doc-only` line) |
| `[[gate]]` | no entry | a gate was passed, or the setup style is not `engineered` |
| `[[override]]` | no override | a check's level differs from the tier's |

The tables keep their inner keys. The names do not collide, so an old pair of files, joined, is a
valid new file. A written default is read and is no finding. In the new file any other top-level key
stops the reader; in an old file it is ignored, as today. A file exists only while it holds a key
or a table.

### D-3 The reader answers every state the same way (DEC-4, DEC-5)

`parse(new, old_style, old_profile)` takes three texts, `None` for an absent file, and is pure;
`read(root)` reads the three paths and calls it. A path that exists (a broken link counts) and
cannot be read as a file, or holds malformed TOML, raises `UnreadableError`.

| New file | Old files | Answer |
|---|---|---|
| absent | none | all defaults, `files` empty |
| present | none | its keys |
| absent | one or both | their keys, joined |
| present | one or both | `UnreadableError`: "`<old>` and `skillery-conf.toml` both exist: run `skillery_conf.py move`" |

The answer holds `style`, `tier` and `archetype` as written (`None` when absent), `gate`,
`override`, `files` (the names read), `style_file` and `profile_file` (the file holding each part,
else the new file's name) and `override_lines` (the line of each uncommented `[[override]]` header).
A `gate` or `override` that is not a list of tables raises `UnreadableError`: `<file>: gate: not a
list of tables`. So does a `style`, `tier` or `archetype` that stands inside one of these tables, where
TOML puts a key written after a table header, while no top level gives it (DD-5). `tier_of(answer, table_text)` gives the written tier, else the style's default;
with neither a tier nor a table it raises `UnreadableError` naming the style table and "re-run the
scaffold with `--skip-existing`", and for a style the table lacks, `<file>: style: unknown style
<x>`.

Commands, each exit 2 with one line on `UnreadableError`: `show <root>` prints six `key=value` lines (`found` 0 or 1, `style`, `tier` and `archetype` as written or empty, `decided` 1
when the last gate entry has a decision, `overrides` a count) and refuses a value that is not a plain
name; `move` (D-8); `init` (D-7).

The fallback row holds through 5.x. Its test is named `test_old_files_are_read_until_6`, so the
change that ends it finds it and turns the row into an `UnreadableError`.

### D-4 The style table is copied into the repository

The profile check and the guard need the style's default tier, a fact that lives only in
`styles.tsv`. The scaffold renders it to `scripts/quality/development-styles.tsv`, as it renders
`gate.tsv` to `style-gate.tsv`. So: no script holds a style name except the default `engineered`.

### D-5 Three checks read through the reader and hold `AGENTS.md` to it (DEC-7)

Each imports the reader from the folder of its own file (`Path(__file__).parent` put first on
`sys.path`), after setting `sys.dont_write_bytecode = True` as `check_setup.py` does today, so no
`__pycache__` appears in the repository; without the reader the check prints `needs skillery_conf.py
beside it` and exits 2.

**Style check.** `problems` calls `read(root)`; findings name `style_file`. The gate table is read
only when the answer holds a `style` key or a gate entry. Today's finding texts stay, the wording
"the record holds" included, with three changes. An absent `style` is `engineered`: a record of
entries without the key is no longer "unknown style", and is judged like any other against its last
entry. "The first entry is not `setup`" applies when there is an entry, and a lighter style with
none is `<file>: gate: a lighter style has no setup entry`. And when `AGENTS.md` exists and has no
style line while the style is not `engineered`:
`AGENTS.md: development style: names none, the record holds <style>`.

**Profile check.** `problems` takes the tier from `tier_of` and the overrides from the reader;
override findings keep `file:line` from `profile_file` and `override_lines`. New, from the line
`- **Assurance tier:** <tier>` of `AGENTS.md`: `AGENTS.md:<line>: tier: names <x>, the settings give
<y>`; and, when the file exists, has no such line and the style table shows that `<y>` is not the
style's default, `AGENTS.md:1: tier: names none, the settings give <y>`. Without a style table that
second rule is skipped.

**Setup check.** `profile_key` is doc-only when the Makefile says so; else `None` when the registry
is absent, with the finding `scripts/quality/assurance-tiers.tsv:1: files: missing`; else
`<archetype>/<tier>` from the reader. `profile_lines` and `effective_levels` test for the registry
where they test for `quality-profile.toml` today. The manifest lists none of the three settings
files (`tools/setup_manifest.py` leaves them out), because `check-setup` downloads the newest
manifest and an unmoved repository must not be told that the new file is missing.

Trap: do not make a missing settings file a finding. A default repository has none.

### D-6 The guard keeps its own copy of the rule (DEC-4, DEC-7)

The guard cannot import the reader (Context). It gains one function, `settings_of(new, old_style,
old_profile, styles)`, giving the tier and the overrides: the new file when present, else the old
files; the written tier, else the style's default. It raises for nothing but malformed TOML and a
missing style table when no tier is written. The rows of `test_states` that give a tier run against
it too, so the two copies cannot part.

One path carries the comparison, so no row is found twice: the first of these that applies.

- Path `skillery-conf.toml`, when its text differs: the comparison below, its findings on the line
  of the row's override header in the new text, else line 1.
- Path `quality-profile.toml`, edited: as today, every line and exit code.
- Path `quality-profile.toml`, added or deleted: the comparison below, its findings on
  `quality-profile.toml:1`, also when the tree holds a new file that git does not show as changed. The
  finding `profile deleted` goes: a deleted Standard profile under `engineered` lowers nothing.
- Path `development-style.toml`, when its text differs: the comparison below, its findings on line
  1. With no tier written, its style alone sets the tier (delivery decision DD-3).
- A compared file that is a link, or gives an unknown style or tier, is exit 2, `<file>: cannot
  parse`. A branch that deletes the registry gets the registry's own finding and no comparison.
- The comparison: nothing if the merge base holds no registry (no tier applied before). Else
  `before = settings_of` the three texts at the merge base, `after` those of the tree; the registry
  and the style table are the tree's. A registry row whose level falls is `level lowered: <id>`,
  lifted by the override's `decision` as today.

So a deleted file of either generation is compared as what remains, an added new file against the
defaults or the old files, and a move gives equal sides, also the move of a default repository,
which deletes two files and writes none. `read` gathers the six texts and the base registry once.

### D-7 The scaffold reads with `show` and writes with `init` (DEC-2)

- When the target holds a settings file of either generation, the scaffold replaces its three `sed`
  and `awk` reads by one call of the template's `skillery_conf.py show <target>`; the style's
  default tier it takes from `styles.tsv`, as today. A target with none needs no call. Where it calls and `python3` is below 3.11, it
  exits 2 with the reader's line `needs Python 3.11`.
- A repository counts as set up when a settings file exists, or it has `openspec/` or the registry.
  Then the recorded style is `style`, else `engineered`. The recorded tier is a written `tier`;
  else, with the registry, the style's default; else there is none. A `--style` or `--assurance`
  that differs from a recorded one is refused, as today.
- Where `AGENTS.md` names a style or a tier, no settings file records it and no flag gives it, it
  exits 2 before writing anything, `--force` included: the file is lost or misnamed (DD-13).
- It installs `skillery_conf.py` and the style table wherever it installs `check_style.py`.
- With no settings file it calls `init` only when the style, the tier or the archetype is not the
  default. `init <target> --style --tier --archetype --date [--decision] --styles` writes the keys
  of D-2 that differ, and one `setup` entry when the style is not `engineered` or a decision is given
  (DD-15); it refuses to write over a file. A given decision is a reason to call it.
- With a settings file it writes none, `--force` included, and prints `= keep`. If this run needs a
  `tier` or `archetype` line that the settings lack, it exits 2 before writing anything: for the new
  file it names the line to add at the top; for old files it names the move, to run first.
- For old files it prints `NOTE: move the old settings files:` and the move command, with the
  template's path when the repository has no `scripts/quality/skillery_conf.py`.
- The two lines of `AGENTS.md` name `skillery-conf.toml`. The warning for a kept `AGENTS.md`
  without the tier line matches the prefix `- **Assurance tier:** <tier>`, so a line that names the
  old file is in order. The two old templates are deleted.

### D-8 The move proves itself before it deletes (DEC-6)

`skillery_conf.py move [root]`, default the current folder:

1. Exit 2 when no old file exists, or when one of `check_style.py`, `check_profile.py`,
   `check_setup.py` in `<root>/scripts/quality/` exists and does not contain the text
   `skillery_conf`, or the guard there exists and does not contain `settings_of`. An absent script
   refuses nothing. The style table is read from that folder too, wherever the reader runs from.
2. Compose the text: a comment line; the keys of D-2 that differ from their default (`tier` as
   written when there is no style table); then each old file from its first uncommented table
   header to its end, byte for byte, with a line break between the parts.
3. One exception, DEC-3: a history of exactly one entry, `setup` to `engineered` with no `decision`,
   is left out. It holds a date and no approval.
4. Prove: `parse` the text. Its gate entries (but for step 3), overrides, style, archetype and
   `tier_of` must equal those of the old files. If not, change nothing and exit 2 naming the part
   that differs; an inline `gate = [...]` array ends here, with "write it as `[[gate]]` tables".
5. Write the new file when the text holds a key or a table, then delete the old files. Print one
   line per file written or deleted, and the line to correct when `AGENTS.md` names an old file.
6. When the new file already exists, an earlier move was interrupted: if it passes the proof of
   step 4, delete the old files; if not, exit 2 naming the part that differs. When only one old
   file is left, the proof compares the parts that file holds; an absent `tier` takes the default of
   the new file's style (DD-2).
7. The new file is written whole beside its place and renamed, so a crash leaves no half file. Just
   before the first delete the old files are read again: exit 2 when they changed since step 2. Exit 2
   also when the new file is a link, and when a top-level key, or a table other than the lone entry of
   step 3, would be left out (DD-4).

### D-9 The status script, the texts and the rule (DEC-4, DEC-8, DEC-9)

`progress.py` loads the reader by path from the sibling skill, as `scaffold.sh` reads
`development-style`'s tables: `../../project-setup/assets/templates/quality/skillery_conf.py`. A
missing file is its `SetupError` "reinstall meaningfy-building". `development-progress.toml` is
untouched. The skills name the new file and, where an agent must find the style, the old one too
("or `development-style.toml` in a repository not yet moved"). In `development-style`, promotion
step 2 removes the `style` line and keeps the entries; step 3 stays a step: raise the tier to the
new style's default, by deleting a written `tier` line. The rule of DEC-9 is the comment above the
reader's key table, one bullet under Maintain in `AGENTS.md`, and the first requirement of the
`repository-settings` spec.

## Algorithm / approach

Stage 1 makes every reader accept both generations and adds the move, while the scaffold still
writes the old files; it can ship alone. Stage 2 changes what is written and corrects the texts.

## Invariants

| Id | Invariant | Kind | Example | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | A gate entry with a decision or an approval, and every override, present before a program writes the settings is present after it | history | holds: a promoted repository is moved and keeps its `promote` entry; breaks: the move drops the history because the style is the default | create: `init`, none (it refuses an existing file); update: none (no program edits a file); replace: `move`; delete: `move` deletes the old files; bulk or import: none; internal: a scaffold re-run | service (`skillery_conf.py`) | tester: one property over generated old files for `move`; builder: `test_rerun_keeps_the_settings_file` for the re-run |
| INV-2 | The style, the archetype and the tier a reader gives are the same before and after a move | state | holds: Critical library before and after; breaks: `tier` dropped although the style is `low-code` | create: none; update: none; replace: `move`; delete: none; bulk or import: none; internal: none | service | tester: the same property as INV-1 |
| INV-3 | The reader gives defaults only when no settings file exists | state | holds: a malformed file exits 2; breaks: a directory of that name read as absent | create: none; update: none; replace: none; delete: none; bulk or import: none; internal: `parse` and `read`, at every call | service | builder: `test_states`, one parametrised test over rows 1 to 4 of the error matrix |

## Error matrix

| State | Who meets it | Result |
|---|---|---|
| No settings file | every reader | defaults; no finding |
| New file and an old file | reader | exit 2, one line naming both and the move |
| The path is a directory, a broken link or malformed TOML | every reader | exit 2, one line naming the file |
| An unknown top-level key in the new file, such as `stlye` | reader | exit 2: `skillery-conf.toml: stlye: unknown key` |
| A low-code repository's file is misnamed | style check | exit 1: `AGENTS.md` names `low-code`, the record holds `engineered` |
| The two old files of a default repository are deleted, by the move or by hand | guard | no finding |
| A `gate` that is not a list of tables, or a style the table lacks | reader | exit 2, one line naming the file and the key |
| A Critical repository's new file is deleted on a branch | profile check; guard | exit 1: `AGENTS.md` names `critical`; `level lowered` per row |
| A new file with `tier = "script"` is added to a Standard repository | guard | `level lowered` per row |
| No tier written and no style table | profile check, guard | exit 2 naming the table and the re-run |
| A repository's first scaffold | guard | no finding (no registry at the merge base) |
| Both generations at the merge base | guard | the new file is read; no exit 2 |
| Older check scripts in the repository | `move` | exit 2 naming the script; nothing changed |
| The composed file does not read the same | `move` | exit 2 naming the part; nothing changed |
| A move was interrupted after the write | `move`, run again | the old files are deleted if the proof holds |
| The settings lack a `tier` line the run needs | scaffold | exit 2 naming the line or the move; nothing written |
| `python3` below 3.11 and a settings file to read or write | scaffold | exit 2: `needs Python 3.11` |
| The reader is not beside a check, or the sibling skill lacks it | that check; `progress.py` | exit 2, one line |

## Risks / Trade-offs

- **RISK-1** A repository copies the new scripts but not the style table; with no tier written the
  profile check exits 2. Possible only after a move, mild. Mitigate: the message names the re-run,
  and the upgrade steps put the re-run before the move.
- **RISK-2** A Critical repository reads as Standard because its file is lost and `AGENTS.md` has no
  tier line. Unlikely, severe. Mitigate: DEC-7 requires the line, and the guard reports a deletion.
- **RISK-3** A repository whose tier is not its style's default, with an `AGENTS.md` that has no
  tier line, gets one new finding when it takes the new scripts and the style table. Certain for
  such repositories, mild: one line to add. Accept; the changelog and the upgrade steps say it. The
  same holds for a lighter style and the style line (DD-10).
- **RISK-4** A person deletes the file by hand, and its gate history with it. As today for
  `development-style.toml`; git keeps it. Accept.
- **RISK-5** Scope trap: validating the tables' inner keys, or a schema, in the reader. Do not; the
  style check and the profile check already judge the entries.
- **RISK-6** The rule exists twice, in the reader and in the guard. Accept: the guard must run
  alone; one table of cases tests both. `progress.py` depends on a file of a sibling skill, as the
  scaffold already does in the other direction.
- **RISK-7** One pull request that copies the scripts and moves the files fails `stage-check`: the
  base's older guard reports `profile deleted`. Mitigate: the upgrade steps make the move its own
  pull request, after the scripts are merged.

## Open Questions

None.
