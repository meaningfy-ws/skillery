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
(`brief-round1.txt`, `brief-round2-3.txt`); no criterion names a planted flaw. Every report is kept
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
- On the clean offer no run flagged the week-six milestone in any round.
- No run returned a verdict, a score or a rewritten passage.

**Result against the bar.** The planted side meets it in every round, 9/9 for each flaw. The clean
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

## Owner's judgement

2026-12-05, after round 4: **the reader is accepted.** The leftover point on the clean offer is a
real sceptical-buyer point, not an invented flaw: no run says the named claim breaks the attack.
Recorded strictly as 2/3 against the D-19 bar on the clean side; the planted side met the bar in
every round (12/12 per flaw).
