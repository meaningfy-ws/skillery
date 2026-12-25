# Closing decision round: own-code-shipped-scripts (never answered; the PLAN is held)

Secondary input for the next derivation. The owner held the PLAN on 2026-12-25 and did not answer
this round. Its ids `D-n`, `A-n`, `RISK-6` to `RISK-9` and its task numbers are those of the held
PLAN, which commit 3155e8be keeps (`design.md`, `tasks.md`). The round as it was written: The gate passed (run 1,
8.5, then 10 of 10 gaps closed), so no gap is open. The repository names its merge policy (rule
P-0009). The PLAN adds no library: `fermut` is already pinned in `requirements-quality.txt`, and
`uv` already runs the tools. The PLAN was derived before the three earlier EPICs are delivered, so
task 1.1 confirms eight assumptions first (`design.md`, A-1 to A-8).

## Q1: Is the pin `fermut`, run directly on each script?

- Asked because: DEC-3 assumed the scaffold's `tests/mutate_changed.py` runs here. It does not: it
  mutates a package's layers against `tests/unit/`. The tool under it runs on a script directly
  (tried: `decide_action.py`, 177 mutants, 11 seconds, 36 survivors) (D-2).
- A (recommended): `fermut` directly, with the script's own test files.
- B: change `mutate_changed.py` so that it runs on this layout too.
- Why A: B changes what a shipped tool does, which the no-gos forbid.

## Q2: Are a stage's characterising tests merged in their own pull request first?

- Asked because: DEC-3 says the tests are merged before the cleaning; DEC-4 counted about 20 pull
  requests. Both together give up to 46: 21 stages of two, and four of one (D-7).
- A (recommended): two pull requests per stage, as DEC-3 says.
- B: one pull request per stage, the tests as its first commit. This rewrites DEC-3's "So".
- Why A: a reverted cleaning leaves its pins in place, and the pins pull request is small.

## Q3: What happens to a finding that cannot be fixed without changing behaviour?

- Asked because: findings of four rules may ask for a behaviour change: reading the
  environment in a single-file script (`TID251`, 20), a hook's last `except` (`BLE001`, 7), an
  exception class whose name is printed (`N818`, in 8 scripts), two method names scaffolded projects
  call (`N802`). The success measure says 0 files on the Ruff list and forbids an entry left (D-5,
  RISK-7).
- A (recommended): the finding is held: code and entry stay for that rule, each a row for you. You
  decide the rows at the close; the measure then reads "0, but the held rows".
- B: the gate's settings exempt these rules for single-file scripts; that is a change of
  `own-code-gate`.
- C: fix them and accept the changed behaviour.
- Why A: unchanged behaviour is the EPIC's first promise, and the real rows are known only after the
  gate is delivered.

## Q4: Do the helpers of stages 2 to 9 get strict types too?

- Asked because: strict typing is about twice the Ruff work (1,148 errors against 601 findings), and
  the EPIC's cut line is those helpers (RISK-9).
- A (recommended): yes, all 63 files leave both lists.
- B: the helpers leave the Ruff list only and stay on the type list.
- Why A: 436 of the errors are calls to an unannotated function and go with the annotation; the
  helpers are 14 small files.

## Q5: Are the two hook scripts cleaned?

- Asked because: `stop-gate.py` and `stage-feed.py` are Python under `skills/`, so DEC-1 covers
  them, and the no-gos say "no change to a hook".
- A (recommended): cleaned, both in stage 21, with unchanged behaviour; the no-go is read as "no
  hook's behaviour or wiring changes".
- B: both stay on the lists, and the measure reads "0, but two hook scripts".
- Why A: they are 2 of the 63 files and have their own tests.

## Q6: Is `project-setup` cut into four stages?

- Asked because: DEC-4 gives one pull request per skill and the guard alone; `project-setup` has 22
  scripts (D-7).
- A (recommended): records checks, other checks, templates, and the guard alone.
- B: one stage for the 21, and the guard alone.
- Why A: 21 scripts in one review defeat DEC-4's own reason.

## Q7: Do the eight interfaces get contract rows in the architecture records here?

- Asked because: `own-code-architecture`'s no-gos leave those rows to this EPIC, and this EPIC's
  proposal writes none.
- A (recommended): not here; named as a follow-up at the close.
- B: added to this EPIC, which is a re-shape.
- Why A: the suites of DEC-2 hold the contracts; rows are a records change outside this shape.

## Q8: Does the new feature file stay?

- Asked because: the no-gos say no change to a feature file, and the planning method asks for the
  scenarios before the gate (D-8).
- A (recommended): `tests/features/own-code-shipped-scripts.feature` stays, as a document with no
  step definition; the no-go covers the existing files.
- B: the scenarios move into `design.md` and the file is not added.
- Why A: it is where every other EPIC's scenarios are.

## Q9: What do you give the unattended demo?

- Asked because: the installed release runs the lead, not the cleaned scripts, so task 25.2 stages
  the closing commit and needs three things from you: a scratch repository, a test item in it, and
  your headless command, loading its plugins from the staged folder.
- A (recommended): you name the three at the close and run the start script once.
- B: the demo runs only the precheck and the claim from the staged folder, with no session.
- Why A: it is the demo the EPIC promises; B leaves the hand-over check and the hooks unseen.

## Q10: Which risks do you accept?

| Risk | Recommended |
|---|---|
| RISK-1 a cleaned unattended script merges, claims or stops wrongly | accept; pinned first, alone in its stage, changed last, and the demo of Q9 |
| RISK-2 scaffolded projects see each changed check as different at upgrade | accept; the changelog names the files |
| RISK-3 another open EPIC edits the same script | accept; that script waits and stays listed |
| RISK-4 a fix uses what a script's lowest Python lacks | accept; each script is started at that version after its cleaning |
| RISK-5 the method of `own-code-repository-tools` differs from what is assumed | accept; tasks 1.1 and 1.2 stop the EPIC if so |
| RISK-6 a builder waives a survivor that can be observed | accept; each waiver is a row the reviewer reads |
| RISK-7 held findings keep files on the Ruff list | decided by Q3 |
| RISK-8 this PLAN is older than the code it plans | accept; task 1.1 confirms eight assumptions first |
| RISK-9 strict typing outgrows LARGE | decided by Q4 |

## Q11: Is the size of the PLAN accepted?

- Asked because: proposal, design and tasks are about 45 KB, and LARGE recommends 32 KB.
- A (recommended): accept; the excess is 25 stages for 63 files and the assumptions table.
- B: cut the per-file task lines and let the builder derive each stage's files from the lists.
- Why A: B moves the pairing of script and test file into delivery, where nobody is asked.
