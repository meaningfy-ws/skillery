# Acceptance runs: commercial-portfolio, stage 4 (tasks 4.1, 4.2)

**Verdict: none yet.** The owner has not seen the runs. Task 4.1 is open: the proposal runs do not yet
pass on every run.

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

**Not counted yet.** A second reader, not the builder, counts (a), (b) and (c) per draft and judges
the two decision deliverable runs; the table goes here.

## Template fields (4.3)

No run met a template field that did not fit. Not proposed to the owner yet.

## Not done

- No run on a real package (DEC-16: outside this EPIC).
- The owner's verdict (4.4).
