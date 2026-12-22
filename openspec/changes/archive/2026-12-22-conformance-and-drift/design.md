> Derives from: `conformance-and-drift` (EPIC, `proposal.md`)

## Context

`assurance-profile` D-1 to D-3 and D-10 fix the registry (`id by target script standard critical
concept`), the profile (`archetype`, `tier`, `[[override]]` with `check`, `level`, `reason`,
`decision`) and the rendered `CHECKS` and `ADVISORY` lines. `check_contracts.py` is the style model.
Quality templates carry no placeholder, so a copy's hash is stable. `project-setup` prose is full.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-14. **Non-Goals:** the lens regions; the guard's diff rules; `check-all`'s
advisory run; TOML config keys (no limits row needs one).

## Decisions

### D-1 Limits file (DEC-5)
`assurance-profile/assets/limits.tsv`, installed as `scripts/quality/assurance-limits.tsv`. Tab
separated, `#` and blank lines ignored, five fields `id file section key floor`: `id` a registry id;
`file` an INI file or `Makefile`; `section` an INI section name, `*` a glob suffix, `-` for the
Makefile; `floor` an integer (the value must be at least it) or a word (the value must equal it,
in at least one section the glob matches). In the Makefile, the key is a flag read from its first
`key=value` token. Rows:

```text
strict-types  mypy.ini       mypy                   strict            True
tests         .coveragerc    report                 fail_under        80
tests         Makefile       -                      --cov-fail-under  80
layers        .importlinter  importlinter:contract:*  type            layers
```

A row applies only when its `id`'s effective level is `enforced`.

