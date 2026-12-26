# Decisions log: own-code-shipped-scripts

## Shaping and planning

2026-12-25 · round 1 · sent with seven questions; a notice of the run told the planner to decide it, and the planner waited · the task forbids shaping on assumed answers
2026-12-25 · DEC-1 to DEC-4 · decided as recommended · the owner answered round 1 "Accept all as recommended (Recommended)"
2026-12-25 · DEC-5 · scope and order written from the assumptions of round 1 · the owner let the listed assumptions stand
2026-12-25 · DEC-6 · four points that wait on earlier EPICs written as assumptions, to be measured again when the PLAN is derived · the coordinator's instruction with the answer
2026-12-25 · DEC-2 · 7 ports, the template's `ConfigResolverABC` left out · assumed, not asked: its implementations are written in scaffolded projects
2026-12-25 · question rounds · closed after one of the four that LARGE allows · round 1 left nothing for the owner to decide
2026-12-25 · EPIC readiness check · pass: kind, success measure with inputs, baseline and what must not be used, a demo the owner can see, no-gos, every key decision decided · `epic-planning`, step 5
2026-12-25 · PLAN · not derived · rule P-0017: derived once `own-code-repository-tools` is archived
2026-12-25 · PLAN · derived now, before `own-code-repository-tools` is archived, a departure from rule P-0017; delivery still starts only after that archive · owner decision, verbatim: "Start shaping them in parallel"; the coordinator's reading: derive the three PLANs now, in parallel, beside the PLAN of `own-code-gate`
2026-12-25 · DEC-6 · its four points and four more stay assumptions A-1 to A-8 of `design.md`, each with what falsifies it; task 1.1 confirms them at the start of delivery · the earlier EPICs are not delivered
2026-12-25 · DEC-3 · its assumption is false: the scaffold's `tests/mutate_changed.py` does not run on this layout; D-2 runs the tool under it, `fermut`, directly on a script · tried on `decide_action.py`, `evidence/baseline.md`; the decision itself stands
2026-12-25 · D-7 · `project-setup`'s 21 scripts other than the guard are three pull requests, smaller than DEC-4's one per skill; each stage is a pins pull request and a cleaning one, as DEC-3 asks, so up to 46 pull requests against DEC-4's "about 20" · 21 scripts in one review defeat DEC-4's reason
2026-12-25 · D-8 · a new feature file is written for this EPIC; the no-go on feature files is read as covering the existing ones · the planning method asks for the scenarios before the gate
2026-12-25 · spec deltas · none, written inline, `skip_specs: true` kept · the EPIC modifies no capability, so there is nothing for a subagent to write
2026-12-25 · attack · by `plan-attacker`, twelve counterexamples, each folded into the PLAN · `evidence/clarity-gate.md`
2026-12-25 · gate · run 1 by `gate-runner` 8.5/10, fail; gap check inline, 10 of 10 gaps closed, pass · `evidence/clarity-gate.md`
2026-12-25 · closing round · written to `inputs/closing-round.md`, eleven questions, not answered · the planner is a worker and cannot ask the owner
2026-12-25 · budget · proposal, design and tasks are about 45 KB, over the 32 KB recommended at LARGE · 25 stages for 63 files in 23 pull requests, and the assumptions table the owner asked for; the two recurring task forms are written once
2026-12-25 · siblings · `own-code-architecture` pushed a PLAN (its rows C-10 to C-25 name skill folders; no file of this PLAN is under them as a new path); the other two had pushed only proposals · read at the fetch before the gate
2026-12-25 · PLAN · held until `own-code-repository-tools` is archived, and derived again then; the closing round is not answered; the proposal is not re-shaped now · owner decision: it is two EPICs away, rests on eight assumptions about EPICs not yet built, and the lead's cross-check found six clashes with the earlier PLANs
2026-12-25 · parked form · `design.md`, `tasks.md` and `tests/features/own-code-shipped-scripts.feature` removed; commit 3155e8be holds them, gated at 8.5 then 10 of 10 gaps closed · the next planner reads them there; the feature file named tasks and tests that no longer exist
2026-12-25 · inputs · kept for the next derivation: `inputs/closing-round.md` (unanswered) and `inputs/held-plan-findings.md` (what corrected the shape, the counts, the six cross-check rows) · the cross-check report is a file outside the repository
2026-12-26 · re-shape · the EPIC is taken up again and re-shaped as a logged event; the `Parked:` line is removed · the coordinator's task of 2026-12-26; `develop` merged at f933a866, with `own-code-gate`, `own-code-architecture` and `own-code-scenario-count` archived and two stages of `own-code-repository-tools` merged
2026-12-26 · senior questions · already done: no, 60 of 70 files are still listed and no port has a suite; needed: the Ruff cleaning and the suites yes, the type check no; to extend: the method of `own-code-repository-tools` (D-3, D-4, D-5, D-9) and the decision line of `own-code-tests` D-2 · measured in `evidence/baseline.md`, never from the held PLAN's figures
2026-12-26 · DEC-1 · rewritten: the finish line is the gate's Ruff list alone; the strict type check of `skills/` and the count of functions over 50 lines are cut · the gate keeps no type list for `skills/` and its settings test forbids one; a type check would be some 50 separate runs with 1,100 to 1,800 errors, two to three times the Ruff work; `C901`, `PLR0912` and `PLR0915` already hold long functions
2026-12-26 · appetite · LARGE to MEDIUM, 13 pull requests · DEC-1's cut removes more than half of the measured work
2026-12-26 · DEC-3 · rewritten: a test of the present behaviour for each untested line that will change, as `own-code-repository-tools` D-4; the mutation run is kept for the five unattended scripts only; tests and cleaning share a pull request · RISK-5 of `inputs/qa.md` came true: the method proven on `tools/` is coverage, not mutation; this also ends the clash between DEC-3 and DEC-4 (46 pull requests against 20)
2026-12-26 · DEC-6 · rewritten: `Starts after:` is `own-code-gate`, archived, no longer `own-code-repository-tools` · with the type check cut the EPIC edits no file under `tools/`, no type settings and no existing test; the method it cites is merged; so rule P-0017 and step 5 of the planning method allow the PLAN now
2026-12-26 · Demo · its third part is the read-only comparison of the unattended scripts with the installed release (D-9), not a watched unattended run · a whole run needs a ready roadmap item, a paid session and a real merge; the answer of `inputs/qa.md` Q5.6 is changed under the owner's word of 2026-12-25
2026-12-26 · held finding 1 · `tests/test_config_resolver.py` created twice: gone · `own-code-repository-tools` named its file `tests/test_tools_config_resolver.py`, and this PLAN does not edit the scaffold's `config_resolver.py` (its `N802` stays), so it creates no such test
2026-12-26 · held finding 2 · the standard-library rule: INV-2 cites the gate's test for the guard and is checked by the lead's reading of added imports · no rule row of that content exists under `architecture/` at f933a866 (searched), so there is no `XC-1` to cite
2026-12-26 · held finding 3 · "a finding stays listed": cited from `own-code-repository-tools` D-9 and D-5; D-5 here adds only its own rows · that EPIC owns the rule
2026-12-26 · held finding 4 · the type settings and `tomllib`: gone with the type check (DEC-1); the lowest Python of a script is recorded by task 1.1 (A-4) and guards the annotation fixes (D-5) · the gate's Ruff targets 3.10
2026-12-26 · held finding 5 · the five unattended scripts are named in DEC-4 from the audit's "Not safe" list, not from the node of a component row · `own-code-architecture` gives that node to whole areas
2026-12-26 · held finding 6 · the template's line for `**/config_resolver.py` is named in D-5 as lasting; the baseline lifts only the debt keys · read in the root `ruff.toml`
2026-12-26 · spec deltas · none, `skip_specs: true` kept, written inline · no requirement of a living spec changes; the suites are tests of DEC-2, and the gate's requirements are read
2026-12-26 · D-8 · the scenarios are in the change's `features/` folder, not under `tests/features/` · as `own-code-tests`; most are shown by a command's output
2026-12-26 · budget · proposal, design and tasks are about 54 KB, over the 22 KB recommended at MEDIUM · 60 files at three per task give 42 tasks in the task skeleton; the shared steps are written once in the head of `tasks.md`
2026-12-26 · DEC-7, D-10 · one `assert listed` line of `tests/test_own_code_gate.py` is removed in task 13.2, the one exception to "no existing test changes" · the attack: the gate's probe test needs a listed file with `PLR2004`, and the EPIC removes them all
2026-12-26 · attack · by `plan-attacker`, 11 counterexamples, all folded into the PLAN · `evidence/clarity-gate.md`
2026-12-26 · gate · run 1 by `gate-runner` 8.2/10, fail, 8 gaps; the PLAN revised; inline gap check 8 of 8 closed, pass · no second scoring (rule R-0005); no scenario sign-off (rule R-0033)
2026-12-26 · INV-4 · narrowed to the 18 pairs of port and implementation D-6 names; its create path is `none` · gate gap 3; a test that finds new implementations is outside DEC-2
2026-12-26 · closing round · answered by recommendation under the owner's word of 2026-12-25 · `inputs/closing-round.md`, nine questions, each recommendation taken
2026-12-25 · impact · not run per task · the index was stale and D-3 keeps every imported name; task 1.1 runs it on the names shipped scripts import from each other

