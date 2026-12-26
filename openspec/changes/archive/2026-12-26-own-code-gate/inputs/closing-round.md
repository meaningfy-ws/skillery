# Closing decision round: own-code-gate

Secondary input, never groomed. Written by the planner on 2026-12-25, after the gate. After the
answers, delivery asks only a scope change or a breaking change to a public interface.

**Answered on 2026-12-25.** The owner: "Accept all as recommended". Q1 A, Q2 A, Q3 A, Q4 A, Q5 A,
Q6 A, Q7 A. Q5 rewrote DEC-5 in `proposal.md`; the PLAN was gated again (run 2, 9.2/10, pass).

**Re-shaped on 2026-12-25, after the answers.** The owner asked for a smaller EPIC: mypy and the
guard's entry-by-entry rule left it. The text below is kept as asked and answered. No longer
applying: Q6, items 3 and 4 of Q7, and the figures 4 stages, 13 tasks and 32,196 bytes.

State: the PLAN has 4 stages and 13 tasks. Gate run 1 scored 8.7/10 with four gaps; the gap check
found 4 of 4 closed (`evidence/clarity-gate.md`). No gate gap is open, so the round has no question
on gaps. The merge policy is named by rule P-0009 (merge on local gates, admin merge), so the round
has no question on it either.

## Q1 The risks of shaping (RISK-1 to RISK-5)

They are in `inputs/qa.md`, each with the response you gave in shaping; `design.md`, *Risks*, says
which task or error-matrix row carries each.

- A. Accept all five as handled there. (Recommended: nothing changed since shaping.)
- B. Name the one to handle differently.

## Q2 RISK-6: nothing runs our code on Python 3.10

`pyproject.toml` declares 3.10 as the lowest version, CI runs 3.11, the local venv 3.14. The PLAN
makes Ruff and mypy target 3.10 (D-2); no interpreter proves it. A file that imports `tomllib` is
listed for `import-not-found`.

- A. Accept: target 3.10, no 3.10 test lane. (Recommended: the declared version is the honest target,
  and a new CI lane is outside this EPIC.)
- B. Target 3.11, the version CI runs. The checks then pass code that the declared version cannot run.
- C. Raise the declared version to 3.11 in this EPIC. A scope change.

## Q3 RISK-7: the formatter also reads Python blocks in Markdown

Ruff 0.17.5 formats Python blocks in Markdown. Today 2 skill references would change
(`skills/design-by-contract/assets/examples.md`,
`skills/linkml-engineering/references/generation-and-templates.md`). Later a Python block in any
skill reference can fail the gate, and its reformatting can lengthen a skill; `make lint` holds the
24 KB budget.

- A. Accept: the Markdown blocks are in the gate, as the shipped `make format` treats them.
  (Recommended: same check as the one we ship, DEC-1.)
- B. Keep Markdown out of our gate. One more named difference from the template.

## Q4 RISK-8: a builder fixes a finding instead of listing it

The scope trap of this EPIC: 229 files with Ruff findings and 233 with mypy errors invite fixing.
Every `Keep:` line of stage 3 forbids a fix, a `noqa`, an annotation and a `type: ignore`.

- A. Accept with that mitigation. (Recommended.)
- B. Allow fixes that Ruff applies by itself (`--fix`). More files change in stage 3; a scope change.

## Q5 Which open pull requests make stage 1 wait

DEC-5 says the reformatting waits until no pull request is open. The PLAN keeps that wording: the
lead reports any open pull request and the stage waits.

- A. Wait only for an open pull request that changes a file the formatter changes. (Recommended: a
  pull request that touches none of them cannot conflict, and with several lead sessions "none open"
  may not come soon; that last part is my estimate, not a measurement. Cost: DEC-5 is rewritten in
  place and logged, and the PLAN gets a fresh gate run, since a changed `DEC-` is a large revision.)
- B. Keep DEC-5 as written: wait for every open pull request. No change to the PLAN.

## Q6 The one new external library

- A. `mypy==1.20.2` in `requirements-quality.txt`, the pin the scaffold ships; local only, plus the
  advisory CI step. No other new dependency. (Recommended: same tool and version as shipped, DEC-1.)
- B. Another version. Then our settings no longer match what a project gets.

## Q7 The planner's assumptions the EPIC did not decide

Each is in `design.md`; say "all" or name the one to change.

1. `tests/fixtures/` and `tests/scenarios/` (24 files, test data, some faulty on purpose) are outside
   the gate (D-1).
2. The shipped second Ruff pass (complexity 5 in `adapters/` and `entrypoints/`) is not run on our
   code; it waits with the import contracts (D-6).
3. `mypy.ini` gets one third-party section that skips `jsonschema`, `referencing` and `rpds`; without
   it mypy stops below Python 3.12 (D-1).
4. The mypy list is one section per module holding `disable_error_code`, not the flags of
   `mypy-ratchet.ini` (D-3).
5. Stage 1 merges by a merge commit, never a squash, so that the listed commit id stays valid (task 1.2).
6. The three files hold 32,196 bytes against the recommended 22,528 (reason in
   `evidence/decisions-log.md`).

- A. All six stand. (Recommended.)
- B. Name the number to change.
