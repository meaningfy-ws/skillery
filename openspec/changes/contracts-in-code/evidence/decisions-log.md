# Decisions log: contracts-in-code

## Shaping and planning

2026-12-20 · DEC-2 · spike run (`evidence/spike-report.md`): icontract 2.7.3 works on ports and async; kill criterion not met · the PLAN proceeds as shaped
2026-12-20 · DEC-6 · icontract-hypothesis 1.1.7 left out: installed, it breaks `import hypothesis` 6.170.15 · DEC-6's own rule
2026-12-20 · rule 5 · reads "an implementation adds no precondition", review only · the spike: icontract ORs an added precondition with the port's
2026-12-20 · proposal · `## What Changes` and `## Impact` cut to pointer lists, no substance changed · the MEDIUM change budget (22,528 bytes)
2026-12-20 · baseline · `epic-planning` prose is 24,502 bytes now, not 24,573 (4.4.0); INV-1 uses the current size · measured with `_prose_size`
cross-check 2026-12-20: 6 clashes; fixed in RISK-12, `tasks.md#roadmap` (rebase notes), D-4 · `pyproject.toml.tmpl` with `strict-typing` (whichever lands second rebases); `tests/test_quality.py` and `tests/test_check_test_integrity.py` after `integrity-guard` (enforced by `Starts after`); `meaningfy-code-review/SKILL.md` and the skill's `AP-CONTRACT-WEAKENED` cell before `rules-to-checks` (it starts after this EPIC); `cosmic-python` prose with `test-setup-lanes` (−1) and `port-contract-tests` (−1), sum with this EPIC's −67 stays below 24,550; `epic-planning` prose with `integrity-guard` (−77), sum with −11 stays below 24,502; `CHANGELOG.md` and the README skill count with every EPIC (rebase). No definition created twice: the four entries are this EPIC's only; `shape-kinds`, `model-behaviour`, `assurance-profile` and `live-conversation` edits to shared files are already on `develop`
2026-12-20 · gate · run 1 8.6/10 fail, run 2 8.9/10 pass at the owner's 8.8 threshold · `evidence/clarity-gate.md`

## Closing round (asked 2026-12-20, awaiting the owner)

1. Gate threshold: accept run 2 at 8.9/10 under the 8.8 rule, with the five gaps of `evidence/clarity-gate.md` as they stand? Recommendation: accept; each gap is cosmetic or answered by questions 2 and 3.
2. Open question 1 (D-6): the brief line conflicts with the no-go "no change to the fixer card", since `builder-brief.md` is the builder and fixer card. (a) the template's **Read:** line gains the clause, **Fixer only:** untouched (asset, 0 counted bytes); (b) one sentence in `epic-delivery/references/stage-loop.md` instead (grows exempt prose, card untouched); (c) drop the brief line and rely on the description. Recommendation: (a), reading the no-go as the fixer's own line.
3. Open question 2 (Q10, DEC-11): confirm the split of `check_invariants.py` into `invariant-trace` (SMALL, starts after this EPIC). Recommendation: confirm.
4. Scenario sign-off: R-0033 retired it; the spec scenarios and S1 to S10 stand as written. Recommendation: no sign-off, per R-0033.
5. RISK-10 (`PYTHONOPTIMIZE` turns contracts off in tests): accept, no CI change. Recommendation: accept.
6. RISK-11 (*Kind* also names the write-path kinds): accept; the cell names its values. Recommendation: accept.
7. RISK-12 (shared files with `strict-typing`, `integrity-guard`, `rules-to-checks`): accept, second to land rebases. Recommendation: accept.
8. RISK-2 (small icontract maintainer base) and RISK-3 (realised): accept RISK-2 with the pin; close RISK-3 by leaving the plugin out. Recommendation: accept both.
9. Library: pin `icontract==2.7.3` in runtime dependencies. Recommendation: yes.
10. Library: no icontract-hypothesis pin; the skill names plain `@given`. Recommendation: yes; revisit only if a release supports Hypothesis 6.170.
11. Merge policy: `AGENTS.md` names no `merge-on:`, so the default applies, the pasted local-gates result (`merge-policy.feature`). Recommendation: the default, one PR per stage, merged on green local gates and review.
12. Paid runs 4.1 and 4.4: approve now in principle, the approval rows (`inputs/approvals.md`) written by the owner at the stage. Recommendation: rows at the stage, with a cap from the baseline.