## Delivery decisions

D-11 is a delivery id; it follows `design.md`'s D-10.

2026-12-26 · A-3 · fails as written, task 1.1 stopped and reported to the lead; A-1, A-2, A-4 and A-5 hold · `fermut` 0.10.0 refuses a repeated `--tests` (exit 2, "cannot be used multiple times"), so D-3's command does not run on `check_test_integrity.py` with its three test files; on `stop-gate.py` with one test file it ran in 21 min 37 s and killed 188 of 522 mutants; `evidence/baseline.md`
2026-12-26 · D-11 · D-3 pin command for several test files: the first test file goes in `--tests`, each further one in `--pytest-arg`, and `--baseline-timeout 2400` is added, so the run is `fermut run --no-cache --no-history --no-coverage --no-fail --baseline-timeout 2400 --python .venv/bin/python <script> --tests <test file> [--pytest-arg <test file>] --json $TMPDIR/<script>.json`, then `rm -rf .fermut`; D-3's `[--tests <test file>]` is amended to this · the lead's decision by recommendation, no stop: a mechanical change of the command, the bet stands; tried on `check_test_integrity.py` with its three test files, the suite green in 214.5 s and 4 mutants killed in a run cut at `--max-time 60` (`evidence/baseline.md`); A-3 holds with the amended command. Not shown: a whole run of that script in 30 minutes (2,257 mutants). Undo: none needed
