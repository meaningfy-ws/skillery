# Acceptance report: phase-opponents

Repository meaningfy-ws/skillery, change `openspec/changes/phase-opponents`. Written 2026-12-17.
Terms: a *workflow file* is a JSON file in a skill that lists the phases of an activity (for example
"cut a release"); an *opponent* is the role or person who attacks a phase's output before it moves
on; an *EPIC* is a planned piece of work delivered in stages; the *adversarial reader* is the
read-only agent that reads a draft against stated criteria and reports where it breaks.

## 1. In short

After the earlier `workflow-contract` change, 23 phases in five workflows (release, documentation,
devops, architecting, modelling) named a placeholder where an opponent belonged, so nothing
challenged their output. Two real defects had slipped through that gap: a false changelog highlight
("delivery runs one session per EPIC") and a documentation page that still described behaviour a
change had replaced. Now all 23 phases name a real opponent, either the adversarial reader or the
developer who receives the output. Release and documentation each gain one extra failure rule, and
the four skills that place a read say where it runs. For someone using skillery, a release, a docs
update, an architecture or a model generation is now read once by a fresh agent before it leaves the
activity. No new agent, role or workflow format was added.

## 2. What was done

- **Stage 1, [PR 655](https://github.com/meaningfy-ws/skillery/pull/655):** the acceptance tests
  (four manual scenarios, six frozen fixtures, a data test), and a new section in the reader's
  reference and agent description so a skill can place a phase read.
- **Stage 2, [PR 658](https://github.com/meaningfy-ws/skillery/pull/658):** the opponent named in
  the five workflow files, the two new failure rules (release `bump`, documentation `write`), one
  line in each of four skills saying where the read runs, a paragraph in the workflows page, a
  changelog line, and the acceptance run.

## 3. How it was done

Two small stages on one branch, `feature/phase-opponents`, tests first, with `make validate` and
`make validate-spine` green on each head. One read per workflow, at the latest phase it covers;
devops adds no read because its phases already hand output to the developer. No review agent ran
(both stages were small); the owner's merge rule was local gates, with CI advisory.

## 4. Decisions to vet

- **DEC-1 to DEC-21 (plan):** taken by recommendation while the owner was away (DEC-22, the LARGE
  appetite, is the owner's). Consequence: four opponent EPICs merged into one, devops gets no new
  read, and the design reads rest on an audit gap rather than a failure seen. Recommendation: accept.
- **D-11 (stage 1):** the reader's brief keeps its old criteria wording and adds the phase-read
  variant, instead of rewriting the line. Consequence: offer, contract and post reads keep their
  wording. Recommendation: accept.
- **Stage 2 trim of the architecture skill:** it sat 342 bytes over its prose budget, so two
  Common-mistakes rows were folded into step 3 and some wording cut. Consequence: slightly less
  prose there; undo is restoring the rows. Recommendation: accept.

## 5. Demo and assessment

The EPIC changes how an activity is read, so the four manual scenarios were run at stage 2 (2026-12-17,
the same code as now), each by one fresh adversarial reader briefed from the phase's own criteria:

| Scenario | Result |
|---|---|
| False changelog highlight (release `bump`) | found, quoting "delivery runs one session per EPIC" |
| Stale page the inventory lists (documentation `write`) | found, quoting "offers no fresh session" |
| ADR with one option (architecting `decide`) | found on ADR-0002; nothing on the sound ADR-0001 |
| Generation touching an unexpected module (modelling `generate`) | found, quoting `src/billing/` |

Against "Succeeds when" (23 phases each name an opponent with a source; the reader finds both real
defects; no new agent; at most one read added per workflow): **pass** on all four. I did not rerun
the reads, to avoid a second set of model runs; the record is `evidence/acceptance.md`.

## 6. Measurements

No measure defined beyond the pass or fail above.

## 7. Left open

- The readers raised extra points beyond the planted defects (for example, a docs-owed claim with
  no check). Two proposed criteria go to you as seeds: check each "updated with" claim by quoting
  the page passage; state each file's provenance in a generation read.
- Devops: a missing daily check-up report notifies nobody; fixing it is an `ops-watch` change.
- Sales and contract opponents are deferred with `commercial-portfolio`; `review-profiles` stays its
  own EPIC and may edit the same reader reference.

## 8. Your answer

Reply `accept phase-opponents` or `reject phase-opponents: <what is wrong>`.