2026-12-20 · closing round · answered: owner accepted all twelve recommendations (item 111).

## Delivery decisions

- D-1 · stage 1 review: 0 Critical; 2 warnings and 3 nits rejected under the floor, one line each in issue #784 (https://github.com/meaningfy-ws/skillery/issues/784). The Rule 6 switch pointer (SKILL.md:38) is the one most worth a later fix: an installed skill cannot read the EPIC folder. Recommendation: a one-line edit in stage 2 or 3.
- D-2 · stage 2 review: 0 Critical; 3 warnings and 2 nits rejected under the floor, one line each in issue #784. The first warning (scaffold probe needs a develop branch with one commit) is the probe repo's setup, recorded in `evidence/scaffold-probe.md`. Recommendation: none further.
- D-3 · stage 3 task 3.5, open question 1 (D-6) taken as option (a): the builder brief's **Read:** line gains the clause, **Fixer only:** stays untouched (the no-go read as the fixer's own line); the template is an asset, 0 counted bytes. Recommendation: none further.
- D-4 · stage 3 review: 0 Critical; 3 warnings (the *Kind* column name beside the six write-path kinds; the S8 anchor in `BP-INVARIANT-IN-MODEL`; `test_invariants_columns` checks the template and checklist words only) and 3 nits (design D-4 offsets stale: `invariants.md` -219, code-review +307; property scenario has no S-number; `AP-CONTRACT-WEAKENED` enforcement not stated in the lens) rejected under the floor, one line each in issue #784. Recommendation: rename the *Kind* column in stage 4 if it has room.
- D-5 · open raised to owner (2026-12-21): task 4.1 pass line failed twice at 8 of 10, 0.658 of the 0.75 USD cap spent; Needs-you item 148. Recommendation: raise the cap by 0.5 USD and rerun the original description at 5 runs.
- D-6 · task 4.1 pass line failed (8 of 10) · by recommendation the lead reworded the description and reran once (still 8 of 10: the two visible misses fixed, two others lost, noise at 3 runs); the owner then raised the cap by 0.5 USD for 5 runs on the original description (item 148): 8 of 10, the two misses stable at 0 of 5. Recommendation: rework the description for those two kinds.
- D-7 · task 4.1 settled · the owner (item 148) chose the rework and a rerun at 5 runs, cap +0.7 USD (1.95 USD in total): 10 of 10 fire at 5 of 5, near-misses 0 of 10, held-out ten no misses, 1.7622 USD spent. Caveat: the rework was written with sight of the two visible misses, as the owner decided; the drafter also saw per-query held-out results from the first 3-run table, so the held-out half is not independent evidence and 10 of 10 is tuned-set evidence. `evidence/trigger-run.md` (its sections that call the rework D-8 or cite D-9 mean this log's D-6; its earlier "pass line does NOT hold" headline is history).
- D-8 · task 4.4 · the owner approved the lens run at a 3 USD cap (item 148); score 1.0, 0.1928 USD, `evidence/scenario-runs.jsonl`.
- D-9 · stage 4 review (PR #788, epic-end): 0 Critical, correctness 4 warnings and 3 nits, design 5 warnings and 2 nits, all rejected under the floor, one line each in issue #784 (the score script's false positives, the near-miss set's weakness, `limits.yaml` against the recorded run, the held-out honesty and the id drift are the ones most worth a later fix). No fix pass.
- D-10 · docs stage · no docs owed (`evidence/docs-owed.md`): the README rows, the CHANGELOG line and the skill's pages were delivered in stages 1 to 3. Recommendation: archive next.
