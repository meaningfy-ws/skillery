---
kind: rule
id: P-0010
type: preference
strength: default
status: active
scope:
  - activity:coding
when: delivering a gated PLAN (the building phase of an EPIC), unless the step changes scope or breaks a public interface
do: "Ask the owner nothing: take the PLAN's recommendation, record each decision as a D-n with its undo, and commit, push, open and merge each stage PR once local gates are green and the review is done"
instead_of: stopping to ask the owner for a choice, a 'yes, push', or a merge
because: on 2026-12-12/13 waits for the owner's yes cost about 7 hours of daytime blocking against minutes of work per stage; questions belong in shaping and planning
source: "2026-12-13 'usually in the implementation/building phase there shall be no questions'; 2026-12-13 'I agree with your rule'; exceptions the owner kept: a scope change or a breaking change to a public interface"
added: 2026-12-13
approved: 2026-12-13
last_confirmed: 2026-12-13
private: false
---
