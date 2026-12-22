# Decisions log: mutation-on-changed-code

## Shaping and planning

- 2026-12-20 · DEC-2 · pinned fermut 0.9.3 · the only tool that met all six criteria; irradiate mutates whole functions, mutmut fails criteria 1 and 4 (`evidence/spike-mutation-tool.md#result`)
- 2026-12-20 · D-1 · fermut runs through `uv run --with`, not in `pyproject.toml.tmpl`'s test group · DEC-10's reason applies to an alpha tool; pending the owner's closing answer
- 2026-12-20 · D-6 · `SUPPRESSIONS` gains `# fermut: ignore` · `integrity-guard` D-2 left the mutation marker to this EPIC; fermut ignores `# pragma: no mutate` (`evidence/spike-mutation-tool.md#marker`)
- 2026-12-20 · D-7 · SM-4's baseline is the merge base, not 4.4.0 · `contracts-in-code` and `test-setup-lanes` add brief lines first
- 2026-12-20 · D-2 · an own `tests/test_mutate_changed.py`, no import from `tests/changed.py` · `strict-typing` and `assurance-profile` edit those files
- cross-check 2026-12-20: 6 clashes; fixed in D-6, D-7, D-2 anti-patterns, INV-1 to INV-5 (Kind, Home), S-3, `tests/test_mutate_changed.py`
- 2026-12-20 · closing round · answered, all recommendations accepted (owner 2026-12-20: accept all)
- 2026-12-21 · parked · deferred until the owner names a Critical-tier project to pilot it; nothing moved to another EPIC and the gated PLAN stays · the owner's decision of 2026-12-21, "I agree with your recommendations go on", on the recommendation "Defer `mutation-on-changed-code` until a Critical-tier project exists". At resume: check the pinned mutation tool is still current, re-gate, and decide whether the symbolic run, the runtime type check and the paid scenario (2.6, 2.7) are cut.
- 2026-12-22 · PLAN revised · needs a new gate run; the EPIC stays deferred · the owner's refresh of the deferred EPICs (`inputs/portfolio-review-2026-12-22.md`)
- 2026-12-22 · SM-1 · the fixture's test asserts only the result's type, was assertion-free · `mfy-test-without-assert` (`rules-to-checks`, archived) now blocks the old fixture
- 2026-12-22 · DEC-2 · fermut stays 0.9.3, re-checked at resume (task 1.1) · 0.10.0 came out on 2026-12-21; both give the same 13 survivors (`evidence/spike-mutation-tool.md#re-run-2026-12-22`)
- 2026-12-22 · DEC-7 · no contracted function is one report line; the keep-or-cut choice is named · `design-by-contract` puts icontract on ports and services, not on the domain
- 2026-12-22 · DEC-10 · all three tools through `uv run --with`, was a pin in `pyproject.toml.tmpl` · the closing round accepted D-1
- 2026-12-22 · DEC-12 · adds a feature file · `AGENTS.md`: a behavioural agent change ships a Gherkin scenario
- 2026-12-22 · D-2 · reuses `PACKAGE` and `_git` of `tests/changed.py`, passes the `gate` profile, prints a multi-line mutant on one line · `strict-typing` is archived, so nothing blocks the import; the default profile is random; the re-run showed line breaks in `original`
- 2026-12-22 · D-4 · rows past the report's cap go to a file; the base of a MEDIUM is named · `guardrails` caps a subagent report at 40 lines
- 2026-12-22 · D-7 · left the design · SM-4 now states the merge base itself
- 2026-12-22 · RISK-1 · left the risk table · closed by the spike: a tool fits
- 2026-12-22 · RISK-5 · few contracted domain functions added, likely H · as DEC-7
- 2026-12-22 · tasks · 1.1 is the pin re-check; the pins (1.2), the targets (1.6, 1.7) and the marker (1.8) are own tasks; the riskiest is 1.3 · at most three files and one behaviour per task; 1.7 can be cut whole
- 2026-12-22 · plan attack and gate · A1 to A10 and G1 to G9 checked against the files and by runs; all fixed, none rejected; A10 and G3 fell away with CrossHair (`evidence/clarity-gate.md`)
- 2026-12-22 · DEC-7 · the CrossHair step is cut: target, brief text, spec scenarios, RISK-5; assumed on the lead's recommendation of 2026-12-22, the owner not asked · few domain functions carry icontract contracts, and no success measure needs the step. To undo: the text (DEC-7, D-3, D-4, task 1.5, the second `epic-delivery` requirement) is at commit `deec899a`; the pin and command are in `evidence/spike-mutation-tool.md#invocations`
- 2026-12-22 · SM-1 · the fixture gains a function whose test kills its mutants · attack A1: printing every mutant would have passed
- 2026-12-22 · D-2 · takes a head and stops when the source differs from it; `--no-fail`; one failure line on stderr, exit 2; a count line on every run · attack A3, A6; gate G2, G4; a run where all mutants timed out scored 100 (`evidence/spike-mutation-tool.md#run-with-a-kill`)
- 2026-12-22 · M-6, M-10 · run the real make targets through `uv`; skipped in CI, which has no `uv`, so tasks 1.6 and 1.7 ask for a run that is not skipped · attack A2
- 2026-12-22 · D-4 · carries the moment and the `D-n`; the lead reads the rows file, in `.gates/` · attack A4, A5; gate G5, G6
- 2026-12-22 · DEC-8 · the target, its brief line and its test are all in 1.7 · attack A9: one cut removes the step
- 2026-12-22 · D-2, D-3, D-4, M-5, M-13, S-3, tasks 1.1, 2.7 · the nine gaps of the second independent read closed; the fixture's files are in `inputs/fixture.md`; the brief lines have a limit of 200 characters (assumed) · `evidence/clarity-gate.md`
- 2026-12-22 · RISK-7 · left the risk table · the proposal's rabbit-hole on shared files says the same
- 2026-12-22 · task 1.1 · checks every DEC-2 criterion and may raise D-1's pin · attack A7

