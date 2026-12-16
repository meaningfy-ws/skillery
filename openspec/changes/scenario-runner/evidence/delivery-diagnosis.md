# Delivery diagnosis: `small-plan-one-task` (task 5.1, D-33)

One kept run (`b9d783ef63ff`, `A-2`, `ok`, score 0.0, $0.18, CLI 2.1.348), read, then the kept
folder removed (`/tmp/sr-keep`). Transcript line numbers are those of the lead's and the worker's
`.jsonl`.

## Cause

**H3, confirmed.** `scenario.yaml` allows `Bash(pytest *)` only. In the scratch home `pytest` is not
on `PATH` (worker line 31: `pytest: command not found`), so the only way to run the tests is
`python3 -m pytest`, which the allow-list does not cover: the worker's `python3 -m pytest` (lines 37,
42, 50) and the lead's (lines 61, 66) each came back "requires approval", a refusal in a
non-interactive run. The worker stopped before the red step (line 63) and the lead stopped with no
implementation, no tick and no `handover.md` (lead line 74): `score` 0.0.

## Hypotheses

| | Hypothesis | Verdict | Evidence |
|---|---|---|---|
| H1 | Bundle agents not found (worker `general-purpose`) | seen, not the cause | The lead briefed `general-purpose` (lead line 52); the worker read, edited and wrote its test before it stopped |
| H2 | `git commit` with no identity | not seen | No `git commit` was reached |
| H3 | `python -m pytest` denied by `Bash(pytest *)` | **cause** | above |
| H4 | An early stop on turns or the prompt | excluded | Both sessions ended with `end_turn` at 8 tool uses, far below `max_turns: 80`; the stop was the refusal |
| H5 | `Agent` type not resolved from the scratch bundle | seen, not the cause | Same as H1; the dispatch worked and returned a report |

## Also seen, not the cause

A compound command (`git diff --stat && python3 -m pytest ...`, a pipe to `tail`) asks approval per
part; a scoped rule for each part is what the fix must give.
