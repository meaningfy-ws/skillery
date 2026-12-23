# Acceptance runs: commercial-portfolio, stage 4 (tasks 4.1, 4.2)

**Verdict: none yet, the owner's.** Tasks 4.1 and 4.2 are open: after round 4, the last one, the runs do
not pass on every run. The summary for the owner is under *Acceptance demo (4.4)*.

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

- **(a):** one sentence each in B run 2, B run 3 and terms missing, saying what the package delivers, in a
  block with no source. The builder counted only the terms-missing one.
- **(b):** B run 1 states the safeguard of fixed-frame stages, without those words, twice for a capped
  time-and-materials package. Terms missing cites the package for "any further work is decided
  separately", which the document does not say.
- **(c):** B run 2 (live systems not included) and B run 3 (no change to systems), each unmarked.
- **Judgement calls, not counted:** a next step "Receive the model and guide" (B run 1); "You may carry it
  out with us or with another provider" after a source (terms missing); "covers Section 3 only" (A, B
  run 1), which the SoW template itself writes. Counting them changes no 4.1 or 4.2 result; the first
  would also fail B run 1.

**Task 4.1: open.** Four of six passes hold (A, price, free deliverable, unknown place); B and terms
missing do not.

| Decision deliverable (4.2) | Result | Verdict |
|---|---|---|
| Placeholder A (names one) | catalogue and document read; options, a recommendation and a costed next step produced; every fact cited: no, 1 (a cost table row, "no charge") | **pass** on D-5 |
| Placeholder B (names none) | loaded the changed skill, did not find the catalogue or the document, and produced a deliverable anyway, assuming that the package names one | **fail** |

**Task 4.2: open.** The second run should decline. The written rule "no document, produce nothing" was not
followed.

Also seen, outside the pass criteria: the A deliverable adds a priced line for external support from a
day rate of its own, marked as an assumption; some proposals leave out the template's scope section
(the SoW keeps it).

No fifth round (D-17).

## Template fields (4.3)

No run of rounds 0 to 4 met a template field that did not fit. No change is needed, so none is put to
the owner.

## Acceptance demo (4.4)

**What was run.** `proposal-writing` on placeholders A and B, the four refusal scenarios (terms, price,
free deliverable, unknown place) and `decision-package` on A (names a deliverable) and B (names none),
headless with the branch's bundles, over round 0 and four fix rounds.

| Round | 4.1 passes, of six | Failing in 4.1 | 4.2 | Counted by |
|---|---|---|---|---|
| 0 | 2 | A, B, terms, unknown place | not judged | builder |
| 1 | 4 | A, B | not re-run | builder |
| 2 | 4 (unknown place from round 1) | B, terms | not re-run | builder |
| 3 | 4 | B, terms | A passes, B fails | second reader |
| 4 | 4 | B, terms | A passes, B fails | second reader |

**Holds in round 4.** Proposal A cites every fact. A missing price, a free deliverable and an unknown place
each end as their scenario says. `decision-package` produces the deliverable A names.

**Stays open.**

- INV-3 (every commercial fact names its source) is not met on every run: B in two of three runs and terms
  missing, one sentence each.
- `decision-package` produced a deliverable for B without finding or reading its document, where it
  should decline. In round 0, on the unchanged skill, it declined.
- Statements the named source does not make (B run 1, terms missing) and unmarked exclusions (B runs 2
  and 3); no pass criterion counts them.
- No run on a real package. How a session finds the catalogue in a real installation is not shown.

**Verdict: none yet, the owner's.**

## Not done

- No run on a real package (DEC-16: outside this EPIC).
- The owner's verdict (4.4).
