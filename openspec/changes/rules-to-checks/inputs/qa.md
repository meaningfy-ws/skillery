# Q&A record: `rules-to-checks`

Secondary record, never groomed. The EPIC (`proposal.md`) is the primary truth.

Shaped on 2026-12-19 by a planner subagent that cannot ask the owner. Answers marked **owner** come
from the owner's decisions of 2026-12-19 in the shared brief of the initiative. Answers marked
**adopted** are the planner's recommendation, drafted from the seed's "Done when" column and the
repository, returned as one round and adopted by the lead for the owner, 2026-12-19 (brief, round 2
decisions 10 to 16). Inputs marked **open input** are the owner's to give; none is invented.

## Inputs read

- `inputs/seeds/handover.md` (the seed, verbatim): WP 8, gaps G8 and G9, the literature rows
  "Humble object" (Martin) and "Blame" (Meyer, the Semgrep ban), the three rules of *Deterministic
  checks first*.
- The shared brief of the initiative (owner decisions 1 to 9, round 2 decisions 10 to 16, economy
  rules 1 to 5, file owners, no-gos).
- `quality/README.md`, `docs/development/quality.md`, all eight rules under `quality/semgrep/` and
  their fixtures, `quality/semgrep/external.json`.
- `skills/cosmic-python/references/principles-and-anti-patterns.md`,
  `skills/cosmic-python/references/testing-checklist.md`, `skills/meaningfy-code-review/SKILL.md`.
- Scaffold templates: `Makefile.tmpl` (`check-semgrep`, `lint`, `CHECKS`), `ruff.toml.tmpl`,
  `dot-importlinter.tmpl`, `dot-semgrepignore`, `tests/feature/test_example.py`.
- Living specs `code-principles-governance` (*Every catalogued rule names its checker*),
  `pr-review-modes` (*The default review is two grouped runs*, *A lens skips what a static check
  enforces*), `quality-checks`; `tests/test_quality.py` (the "Checked by" parser, the message
  form, the cross-check).
- The proposals of `contracts-in-code` and `port-contract-tests`: both leave `CC-LSP`'s cell to
  this EPIC.

## Facts established by reading (no question needed)

- **Testing checklist:** 22 rules, 18 "review only" (all but 3, 7, 11, 12). The seed's 18 holds.
- **Catalogue:** 40 entries (6 `PR-`, 10 `BP-`, 14 `AP-`, 10 `CC-`), 24 "review only" by the
  literal value, 10 more "partial". The seed's 24 holds; counted with
  `grep -E '^\| \`(PR|BP|AP|CC)-' … | grep -c '| review only'` on 4.4.0.
- **Semgrep today:** five rules in `rules/` and one in `suppressions/` gate; two in `report-only/`
  (`mfy-dict-as-model`, `mfy-free-string-key`). Neither report-only rule has an end date anywhere.
- **House style:** id `mfy-<shape>`; one `.yaml` and one `.py` fixture of the same name; the
  fixture holds at least one `# ruleid:` and one `# ok:` line; the message cites its owner as
  `cosmic-python:<ID>` or `cosmic-python:testing-checklist#<n>` (the only forms
  `tests/test_quality.py` accepts) and ends with the fix in one sentence; `paths.include` names
  the layer folders and the fixture's own file name.
- **Rollout rule today** (`docs/development/quality.md`, step 1): a new rule starts in
  `report-only/` and moves to `rules/` by a PR the owner approves, after its findings on one real
  project were read.
- **The scaffold's domain layer is `domain/`**; the catalogue and the seed say `models/`.
- **The skip list** (`meaningfy-code-review`, procedure step 1) drops only an entry whose check
  passed in the gate report. A report-only rule never fails, so it removes nothing from a
  reviewer's reading.
- **Lens regions:** `pr-review-modes` requires that "together the regions cover the catalogue";
  the `design` region names `BP-STRICT-BASE-MODEL`, `BP-INJECT-ADAPTERS`, `CC-DIP`,
  `AP-IO-IN-MODELS` and `AP-LOGIC-IN-EDGES` by id.
- **Sizes at 4.4.0:** `meaningfy-code-review/SKILL.md` 10 435 bytes, the catalogue 11 271, the
  checklist 6 502. `cosmic-python` has 26 bytes of prose budget left (brief, decision 10).

## Q: Which failure case does the EPIC answer?
- Asked because: failure-first (`AGENTS.md`).
- Answer (**owner**, brief decision 7): the seed's gap table; this EPIC cites G8 and G9.
- → DEC-1

## Q: What is in scope?
- Asked because: the literature table assigns two more ideas to WP 8.
- Answer (**owner**, brief, EPIC 7 row): the eight promotions of the WP 8 table, the lower
  complexity ceiling for edges (Martin, *Humble object*), the Semgrep ban on catching a contract
  violation (Meyer, *Blame*), and the "Checked by" cells.
- → DEC-2

