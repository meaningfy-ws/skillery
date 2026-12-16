# Clarity gate: lean-shaping-planning

Attack (`plan-attacker`), 2026-12-16: 14 findings; the PLAN took them in D-1 to D-3, D-5, D-9,
D-10, the error matrix and tasks 1.1 to 1.4, 2.1, 3.1, 3.6 to 3.10. The 4.8 KB checklist estimate was
wrong (3,735 bytes measured).

- run 1, 2026-12-16, 8.9/10, fail (`gate-runner`): item 10, `none` cells without a reason and tests
  not per path; item 4, two questions left open.
- run 2, 2026-12-16, 9.2/10, pass (inline, on those two gaps): reasons and one property per row;
  D-11 and D-12 decide the questions.

Item 12 as written today asks for `design.md#d-n` anchors; tasks cite `D-n` ids by DEC-8, each
resolving to a `### D-n` heading (run 1 checked all 22). Task 2.1 changes the item.

Scenarios signed off by the owner, 2026-12-16 (`inputs/qa.md`, closing round).
