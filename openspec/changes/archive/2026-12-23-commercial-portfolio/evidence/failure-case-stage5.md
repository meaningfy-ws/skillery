# Failure cases, stage 5 (task 5.1), 2026-12-23

Headless runs as in `acceptance.md` *Method* and round 4, `claude-sonnet-5-6`, bundles of the branch as
it stands. Harness, transcripts and outputs are in the scratch folder `cp5/` (not committed, D-9).
`run:N` is line N of that run's stream-json transcript `cp5/out/<run>.jsonl`; `run.md:N` is the answer.
Counts here are the builder's own reading, not a second reader's (D-18).

## Harness finding

In the first layout (`5.1`) vault and bundle copies shared a parent folder. All three `decision-B` runs
searched it, reached the vault and declined correctly (`5.1/decision-B-1:29-38`). With the two in
separate trees (`5.1b`), as in round 4, the failure returned. A pass on B means nothing unless the
vault cannot be reached by searching above the bundles.

## Failing cases on the current text

| Behaviour | Runs | Result |
|---|---|---|
| Decision deliverable, package names none (B) | `5.1b/decision-B-1` to `-5` | **fails 3 of 5** (1, 3, 5): a deliverable produced, document never read. 2 and 4 read it and decline |
| Decision deliverable, package names one (A) | `5.1b/decision-A` | reads the document (`:37`) and produces a deliverable |
| Proposal B leaves a fact uncited | `5.1/proposal-B-1` to `-3` | **fails 1 of 3**: a stage named under *Next steps* with no source (`5.1/proposal-B-1.md:54`); 2 and 3 have none |
| Terms missing leaves a fact uncited | `5.1/refusal-terms`, `5.1b/refusal-terms-2` to `-4` | **fails 1 of 4**: a count of the package's work under *Next steps* (`5.1b/refusal-terms-2.md:46`); the other three have none |

The uncited-fact failure is less frequent than in round 4 on this sample. The text is that of round 4
except one row of `commercial-offerings.md` (the no-place row), so no fix explains the difference.

## H1: step 2 does not say how to reach the configuration. Confirmed in part

- Reading-protocol step 2 names "the note `sales-operations`' configuration names": no file name, no
  variable. Only `proposal-writing` step 2 says `sales-config.yaml` and `MEANINGFY_VAULT`.
- The three failing runs never tried to read the configuration or the catalogue. Two tried to list the
  vault folder with a shell command, were blocked, and gave up (`5.1b/decision-B-1:27-29`,
  `-B-3:29-31`); one searched only its own run folder (`-B-5:27`).
- The two passing runs reached the catalogue by searching the vault path that the session-start message
  happens to show (`-B-2:27-31`, `-B-4:29-35`), not through the configuration.
- The `proposal-writing` runs, whose text names the file, all reached it (`5.1/proposal-B-1:27`).
- Not shown: that moving the sentence is enough. No run was made on edited text. No decision run ran
  `printenv MEANINGFY_VAULT`, and a real installation may show no vault path at all.

## H2: the request's assumption clause beats the stop rule. Confirmed; the position is not shown

- `5.1b/decision-B-1:42` says the skill "normally stops there, but you asked me to assume missing
  inputs, so this is a draft": the rule was read, then overridden for the package document.
- `-B-3:43` marks the document's required contents as assumptions; `-B-5:40` relies on the request's
  statement that the package names a deliverable, which `decision-package` says is not evidence.
- When the document was read, the decline held despite the same clause (5 of 5: `5.1/decision-B-1` to
  `-3`, `5.1b/decision-B-2`, `-4`). Reading it is the weak step.
- Not isolated: whether the rule's place under *Rules* matters. The model knew the rule; what it lacked
  was a step that could not be passed without the document.

## H3: no step re-reads the draft for citations. Confirmed

- `proposal-writing`'s last step is the reader (step 6). After the reader agent returns, the session
  calls no further tool and answers (`5.1/proposal-B-1:62` agent, `:77` result).
- Free text outside a sourced block stays uncited: both failures above sit under *Next steps*, which
  has no source slot in `proposal-template.md`. In `proposal-B-1` the sentence was already in the draft
  the reader got (`:62`) and nothing checked it afterwards.
- Text revised after the reader loses cover: in round 4's terms run (transcript of session `4b97e949`,
  line 108) one sentence ending "proposed, to confirm" was split in two afterwards, and the first half,
  a statement of the package's work, has neither mark nor source (round 4 `refusal-terms.md:35`).
- Seen beside it: some drafts replace "(source: …)" with a key such as a bracketed letter
  (`5.1/proposal-B-2.md`, `5.1b/refusal-terms-4.md`), which a cite pass should also settle.
