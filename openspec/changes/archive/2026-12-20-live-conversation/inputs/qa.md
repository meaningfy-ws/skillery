# Q&A record: live-conversation

Secondary, never groomed or deleted. The planner ran as a subagent and could not ask; round 1 went
through the main session on 2026-12-19. Appetite MEDIUM: cap three rounds. The change was first
shaped as `interviewing-skill` and renamed to `live-conversation` after Q1.

Already decided before round 1 (session brief): option B, one new small skill in `meaningfy-core`,
neighbours cite it and cut their copies, no bundle re-cut (→ DEC-1).

## Round 1

## Q: What is the skill called?
- Asked because: `interviewing` was a placeholder; the name is the folder, the capability and part
  of how agents find it.
- Options: A `interviewing`; B `live-conversation` (recommended); C `talking-with-people`; D other.
- Answer (owner): `live-conversation`.
- → DEC-1

## Q: Who owns the question format?
- Asked because: `epic-delivery` lists "the question format" as its own; two homes would break "one
  fact, one owner".
- Options: A move it to the new skill, `epic-delivery` keeps when to ask (recommended); B leave it.
- Answer (owner): move it to the new skill. `epic-delivery` keeps when a lead may ask and when it
  must stop. A boundary move, with its spec delta.
- → DEC-2

## Q: Which files cut their copy and cite the skill?
- Asked because: sets the appetite.
- Options: A the three interviewing lead agents plus `epic-planning`, `project-setup` and
  `epic-delivery`, MEDIUM (recommended); B every lead agent, LARGE; C the three agents, SMALL.
- Answer (main session default, shown to the owner, who did not object): A. Appetite MEDIUM.
- → DEC-5

## Q: What is the recorded failure case, and what must the baseline prove?
- Asked because: a new skill needs a written failure case; three diverging texts are not one.
- Options: A the owner supplies sessions; B quote a private rule of the owner; C both.
- Answer (main session default, shown to the owner, who did not object): the failure case is
  recorded by running the scenarios without the skill, then with it (the repository's baseline
  rule). No private rule of the owner is quoted or cited anywhere in the repository; the skill
  states the practice in its own words. The owner supplied no session; none is invented.
- → DEC-7

## Q: Risk: what outside this work could change, and what do we do?
- Asked because: the method requires a risk question.
- Options: A accept the rebase with `shape-kinds`, one positive and one near-miss probe, body under
  6 KB, no net growth in the text the lead agents load (recommended); B a hidden skill; C start after
  `shape-kinds` is archived.
- Answer (main session default, shown to the owner, who did not object): A.
- → RISK-1, RISK-3, RISK-4 (design.md)

## Q: Which fact must stay true?
- Asked because: the method requires the invariants question.
- Options: A the conversation format is stated in exactly one skill, the rest cite it (recommended);
  B A plus every interviewing lead agent names the skill; C none.
- Answer (main session default, shown to the owner, who did not object): A.
- → INV-1 (design.md)

## Owner statements added to scope, 2026-12-19

## S: Propose a visual and ask on it
- Owner, verbatim: "the interviewer i hope the interviewer can also porpose visual reperesentations
  and ask questions on those, as one of the elicitation method,"
- Read as: one elicitation method in which the agent proposes a table, a diagram or a sketch of the
  thing discussed and asks its questions on it, so the person corrects the picture. The skill owns
  when and how to ask on a visual; how to draw one stays with `architecture`, `conceptual-modelling`
  and `technical-writing`.
- → DEC-8

## S: Open questions beside confirmations; efficient confirmations
- Owner, verbatim: "it can also ask the wjy questions, or otehr kind of journalisetic questions
  besides confirmations , but the confimraitons shall be as maximally dialecticly efficient pas
  possible"
- Read as: (1) open questions (who, what, when, where, why, how) for discovery, when the agent cannot
  yet offer options; the decision format is for decisions. (2) ASSUMED (main session's reading, not
  the owner's words): an efficient confirmation is the fewest turns and the least text for the
  person: the agent states its understanding as numbered claims and the person marks only what is
  wrong. The planner adds: a claim the agent is unsure of is shown beside its strongest other
  reading, for the person to pick. Open as closing-round question C2.
- → DEC-9, DEC-10

## Closing decision round (answered 2026-12-20)

## C1: May we spend model time on the baseline?
- Options: A four runs (recommended); B two runs, without only; C none.
- Answer (owner): yes, all four runs (two scenarios, each once without and once with the skill,
  Sonnet subagent). If a run without the skill shows no failure, the EPIC stops and writes no skill.
- → D-4, task 1.1

## C2: What does "dialectically efficient" confirmation mean?
- Options: A numbered points, the person names what is wrong; B each point beside its strongest
  other reading; C A where sure, B where unsure (recommended).
- Answer (owner): C. Where the agent is sure, numbered points and the person names only what is
  wrong; where unsure, its reading beside the strongest other reading and the person picks.
- → DEC-10 (no longer assumed)

## C3: Can the architect's and modeller's sessions carry about 5 KB more?
- Options: A accept, preload (recommended); B load on first question; C cut the skill below 3 KB.
- Answer (owner): preload the skill in all three lead agents. This replaces the Q5 default "no net
  growth in the text the lead agents load" for the architect and modeller; `epic-planning` must
  still end net-negative in bytes.
- → D-3, RISK-3, DEC-11

## Cross-check (main session, 2026-12-20)
- `shape-kinds` will require a `## Kind` section; this change is the `general` kind.
