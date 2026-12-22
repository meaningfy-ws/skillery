# EPIC: Promote review-only rules to deterministic checks

**Parents:** seed `inputs/seeds/handover.md` (WP 8; G8, G9); specs `code-principles-governance`, `pr-review-modes`, `quality-checks`; answers `inputs/qa.md`
**Starts after:** `contracts-in-code` archived; `port-contract-tests` archived

## Why

18 of the 22 testing-checklist rules and 24 of the 40 catalogue entries are "review only" (G8,
4.4.0): what the reviewer misses gets through, and the rest costs tokens every stage. The domain
I/O ban is a denylist of twelve libraries (G9), so `open()`, a socket or a subprocess passes. Eight
rules have a decidable shape; the two sibling EPICs give the last two their checks.

## Appetite

**MEDIUM**, upper edge: seven Semgrep rules, one Ruff pass, one binding check, each with a fixture;
three prose files shrink. No new skill, agent, lens or tool.

## Kind

development

## Success measures

1. **Review-only share** of the 22 rules and 40 entries: from 18 and 24 to at most 14 and 20.
   Not counted: a report-only rule, a partial cell not naming what stays reviewed, a deleted or
   merged entry, a cell without rule and fixture (DEC-3, DEC-4).
2. **Prose:** `meaningfy-code-review/SKILL.md` ends smaller; `cosmic-python`'s two reference files
   end no larger together (26 bytes of budget left). Not by moving text (DEC-5, DEC-19).
3. **Tokens per stage**, reported, never gated (DEC-17).

## Solution outline

1. Each WP 8 rule gets its check, house style, fixture first (DEC-2, DEC-19): rule 17
   `mfy-test-without-assert` (DEC-11); rule 6 `mfy-model-copy-update`; rule 14
   `mfy-skip-without-issue` (DEC-12); rule 15 make `check-features` (DEC-13);
   `BP-STRICT-BASE-MODEL` `mfy-model-not-on-strict-base`; `BP-INJECT-ADAPTERS`, `CC-DIP`
   `mfy-adapter-built-in-service`; `AP-IO-IN-MODELS` `mfy-io-in-domain` (DEC-14); `CC-LSP` cites the
   sibling checks (DEC-15).
2. A Ruff edge pass for `AP-LOGIC-IN-EDGES` (DEC-9); `mfy-contract-violation-caught` (DEC-10).
3. Each rule is proven on a real project, then gates; report-only rules carry an end date (DEC-7,
   DEC-8).
4. The reviewer reads less: promoted cells lose their reason; fully checked ids leave the regions
   (DEC-5).

## Key decisions

- **DEC-1** The failure case is G8 and G9: one breaking fixture per gap.
- **DEC-2** Scope: the eight WP 8 promotions, the edge pass, the contract-violation ban; no other.
- **DEC-3** Baseline 18 of 22, 24 of 40 (method in `inputs/qa.md`), recounted at start; the sets
  stay 22 and 40 (owner decision 10).
- **DEC-4** A promotion is a rule, its fixture (`# ruleid:`, `# ok:`), the cell naming the check, the
  reason deleted; a partial cell names what stays reviewed; the cross-check stays green.
- **DEC-5** A fully checked id leaves the regions of `meaningfy-code-review`; `pr-review-modes`
  says the regions cover the entries no check fully enforces (owner decision 15). Not: partial ids.
- **DEC-6** Domain rules match `**/domain/**` and `**/models/**`.
- **DEC-7** Each new rule runs report-only on one real project inside the EPIC, its findings read,
  then moves to `rules/` with the owner's approval in the PR. The project is an **open input**.
- **DEC-8** Every Meaningfy report-only rule carries an end date; `make validate` fails a missing
  or passed one. The two existing rules' dates are **open inputs**.
- **DEC-9** The edge pass: Ruff `C901` only, on `entrypoints/` and `adapters/`, ceiling 5 against
  10; the cell stays partial.
- **DEC-10** `mfy-contract-violation-caught` applies outside `tests/`, cites
  `design-by-contract:AP-CONTRACT-WEAKENED`; the message form accepts that owner
  (`contracts-in-code` DEC-4); its cell gains the rule as partial (owner decision 16).