## Delivery decisions
2026-12-22 · stage 1 · D-8 · review under the floor: design 1 medium and 3 low, correctness 1 medium and 2 low, tester none Critical; none fixed, listed in https://github.com/meaningfy-ws/skillery/issues/844 · undo: fix them from the issue in a later change
2026-12-22 · stage 1 · D-9 · beartype (1.7, M-10, DEC-8) is kept as built, on the lead's recommendation under the owner's "accept all" of 2026-12-20; no other task depends on it · undo: drop the target, pin, brief line, M-10 and its spec requirement
2026-12-22 · stage 1 · D-10 · the PR body states `suppressions: 8`, the integrity guard's count: all eight are mentions of marker names (spike note, tasks.md, the SUPPRESSIONS tuple, one test string) and none suppresses a check; the validate workflow is disabled, so the merge rests on the local full gates at a73e9bbb (merge-on: local-gates) · undo: none
2026-12-22 · stage 2 · D-11 · review (correctness, design) found no Critical; two warnings (feature line 116 names only the beartype test; `team-and-briefs.md:169` lacks "not clean") rejected under the floor and added to issue #844; the checker passed with 0 findings; the builder's extra sentence on incomplete reports sits outside D-4's counted lines and is kept · undo: fix them from the issue in a later change
2026-12-22 · stage 3 · D-12 · the owner kept the scenario (item 172, 2026-12-22), so 2.6 and 2.7 are built · undo: delete `tests/scenarios/meaningfy-building/epic-delivery/tester-survivor-rows/`
2026-12-22 · stage 3 · D-13 · the scenario's input is the scaffolded skeleton trimmed to what `make mutate-changed` needs, with the base files; the head is `task.patch`, which the session commits, because the runner makes one commit and BASE..HEAD needs two; `uv.lock` is force-added so that `make install` runs; 13 survivors and 5 killed reproduced from this input · undo: ship the full skeleton, or teach the runner a second commit
2026-12-22 · stage 3 · D-14 · no paid run is made: tasks 2.6 and 2.7 ask for none and the change has no approval row, which the runner requires; the scenario loads and its score is checked on sample reports only · undo: the owner approves a run
2026-12-22 · stage 3 · D-15 · gate config changed, on purpose: `tests/conftest.py` excludes the scenario input from this repository's pytest run, whose `tests` package it would shadow; `tests/scenarios/meaningfy-building/epic-delivery/tester-survivor-rows/input/pytest.ini` and `tests/scenarios/meaningfy-building/epic-delivery/tester-survivor-rows/input/tests/conftest.py` are the scaffold's own files in the scenario's project and gate nothing here · undo: with D-12
2026-12-22 · stage 3 · D-16 · accepted (correctness and design, Critical): the scenario input declared no appetite, so a correct lead could skip the mutation run; it now declares LARGE. Rejected under the floor, added to issue #844: a `.gates` file without rows hides the report; numbered rows are not read; a placeholder passes as a reason; a non-UTF-8 report ends in a traceback · undo: fix them from the issue in a later change
2026-12-22 · stage 3 · D-17 · PR #846 merges on the local full gates with `gh pr merge --admin`, CI not waited for (rule P-0009, merge-on: local-gates), overriding "merge only on green CI" (#415) · undo: revert the merge commit
2026-12-22 · docs stage · D-18 · docs are owed, small: `dependencies.yaml` gets rows for fermut and beartype, and `docs/environment/external-dependencies.md` is regenerated from it; no other page; taken by recommendation · undo: drop the two rows and run `make skill-inventory`
2026-12-22 · docs stage · D-19 · PR #851 merges on the local full gates with `gh pr merge --admin`, CI not waited for (rule P-0009, merge-on: local-gates), overriding "merge only on green CI" (#415) · undo: revert the merge commit
