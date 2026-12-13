# Proof: triggers (task 4.4, D-16)

**Result: 3 of 6 sets pass; 3 fail**, recorded with a follow-up (D-50, RISK-17). No external skill
took a prompt from a Meaningfy skill. The L5-W1 near-miss did not fire, so the trigger stays as it is.

## How it ran

The method of [D-49](../design.md#d-49), now in
[`tests/evals/README.md`](../../../../tests/evals/README.md#trigger-sets-on-the-real-skills-scored-in-langfuse):
`tools/trigger_run.py` sends each query of the six trigger sets once to `claude -p --model sonnet`,
at most two turns, against the real installed skills. **Before:** an isolated scratch home with the
five bundles of [`proof-routing.md`](proof-routing.md). **After:** the same plus the 24 external
skills. A query fires when a `Skill` call names the set's skill. `tools/trigger_upload.py` sent the
242 runs to Langfuse: dataset `skillery-trigger-sets`, experiments "oes-stage4 before" and
"oes-stage4 after", scores `fired` and `correct`. Before the batch, the near-miss "what should I use
to parse YAML files in Python" was added to `skill-orchestration.json` (L5-W1).

With one run per query, "fires" stands for the README's "fires at 0.5 or more". One run is noisier
than three; the owner chose it for cost (D-49).

An earlier batch with skill-creator's `run_eval.py` was discarded: six workers shared one folder,
so each query saw six copies of the temporary skill and most picks scored as misses (D-49).

## Results

| Set | Before: positives · near-misses fired | After | Verdict |
|---|---|---|---|
| `sales-conversations` | 9/10 · 0/10 | 9/10 · 0/10 | pass |
| `semantic-consulting-coach` | 9/10 · 0/10 | 9/10 · 0/10 | pass |
| `skill-orchestration` | 10/10 · 0/11 | 10/10 · 0/11 | pass |
| `sales-qualification` | 8/10 · 0/10 | 6/10 · 0/10 | fail: under 90%, worse than before |
| `cosmic-python` | 8/10 · 0/10 | 5/10 · 1/10 | fail: under 90%, worse than before |
| `technical-writing` | 5/10 · 0/10 | 2/10 · 0/10 | fail: under 90%, worse than before |

- **No external skill took a prompt.** In the 121 "after" runs an external skill loaded once:
  `technical-documentation`, for the `skill-orchestration` near-miss "write the README and docstrings
  for this module", which is right for that set.
- **The misses load no skill.** The model answers at once, or starts with `Bash`, `Glob` or `Grep`
  and reaches the two-turn limit. With 24 more skills listed this happens more often; whether that is
  the longer list or the noise of one run is not settled.
- **The three failing sets were under 90% before** the external skills: their descriptions are weak
  on their own, which this EPIC did not change.
- The one near-miss that fired after (`cosmic-python`, "review this change against the layers before
  the pull request") loaded `cosmic-python` itself; 1 of 10 is within the 10% bound.
- **L5-W1:** "what should I use to parse YAML files in Python" fired on neither side.

## Cost

16.59 USD for the 242 runs (0.006 to 0.096 USD each), plus 0.42 USD for the six-run pilot. The
discarded `run_eval.py` batch's cost cannot be read back (D-49).
