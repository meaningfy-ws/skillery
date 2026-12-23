# Check a project's conformance and setup drift

How to find out, in a project scaffolded by `project-setup`, two things: whether the checks its
quality profile says must run really run, and whether its setup has fallen behind the current
scaffold. The rules live in the [`assurance-profile`](../../../skills/assurance-profile/SKILL.md)
skill; this page only says how to run the two targets and read their lines.

You need: a scaffolded repository (it has `scripts/quality/` and a `quality-profile.toml`),
Python 3.11 or later, and, for the second target, `curl` and network access.

## 1. Check that the profile is honoured

```bash
make check-profile
```

- **Silent besides the progress lines, exit 0:** every check enforced at your tier is in `CHECKS`
  in the `Makefile`, `check-all` runs `CHECKS`, and each config key listed in
  `scripts/quality/assurance-limits.tsv` (for example `strict` in `mypy.ini`, or the coverage
  floor) is at or above its floor.
- **Findings, exit 1:** one line per finding, `file:line: id: reason`, for example:

  ```text
  Makefile:335: integrity-guard: check-integrity is enforced (standard) but not in CHECKS
  ```

  Fix the file the line names: put the target back in `CHECKS`, or restore the config key to its
  floor. To lower a level on purpose, edit the override in `quality-profile.toml` with a `reason`
  and a `decision` id, then move the target from `CHECKS` to `ADVISORY` by hand.
- **Exit 2:** an input could not be read (a missing profile or tier file). The line names it.

The exit codes are the script's (`python3 scripts/quality/check_profile.py`); `make` reports any
non-zero code as its own failure.

Raising a level or tightening a key never produces a finding. `check-profile` is part of
`make check-all`, so you rarely run it alone.

## 2. Report drift from the current scaffold

```bash
make check-setup
```

It downloads the setup manifest of the newest release and compares your repository with it. It
gates nothing: run it when you start a body of work or after a toolkit upgrade, and treat each line
as a follow-up.

- **No output, exit 0:** the repository is current.
- **Lines, exit 1:** `file:line: topic: reason`, sorted. They cover standard files the scaffold
  lays down and you lack, pins (quality version, OpenSpec version, the `AGENTS.md` template
  version) behind the manifest, and copies in `scripts/quality/` whose bytes differ from the
  manifest's (a stale copy counts as a pin behind). A pin ahead is not a finding. Lines from
  `check-profile` are repeated once.
- **Exit 2 and one line:** the manifest could not be downloaded (offline, or an HTTP error such
  as 404 when the release has not published it) or could not be read. To run without the
  download, give the script a manifest file yourself:
  `python3 scripts/quality/check_setup.py MANIFEST [root] [--fan] [--rubric]`.

To bring a stale file up to date, re-run the scaffold's `scaffold.sh` for that project.

### Optional views

| Command | Adds |
|---|---|
| `make check-setup FAN=1` | One `fan: <package>/<sub>: in <n>, out <n>` line per direct subpackage: how many other components import it and how many it imports. No threshold; never changes the exit code. |
| `make check-setup RUBRIC=1` | The sixteen-dimension gap rubric, one `rubric: <id>: ...` line per row. Rows that read `rate by hand` you rate as conformant, partial or missing; rows that read `enforced, <n> findings` or `advisory, <n> findings` are rated by `check-profile` (`<n>` is its finding count). |

The rubric is the one used when modernising an existing project
([`modernizing-existing-projects.md`](../../../skills/project-setup/references/modernizing-existing-projects.md)).
