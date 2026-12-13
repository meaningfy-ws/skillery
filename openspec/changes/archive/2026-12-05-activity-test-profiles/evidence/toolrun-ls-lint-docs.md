# Tool run: ls-lint on `docs/`

Task 1.3 of `activity-test-profiles` (design D-7). Scratch run; nothing under `quality/` was
written. Paths in scratch are shown as `<scratch>`.

| Field | Value |
|---|---|
| Date | 2026-12-04 |
| Commit | `8d9b738` (`develop`) |
| Tool | ls-lint v2.3.2 (go1.27.2), linux-amd64 binary from the GitHub release, the version `LS_LINT_VERSION` pins in `skills/project-setup/assets/templates/root/Makefile.tmpl` |
| Download | `https://github.com/loeffel-io/ls-lint/releases/download/v2.3.2/ls-lint-linux-amd64` |
| Command (repo root) | `<scratch>/ls-lint-bin/ls-lint --config <scratch>/ls-lint-docs.yml` |
| Run time | 0.12 s wall clock |
| Exit code | 0 |

## Configuration (scratch)

```yaml
ls:
  docs:
    .dir: kebab-case
    .md: kebab-case | regex:(README|CHANGELOG)
ignore:
  - docs/rules
```

`README.md` and `CHANGELOG.md` are exempt through the `regex:` alternative (ls-lint matches the name
without its extension); `docs/rules/` is exempt through `ignore`, because rule files carry spaces by
design. Only `.md` files and directories are constrained; other extensions under `docs/` are not.

## Scope

- `docs/` holds 85 files outside `docs/rules/`, 81 of them `.md`, in 17 directories (`docs/` and
  16 below it); `docs/rules/` holds 9 rule files.
- A cross-check with `find` and a kebab-case pattern over every name outside `docs/rules/` found two
  non-kebab names, both `README.md`, both exempt.

## Counts per rule

| Rule | Selector | Findings |
|---|---|---|
| `kebab-case` | `.dir` under `docs/` | 0 |
| `kebab-case \| regex:(README\|CHANGELOG)` | `.md` under `docs/` | 0 |
| **Total** | | **0** |

No examples exist for the repo run. The examples below come from the two control runs that show the
configuration bites.

## Control runs (the configuration is not vacuous)

1. **Bad fixture in scratch.** A scratch tree `docs/` with `Bad_Name.md`, `Camel_Dir/ok.md`,
   `README.md`, `CHANGELOG.md`, `good-name.md` and `rules/P-0001 spaced name.md`, linted with the
   same configuration (exit code 1):

   ```text
   docs/Bad_Name.md failed for `.md` rules: kebabcase | regex:(README|CHANGELOG)
   docs/Camel_Dir failed for `.dir` rules: kebabcase
   ```

   `README.md`, `CHANGELOG.md`, `good-name.md` and the spaced rule file pass.

2. **The repo without the `docs/rules` exemption.** The same configuration minus `ignore` flags all
   9 rule files on the `.md` rule, for example:

   ```text
   docs/rules/P-0001 run it through the meaningfy-release skill.md failed for `.md` rules: kebabcase | regex:(README|CHANGELOG)
   docs/rules/P-0005 give it a pointer that says.md failed for `.md` rules: kebabcase | regex:(README|CHANGELOG)
   docs/rules/P-0009 merge with gh pr merge --admin.md failed for `.md` rules: kebabcase | regex:(README|CHANGELOG)
   ```

## Unexpected

- **A directory argument lints nothing.** `ls-lint --config <cfg> docs` (also `docs/` and `./docs`)
  exits 0 with no output even on the bad fixture; a file argument (`docs/Bad_Name.md`) is linted.
  Observed, not traced to the source: in v2.3.2 a directory argument selects no file. The
  run above therefore gives no path argument and scopes through the configuration's `ls.docs` key.
  A Makefile target or tool test for `quality/ls-lint/docs.yml` should do the same (or use
  `-workdir`), and the tool test must include a bad fixture, or a silent pass goes unnoticed.
- The rule name prints as `kebabcase` in the error, not `kebab-case` as configured; a tool test that
  matches on the rule name should match `kebabcase`.
