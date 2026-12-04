---
kind: rule
id: P-0009
type: preference
strength: default
status: active
scope:
  - activity:coding
when: merging a stage PR of an EPIC in this repository, once the lead's make validate on the head commit is green
do: "merge with gh pr merge --admin without waiting for CI, record the grant as a D-n of the stage, and name the override of 'merge only on green CI' (#415) in the PR body"
because: CI repeats the local gates the lead has just run on the same commit; waiting adds time, not evidence
source: "2026-12-03 'merge admin skip cis'; 2026-12-03 'merge #419 admin skip ci'; 2026-12-04 the owner's answer 'Same as stage 1' (admin merge, skip CI)"
added: 2026-12-04
approved: 2026-12-04
last_confirmed: 2026-12-04
private: false
---