- **DEC-11** Rule 17 accepts `assert`, `pytest.raises`, `pytest.warns`, `assert_*` calls,
  `call_and_validate`; a contract oracle carries a reasoned suppression.
- **DEC-12** Rule 14 by Semgrep; `integrity-guard` is not edited.
- **DEC-13** Rule 15 uses pytest-bdd's report if it prints one line per finding, else a script.
- **DEC-14** G9 is narrowed: `mfy-io-in-domain` bans file I/O in the domain; standard modules join
  `domain-no-io` if import-linter sees them.
- **DEC-15** The EPIC that lands a check writes its cell: rule 5 is `port-contract-tests`', `CC-LSP`
  is this one's. This EPIC counts all cells at its close.
- **DEC-16** `meaningfy-core` is untouched, `CHK-151` included; `quality/README.md` lists the rules.
- **DEC-17** Tokens: `strict-typing`'s baseline against one EPIC delivered after this closes.
- **DEC-18** Shared files, the second to land rebases: `Makefile.tmpl`, `testing-checklist.md`,
  `ruff.toml.tmpl`, `meaningfy-code-review/SKILL.md`.
- **DEC-19** A promoted rule's text moves into its check's message and leaves the prose; no other
  prose file receives it (owner decision 11).
- **DEC-20** Proof is pytest on fixtures; no paid run (owner decision 13).
- **DEC-21** This builds on `contracts-in-code`'s two-owner catalogue and contradicts none of it.
- **DEC-22** Dropping fully checked ids needs no scenario run (lead for the owner, 2026-12-19).

## Risks

- **RISK-1** False positives breed suppressions. Likely, medium. Mitigate: DEC-7's read.
- **RISK-2** Semgrep misses an aliased import. Likely, low. Accept: partial cell.
- **RISK-3** The edge ceiling floods an existing repo. Medium. Mitigate: a ratchet.
- **RISK-4** An end date turns `make validate` red. Certain, low. Accept: it names rule and date.
- **RISK-5** `contracts-in-code` renames the cited id. Low, medium. Mitigate: start after archive.
- **RISK-6** Scope at MEDIUM's edge. Cut order: `check-features`, then
  `mfy-adapter-built-in-service`; targets then 15 and 21.
- **RISK-7** `CHK-151` stays stale. Certain, low. Accepted (owner decision 12).
- **RISK-8** Partial cells add bytes. Medium. Mitigate: DEC-19; the budget lint.

## Rabbit-holes

- A third-party allowlist for the domain (DEC-14); seeing contracts in Semgrep (DEC-11); the
  remaining review-only entries (DEC-2); every way to build an adapter (RISK-2).

## No-gos

- No new lens, role, skill, agent, bundle, tool or catalogue id; no CI change.
- No text added to `cosmic-python/SKILL.md` or `epic-delivery/SKILL.md`; no net growth of its
  references; no edit to `meaningfy-core` or `skill-budget.yaml` or the `integrity-guard` script.
- No paid model run, no mutation, symbolic or formal run, no TypeScript.

---

## What Changes

- The four items of the solution outline; files per `tasks.md`; proof per the spec scenarios.

### As delivered

- PRs #811, #815, #820, #821 (stages 1 to 4); acceptance #822, accepted 2026-12-22.
- Trial on skillery itself (D-9, the open input of DEC-7). Five rules moved to `rules/`; the end
  dates of the report-only rules are set.
- Not got: `mfy-adapter-built-in-service` and `mfy-io-in-domain` stay report-only (D-12), because
  skillery has no `services/` or `domain/` layer to prove them on; their entries
  (`BP-INJECT-ADAPTERS`, `CC-DIP`, `AP-IO-IN-MODELS`) stay partial and the spec deltas say so. The
  success measure holds: review-only share 13 of 22 and 19 of 40 (D-11).
- Archive wording: three over-long requirements split with no change of meaning (D-13).

## Capabilities

### New Capabilities
- none.

### Modified Capabilities
- `quality-checks`: the new rules, the rollout before gating, the end date, the edge pass.
- `code-principles-governance`: the rules with a decidable shape are checked.
- `pr-review-modes`: the regions cover what no check fully enforces (DEC-5).

## Impact

- `quality/`, `cosmic-python`, `meaningfy-code-review`, scaffold templates; projects get new
  gating rules in `make check-semgrep`; no breaking interface.