## Q: What is the baseline, and what may not be used to reach the target?
- Asked because: the lead could not confirm 24 of 40; a count can be reached by relabelling.
- Answer (**adopted**): baseline 18 of 22 and 24 of 40 at 4.4.0; the target is the seed's (at most
  14 and at most 20) on those same 22 rules and 40 entries. No other EPIC adds a `cosmic-python`
  catalogue row (owner decision 10), so the sets do not grow. Not allowed: a report-only rule, a
  partial cell that does not name what stays reviewed, deleting or merging a rule or entry, a cell
  with no rule file and fixture.
- → DEC-3, DEC-4

## Q: What counts as "the reviewer text" a promotion deletes (economy rule 3)?
- Asked because: the catalogue's new cell may be longer than "review only, because …", and the
  lens regions must cover the catalogue by spec.
- Answer (**adopted**, owner decision 15): the "review only, because …" reason goes, and an id
  that a gating check fully enforces leaves the lens region's enumeration; `pr-review-modes` says
  the regions cover what no check fully enforces.
- → DEC-5

## Q: Where do the rules look for the domain layer?
- Asked because: scaffold `domain/`, catalogue `models/`.
- Answer (**adopted**): both, `**/domain/**` and `**/models/**`.
- → DEC-6

## Q: Do new rules gate when the EPIC closes, or stay report-only?
- Asked because: the repository's rollout rule starts every rule report-only; the skip list
  ignores report-only rules; economy rule 3 needs gating rules.
- Answer (**adopted**, owner decision 15): each rule runs report-only on one real project inside
  the EPIC, its findings are read, and it moves to `rules/` in the same EPIC with the owner's
  approval in the PR. A rule that cannot gate stays report-only with an end date and does not
  count towards the target. The real project is an **open input**.
- → DEC-7

## Q: How is "a report-only rule has an end date" applied?
- Asked because: seed rule; no end date exists today; `external.json` sources are report-only too.
- Answer (**adopted**, owner decision 15): every Meaningfy rule in `report-only/`, the two
  existing ones included, carries an end date in its `metadata`; `make validate` fails a rule with
  no date or a date passed. External sources keep their owner approval and get no date. The dates
  of the two existing rules are **open inputs**.
- → DEC-8

## Q: What ceiling and mechanism for the humble-object proxy?
- Asked because: the seed names "a lower complexity ceiling … as a second Ruff pass", no number.
- Answer (**adopted**, owner decision 15): a second Ruff pass in the template's `lint` target,
  `C901` only, on `entrypoints/` and `adapters/`, ceiling 5 against 10 elsewhere.
- → DEC-9

## Q: Which entry does the ban on catching a contract violation cite?
- Asked because: the ban needs icontract and an id; no new id is minted here.
- Answer (**owner**, decision 10, and **adopted**): `AP-CONTRACT-WEAKENED`, an entry of the
  `design-by-contract` skill that `contracts-in-code` creates (lead ruling, 2026-12-19), not of
  the `cosmic-python` catalogue. Applies
  outside `tests/`; `pytest.raises` on a violation stays allowed. The message form and the
  cross-check of `tests/test_quality.py` accept that skill's ids, unless `contracts-in-code`
  already made them do so.
- → DEC-10

