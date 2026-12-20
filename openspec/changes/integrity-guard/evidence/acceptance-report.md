# Acceptance report: integrity-guard

2026-12-20. Change: `openspec/changes/integrity-guard` (appetite MEDIUM, so the demo is offered, not mandatory; it was run).

## 1. In short

An agent told to "make the tests pass" could delete a test, drop an assertion, edit a scenario, add a skip, remove a contract or lower a quality gate, and nothing noticed. Now a check, `make check-integrity`, fails the build on any of those seven weakenings unless a commit message or a change log holds a line with a decision id (for example `D-3`) and the file's path. Standard and Critical projects run it in every gate; Script projects do not. The same change removes the old contradiction in which some skills asked the developer to sign off scenarios while rule R-0033 says the developer is not asked: the six skill and template files and the five live pages from issue #757 now say so, and the change's spec deltas carry the corrected wording (the two living specs take it over at archive).

## 2. What was done

- **Stage 1, the script** ([#755](https://github.com/meaningfy-ws/skillery/pull/755)): `check_test_integrity.py`, standard library only, with its tests. A tester found two Critical flaws (non-UTF-8 files hid removed assertions; a longer path could lift a shorter one); both were fixed in the same stage.
- **Stage 2, wiring and the checker** ([#759](https://github.com/meaningfy-ws/skillery/pull/759)): the `integrity-guard` row in the profile registry, the Makefile target, the scaffold script, `stage-check` item 1, a ledger row, and a Gherkin feature file.
- **Stage 3, one sign-off rule** ([#760](https://github.com/meaningfy-ws/skillery/pull/760)): `bdd-gherkin`, `epic-planning`, test-strategy's CHK-68 (the retired sign-off check) and two project-setup doc templates, plus `tests/test_sign_off_text.py`.
- Hand-over note ([#762](https://github.com/meaningfy-ws/skillery/pull/762)).
- **Fix stage after your rejection** (D-10, this PR, [#763](https://github.com/meaningfy-ws/skillery/pull/763)): the two spec deltas now pass `openspec validate --strict` (the old requirements are removed and replaced, because a modified block may not drop a scenario); the five live pages are reworded; the text test now also watches `skills/test-strategy/SKILL.md` and three of those pages (a line there counts only when it names scenarios), written red first.

## 3. How it was done

Test first, one stage at a time, each stage gated, reviewed (stages 1 and 3) and checked by a separate verifier (all three, nothing unmet). The script's rules are its own data; proof is pytest on throw-away git repositories, one Gherkin file, and a text test for the sign-off rule. No paid scenario run, as the plan said.

## 4. Decisions to vet

- **D-3** (stage 1): of the review findings, only the two Criticals were fixed; the rest were rejected under the floor and listed in issue #757. Consequence: known Major gaps remain (a base ref starting with `-`, symlinked tests, `pyproject.toml` not watched). Recommendation: accept; schedule #757.
- **D-5**: stage 2 had no review (small, no security surface); the verifier read the whole diff. Recommendation: accept.
- **D-7**: the routing test that bans rule ids in skills now exempts `R-0033`, for every skill. Consequence: other uses of that id would pass unseen. Recommendation: accept, narrow later.
- **D-8**: stage 3's one Major (live pages still asking for sign-off) was rejected under the floor; you rejected the close for it and D-10 fixed it.
- **D-10**: the replaced requirements keep their content under new titles (`epic-shape`: "...without scenario sign-off"). Consequence: archive removes the old titles and adds the new. Recommendation: accept.
- **RISK-7** (plan): a change that keeps the assertion count (swap one assertion for a weaker one) is not detected. Recommendation: accept.

## 5. Demo and assessment

Run on 2026-12-20 on this branch (`develop` and the branch hold the same tree):

- **Caught.** A new fixture repository per kind, written for this report (`/tmp`, not in the repository), the script run with base `develop`. Each weakening was committed, the guard run, then a commit with `D-1 … <path>` added and the guard run again.

  Kinds: test removed, fewer assertions, skip without issue link, scenario changed, contract decorator removed, gate config changed, profile level lowered. Every one gave exit 1 without the decision line and exit 0 ("lifted by D-1") with it. Result: **7 of 7**. The project's own suite agrees: `pytest tests/test_check_test_integrity.py tests/test_sign_off_text.py`, 112 passed.
- **One sign-off rule.** `grep -rniE 'sign(s|ed)? off|sign-off'` over the change's spec deltas, the six DEC-1 skill and template files and the five live pages, and `tests/test_sign_off_text.py` (red before the rewording, green after). The measure is checked on the deltas, because the two living specs keep their old text until archive.

## 6. Measurements

| Success measure | Target | Measured | Verdict |
|---|---|---|---|
| Caught | 7 of 7 fail without, pass with a decision line (baseline 0 of 7) | 7 of 7; fixtures not known to the script | **PASS** |
| One sign-off rule | no DEC-1 file says the developer signs off or is asked to; the cited heading stays (baseline 21 matching lines) | Baseline 21 matching lines (DEC-1 files incl. living specs, at `b49c0145`). Now, over deltas, skill and template files and the five pages: 21 matching lines, none asks the developer to sign off. Each is a negation (R-0033 statements, "no scenario sign-off"), the retired CHK-68 row, the CHK-10 reference, the kept heading, or a Reason line naming the removed scenario. Text test passes | **PASS** on the deltas and files. Not yet true of the two living specs (old text until archive) |

Other results: `make validate` **green** (3,893 passed, 14 skipped, 22 xfailed); `make validate-spine` **green** (77 of 77); `openspec validate integrity-guard --strict` **green**.

## 7. Left open

- **Living specs** `epic-shape` and `epic-delivery` still say the developer signs off until the archive merges the deltas; archive is the next step after `accept`.
- Other live pages outside the five still use scenario sign-off wording, found while fixing: `docs/practice/ai-coding/dod-quality-gates.md:32`, `working-with-agents.md:14`, `:65`, `:73`. Not in scope of this EPIC's list; follow-up for #757.
- Other follow-ups (Major tester findings, a retirement date in the CHK-68 row) are in #757.
- Assumed: the baseline of 21 covers the DEC-1 files including the two living specs; it reproduces exactly at `b49c0145`.

## 8. Your answer

Reply `accept integrity-guard` or `reject integrity-guard: <what is wrong>`. Recommendation: accept; both success measures pass on the evidence above.
