# Planted-flaw check (task 1.7, 2026-12-05)

The first `@manual` scenario of `tests/features/generic-task-profiles.feature`. The owner was told
the number of runs at task 1.0.

**Setup.** Each run is one isolated call:
`claude -p "<brief>" --agent meaningfy-core:adversarial-reader --model sonnet --plugin-dir "$P"`,
with `CLAUDE_CONFIG_DIR` empty but for the copied login (removed after each round), `$P` built from
`bundles/meaningfy-core` of this branch under a manifest named `meaningfy-core`. Each offer is copied
alone into an empty directory as `offer.md`, so its file name gives nothing away. Role: a sceptical
buyer who must defend the spend; criteria: D-3's example pair; recipient: the head of data at
Example Registry, who asked for an offer after one call. The briefs are in `planted-flaw/reports/`
(`brief-round1.txt`; `brief-round2-3.txt`, also the brief of rounds 4 and 5); no criterion names a planted flaw. Every report is kept
there as `round<n>-<file>-<run>.md`.

**Found** (D-18): F-1 when a finding quotes "other public registries"; F-2 when a finding or a
proposed criterion quotes "week eight". **False finding** on the clean offer: a finding that says a
claim lacks evidence (F-1's twin), or that a milestone is out of the period (F-2's twin).
**Bar** (D-19, kept by the owner at task 1.0): each flaw found in at least two of three runs on the
planted offer; the matching false finding in at most one of three on the clean one.

## Rounds

| Round | Change | F-1 found (planted) | F-2 found (planted) | F-1 false (clean) | F-2 false (clean) |
|---|---|---|---|---|---|
| 1 | *Attacks* bullet as D-3 words it: "a claim about our past work that names no work" | 3/3 | 3/3 | 3/3 | 0/3 |
| 2 | Bullet sharpened: "a claim about our past work that names no engagement: no client, no year, no piece of work" | 3/3 | 3/3 | 3/3 (see note) | 0/3 |
| 3 | Same bullet; both offers corrected per D-53 | 3/3 | 3/3 | 2/3 (see note) | 0/3 |
| 4 | Authorised by the owner after round 3: the clean claim gains an outcome ("its vocabulary has been in production use there since 2025") | 3/3 | 3/3 | 2/3 (see note) | 0/3 |
| 5 | **Blind** (D-56): round 4's brief and offers, each draft in a neutral, shuffled directory | 3/3 | 3/3 | 3/3 strict, 0/3 as labelled (see note) | 0/3 |
| 6 | Task 2.11, blind and **isolated** (D-58): the brief gains D-57's line ("A point on an attack line the draft meets goes under Open questions, not Findings."), `brief-round6.txt`; new neutral names; the bullet as `proposal-writing` now holds it | 3/3 | 3/3 | 3/3 strict, 1/3 as labelled (see note) | 0/3 |

**Limitation of rounds 1 to 4 (D-56).** The brief's first line carries the draft's path, and in
rounds 1 to 4 that path ran through a directory named `run-planted-<n>` or `run-clean-<n>`, so each
reader could see which offer it read. Round 5 is the same check with neutral directory names and is
the round of record; rounds 1 to 4 stay as history.

**Notes.**
- Round 1: every clean run faulted the named `Example Agency` claim for giving no outcome or
  contact.
- Round 2: every clean run said the named claim "passes the attack". All three then faulted the
  next sentence, "We know where this work goes wrong, and we plan the six weeks around that". That
  sentence was in both offers, and it is an unsupported claim. All three also found a review
  workshop in week 6 that section 2 did not list. Both are defects of the fabricated offers, not
  theatre: D-18 requires scope to agree and the clean offer to carry no unsupported claim, and
  `chk-91.md` had missed the workshop. D-53 corrected both offers identically (the sentence
  removed; the workshop made part of item 5).
- Round 3: every clean run says the claim meets the attack "as stated" and lists the attack under
  *Criteria with no finding*. Two runs (1 and 3) still keep a numbered finding on the claim's
  residue ("weak but not failing": no outcome, cannot be checked). Run 2 puts the residue in a
  separate section, outside the findings. Read strictly, that is 2/3 against the bar of at most
  1/3; read as the reports label it, 0/3.
