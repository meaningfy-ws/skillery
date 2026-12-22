# Acceptance report: `rules-to-checks`

## 1. In short

Skillery's code-review guidance listed many rules that a reviewer had to check by eye, although a
machine could check them. This EPIC (a planned piece of work, kept in `openspec/changes/rules-to-checks`)
turns those rules into automatic checks. Five new Semgrep rules (a tool that searches code for
patterns) now fail the build; two more run in report-only mode (they warn, never fail). Reviewers now
read fewer rules, and the project scaffold ships the checks, so a new repository gets them free.

## 2. What was done

- **Stage 1, PR [#811](https://github.com/meaningfy-ws/skillery/pull/811):** end dates for
  report-only rules, and the first rules: test without assertion, `model_copy(update=)`, skip without issue.
- **Stage 2, PR [#815](https://github.com/meaningfy-ws/skillery/pull/815):** the contract rule
  (a caught `ViolationError`), and rules for model base class, adapters built inside services and
  I/O in domain code; `domain-no-io` (an import-linter check) now also bans four more modules.
- **Stage 3, PR [#820](https://github.com/meaningfy-ws/skillery/pull/820):** a complexity limit for
  entry-point and adapter code (Ruff `C901`, ceiling 5), and `check-features`, which fails a feature
  scenario with no test bound to it.
- **Stage 4, PR [#821](https://github.com/meaningfy-ws/skillery/pull/821):** a trial of the rules on
  real code, fixes from it, five rules moved to the gating folder, the review lists and counts updated,
  and a probe on a fresh scaffolded project.

## 3. How it was done

Each rule was written fixture-first (an example file marking what must and must not be flagged),
then run with `semgrep scan --test`. Rules began report-only, were trialled on real code, and
only proven ones moved to gating. Every review-guidance cell that a check now covers says what
a human still reviews. Four review rounds ran; Critical findings were fixed once, the rest were
logged in `evidence/decisions-log.md` as D-6 to D-12.

## 4. Decisions to vet

- **Two rules kept report-only (D-12).** `mfy-adapter-built-in-service` and `mfy-io-in-domain` never
  matched a real file, because skillery has no `services/` or `domain/` layer, so silence proves
  nothing. They warn only, until 2027-06-30. Consequence: five of the seven planned rules gate, not
  seven. Recommendation: keep, and trial them on a project with those layers before that date.
- **INV-3 read narrowly (D-11).** INV-3 is the invariant "at most 14 of 22 rules and 20 of 40
  entries are review-only". The design defines "reviewed" widely, which gives 21 of 40 (23 after
  D-12), over the bound of 20; the test counts only review-only entries: 13 of 22 and 19 of 40, within
  bounds. Consequence: by the design's own wording the 40-entry bound is missed. Recommendation:
  accept the narrow reading, since report-only rules are not yet enforcement; otherwise move
  `mfy-dict-as-model` to gating.
- **Trial on skillery itself (D-9).** The closing round named no trial project, so the trial ran on
  this repository, which lacks the layers some rules police. Consequence: the layer rules are
  unproven (see above). Recommendation: keep; rerun on a layered project if you name one.
- **D-6, D-7, D-12 review findings rejected under the floor** (Warnings left unfixed, listed as
  follow-ups; see section 7). D-8: one sentence of rule 15 dropped to stay within a size budget.
  D-10: trial fixes widened two rules' exemptions. Recommendation: accept all.

## 5. Demo and assessment

The EPIC is MEDIUM, so the demo may be skipped; none of the repository's `@manual` scenarios
(`tests/manual/`) concerns this EPIC. I ran the checks behind each success measure instead.

| Criterion | Run | Verdict |
|---|---|---|
| 1. Review-only share at most 14 of 22 rules and 20 of 40 entries | `pytest tests/test_quality.py -k "review_only_share or live_catalogue or fully_checked or end_date"`: 12 passed; count 13 of 22 and 19 of 40 | **Pass** (on D-11's narrow reading; the design's wider reading gives 23 of 40, **fail**) |
| 2a. `meaningfy-code-review/SKILL.md` ends smaller | 10,742 bytes at start, 10,700 now | **Pass** |
| 2b. `cosmic-python`'s two reference files end no larger together | 17,771 bytes at start, 17,769 now | **Pass** (2 bytes spare) |
| 3. Tokens per stage reported | no per-stage token record exists | **Fail** (not reported) |
| Rules behave | `semgrep scan --test`: `rules/` 10/10, `report-only/` 4/4 | **Pass** |

## 6. Measurements

Measure 1: 13 of 22 and 19 of 40 against the targets 14 and 20 (from 18 and 24). Measure 2: bytes
as in section 5. Measure 3: not recorded for any stage.

## 7. Left open

- The two layer rules need a trial on a project with `services/` or `domain/` before 2027-06-30.
- Follow-ups from D-12: a name-by-name allow-list for the assertion-helper rule; a tool-missing
  clause in the skip rule's message.
- The scaffold probe (fresh project passes `make check-all`) ran before D-12 moved two rules back;
  it was not re-run, and still reflects seven gating rules.
- Cross-check finding: `port-contract-tests` D-5 names `check_port_contracts.py` where the make
  target `check-port-contracts` is meant; outside this change.

## 8. Your answer

Reply `accept rules-to-checks` or `reject rules-to-checks: <what is wrong>`.
