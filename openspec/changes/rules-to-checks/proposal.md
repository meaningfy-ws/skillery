# EPIC: Promote review-only rules to deterministic checks

**Parents:** seed `inputs/seeds/handover.md` (WP 8; gaps G8, G9; literature rows *Humble object*, *Blame*); living specs `code-principles-governance`, `pr-review-modes`, `quality-checks`; answers `inputs/qa.md`
**Starts after:** `contracts-in-code` archived; `port-contract-tests` archived

## Why

Most of the toolkit's coding rules are enforced only by a reviewer reading the diff (G8): 18 of
the 22 testing-checklist rules and 24 of the 40 catalogue entries say "review only" (counted on
4.4.0, `inputs/qa.md`). What the reviewer misses gets through, and the rest costs reviewer tokens
on every stage. The domain layer's I/O ban is a denylist of twelve libraries (G9), so `open()`, a
socket or a subprocess call passes. Eight of these rules have a shape a script can decide. Now,
because `contracts-in-code` and `port-contract-tests` give the last two of them (`CC-LSP`, the
contract-violation ban) the checks they need, and the reviewer skip list already drops whatever a
passed check enforces.

## Appetite

**MEDIUM**, at its upper edge. One capability, the shared checks of `quality/`, grows by seven
Semgrep rules, one Ruff pass and one binding check, each with a fixture; three prose files shrink.
No new skill, agent, lens or tool.

## Kind

development

## Success measures

1. **Review-only share.** Inputs: the "Checked by" values of the 22 checklist rules and the 40
   catalogue entries of `cosmic-python`. Baseline: 18 of 22, 24 of 40 (4.4.0). Target: at most 14
   and at most 20; expected 14 and 19. Not to be used: a report-only rule, a partial cell that
   does not name what stays reviewed, deleting or merging a rule or entry, a cell without a rule
   file and fixture (DEC-3, DEC-4).
2. **Reviewer text and the prose budget.** Inputs: the byte sizes, when this EPIC starts, of
   `meaningfy-code-review/SKILL.md` and of `cosmic-python`'s two reference files. Target: the
   first ends smaller; the two `cosmic-python` files together end no larger, since that skill has
   26 bytes of budget left (owner decision 10). The PLAN states the byte sum per file. Not to be
   used: moving text to another prose file (DEC-5, DEC-19).
3. **Tokens per stage** (economy rule 4). Inputs: `session-retrospective` on one real EPIC.
   Baseline: `strict-typing`'s figure. Reported, never gated (DEC-17).

## Solution outline