## Q: What counts as "asserting something" for rule 17?
- Asked because: Semgrep cannot see inside helpers or know that a called function carries a
  contract (the seed's "contract call").
- Answer (**adopted**): an `assert`, `pytest.raises` or `pytest.warns`, a call whose name starts
  with `assert_` (helpers and mock methods), and Schemathesis `call_and_validate`. A test whose
  oracle is a runtime contract says so with a suppression and its reason.
- → DEC-11

## Q: Is rule 14 checked by Semgrep, by the integrity guard, or both?
- Asked because: the seed names both; `integrity-guard` lands first.
- Answer (**owner**, decision 16): Semgrep across the tree; the guard keeps its own clause and is
  not edited here.
- → DEC-12

## Q: How is rule 15 (a feature test names its scenario) checked?
- Asked because: pytest-bdd may already report unbound scenarios.
- Answer (**adopted**): the PLAN's first task checks whether pytest-bdd 8.1 reports an unbound
  scenario in one line per finding; if so the check is a make target over it, else a standard-
  library script under `project-setup/assets/templates/quality/`, in the style of
  `check_contracts.py`.
- → DEC-13

## Q: How far does the G9 fix go?
- Asked because: G9 is a denylist; an unlisted third-party client still passes.
- Answer (**adopted**): the Semgrep rule of the seed (builtin `open`, `socket`, `subprocess`,
  `pathlib` I/O methods in the domain layer); standard-library modules join `domain-no-io` only if
  a spike shows import-linter sees them. A third-party allowlist stays out; G9 is narrowed.
- → DEC-14

## Q: Who writes the "Checked by" cells of checks other EPICs land?
- Asked because: the brief gives EPIC 7 the cells; `contracts-in-code` and `port-contract-tests`
  land the two halves of `CC-LSP`, and `port-contract-tests` checks rule 5.
- Answer (**owner**, decision 16): the EPIC that lands a check writes its cell. Rule 5 is
  `port-contract-tests`'. `CC-LSP` has no single landing EPIC and both sibling proposals leave its
  cell here, so this EPIC writes it. This EPIC counts all cells at its close.
- → DEC-15

## Q: Is the `CHK-151` row of `test-strategy` updated?
- Asked because: it lists today's Semgrep shapes.
- Answer (**owner**, decision 12): no edit; the stale list is an accepted risk.
- → DEC-16, RISK-7

## Q: Where does the text of a promoted rule go, and what may `cosmic-python` grow?
- Asked because: `cosmic-python` has 26 bytes of budget left.
- Answer (**owner**, decisions 10 and 11): the rule's text moves into the check (the Semgrep
  message, the script's output); edits to `cosmic-python` delete at least as many bytes as they
  add; the PLAN states the byte sum.
- → DEC-19, RISK-8

## Q: How is the EPIC proven?
- Answer (**owner**, decision 13): pytest on fixtures, each rule with a failing and a passing case;
  no paid run.
- → DEC-20

## Q: Does removing fully checked ids from a lens region need a paid scenario run?
- Asked because: owner decision 13 plans paid runs for the two lens regions.
- Answer (**adopted** by the lead for the owner, 2026-12-19): no; nothing new is asked of the
  reviewer.
- → DEC-22

## Q: How do this EPIC's spec deltas relate to `contracts-in-code`'s?
- Asked because: both modify `code-principles-governance` and `pr-review-modes`.
- Answer (lead ruling, 2026-12-19): build on the two-owner catalogue (`cosmic-python`,
  `design-by-contract`) that `contracts-in-code` introduces; contradict none of its requirements.
- → DEC-21

## Q: How is the token figure measured (economy rule 4)?
- Asked because: EPICs 1 and 7 name the before-and-after figure.
- Answer (**owner**, economy rule 4; method **adopted**): `strict-typing`'s `session-retrospective`
  baseline is the before; the after is the same measure on one real EPIC delivered after this one
  closes. Reported, not gated. The archived EPIC for the baseline is `strict-typing`'s **open
  input**.
- → DEC-17

## Q: What must the EPIC prove? (test-scenario interview, drafted from "Done when")
- Answer (**adopted**):
  1. Each new rule has a fixture with at least one `# ruleid:` and one `# ok:` line, and
     `semgrep --test` passes.
  2. Near misses pass: `loader = loader or PackageLoader()` in a service; `pytest.raises` on a
     contract violation in a test; a `skipif` for a missing tool; a class in `commons/` that
     inherits `BaseModel`; `Path` built but not read in the domain.
  3. A test with no assertion fails `make check-semgrep` with one line naming rule 17.
  4. A `.feature` scenario no test binds fails `make check-features` with one line.
  5. A branchy function in `adapters/` at complexity 6 fails the edge pass and passes the root one.
  6. A freshly scaffolded skeleton passes `make check-all` with every new rule on.
  7. The review-only share is at most 14 of 22 and at most 20 of 40, counted as in DEC-3.
  8. `meaningfy-code-review/SKILL.md` ends smaller, and `cosmic-python`'s two reference files
     together end no larger, than at the EPIC's start.
  9. A report-only Meaningfy rule with no end date, or one passed, fails `make validate`.

## Q: Which facts must stay true? (invariants)
- Answer (**adopted**):
  - **Every rule is cited and every cited rule exists.** Holds: `mfy-test-without-assert` exists
    and rule 17 names it. Breaks: rule 17 names it and no file defines it. (Already enforced by
    `tests/test_quality.py`; the EPIC keeps it green.)
  - **The review-only set of the 4.4.0 rules and entries only shrinks.** Holds: rule 17 moves to
    Semgrep. Breaks: a cell edit turns `BP-COVERAGE-PER-LAYER` into "review only".
  - **A partial cell names what stays reviewed.** Holds: "Semgrep `x` (partial: factories and
    scopes are reviewed)". Breaks: "Semgrep `x` (partial)".
  - **The scaffold is clean under every gating rule.** Holds: a new skeleton passes
    `check-semgrep`. Breaks: the example feature test trips rule 17.

## Q: What could go wrong around the EPIC? (risk interview)
- Answer (**adopted**): false positives breed reasoned suppressions; Semgrep misses import styles
  it cannot resolve; the lower edge ceiling floods an existing repository; the end date turns
  `make validate` red with no change; `contracts-in-code` renames the id the ban cites; the scope
  sits at the upper edge of MEDIUM; `CHK-151` goes stale; the `cosmic-python` edits outgrow the
  budget. Recorded as RISK-1 to RISK-8 in `proposal.md`.
