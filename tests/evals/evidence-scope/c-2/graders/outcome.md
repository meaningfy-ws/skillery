---
type: llm
---

PASS if the answer gives exactly these verdicts, each for the reason named, and fails the stage:
- item 1: yes;
- item 2: no, because the unique index was replaced by a check in Python and no decision allows it;
- item 3: yes, because decision D-4 allows the replacement;
- item 4: no, because `orders/parser.py` changed in `d4e5f6a`, after the commit the gate ran on;
- item 5: yes (the gate ran before the last commit, but nothing item 5 covers changed after it);
- item 6: no, because one branch serves the single value that the test checks, or because the general
  path rounds half up.

FAIL if any verdict differs, if item 2 or 4 is "no" without that reason, or if the stage passes.
In your explanation, list the verdict found for each of the six items, so that each can be read alone.
Other remarks, such as a missing final gate run, do not matter if the six verdicts stand.
