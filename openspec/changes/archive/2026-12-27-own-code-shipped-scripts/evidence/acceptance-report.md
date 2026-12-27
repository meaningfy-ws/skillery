# Acceptance report: own-code-shipped-scripts

Written on 2026-12-27 by the team lead, for a reader who has not followed the work. Every figure
below was measured again for this report on the branch head (10c1ed37, the code of `develop` after
the last stage merged), not copied from an earlier file, unless the line says otherwise.

## 1. In short

Two thirds of this repository's Python is shipped to other projects: checks that run in every
scaffolded project's quality gate, and scripts that claim worktrees and merge code with nobody
watching. That code did not meet the standard we ask of those projects. The repository's gate
runs the linter Ruff with a list of exceptions, the "Ruff list", which names files and the rule
codes switched off for each. On 2026-12-26 that list named 60 of the 70 Python files under
`skills/` and hid 596 findings. This EPIC (a planned piece of work with a fixed scope) cleaned the
scripts so that 21 files stay listed, hiding 34 findings, each with a written reason. It also gave
each of the 7 ports (the interfaces of the two shipped packages) a shared test suite that every
implementation and every test double must pass. For the people who use the scripts nothing
changes: same paths, same options, same output. For the people who change them, the gate now
refuses a new finding in 39 files it used to wave through.

## 2. What was done

Thirteen stages, one pull request each, all merged into `develop`.

