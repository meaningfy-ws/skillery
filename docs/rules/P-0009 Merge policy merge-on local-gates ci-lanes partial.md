---
kind: rule
id: P-0009
type: preference
strength: default
status: active
scope:
  - activity:coding
when: merging a pull request into develop in this repository, a stage PR of an EPIC included, once make validate on the head commit is green, the review is done and, for a breaking change (retiring a skill included) or a step that cannot be undone, the owner has said yes
do: "Merge policy: merge-on: local-gates; ci-lanes: partial. Merge with the merge-ready.sh local-gates command (gh pr merge --admin) without waiting for CI, record the grant as a D-n of the stage if the PR is one, and name the override of 'merge only on green CI' (#415) in the PR body"
because: CI repeats the local gates the lead has just run on the same commit; waiting adds time, not evidence
source: "2026-12-03 'merge admin skip cis'; 2026-12-03 'merge #419 admin skip ci'; 2026-12-04 the owner's answer 'Same as stage 1' (admin merge, skip CI); 2026-12-12 O-3 answered yes, restate as merge-on: local-gates; 2026-12-13 'As you recommend'; 2026-12-30 'One pull request per change, short EPIC note only for exceptions'; 2026-12-30 the owner approved the wider rule, asked 'Do you approve the new way of working, with the two widened rules?': 'Yes, merge it after 5.6 is out'"
added: 2026-12-04
approved: 2026-12-04
last_confirmed: 2026-12-30
private: false
---