1. **Each rule of the WP 8 table gets its check** (DEC-2), in the house style of `quality/`
   (fixture first, `mfy-` id, message citing its owner and carrying the rule's text, DEC-19):

   | Rule | Check |
   |---|---|
   | Testing rule 17, every test asserts | Semgrep `mfy-test-without-assert` (DEC-11) |
   | Testing rule 6, no `model_copy(update=…)` | Semgrep `mfy-model-copy-update`, in tests |
   | Testing rule 14, a skip carries an issue link | Semgrep `mfy-skip-without-issue` (DEC-12) |
   | Testing rule 15, a feature test names its scenario | make `check-features` (DEC-13) |
   | `BP-STRICT-BASE-MODEL` | Semgrep `mfy-model-not-on-strict-base` |
   | `BP-INJECT-ADAPTERS`, `CC-DIP` | Semgrep `mfy-adapter-built-in-service` |
   | `AP-IO-IN-MODELS` beyond the twelve | Semgrep `mfy-io-in-domain` (DEC-14) |
   | `CC-LSP` | the cell cites `contracts-in-code`'s and `port-contract-tests`' checks (DEC-15) |

2. **Two ideas from the literature ride along.** A second Ruff pass with a lower complexity ceiling
   on `entrypoints/` and `adapters/`, a proxy for `AP-LOGIC-IN-EDGES` (DEC-9). Semgrep
   `mfy-contract-violation-caught` bans catching a contract violation outside tests (DEC-10).
3. **Each rule is proven on a real project, then gates** (DEC-7). A rule that cannot gate by the
   close stays report-only with an end date; every Meaningfy report-only rule gets one (DEC-8).
4. **The reviewer reads less** (DEC-5). Each promoted cell loses its "review only, because …"
   reason; an id a gating check fully enforces leaves the lens regions.

**Reading, per role** (economy rule 5): the builder reads nothing new, and a failing rule costs
one line; the reviewer reads fewer review-only entries and a shorter `design` region; the checker
and the lead read nothing new.

## Key decisions

- **DEC-1** The failure case is the seed's G8 and G9 (owner, brief decision 7). Because:
  failure-first. So: the change's tests start from one breaking fixture per gap.
- **DEC-2** Scope is the eight WP 8 promotions, the edge complexity pass and the contract-violation
  ban. Because: the owner's EPIC table. So: no other rule is promoted here. Not: the remaining
  review-only entries, which need judgement.
- **DEC-3** Baseline 18 of 22 and 24 of 40, counted on 4.4.0 (method in `inputs/qa.md`), recounted
  on the same sets when this EPIC starts. No other EPIC adds a `cosmic-python` catalogue row (owner
  decision 10), so the sets stay 22 and 40.
- **DEC-4** A promotion is a rule file, its fixture (a `# ruleid:` and a `# ok:` line), the cell
  naming the check, and the reason deleted. A partial cell names what stays reviewed. Because: a
  relabelled cell proves nothing. So: `tests/test_quality.py`'s cross-check stays green.
- **DEC-5** An id a gating check fully enforces leaves the region lists of
  `meaningfy-code-review`, and `pr-review-modes` says the regions cover the catalogue entries no
  check fully enforces (owner decision 15). Because: the skip list alone deletes no text. So:
  `meaningfy-code-review/SKILL.md` ends smaller. Not: also dropping partially checked ids.
- **DEC-6** Rules for the domain layer match `**/domain/**` and `**/models/**`. Because: the
  scaffold says `domain/`, the catalogue `models/`.
- **DEC-7** Rollout: each new rule runs report-only on one real project inside the EPIC, its
  findings are read, and it moves to `rules/` in the same EPIC with the owner's approval in the PR
  (owner decision 15). The project is an **open input** the owner names before the trial task.
  Because: `docs/development/quality.md` requires the read, and only a gating rule leaves the skip
  list. So: only gating rules count in measure 1.
- **DEC-8** Every Meaningfy rule in `report-only/`, the two existing ones included, carries an end
  date in its `metadata`; `make validate` fails a rule with no date or a date passed (owner
  decision 15). External sources keep their owner approval and get none. The two existing rules'
  dates are **open inputs** from the owner; none is invented. Because: the seed's rule "by that
  date it gates or it is removed".
- **DEC-9** The humble-object proxy is a second Ruff pass, `C901` only, in the template's `lint`
  target, on `entrypoints/` and `adapters/`, ceiling 5 against the root's 10 (owner decision 15).
  Because: Ruff has no per-folder ceiling in one config. So: `AP-LOGIC-IN-EDGES`'s cell is partial,
  placement still reviewed.
- **DEC-10** `mfy-contract-violation-caught` applies outside `tests/` and cites
  `design-by-contract:AP-CONTRACT-WEAKENED` (owner decision 10). Because: a caught violation hides
  the blame (Meyer); no id is minted here. So: the message form of `tests/test_quality.py` accepts
  `design-by-contract:<ID>` (the cross-check already reads that skill, `contracts-in-code` DEC-4),
  and this EPIC adds the rule to that entry's "Checked by" cell as partial (owner decision 16).
- **DEC-21** Overlap with `contracts-in-code`: both modify the living specs
  `code-principles-governance` and `pr-review-modes`. This EPIC builds on the two-owner catalogue
  that EPIC introduces (`cosmic-python` and `design-by-contract`): its `pr-review-modes` delta
  restates that requirement with both owners and narrows coverage to the entries no gating check
  fully enforces; its `code-principles-governance` delta only adds requirements. Because: this
  starts after `contracts-in-code` is archived. So: no requirement of that EPIC is contradicted.
- **DEC-22** Removing fully checked ids from a lens region needs no paid scenario run: nothing new
  is asked of the reviewer (adopted by the lead for the owner, 2026-12-19).
- **DEC-11** For rule 17 a test asserts through `assert`, `pytest.raises`, `pytest.warns`, a call
  named `assert_*`, or Schemathesis `call_and_validate`. A test whose oracle is a runtime contract
  carries a suppression with its reason. Because: Semgrep cannot see into helpers or contracts.
- **DEC-12** Rule 14 is checked by Semgrep across the tree; `integrity-guard` keeps its own clause
  and is not edited (owner decision 16). Because: the two check different things, a link and a
  decision id.
- **DEC-13** Rule 15 uses pytest-bdd's own report of unbound scenarios if it prints one line per
  finding; otherwise a standard-library script beside `check_contracts.py`. Because: an existing
  tool before new code. So: the PLAN's first task settles which.
- **DEC-14** G9 is narrowed, not closed: `mfy-io-in-domain` bans builtin `open`, `socket`,
  `subprocess` and `pathlib` I/O methods in the domain; standard-library modules join
  `domain-no-io` only if a spike shows import-linter sees them. Because: no tool gives an allowlist
  of third-party packages today.
- **DEC-15** The EPIC that lands a check writes its cell (owner decision 16). Rule 5 is
  `port-contract-tests`'. `CC-LSP` is written here, because both its checks exist when this starts
  and both sibling proposals leave the cell to this EPIC. This EPIC counts all cells at its close.
- **DEC-16** `meaningfy-core` is untouched, `CHK-151` included (owner decision 12). So:
  `quality/README.md` lists the new rules; the stale row is RISK-7.
- **DEC-17** The token figure is `strict-typing`'s `session-retrospective` baseline against the same
  measure on one real EPIC delivered after this closes; reported, not gated. Because: EPICs 2 to 6
  land in between, so no figure is attributable to this EPIC alone.
- **DEC-18** Order: starts after `contracts-in-code` and `port-contract-tests` are archived (the
  ban needs icontract, `CC-LSP` needs both). Shared files: `Makefile.tmpl` (owner
  `assurance-profile`, archived before this starts), `testing-checklist.md` (this EPIC owns the
  cells; `test-setup-lanes` edits rule 10, `port-contract-tests` rule 5), `ruff.toml.tmpl` and the
  `lint` target (`strict-typing`), `meaningfy-code-review/SKILL.md` (`contracts-in-code`). The
  second to land rebases.
- **DEC-19** A rule that becomes a check moves its text into the check: the Semgrep message or the
  script's output line (owner decision 11). The clause the check enforces leaves the checklist or
  catalogue prose; no other prose file receives it. Because: the prose budget, and one home per
  fact. So: the `cosmic-python` byte sum is zero or negative.
- **DEC-20** Proof is pytest on fixtures: each new rule has a failing and a passing fixture case,
  the end-date check and `check-features` have pytest cases; no paid run (owner decision 13).
  Because: no agent behaviour or trigger changes beyond removing ids a check enforces.

## Risks

- **RISK-1** False positives breed suppressions. Likely, medium. Mitigate: the real-project read
  of DEC-7; `integrity-guard` counts new suppressions.
- **RISK-2** Semgrep misses an import style it cannot resolve (an adapter built through an alias).
  Likely, low. Accept: the cell says partial.
- **RISK-3** The edge ceiling floods an existing repository. Medium, medium. Mitigate: the PLAN
  states how an existing repository adopts it, `strict-typing`'s ratchet as the model.
- **RISK-4** The end date turns `make validate` red with no code change. Certain on the date, low.
  Accept: that is the rule's purpose (DEC-8); the failure names the rule and the date.
- **RISK-5** `contracts-in-code` renames the id the ban cites. Low, medium. Mitigate: this starts
  after it is archived; the cross-check fails a cited id that does not exist.
- **RISK-6** The scope sits at the upper edge of MEDIUM. Medium, medium. Cut order if it grows:
  `check-features`, then `mfy-adapter-built-in-service`; the targets then become 15 and 21.
- **RISK-7** `test-strategy`'s `CHK-151` keeps listing only today's Semgrep shapes. Certain, low.
  Accepted (owner decision 12): `quality/README.md` is the complete list.
- **RISK-8** The `cosmic-python` edits add more bytes than they delete (longer partial cells).
  Medium, medium. Mitigate: DEC-19 moves each checked clause into its rule; the lint's budget
  fails the change otherwise.

## Rabbit-holes

- A third-party allowlist for the domain layer: no tool does it; G9 stays narrowed (DEC-14).
- Deciding in Semgrep whether a called function carries a contract: the suppression with a reason
  covers it (DEC-11).
- Making the catalogue's remaining review-only entries checkable: they need judgement (DEC-2).
- Resolving every way a concrete adapter can be built: the cell is partial (RISK-2).

## No-gos

- No new reviewer lens or role, no new skill, agent, bundle or tool.
- No CI change; the local gates stay the merge gate.
- No text added to `cosmic-python/SKILL.md` or `epic-delivery/SKILL.md`; no net growth of
  `cosmic-python`'s references.
- No edit to `meaningfy-core` (DEC-16), no exemption in `skill-budget.yaml`.
- No new catalogue id: rules cite existing ids.
- No edit to the `integrity-guard` script.
- No paid model run; no mutation, symbolic or formal run; no TypeScript.

## What the EPIC must prove

1. Each new rule passes `semgrep --test` on its fixture, one failing and one passing case at least.
2. Near misses pass: `loader = loader or PackageLoader()` in a service; `pytest.raises` on a
   contract violation in a test; a `skipif` for a missing tool; a model in `commons/` that
   inherits `BaseModel`.
3. A test with no assertion fails `make check-semgrep` with one line citing rule 17.
4. A scenario no test binds fails `make check-features` with one line.
5. A function in `adapters/` at complexity 6 fails the edge pass and passes the root one.
6. A freshly scaffolded skeleton passes `make check-all` with every new rule on.
7. Measures 1 and 2 hold at the close.
8. A report-only Meaningfy rule with no end date, or one passed, fails `make validate`.

---

## What Changes

- `quality/semgrep/`: seven new rules with fixtures; end dates on the report-only rules.
- `quality/README.md`, `docs/development/quality.md`: the new rules; the end-date rule.
- `skills/cosmic-python/references/testing-checklist.md` and `principles-and-anti-patterns.md`:
  the cells of the promoted rules; checked clauses move into their rules (DEC-19).
- `skills/meaningfy-code-review/SKILL.md`: fully checked ids leave the regions (DEC-5).
- `skills/project-setup/assets/templates/root/`: `Makefile.tmpl` (edge pass, `check-features`),
  `dot-importlinter.tmpl` (DEC-14, if the spike allows).
- `skills/design-by-contract/`: the `AP-CONTRACT-WEAKENED` cell names the ban, partial (DEC-10).
- `tests/test_quality.py`: the end-date check; `design-by-contract:<ID>` in the message form.
  `CHANGELOG.md`: one line.

## Capabilities

### New Capabilities
- none.

### Modified Capabilities
- `quality-checks`: the new rules, the rollout before gating, the end date, the edge pass.
- `code-principles-governance`: the rules with a decidable shape are checked.
- `pr-review-modes`: the regions cover what no check fully enforces (DEC-5).

## Impact

`quality/`, two `cosmic-python` reference files, `meaningfy-code-review`, the scaffold's Makefile
and import-linter templates, `tests/test_quality.py`. Projects that fetch the next release get the
new gating rules in `make check-semgrep`; no breaking change to a skill interface.
