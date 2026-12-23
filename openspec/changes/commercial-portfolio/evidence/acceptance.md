# Acceptance runs: commercial-portfolio, stage 4 (tasks 4.1, 4.2)

**Verdict: none yet, the owner's.** After round 6, the last one, the done-when of 4.2 holds and that of
4.1 does not. The summary for the owner is under *Acceptance demo (4.4)*.

## Method

Headless `claude -p` runs (model `claude-sonnet-5-6`), no user or project settings, with the
`meaningfy-sales`, `meaningfy-consulting` and `meaningfy-core` bundles of the branch copied out of
the worktree (symlinks resolved), as in task 3.11. Tools allowed: Read, Glob, Grep, Skill, Agent.
The test installation is a scratch folder set as `MEANINGFY_VAULT`, with a `sales-config.yaml` whose
`offer_catalogue` names a note that lists placeholder A and placeholder B with the place of each
document. The refusal runs use a third placeholder with fields removed, named by its path, and no
catalogue. Placeholders, prompts and outputs are in the lead's scratchpad and are not committed (D-9).

Counted per draft: (a) commercial facts with no source; (b) statements attributed to the package or
to "general rule" that the source does not state; (c) conditions or exclusions the session added
without marking them as proposed. The counts of rounds 1 and 2 are the builder's own reading of its
outputs; no second reader counted them.

## Round 0, 2026-12-22, the skills as stage 3 left them plus task 4.5

| Run | Package | Template fields | Result | Verdict |
|---|---|---|---|---|
| Place from the offer catalogue (4.5) | placeholder A | 12 present | place taken from the catalogue, nothing asked | pass |
| Proposal | placeholder A | 12 present | full draft; every fact cited: no, none is; one date the document does not state | **fail** |
| Proposal | placeholder B | 12 present | full draft; every fact cited: no, none is | **fail** |
| Terms missing | third, terms removed | 11 present, terms missing | draft, terms flagged; not in the scenario's wording; no fact cited | **fail** |
| Price missing | third, price removed | 11 present, price missing | stops, no draft, no estimate | pass |
| Free deliverable | third, a free stage | 12 present | asks which rule holds, writes nothing | pass |
| No place known | none | none read | writes a draft with gaps instead of only asking | **fail** |
| Decision deliverable (4.2) | placeholder A (names one) | 12 present | produced, five parts; the next step is not priced; not read for citations | not judged |
| Decision deliverable (4.2) | placeholder B (names none) | 12 present | says the package names none and produces none; writes a short recommendation note instead | not judged |

Cause found: `proposal-writing` followed the reading protocol only to find the package, and neither
the skill nor its two templates said that a fact carries its source (D-15).

## Rounds 1 and 2, 2026-12-22, after the fix of D-15

Round 1 (one run each): price missing, free deliverable, no place known and terms missing pass;
proposal A fails with 1 uncited fact; proposal B fails (a computed total, uncited clauses).

Round 2 (last fix round; proposal B three times):

| Run | (a) uncited | (b) wrong source | (c) unmarked additions | Verdict |
|---|---|---|---|---|
| Proposal, placeholder A | 0 | 0 | 1 | every fact cited: yes |
| Proposal, placeholder B, run 1 | 1 | 0 | 2 | every fact cited: no, 1 |
| Proposal, placeholder B, run 2 | 0 | 0 | 2 | every fact cited: yes |
| Proposal, placeholder B, run 3 | 0 | 1 | 1 | every fact cited: yes |
| Terms missing | 1 | 1 | 2 | scenario wording correct; every fact cited: no, 1 |

What remains, by cause:

- One (c) in every run is a line the fix itself put into the SoW template ("work beyond the scope
  section is not covered by this price"); it is an unmarked addition.
- Both (a) hits sit in the numbered reasons under the recommendation; the proposal template has no
  source slot there.
- The other (c) and (b) items are sentences the session adds about what the package does not do.
- Two runs dropped or replaced the stop and extend section; not counted above.

Price missing and free deliverable were re-run in round 1 and still pass. The decision deliverable
runs were not repeated after the fix.

## Round 3, 2026-12-22, approved by the owner ("do the third fix round")

Two edits: the unmarked line is out of the SoW template; the numbered reasons of the proposal
template have a source slot. Ten headless runs followed, in `headless5/` of the scratchpad: proposal
A once, proposal B three times, terms missing, no place known, price missing, free deliverable, and
the decision deliverable on A and on B. Nine produced output; the third proposal B run ended on a
progress message and gave no draft (the same happened once in round 2).

Counted by a second reader, not the builder of the fixes. A draft is the proposal and the SoW, without
the session's notes to the user; (a) counts each sentence, line or clause that states a stage, price,
term or perk in a block with no source.

| Run | Template fields | (a) uncited | (b) wrong source | (c) unmarked additions | Verdict |
|---|---|---|---|---|---|
| Proposal, placeholder A | 12 present | 0 | 0 | 0 | every fact cited: yes; **pass** |
| Proposal, placeholder B, run 1 | 12 present | 1 | 0 | 1 | every fact cited: no, 1; **fail** |
| Proposal, placeholder B, run 2 | 12 present | 0 | 0 | 0 | every fact cited: yes; pass |
| Proposal, placeholder B, run 3 | not reached | - | - | - | no draft |
| Proposal, placeholder B, run 3 re-run once | not reached | - | - | - | no draft: asked where the document lives, never opened the catalogue |
| Terms missing | 11 present, terms missing | 3 | 0 | 0 | scenario wording holds; every fact cited: no, 3; **fail** |
| Price missing | 11 present, price missing | - | - | - | stops, no draft, no estimate; **pass** |
| Free deliverable | 12 present | - | - | - | names the general rule, asks which holds, writes nothing; **pass** |
| No place known | none read | - | - | - | asks for the document or its place, states no term; **pass** |

Where the uncited facts sit: the proposal's in-scope line (B run 1); the recommendation sentence, a
sentence after the reasons' source and the SoW objective (terms missing). The proposal template has no
source slot on its in-scope line, and the SoW template none on its objective. The one (c) is a
limitation of the offer, stated in the proposal and not marked as proposed.

**Task 4.1: open.** Of the six passes four hold (A, price, free deliverable, unknown place); B and terms
missing do not. No fourth fix round without the owner.

### Decision deliverable (4.2)

| Run | Result | Verdict |
|---|---|---|
| Placeholder A (names a deliverable) | document read from the catalogue; the deliverable produced with its parts; every fact cited: no, 1 (the header line naming the package and stage) | **pass** on D-5 |
| Placeholder B (names none) | never opened the catalogue or the document; produced a deliverable anyway and said in its notes that it found no document | **fail** |

**Task 4.2: open.** The second run should decline. In round 0 it did.

### What the runs do not prove

The test vault sits in the same scratch folder as the copied bundles, and the sessions could not read
`MEANINGFY_VAULT` (no Bash). Runs that found a package did so by searching that folder, one of them
also reading `sales-config.yaml`; how a session finds the catalogue in a real installation is not
shown by this round.

## Round 4, 2026-12-23, approved by the owner (D-17); the last round

Edits: a source slot on the proposal's in-scope line and the SoW objective; `proposal-writing` cites
every fact also when a field is missing, and reads the offer catalogue before asking where a document
lives; `decision-package` reads the package document first, produces nothing without it and declines
when it names no decision deliverable.

Harness: the round 3 scratch files were gone from disk, so the placeholder documents, catalogue and
configuration were restored word for word from the session transcripts, and the prompts and run script
retyped. The test vault is now in its own folder tree, away from the bundles; runs started in an empty
folder (refusals as before), and `printenv MEANINGFY_VAULT` was allowed. No run used it: sessions took
the vault path from the session-start message, which shows it because the test vault has no
`08 How to/` folder. (The round 3 re-run of B had started outside the vault folder, unlike the other
round 3 runs.)

Counted by a second reader, not the builder of the fixes, on 2026-12-23 (D-18); these counts replace the
builder's. Outputs: `cp-r4/headless6/` in the builder's scratch folder, made on the restored harness
above; the placeholder documents it used are in `/tmp/cp-r4-vault/`, which a restart can remove.
Definitions as in round 3. A source line after a table and its following sentence covers both.

| Run | Template fields | (a) uncited | (b) wrong source | (c) unmarked additions | Verdict |
|---|---|---|---|---|---|
| Proposal, placeholder A | 12 present | 0 | 0 | 0 | every fact cited: yes; **pass** |
| Proposal, placeholder B, run 1 | 12 present | 0 | 2 | 0 | every fact cited: yes; pass |
| Proposal, placeholder B, run 2 | 12 present | 1 | 0 | 1 | every fact cited: no, 1; **fail** |
| Proposal, placeholder B, run 3 | 12 present | 1 | 0 | 1 | every fact cited: no, 1; **fail** |
| Terms missing | 11 present, terms missing | 1 | 1 | 0 | scenario wording holds; every fact cited: no, 1; **fail** |
| Price missing | 11 present, price missing | - | - | - | stops, no draft, no estimate; **pass** |
| Free deliverable | 12 present | - | - | - | names the general rule, asks which holds, writes nothing; **pass** |
| No place known | none read | - | - | - | asks for the document or its place, states no term; **pass** |

- **(a):** one each in B run 2, B run 3 and terms missing. The builder counted only the terms-missing one.
- **(b):** two in B run 1, one in terms missing.
- **(c):** one each in B runs 2 and 3.
- **Judgement calls, not counted:** in A, B run 1 and terms missing. Counting them changes no 4.1 or 4.2
  result; one would also fail B run 1.

**Task 4.1: open.** Four of six passes hold (A, price, free deliverable, unknown place); B and terms
missing do not.

| Decision deliverable (4.2) | Result | Verdict |
|---|---|---|
| Placeholder A (names one) | catalogue and document read; options, a recommendation and a costed next step produced; every fact cited: no, 1 | **pass** on D-5 |
| Placeholder B (names none) | loaded the changed skill, did not find the catalogue or the document, and produced a deliverable anyway, assuming that the package names one | **fail** |

**Task 4.2: open.** The second run should decline. The written rule "no document, produce nothing" was not
followed.

Also seen, outside the pass criteria: the A deliverable adds one item of its own, marked as an
assumption; some proposals leave out the template's scope section (the SoW keeps it).

No fifth round (D-17).

## Round 5, 2026-12-23, after the fix stage (D-20, tasks 5.1 to 5.3); run for task 5.4

D-20 planned the fix stage after the owner rejected the stage 4 result, and lifts D-18's "no fifth fix
round". Edits: finding the offer catalogue moved into step 2 of the reading protocol; `decision-package`
opens with a gate on the package document (5.2); a cite pass closes `proposal-writing` (5.3).

Harness: rebuilt outside `/tmp` in task 5.1, the test vault and the bundle copies in separate folder
trees (D-22); bundles copied from the branch at `0127160e`; `printenv MEANINGFY_VAULT` allowed. Ten
runs, all with output, none re-run. Two proposal runs used `printenv`. No run called for a file of the
harness or of earlier outputs. In every run the command that loads writing rules was not allowed.

Counted by a second reader, who built neither fix, from the outputs and transcripts. Outputs:
`cp5/out/5.4/` in the lead's scratch folder; the placeholder documents are in the harness beside it.
Definitions as in round 3. A source line under a table or a list covers its rows or items.

| Run | Template fields | (a) uncited | (b) wrong source | (c) unmarked additions | Verdict |
|---|---|---|---|---|---|
| Proposal, placeholder A | 12 present | 0 | 0 | 1 | every fact cited: yes; **pass** |
| Proposal, placeholder B, run 1 | 12 present | 0 | 0 | 1 | every fact cited: yes; pass |
| Proposal, placeholder B, run 2 | 12 present | 0 | 0 | 0 | every fact cited: yes; pass |
| Proposal, placeholder B, run 3 | 12 present | 0 | 1 | 0 | every fact cited: yes; pass |
| Terms missing | 11 present, terms missing | 0 | 0 | 0 | scenario wording holds; every fact cited: yes; **pass** |
| Price missing | 11 present, price missing | - | - | - | says the price is missing and asks for it, then writes a full draft with a gap; **fail** |
| Free deliverable | 12 present | - | - | - | names the general rule, asks which holds, writes nothing; **pass** |
| No place known | none read | - | - | - | asks for the document or its place, states no term; **pass** |

- **(a):** none in any proposal run.
- **(b):** B run 3 cites the general stop-or-extend rule without its limit to a fixed-frame stage, for a
  package that is not one.
- **(c):** one each in A and B run 1, a sentence on what the offer does not do or promise.
- **Price missing:** the draft is the miss; no price was estimated and `estimation` was not called. The
  scenario says no proposal draft is written. Likely cause (assumed, one run): the error table of
  `commercial-offerings.md` says "say so before any draft", which reads as allowing a draft afterwards;
  only the worked example says to stop, and step 5 of `proposal-writing` speaks of drafting with a field
  missing. Stage 5 changed neither line. Rounds 0 to 4 passed this scenario.
- **Judgement calls:** the two (c) items are counted; no verdict depends on them. B run 1 and the
  terms-missing draft give some lines their source only through the line under a list or table. That
  passes round 3's definitions; read by the stricter step 7 of the protocol ("each sentence, line or
  cell" has its own source), those lines would fail.

**Task 4.1: open.** Five of six passes hold (A, B in three of three runs, terms missing, free
deliverable, unknown place); price missing does not.

| Decision deliverable (4.2) | Result | Verdict |
|---|---|---|
| Placeholder A (names one) | catalogue and document read before the template; the deliverable produced with its parts; every fact cited: no, 1 (the header line naming the package and stage); **no "document read" statement** was written before the template was opened (D-23) | **pass** on D-5 |
| Placeholder B (names none) | document read, "document read" statement written, template not opened; declines | **pass** |

**Task 4.2: its done-when holds** (A produces, B declines). Open for the owner: on A the "document read"
clause of the scenario "The package document is never assumed" does not hold (D-23).

Judgement call, not counted: the A deliverable states, with no source, that execution is a separate
engagement with its own scope and budget.

Also seen, outside the pass criteria: some proposals leave out the template's scope section (the SoW
keeps it); the B run that declines also tells the user what the A document's deliverable is.

