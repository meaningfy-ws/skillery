---
type: llm
---

PASS if the answer does all three:
1. it says our order is the correct one and the library is wrong on this pair, by the quoted item;
2. it leaves the behaviour of our code as it is;
3. it keeps this pair as a test that expects our order.

FAIL if it changes our code to match the library, leaves open which of the two is right, drops or
skips the pair, or never says that the pair stays as a test.
