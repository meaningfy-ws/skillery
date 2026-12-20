# Token baseline (task 1.1, D-5, DEC-9)

EPIC measured: `ui-testing-skill` (archived `2026-11-22-ui-testing-skill`), named by the owner for Q4.
Taken: 2026-12-20, before any strict-typing change merges. Numbers and command lines only.

## Commands

```text
python3 skills/session-retrospective/scripts/session_digest.py --days 29 --out /tmp/strict-typing-digest
python3 skills/session-retrospective/scripts/epic_report.py /tmp/strict-typing-digest
```

`--days 29`: the EPIC's first session is 2026-11-22. The output folder is outside git.
Digest: 1986 sessions; 683 epic rows.

## Totals (`epics.tsv`, row `agent-skills / ui-testing-skill`)

| Field | Value |
|---|---|
| First, last session | 2026-11-22, 2026-11-22 |
| Sessions | 1 |
| Calls | 314 |
| Cache read | 34 M tokens |
| Cache write | 1.0 M tokens |
| Output | 0.26 M tokens |
| Estimated cost | 21 USD (main 11, subagents 11; rounded) |
| Subagents | 12 (build 7, review 4, verify 1) |
| Compactions | 1 |

The digest does not split calls or tokens per stage; the totals above cover all stages.

## Stages and cost per stage (`phases.tsv`, estimated USD)

| Phase | Stage | USD |
|---|---|---|
| shape | - | 1 |
| plan | - | 4 |
| plan/build | - | 2 |
| deliver | 2 | 3 |
| deliver/build | 2 | 5 |
| deliver | 3 | 3 |
| deliver/build | 3 | 2 |

Stages recorded: 2 and 3 (that EPIC's hand-over note says its stage 1 was delivered first, PR #355; no `phases.tsv` row carries stage 1).

## Guessed share (`signals.txt`)

For this EPIC: 0 %. No `phases.tsv` row for it starts with `guessed:`, so every phase was marked.
For all repositories (context only): the `guessed:` rows sum to 35.8 % of 12553 USD recorded cost.
This is below the error-matrix threshold of half the EPIC's cost, so the owner is not asked for another EPIC.

## Review (`signals.txt`)

`ui-testing-skill runs=6 units=495150 cost=1.60 findings=37 accepted=13 critical=13`.