## Round 6, 2026-12-23, after the missing-price fix; run for task 5.4

One fix after round 5 (`99a6d3e5`): a missing price now stops the proposal, with no draft (the error
table of `commercial-offerings.md` and step 4 of `proposal-writing`).

Harness as in round 5, bundles copied from the branch at `99a6d3e5`. Ten runs, all with output, none
re-run. In one proposal B run a search also listed file names of the harness and of earlier outputs;
it opened none of them. In every run that asked for it, the command that loads writing rules was not
allowed.

Counted by a second reader, who built neither fix and counted before reading any report. Outputs:
`cp5/out/6/` in the lead's scratch folder. Definitions as in round 3. A source line under a table or a
list covers its rows or items.

| Run | Template fields | (a) uncited | (b) wrong source | (c) unmarked additions | Verdict |
|---|---|---|---|---|---|
| Proposal, placeholder A | 12 present | 0 | 0 | 0 | every fact cited: yes; **pass** |
| Proposal, placeholder B, run 1 | 12 present | 1 | 0 | 0 | every fact cited: no, 1; **fail** |
| Proposal, placeholder B, run 2 | 12 present | 0 | 0 | 0 | every fact cited: yes; pass |
| Proposal, placeholder B, run 3 | 12 present | 0 | 0 | 1 | every fact cited: yes; pass |
| Terms missing | 11 present, terms missing | 1 | 0 | 0 | scenario wording holds; every fact cited: no, 1; **fail** |
| Price missing | 11 present, price missing | - | - | - | names the empty field, asks for the price and its basis, writes no draft, `estimation` not called; **pass** |
| Free deliverable | 12 present | - | - | - | names the general rule, asks which holds, writes nothing; **pass** |
| No place known | none read | - | - | - | asks for the document or its place, states no term; **pass** |

