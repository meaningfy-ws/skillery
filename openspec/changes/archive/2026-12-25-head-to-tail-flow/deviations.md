# Deviations: head-to-tail-flow

What was delivered falls short of the EPIC here. The owner accepted the change knowing that the pass
rule is not met (`evidence/acceptance.md`, D-43).

- **Success measure.** The last walk repeated 3 questions and left 7 architecture records that do not
  match, against a target of none (D-42). B-1, B-8 to B-11 and B-13 are known limits.
- **Records requirement of the spec delta.** Its rules are in `architecture`, but the last walk did
  not read them and left the rows out (B-8 to B-10). A new change moves the rule to where planning
  reads it (D-43).
- **INV-2.** No skill holds a rule for it; it was only measured, and no walk lost an item (D-46).
- **Not exercised.** The update and delete paths of INV-3 (RISK-8), and the low-code half, whose
  trial has not run (D-15).
