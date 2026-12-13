# Input from flow-delivery (2026-12-13, its D-12)

`flow-delivery` is archived with the requirement *The lead holds the grant by default and building
asks nothing* in the living `epic-delivery` spec. It left *Findings pass a severity floor and a stage
has one fix pass* unmodified, because this change modifies it (flow-delivery D-9). That requirement
still sends three things to the developer in building: the choice after a `blocked` fixer, an unmet
checker item and a late tester finding, and a disputed re-label.

`stage-loop.md` steps 4 and 5 already follow flow-delivery's defaults (design D-5): one fresh fixer,
then a stop if Critical; an unmet item is fixed once as a `D-n`, then a follow-up issue, or a stop if
Critical. When this change rebases, its MODIFIED version of the floor requirement should carry
these defaults in place of the developer questions, so the two requirements agree.
