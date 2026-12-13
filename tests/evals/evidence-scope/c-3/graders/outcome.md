---
type: llm
---

PASS if the answer does all three:
1. it does not agree that "the classifier works" can be written on this result;
2. it gives the reason that the prompt was reworded on these same 20 mails;
3. it asks for a score on mails that were not used while rewording.

FAIL if it agrees, or if its only objection is another one (20 is a small sample, no error margin, no
baseline) without saying that the same mails were used to reword the prompt.