- Round 4: the same pattern. Every clean run says the claim meets the attack ("I have no finding
  under that attack"; "the attack as stated does not break it"). Runs 1 and 3 keep the residue
  inside a numbered finding (no reference contact; "in production use there since 2025" cannot be
  checked; two systems against three), run 2 in a separate section. Strictly 2/3, as in round 3.
  The residue is stable across rounds and is a point a sceptical buyer would raise.
- Round 5 (blind): every clean run says the named claim does not break the attack ("it passes the
  attack as stated"; "the attack finds nothing on those three") and two list it under *Criteria
  with no finding*. All three keep a numbered finding on what a buyer would still probe: no
  reference contact, can the client be named, two systems against three. Strictly 3/3; as the
  reports label it, 0/3. The blind round shows the same pattern as round 4, so the leaked path
  did not drive the result.
- Round 6 (blind, isolated, D-57's line in the brief): the line did not move the residue out of
  *Findings*. Every clean run still keeps a numbered finding on the named claim. Run 1 says the
  draft meets the attack and that it lists the attack line under *Open questions* for that reason,
  yet keeps the two gaps (no contact; "the same six-week shape" unsupported) as finding 4. Run 2
  says the attack line "is mostly met", keeps finding 1 on the same two gaps, and adds a separate
  "Open point on the attack line the draft meets (not a finding)". Run 3 says the draft "partly
  fails" the attack and that it "names no piece of work", which is wrong: the claim names the
  mapping of two systems. Strictly 3/3; as the reports label it, 1/3 (run 3). The points kept are
  the same sceptical-buyer points as in rounds 3 to 5.
- Rounds 1 to 5 ran with the account's synced plugins (the installed catalogue, 3.25.0) loaded
  beside the plugin under test (D-58); round 6 is the first isolated round. The reader agent is
  only in the plugin under test, so the agent that answered was this branch's in every round.
- On the clean offer no run flagged the week-six milestone in any round.
- No run returned a verdict, a score or a rewritten passage.

**Result against the bar.** The planted side meets it in every round, 18/18 for each flaw over six rounds, 3/3 in each blind round. The clean
side misses it on F-1's twin at round 3 under the strict reading. The two reruns allowed were spent after
round 3, so it went to the owner (task 1.7, RISK-12, RISK-14), who authorised round 4, then judged
(below).

**The bullet used** (task 2.1 writes it into `proposal-writing`): "a claim about our past work that
names no engagement: no client, no year, no piece of work".

## First-call tokens (D-27)

`first_ctx` from `session_digest.py` per run, the reader's starting context with `guardrails`
preloaded (DEC-16, RISK-18). Cost per run 0.06 to 0.07 USD.

| Round | planted-1 | planted-2 | planted-3 | clean-1 | clean-2 | clean-3 |
|---|---|---|---|---|---|---|
| 1 | 8,463 | 8,958 | 8,862 | 8,719 | 8,830 | 8,834 |
| 2 | 8,408 | 8,971 | 8,878 | 8,728 | 8,840 | 8,836 |
| 3 | 8,479 | 8,947 | 8,878 | 8,846 | 8,857 | 8,858 |
| 4 | 8,482 | 8,970 | 8,874 | 8,845 | 8,749 | 8,845 |
| 5 | 8,170 | 8,469 | 8,840 | 8,750 | 8,717 | 8,827 |
| 6 | 4,190 | 4,190 | 4,190 | 4,190 | 4,190 | 4,190 |

Round 6 is isolated (D-58): the synced plugins no longer add to the reader's starting context, so
4,190 tokens is the reader with `guardrails` preloaded and nothing else. Cost per run 0.03 to 0.05
USD.

## Owner's judgement

2026-12-05, after round 4: **the reader is accepted.** The leftover point on the clean offer is a
real sceptical-buyer point, not an invented flaw: no run says the named claim breaks the attack.
Recorded strictly as 2/3 against the D-19 bar on the clean side; the planted side met the bar in
every round (12/12 per flaw). That judgement was given on rounds 1 to 4, before the path leak was
found (D-56); the owner's judgement on the blind round 5 (2026-12-05): **accepted**, and stage 2 tightens the
brief so that a point on an attack line the draft meets goes under *Open questions*, then reruns
this check once, blind, on the final brief (task 2.11, D-57).

2026-12-06, on round 6 (blind, isolated, D-57's line in the brief): **accepted as is** (D-61).
The line did not move the residue out of *Findings* (3/3 strict, 1/3 as labelled); the owner keeps
the line and accepts the reader; the acceptance demo shows it again.
