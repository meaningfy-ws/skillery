# Acceptance report: integrity-guard

2026-12-20. Change: `openspec/changes/integrity-guard` (appetite MEDIUM, so the demo is offered, not mandatory; it was run).

## 1. In short

An agent told to "make the tests pass" could delete a test, drop an assertion, edit a scenario, add a skip, remove a contract or lower a quality gate, and nothing noticed. Now a check, `make check-integrity`, fails the build on any of those seven weakenings unless a commit message or a change log holds a line with a decision id (for example `D-3`) and the file's path. Standard and Critical projects run it in every gate; Script projects do not. The same change removes the old contradiction in which some skills asked the developer to sign off scenarios while rule R-0033 says the developer is not asked: the six skill and template files are now consistent; the two living specs still carry the old wording until the change is archived.

## 2. What was done

- **Stage 1, the script** ([#755](https://github.com/meaningfy-ws/skillery/pull/755)): `check_test_integrity.py`, standard library only, with its tests. A tester found two Critical flaws (non-UTF-8 files hid removed assertions; a longer path could lift a shorter one); both were fixed in the same stage.
- **Stage 2, wiring and the checker** ([#759](https://github.com/meaningfy-ws/skillery/pull/759)): the `integrity-guard` row in the profile registry, the Makefile target, the scaffold script, `stage-check` item 1, a ledger row, and a Gherkin feature file.
- **Stage 3, one sign-off rule** ([#760](https://github.com/meaningfy-ws/skillery/pull/760)): `bdd-gherkin`, `epic-planning`, test-strategy's CHK-68 (the retired sign-off check) and two project-setup doc templates, plus `tests/test_sign_off_text.py`.
- Hand-over note ([#762](https://github.com/meaningfy-ws/skillery/pull/762)).

## 3. How it was done

Test first, one stage at a time, each stage gated, reviewed (stages 1 and 3) and checked by a separate verifier (all three, nothing unmet). The script's rules are its own data; proof is pytest on throw-away git repositories, one Gherkin file, and a text test for the sign-off rule. No paid scenario run, as the plan said.

## 4. Decisions to vet

- **D-3** (stage 1): of the review findings, only the two Criticals were fixed; the rest were rejected under the floor and listed in issue #757. Consequence: known Major gaps remain (a base ref starting with `-`, symlinked tests, `pyproject.toml` not watched). Recommendation: accept; schedule #757.
- **D-5**: stage 2 had no review (small, no security surface); the verifier read the whole diff. Recommendation: accept.
- **D-7**: the routing test that bans rule ids in skills now exempts `R-0033`, for every skill. Consequence: other uses of that id would pass unseen. Recommendation: accept, narrow later.
- **D-8**: stage 3's one Major (live pages still asking for sign-off, below) was rejected under the floor. Recommendation: do not accept silently; see section 7.
- **RISK-7** (plan): a change that keeps the assertion count (swap one assertion for a weaker one) is not detected. Recommendation: accept.

## 5. Demo and assessment

Run on 2026-12-20 on this branch (`develop` and the branch hold the same tree):

- **Caught.** A new fixture repository per kind, written for this report (`/tmp`, not in the repository), the script run with base `develop`. Each weakening was committed, the guard run, then a commit with `D-1 … <path>` added and the guard run again.

| Kind | Without a decision line | With one |
|---|---|---|
| Test removed | exit 1 | exit 0, "lifted by D-1" |
| Fewer assertions | exit 1 | exit 0 |
| Skip without issue link | exit 1 | exit 0 |
| Scenario (`.feature`) changed | exit 1 | exit 0 |
| Contract decorator removed | exit 1 | exit 0 |
| Gate config changed | exit 1 | exit 0 |
| Profile level lowered | exit 1 | exit 0 |

  Result: **7 of 7**. The project's own suite agrees: `pytest tests/test_check_test_integrity.py tests/test_sign_off_text.py`, 112 passed.
- **One sign-off rule.** `grep -rniE 'sign(s)? off|sign-off'` over the DEC-1 files, at the plan commit `b49c0145` and now.

## 6. Measurements

| Success measure | Target | Measured | Verdict |
|---|---|---|---|
| Caught | 7 of 7 fail without, pass with a decision line (baseline 0 of 7) | 7 of 7; fixtures not known to the script | **PASS** |
| One sign-off rule | no DEC-1 file says the developer signs off or is asked to; the cited heading stays (baseline 21 matching lines) | 21 → 13 lines. Six skill and template files: 5 lines left, all legitimate (the R-0033 statements, the retired CHK-68 row, the CHK-10 reference, the kept heading); `tests/test_sign_off_text.py` passes. Living specs `epic-shape` (4 lines, 4 asking for sign-off) and `epic-delivery` (4 lines, 3 of them a sign-off scenario) still carry the old text | **FAIL as measured today**; the corrected wording sits in the change's spec deltas and takes effect only at archive, which currently does not validate (section 7) |

Other results: `make validate` **green** (3,893 passed, 14 skipped, 22 xfailed); `make validate-spine` **green** (77 of 77). `openspec validate integrity-guard --strict` **fails** with two errors (section 7).

## 7. Left open

- **Archive is blocked.** The deltas for `epic-delivery` and `epic-shape` replace two scenarios ("A sign-off that does not block", "Scenarios are signed off at the gate") under new names, and `openspec validate --strict` reports them as omitted. The tasks' own Verification line requires this command to pass. A fix before archive (a REMOVED entry or a corrected block) is needed; I did not change the specs in this close.
- **Live pages still ask for sign-off**, outside the test's file list (issue #757): `docs/development/README.md:110` and `:359`, `docs/practice/ai-coding/build-lifecycle.md:82`, `roles-and-raci.md:190`, `skills/test-strategy/SKILL.md:121`. The "none" target is met only for the listed files. Follow-up: reword them and widen the text test.
- Other follow-ups are in #757 (Major tester findings above, minor ones including a retirement date of 2026-12-19 in the CHK-68 row against 2026-12-20 in the log).
- Assumed: the baseline of 21 was counted over the same file set as DEC-1 including the two living specs; that reproduces exactly (21 at `b49c0145`).
- The repository's `.venv` lacked pytest; I installed the dev requirements into it (not committed).

## 8. Your answer

Reply `accept integrity-guard` or `reject integrity-guard: <what is wrong>`. Recommendation: reject, or accept on the condition that the archive blockers in section 7 are fixed first, because one success measure does not yet pass as written.