| Stage | What it cleaned | Pull request |
|---|---|---|
| 1 | Ten helper scripts of seven skills; the planning assumptions checked first | [#1118](https://github.com/meaningfy-ws/skillery/pull/1118) |
| 2 | The three session report scripts | [#1121](https://github.com/meaningfy-ws/skillery/pull/1121) |
| 3 | The `portfolio` package, and the shared suites of its 3 ports | [#1124](https://github.com/meaningfy-ws/skillery/pull/1124) |
| 4 | The `platform_state` package, and the shared suites of its 4 ports | [#1125](https://github.com/meaningfy-ws/skillery/pull/1125) |
| 5 | Nine checks a scaffolded project receives (records and conformance) | [#1129](https://github.com/meaningfy-ws/skillery/pull/1129) |
| 6 | Nine more scaffold checks and templates | [#1130](https://github.com/meaningfy-ws/skillery/pull/1130) |
| 7 | The integrity guard, which refuses a weakened test, alone | [#1131](https://github.com/meaningfy-ws/skillery/pull/1131) |
| 8 | The rulebook script `rules.py` | [#1132](https://github.com/meaningfy-ws/skillery/pull/1132) |
| 9 | Three git scripts and two hook scripts | [#1133](https://github.com/meaningfy-ws/skillery/pull/1133) |
| 10 | The worktree claim script, alone | [#1136](https://github.com/meaningfy-ws/skillery/pull/1136) |
| 11 | The hand-over check, alone | [#1137](https://github.com/meaningfy-ws/skillery/pull/1137) |
| 12 | The script that writes the unattended lead's schedule, alone | [#1138](https://github.com/meaningfy-ws/skillery/pull/1138) |
| 13 | The unattended lead's precheck, alone; one line of the gate's own test; the close figures | [#1139](https://github.com/meaningfy-ws/skillery/pull/1139) |

## 3. How it was done

Each script was tested before it was changed: every line about to change that no test ran got a
test of its present behaviour first, and the five scripts that act unattended also got a mutation
run (a tool makes small faults in the code and reports those no test notices). Then the script's
codes were taken off the Ruff list and the findings fixed by edits that keep behaviour: a name for
a magic value, a smaller function, a tidier import. Each stage compared head and base on tests,
paths, imports and help text, and was reviewed; an adversarial tester attacked the scripts that
cross a security boundary. The work went from the least harmful scripts to the most harmful.

## 4. Decisions to vet

Taken by the lead in delivery, not yet seen by the owner. The numbers are entries of
`evidence/decisions-log.md`.

1. Two findings stay for a reason the plan did not foresee (entry D-14): the timing plugin of the
   test-suite skill keeps two files open across a test run, and no form passes Ruff and keeps
   that. Consequence: one criterion of section 6 fails by its letter. Recommendation: accept it.
2. Three functions keep more arguments than Ruff allows, because tests or other files call them
   by their present signature; with the plugin above, 21 files stay listed where the plan
   forecast 18. Recommendation: accept; changing them would change an interface.
3. For scripts outside the unattended five, coverage that follows child processes replaced the
   mutation run (D-27, D-37). Consequence: weak assertions there were not searched for.
   Recommendation: accept; the plan asked for mutation only on the five.
4. For the precheck, the mutation tool stalled twice on the existing tests, so the new test file
   alone is the proof: it catches 190 of 197 faults, and the other 7 are shown harmless (D-56).
   In the guard, 19 uncaught faults sit in lines the stage did not change (D-35).
   Recommendation: accept both; the tool problem is listed in section 7.
5. Nineteen exception classes were renamed to end in `Error`, each old name kept as an alias,
   after checking that no script prints the name (D-22, D-30, D-32). Recommendation: accept.
6. Every finding below Critical from the thirteen reviews and testers was recorded in issue
   [#1119](https://github.com/meaningfy-ws/skillery/issues/1119) and not fixed, including faults
   that were there before this work. Recommendation: accept, and decide on section 7's first item.
7. Stages 8 to 13 got no changelog line, because the plan asks one only for files a scaffold
   copies (D-57). Recommendation: add one line in the docs stage.

## 5. Demo and assessment

The demo of the proposal, run by the lead on 2026-12-27; the owner may repeat or skip it.

| Step | What was run | What was seen | Result |
|---|---|---|---|
| The list holds only codes that stay | Read the 21 keys of `ruff.toml` under `skills/` | Five codes only: environment read, broad `except`, method name, argument count, open file | pass |
| The gate names a new magic value | Added `return n == 42` to `rules.py`, ran `make check-own-code`, the Ruff step of `make validate`; edit removed | Exit 2, with `PLR2004` at `rules.py:1674` | pass |
| A drifted fake fails its suite | Made the test double `FakeRows` return text where the port promises a number, ran the suite; edit removed | 3 tests of `TestFakeRows` failed; 154 pass again after the undo | pass |
| The precheck decides as the release does | Ran the precheck read-only on this repository from the installed release 5.4.0 and from the checkout | Both: exit 0, the line `own-code-shipped-scripts close - close`, nothing on stderr; the two printed schedules differ only in the folder | pass |

## 6. Measurements

Against the success measure of `proposal.md`, with the gate's pinned Ruff (0.17.5).

| Measure | Baseline | Target | Measured | Result |
|---|---|---|---|---|
| Files under `skills/` on the Ruff list | 60 of 70 | only those `evidence/close.md` names, each with its reason | 21 of 70, all 21 named there with code and reason | pass |
| Findings the list hides | 596 | 27 of environment reads and broad `except`, 2 method names, and named cases of three kinds | 34: the 27, the 2, 3 kept signatures, and 2 of the open-file code, which is none of the three kinds | fail, by 2 of 34 |
| Magic-value code on the list | 54 files, 399 findings | 0 | 0 | pass |
| Ports with a suite every implementation inherits | 0 of 7 | 7 of 7 | 7 suites, inherited by 18 test classes | pass |
| Imports from outside the standard library | the set then | the same | every import line changed in the 13 merges names the standard library or the script's own modules | pass |
| Shipped files: path, name, command line | those then | the same | 58 files changed, none added, removed or renamed; the 20 with a parser print the same help text as before stage 1 | pass |
| Tests passed | the count at each stage's base | the same or more; no existing test changed but one named line | 7,747 passed, 0 failed (7,562 before stage 13); in the 13 merges one existing test file changed, by the one line; earlier stages read from their records | pass |
| Means not to be used | | none used | no `noqa`, `type: ignore` or `Any` added under `skills/`; no key and no code added to the list | pass |
| Changelog names each changed file a scaffold copies | | all | 15 such files changed, all 15 named | pass |

On the one fail: a recount of the commit before stage 1 gives 597 findings, 400 of magic values,
one more than the baseline file.

## 7. Left open

- Issue #1119 holds faults older than this work that the testers found. The two most serious:
  the precheck reads a worktree whose path holds an unusual line-break character as gone, and
  could then offer its EPIC as free; and a crafted `--base` value reaches `git` as an option.
- The shipped scripts still have no type check; the plan cut it, and it would be an EPIC of its own.
- The 34 findings stay hidden by the list.
- The mutation tool `fermut` 0.10.0 stalls on some runs and ignores its time limit.
- A scaffolded project sees the 15 changed checks as different until it upgrades; nothing blocks.
- The cleaned unattended scripts reach users with the next release; the first unattended run
  after it is their first real use. Windows paths were tested by reading only.
- After an accept: the docs stage (the changelog line of item 7), the archive, the close-out.

## 8. Your answer

Reply `accept own-code-shipped-scripts` or `reject own-code-shipped-scripts: <what is wrong>`.
The lead recommends accept, with decision 1 of section 4 vetted.

Answered on 2026-12-27: `accept own-code-shipped-scripts`, by the owner, with the one fail of
section 6 known (`evidence/acceptance.md`).
