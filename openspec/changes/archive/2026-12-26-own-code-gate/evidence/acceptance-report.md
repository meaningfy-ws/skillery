# Acceptance report: own-code-gate

Written 2026-12-26 on the branch `feature/own-code-gate`, at commit fe64ae00. Every figure below was
measured again on that commit unless it says otherwise.

## 1. In short

Skillery gives other projects a starter kit (the scaffold) whose quality checks include Ruff, a tool
that formats Python and reports faulty patterns. Skillery's own Python was never held to those checks:
276 of 313 files were unformatted and 229 had findings. Now `make validate`, the command every
contributor runs before a pull request, applies the scaffold's own Ruff settings to our code. All
Python is formatted, new faults stop the gate, and the old faults sit on a written list of excused
files that can only shrink. Projects made from the scaffold gain one thing: their `make lint` now
fails on an unformatted file.

## 2. What was done

- **Stage 1**, [#1075](https://github.com/meaningfy-ws/skillery/pull/1075): all Python was reformatted
  once, in one commit, with nothing changed by hand except one test.
- **A decision before stage 2**, [#1078](https://github.com/meaningfy-ws/skillery/pull/1078): how the
  guard may be overruled was narrowed (see section 4). The guard is the script that refuses a change to
  the check settings unless a written decision names the settings file.
- **Stage 2**, [#1079](https://github.com/meaningfy-ws/skillery/pull/1079): the gate itself,
  `make check-own-code`, now part of `make validate`; the list of 227 excused files in `ruff.toml`; the
  tests that keep our settings equal to the scaffold's; an advisory step in the continuous integration
  (CI) workflow.
- **Stage 3**, [#1082](https://github.com/meaningfy-ws/skillery/pull/1082): the scaffold's `make lint`
  checks the format; the contributor pages and the changelog describe the gate.

## 3. How it was done

The checks are the ones the scaffold ships, not a second set: a test fails if our settings differ from
the template in anything but the paths and the list. Old findings were not fixed here; each file that
had them is excused by name and rule, and later work removes the entries. Each stage was built
test-first, passed the full `make validate`, was reviewed by independent reviewers and checked against
its brief before it merged.

## 4. Decisions to vet

These were taken during delivery and you have not confirmed them.

- **The guard is overruled only by the change a pull request belongs to** (delivery decisions D-3 and
  D-4). As designed, a decision line in any open change would have overruled it for everyone. This
  holds only for the new settings check; scaffolded projects see no difference. Recommendation: keep.
- **Review findings below the fixing threshold were not fixed** (D-1, D-8, D-10): 5 rated Important
  and 19 Minor, counted from the decisions log, are listed in issue #1076. The weightiest: a second Ruff settings file placed elsewhere
  in the repository can switch the gate off unnoticed. Recommendation: accept, and fix that one first in
  the next piece of work, `own-code-repository-tools`.
- **The formatter changed 267 files, not the 272 planned, and one later file was formatted by the
  lead** (D-2, D-7). No consequence. Recommendation: keep.
- **The advisory CI step merged without ever running** (D-9), because the `validate` workflow is
  switched off in the repository's settings. Recommendation: accept; see sections 5 and 7.

## 5. Demo and assessment

For work of this size the demo is offered and you may skip it. The lead ran its three steps; you can
repeat them with the same commands.

| Criterion | What was run and seen | Verdict |
|---|---|---|
| A magic number in a clean file stops the gate | A new file `tools/probe_own_code_gate.py` holding `return x == 42`, then `make check-own-code`: Ruff named the file, line 2 and rule `PLR2004`; exit 2 | pass |
| Excusing that file without a written decision is refused | The file added to the list in `ruff.toml`, then `make check-own-code`: "ruff.toml:50: gate config changed: no decision line names this path"; exit 2. Both edits were then removed | pass |
| An unformatted file fails `make lint` in a scaffolded project | The test `test_lint_fails_on_an_unformatted_file` scaffolds a project and runs it: passed | pass |
| The seven automated scenarios of `tests/features/own-code-gate.feature` | Their seven named tests: all passed; the three test files they sit in: 761 passed | pass |
| Manual scenario: the reformatting keeps every syntax tree | Not run again; the record of #1075: 0 of 267 files differ, 6196 tests passed before and after | pass |
| Manual scenario: the gate in CI is red while the job stays green | Never run: the workflow is disabled, so only the workflow file shows it (`continue-on-error: true`) | **fail** |
| `make validate` green on each stage's head | The records of #1075, #1079 and #1082, and a run on this report's commit | pass |

Assessment: the gate does what the EPIC promised on a contributor's machine. Its behaviour in CI is
unproved.

## 6. Measurements

| Measure | Baseline | Target | Measured | Verdict |
|---|---|---|---|---|
| Files the formatter would change | 276 of 313 | 0 | 0 ("623 files already formatted") | pass |
| Files outside the list with a finding; the gate fails on one | not gated | 0, and it fails | 0 ("All checks passed!"); fails as in section 5 | pass |
| Files on the list | 229 with findings | at most 229 | 227 files, 527 file and rule pairs | pass |
| Tests passed before and after the reformatting | same count | same count | 6196 and 6196 (record of #1075, not run again) | pass |
| Unformatted file in a scaffolded project | `make lint` passes | it fails and names `make format` | fails, prints "unformatted files: run make format" | pass |
| Time the gate adds | 0 | measured and reported | 0.28 s first run, 0.16 s after | pass |

## 7. Left open

- **CI.** Until the `validate` workflow is switched on, nothing but a contributor's own `make validate`
  runs the gate. Switching it on is a repository setting, outside this EPIC.
- **Issue [#1076](https://github.com/meaningfy-ws/skillery/issues/1076)** holds every unfixed review
  finding, the second settings file first among them.
- **The 227 listed files** still carry their old findings; `own-code-repository-tools` and
  `own-code-shipped-scripts` remove them. Type checking was cut from this EPIC and starts in the first
  of those.
- **Upgrading projects**: a project that takes the new scaffold and has unformatted files will see
  `make lint` fail until it runs `make format` once; the changelog says so.

## 8. Your answer

One criterion failed: the CI scenario, for a reason outside the code. Reply `accept own-code-gate` or
`reject own-code-gate: <what is wrong>`.
