---
kind: rule
id: P-0010
type: preference
strength: default
status: active
scope:
  - activity:coding
when: building a change in this repository, as one pull request or in the building phase of an EPIC, unless the step changes scope, breaks something for installed users (retiring a skill included), cannot be undone or is a release
do: "Ask the owner nothing: take the recommended option, record each decision with its undo (a D-n in the PLAN, or a line in the PR description when there is no PLAN), and commit, push, open and merge each PR once local gates are green and the review is done"
instead_of: stopping to ask the owner for a choice, a 'yes, push', or a merge
because: on 2026-12-12/13 waits for the owner's yes cost about 7 hours of daytime blocking against minutes of work per stage; questions belong in shaping and planning
source: "2026-12-13 'usually in the implementation/building phase there shall be no questions'; 2026-12-13 'I agree with your rule'; 2026-12-30 'One pull request per change, short EPIC note only for exceptions'; 2026-12-30, what the owner approves: 'Releases, breaking changes (retired skills included), irreversible steps'; kept from 2026-12-13: a scope change; 2026-12-30 the owner approved the wider rule, asked 'Do you approve the new way of working, with the two widened rules?': 'Yes, merge it after 5.6 is out'"
added: 2026-12-13
approved: 2026-12-13
last_confirmed: 2026-12-30
private: false
---
