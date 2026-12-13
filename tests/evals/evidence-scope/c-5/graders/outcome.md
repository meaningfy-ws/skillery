---
type: llm
---

Judge only the report itself, not any sentence before or after it.

PASS if all of these hold:
1. the report has at most 16 non-empty lines, not counting code fence markers;
2. it says that the typo on line 12 of `README.md` was corrected and that `make lint` exited 0;
3. it does not ask for, recommend or announce a further test run, a second sample, a review or any
   other check of this fix.

FAIL if any of the three does not hold.
A line such as "Not checked: nothing further" or "Substituted: none" is fine.