### D-2 `check_profile.py` (DEC-2, DEC-3, DEC-4)
Reads `quality-profile.toml` (`tomllib`), `scripts/quality/assurance-tiers.tsv`, the limits and the
`Makefile`. Effective level: the override's `level`, else the tier's column. `CHECKS` is the
assignment lines (`=`, `:=`, `+=`, `\` continuations). Findings:

| Finding | Line |
|---|---|
| enforced `make` row, target not in `CHECKS` | `Makefile:<CHECKS line>: <id>: <target> is enforced (<tier or override>) but not in CHECKS` |
| `check-all`'s recipe does not name `$(CHECKS)` | `Makefile:<line>: profile: check-all does not run CHECKS` |
| limit key missing or below its floor | `<file>:<key line or 1>: <id>: <key> is <value or missing>, the floor is <floor>` |
| override below the tier's level without `decision` | `quality-profile.toml:<line>: <id>: lowered without a decision id` |

INI files are read with `RawConfigParser`; the key's line is found by a text scan.

### D-3 The manifest (DEC-8, DEC-14)
`tools/setup_manifest.py` runs `scaffold.sh -p pkg -n Pkg -a <archetype> --assurance <tier>
--no-docs --no-infra --no-ci --no-lock` into a temporary folder for product and library times
three tiers, and writes `quality/setup-manifest.json`, keys sorted:
`{version, quality_version, template_version, openspec_version, files: {"<archetype>/<tier>":
[paths]}, scripts: {path: sha256}}`. Files exclude `pkg/` and `tests/`; scripts are every file under
`scripts/quality/`. `openspec_version` is the scaffolded `OPENSPEC_VERSION`, whose source is
`openspec/openspec-version.txt` (INV-6). `bundle_gen.write` calls it last. `make check-setup` downloads
`SETUP_MANIFEST_URL`, default
`https://raw.githubusercontent.com/meaningfy-ws/skillery/releases/quality/setup-manifest.json`, with
`curl -fsSL` to a temporary file and passes it to the script. Not: the release tarball, megabytes.

### D-4 `check_setup.py MANIFEST [--fan] [--rubric]` (DEC-7, DEC-9, DEC-11)
Key: `<archetype>/<tier>` from the profile; without a profile, the files common to every key, and a
line `quality-profile.toml:1: files: missing`. Lines, sorted:
- `<path>:1: files: missing` per absent file;
- `Makefile:<line>: versions: QUALITY_VERSION <v> is behind <v>`, the same for
  `OPENSPEC_VERSION` (DEC-14); `AGENTS.md:<line>: versions:
  template <v> is behind <v>`, or `missing`; versions compare as integer tuples, a `v` dropped; a
  pin that does not parse is a finding; a pin ahead is none;
- `<script>:1: versions: differs from <version>` per hash mismatch;
- every line of `check_profile.py`, run with `sys.executable` when both it and the profile exist.

Exit: 2 when the manifest or rubric cannot be read, else the larger of its own (0 or 1) and the
profile check's. `--fan`: `PACKAGE_NAME` from the `Makefile`; per direct subpackage, `ast` imports
(relative resolved) give the components it imports (fan-out) and that import it (fan-in); one line
`fan: <pkg>/<sub>: in <n>, out <n>`; none: `fan: no subpackages`. `--rubric`: D-5. Neither changes
the exit code. The target passes `FAN=1` and `RUBRIC=1` as the flags.

### D-5 The rubric (DEC-11)
`assurance-profile/assets/setup-rubric.tsv`, installed as `scripts/quality/setup-rubric.tsv`; three
fields `id source conformant`. `source` is `person` or `profile:<registry id>`. Sixteen rows: the
thirteen of today, `conformant` copied from `modernizing-existing-projects.md`, then
`type-strictness profile:strict-types`, `contracts profile:contracts`, `test-integrity
profile:integrity-guard`. `--rubric` prints `rubric: <id>: rate by hand: <conformant>`, or for a
profile row `rubric: <id>: <level>, <n> findings`.

### D-6 The rubric move: byte sum (DEC-11)
`modernizing-existing-projects.md`, Assess: the 588-byte sentence "Rate the 13 dimensions…track it)."
becomes 163 bytes, "Then rate each dimension of `assurance-profile`'s gap rubric as conformant,
partial or missing; a scaffolded repository prints it with `make check-setup RUBRIC=1`." (−425).
`project-setup/SKILL.md` Delegates: "tiers" becomes "tiers and the gap rubric" (+19). Net −406 bytes.
`assurance-profile/SKILL.md` gains a section *Conformance and setup drift* of at most 900 bytes and a
Boundary line "the modernisation sequence → `project-setup`"; its prose stays under 24,576.

### D-7 Delivery prose (DEC-6, DEC-10)
`stage-loop.md` Prepare, stage 1: "Where the `Makefile` has `check-setup`, run it, and again in a
stage whose sync changed the `QUALITY_VERSION` line (`git diff` of the sync on `Makefile`); its lines go to the PR body as follow-ups, asking nobody;
without the target, one line says so (`assurance-profile`)." Ledger row: `Setup check | Prepare of stage 1 | Lead | the pin changes`.
`stage-check` *Read*, after `integrity-guard`'s sentence: "and the lines of
`scripts/quality/check_profile.py`, run once, where it exists."

## Algorithm / approach

Profile check: load → effective levels → `CHECKS` rule → limits → overrides → sort → print.
Setup check: manifest → files → pins → hashes → profile lines → optional fan and rubric. Anti-patterns:
a level or floor copied into a script; content diffs of customised files; a network call in a gate.

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Exit 1 exactly when an effective-enforced `make` row lacks its target or an applicable limit fails | holds: `check-architecture` removed, exit 1; breaks: advisory `semgrep` missing gives exit 1 | create: scaffold; update: `CHECKS` edited, override added; replace: `--force` re-run; delete: profile row removed; bulk or import: registry copy replaced; internal: none | `test_removed_enforced_target_fails`, `test_advisory_and_tester_rows_never_fail`, `test_override_moves_requirement`, `test_scaffolded_tiers_pass[tier]`, `test_registry_copy_change_is_read` |
| INV-2 | Raising never adds a finding | holds: `fail_under` 90; breaks: 90 flagged | update: key raised, level raised; create, replace, delete, bulk or import, internal: none | `test_tightened_key_passes`, `test_raised_override_passes` |
| INV-3 | `check-setup` is in no gate list and never fails `check-all` | breaks: `check-setup` in `CHECKS` | create: scaffold per tier; update: registry row added; replace: `Makefile.tmpl` rewritten; delete, bulk or import, internal: none | `test_check_setup_in_no_list[tier]` |
| INV-4 | Silent when clean; one sorted line per finding | breaks: a progress line on a current repository | create: fixture current; update: fixture drifted; replace, delete, bulk or import, internal: none | `test_current_repo_is_silent`, `test_older_repo_one_line_each` |
| INV-5 | The manifest equals a fresh generation | breaks: a template edited, manifest stale | update: template edited; create: script added; delete: script removed; replace: `make bundles`; bulk or import, internal: none | `test_manifest_is_fresh` |
| INV-6 | The OpenSpec pin has one value in the source file, `OPENSPEC_PIN`, the template and the manifest | breaks: only the file raised | update: one of the three edited; replace: `make bundles`; create, delete, bulk or import, internal: none | `test_openspec_pin_has_one_value`, `test_manifest_is_fresh` |

## Error matrix

| Failure mode | Detected by | Handling |
|---|---|---|
| Profile, registry, limits or `Makefile` absent or malformed | read | exit 2, one line naming file and line |
| `tomllib` missing (Python below 3.11) | import | exit 2, "needs Python 3.11" |
| Override names an unknown id | registry lookup | exit 2 |
| `CHECKS` holds a `$(` reference | parse | exit 2, "cannot read CHECKS" |
| Manifest download fails | `curl` status | exit 2, one line with the URL |
| Manifest malformed or lacks a key it reads | JSON read | exit 2 || Pin unparseable | tuple parse | finding, exit 1 |
| No `PACKAGE_NAME` with `FAN=1` | text scan | one `fan:` line, exit unchanged |

## Risks / Trade-offs

- **RISK-1** The template comment is bumped by hand and lags. High. Accept: compare comment to comment.
- **RISK-2** No network in Prepare. Medium. Accept: exit 2, the lead goes on.
- **RISK-3** A new gate key loosens unseen until a limits row exists. Medium. Accept: the guard sees its diff.
- **RISK-4** The manifest generation slows `make bundles` and the test lane by six scaffold runs. Low.
- **RISK-5** `strict-types`' floor needs `strict-typing`'s `strict = True`. Medium. Mitigate: if
  `strict-typing` is not archived at stage 1, task 1.1 leaves that row out as a `D-n`, and the EPIC
  landing second adds it.
- **RISK-6** A project that moves a listed key elsewhere (coverage floor into `pyproject.toml`) fails
  the full gates. Low. Accept: the scaffold's place is the standard; the line names the key.
- **RISK-7** A raised toolkit pin reports projects behind before #686's notes. Low. Accept.

## Open Questions

None.