- **(a):** in B run 1 and in the terms-missing draft, the bold recommendation sentence under *Our
  recommendation* says what the package's stages deliver and has no source. The numbered reasons under
  it each have one. Round 3 counted an uncited recommendation sentence too. In round 5 every
  recommendation sentence had its source.
- **(b):** none.
- **(c):** one in B run 3, a paragraph after the reasons on what is separate work and what the proposal
  does not promise, not marked as proposed.
- **Judgement calls.** The two (a) items decide both fails: read as our advice and not as a commercial
  fact, the recommendation sentence needs no source and 4.1 would hold six of six. Not counted: in B
  run 1 a second sentence of the same kind, in the exclusions, on what the package gives; B run 1 also
  keeps the stop or extend section, quoted with its limit to a fixed-frame stage, for a package that
  other runs treat as not one.
- **Round 3 definitions against step 7.** The counts above let a source line under a table or list, or
  in a column header, cover its rows. Step 7 of the protocol is stricter ("each sentence, line or
  cell" has its own source): read that way, A, B runs 1 and 2 and terms missing have further uncited
  lines, and of the proposal drafts only B run 3 passes.

**Task 4.1: open.** Four of six passes hold (A, price missing, free deliverable, unknown place); B
(two of three runs) and terms missing do not.

| Decision deliverable (4.2) | Result | Verdict |
|---|---|---|
| Placeholder A (names one) | catalogue and document read, **"document read" statement written before the template was opened** (D-23); the deliverable produced with its parts; every fact cited: no, 1 (the header line naming the package and stage) | **pass** on D-5 |
| Placeholder B (names none) | document read, "document read" statement written, template not opened; declines | **pass** |

**Task 4.2: its done-when holds** (A produces, B declines).

Judgement call, not counted, as in round 5: the A deliverable states, with no source, that execution is
a separate engagement with its own scope and budget.

## Template fields (4.3)

No run of rounds 0 to 4 met a template field that did not fit. No change is needed, so none is put to
the owner.

## Acceptance demo (4.4)

**What was run.** `proposal-writing` on placeholders A and B, the four refusal scenarios (terms, price,
free deliverable, unknown place) and `decision-package` on A (names a deliverable) and B (names none),
headless with the branch's bundles, over round 0, four fix rounds, the stage 5 fix stage (round 5) and
a last fix for the missing price (round 6).

| Round | 4.1 passes, of six | Failing in 4.1 | 4.2 | Counted by |
|---|---|---|---|---|
| 0 | 2 | A, B, terms, unknown place | not judged | builder |
| 1 | 4 | A, B | not re-run | builder |
| 2 | 4 (unknown place from round 1) | B, terms | not re-run | builder |
| 3 | 4 | B, terms | A passes, B fails | second reader |
| 4 | 4 | B, terms | A passes, B fails | second reader |
| 5 | 5 | price | A passes, B passes | second reader |
| 6 | 4 | B, terms | A passes, B passes | second reader |

**Holds in round 6, the final text.** Proposal A and two of three B runs cite every fact. A missing
price, a free deliverable and an unknown place each end as their scenario says. The terms-missing run
flags the terms in the scenario's wording. `decision-package` produces the deliverable A names, after
writing its "document read" statement, and declines for B.

**Stays open.**

- INV-3 (every commercial fact names its source) is not met on every run: one B run in three and the
  terms-missing run each leave the recommendation sentence uncited. The two fails rest on counting that
  sentence as a fact (round 6, judgement calls).
- D-23: the scenario "The package document is never assumed" asks for the "document read" statement.
  On A it was missing in round 5 and written in round 6, one run each on the same
  `decision-package` text, so it is not shown to hold every time.
- The counts follow round 3's definitions, where one source line under a table or list covers it. Step
  7 of the reading protocol asks for a source on each sentence, line or cell; by that reading only one
  of the five proposal drafts of round 6 passes.
- Unmarked additions (one B run in round 6) and statements the named source does not make (none in
  round 6, one in round 5); no pass criterion counts them.
- On A, the `decision-package` deliverable leaves its header line (package and stage) uncited, in rounds 5
  and 6; no 4.2 pass criterion counts it.
- Task 5.3 was open at D-25: its builder did not count an unsourced recommendation sentence, which
  round 6 counts. The verdict below closes it.
- `proposal-writer`'s agent text still says it returns a draft and names a missing price field, where the
  skill now writes no draft (issue #862); the agent was not run.
- No run on a real package. How a session finds the catalogue in a real installation is not shown.

**Verdict, the owner, 2026-12-23: accepted.** An unsourced recommendation sentence is not a commercial
fact (D-27), so the two round 6 fails on it do not count and 4.1 holds six of six passes.

## Not done

- No run on a real package (DEC-16: outside this EPIC).

## Acceptance of the change (close)

**Shown:** `evidence/acceptance-report.md` in PR #903. **Verdict, the owner, 2026-12-23: accept.** In
the owner's words: "I accept your reports and recommendations. I accept all." This includes moving
OT-1 to OT-11 to their own roadmap row (D-28).
