---
name: proposal-writing
description: "Produce the proposal and Statement of Work (SoW) with an explicit in/out scope boundary. Triggers: \"write a proposal\", \"draft the SoW\", \"scope boundary for this engagement\". Not for the deliverable itself (decision-package)."
license: Apache 2.0
metadata:
  purpose: proposals
  area: sales
  subject: semantic-data
  type: practice
  stage: sell
  maturity: stable
---

# Proposal Writing

A proposal drifts into open-ended discovery at a day rate with a vague "out" list; this skill
holds it to the offer of the package in hand, an explicit in/out scope boundary and the price the
package document gives. It is provisional until the first paid engagement is sold and delivered:
refine it then.

## Quick Start

Input: a deal `sales-qualification` handed over; the agency's data lead asks "which vocabulary do
we adopt first, and why?". The package document (pasted or a path) holds the offer that fits, with
its price and basis. The offer needs effort that is not in the document, so `estimation` returns
the effort and the exclusions: `<exclusion A>`, `<exclusion B>`.

Output: a proposal in SCQA form whose recommendation is `<the offer of the package>`, whose
deliverable and price are the package's fields, and a SoW whose section 4 (out) lists the
estimate's exclusions word for word, whose section 8 holds the stop/extend mechanics when the
package is a fixed frame, and whose section 9 names the clean handover.

## Workflow

**Inputs:** presale notes and prospect context (the qualification signals the coach surfaced).
**Output:** a proposal + SoW for the offer of the package in hand, with an explicit in/out scope
boundary and the package document's price.

**Step 0, the reading gate.** Before you write any part of the proposal or the SoW, load
`semantic-consulting-coach`, open its `references/commercial-offerings.md` and find the package
document by the reading protocol there. No document, and the offer is not bespoke: ask as step 2 says
and stop. Open both templates, [`assets/proposal-template.md`](assets/proposal-template.md) and
[`assets/sow-template.md`](assets/sow-template.md). Then write this line, outside the two documents:
"document read: `<path, pasted, or none: bespoke offer>`; source line: `<as *Citing* words it, filled
in>`; templates read: `<both paths>`". Name only what you opened in this session. Go on in the same
turn, unless a step below stops the draft. The draft repeats that source line, in full, wherever
*Citing* asks for the document as the source; other sources follow *Citing* too.

1. **Confirm the paid boundary.** Confirm the prospect has crossed the free→paid boundary — they
   are asking *"what do we do first, and why?"*, not *"is this relevant?"*. If they have not, this
   is still presale; do **not** write a paid proposal yet (load `semantic-consulting-coach` for
   the boundary discipline). Capture the problem, the deciding persona, the measurable outcome and
   the constraints. State the success and failure criteria from the *Review profile* below,
   adapted to this offer; once step 2 has the package document, draft at once and hand the criteria
   over with the draft.
2. **Read the package.** Load `semantic-consulting-coach` and follow all seven steps of its reading
   protocol (`commercial-offerings`), not only finding the package. Only when that gives no
   document, and none is pasted or named, ask where the offerings live, or for the document itself,
   and write no draft, not even one with gaps.
3. **Frame its offer.** State what the package delivers, from its own fields (deliverable,
   duration, price and basis, what is out). Frame it answer-first as the offer that makes
   committing safe, not as open-ended discovery. If the package names a decision deliverable,
   `decision-package` defines it.
   External skills help here; `skill-orchestration` names them, when to use them and the Meaningfy rule that wins.
4. **Settle the price.** The price and its basis come only from the package document. No price
   there: ask for it and stop, writing no draft, not even one with a gap. Another field missing:
   name it and ask. Never estimate a price. Run `estimation` only where the
   basis needs effort: take back the effort, the assumptions and the exclusions; its number never
   replaces the document's price. A bespoke offer takes effort from `estimation` and the price
   from the owner, and the output is marked "no package". The SoW scope boundary and the
   estimate's exclusions are the **same list** — keep them in lock-step (the first rule below).
5. **Write the proposal + SoW.** Copy the two templates of step 0. Write the proposal in the executive
   voice (`executive-communication`);
   write the SoW as the contractual companion that pins scope, deliverables, price, and exclusions.
   In both, commercial facts name their source as *Citing* in `commercial-offerings` says. A draft with
   a field missing, such as the terms, still cites every fact it does use. A condition,
   exclusion, assumption or input we add is marked "proposed, to confirm" and gets no source.
   "General rule" is only what `engagement-lifecycle` says, in its words, nothing added. State no
   figure or date the document does not state, not even a computed total.
6. **Have it read.** Before hand-over, read `references/adversarial-reader.md` of `guardrails`:
   it holds the brief you start the adversarial reader with, against the review profile below.
7. **Cite pass.** After the reader's revisions, apply step 7 of the protocol to the proposal and
   SoW as they will be handed over, *Next steps* and other free text included; an addition of
   ours is marked "proposed, to confirm" instead. A count of the package's work needs a source too.
   State the result in one line under the draft, outside it, and change nothing afterwards.

## Rules

The **explicit in/out scope boundary** is the discipline this skill owns. The "out" list is not
filler: it protects the boundary with the execution stage (always a separate engagement)
and pre-empts scope creep on the package's price.

- **The SoW "out of scope" list = the estimate's exclusions.** They are one list in two documents.
  If `estimation` excluded it from the number, the SoW must exclude it from the commitment.
- **Name the clean handover.** State that the execution stage is separately scoped and priced — the proposal
  earns the right to say *"from here, we can execute, or you can take this and execute with someone
  else."*
- **The price is the package document's**, never an open day-rate and never an estimate of ours.
  When the package is a fixed frame, this skill wraps the price with the **stop/extend mechanics**
  so the frame stays honest: the SoW already names the option to reduce scope, take a short
  extension, or stop cleanly with partial delivery — never silent overwork (the safeguard of a
  fixed-frame stage in `semantic-consulting-coach`). When it is not a fixed frame, the section is
  dropped.
- **Voice.** British English. The proposal is an executive artefact: answer-first, concise, every
  claim load-bearing; scope boundaries and trade-offs explicit, never hedged; the engagement's
  executive voice (`executive-communication`), not consultancy-bland. The SoW is its contractual
  companion: precise, enumerated, no marketing prose.

## Before you hand over

Read `references/scope-boundary-checklist.md` before the proposal and SoW ship: it holds the
in-scope, out-of-scope, price and handover checks, and the one invariant they serve.

| Question | If not | Action |
|---|---|---|
| Has the prospect asked "what do we do first, and why?" | it is still presale | stop; coach with `semantic-consulting-coach` |
| Does the proposal open with the recommendation? | the reader hunts for the offer | rewrite answer-first (`executive-communication`) |
| Is the price traced to a field of the package document? | the price is a guess | name the field and ask; never estimate a price |
| Is every exclusion traced to an `estimation` worksheet where effort was needed? | the list is a guess | run `estimation` for the effort |

## Review profile

The steps, and when they apply, are in `guardrails` (`references/adversarial-reader.md`).

**Succeeds** (example criterion): the budget holder can say in two minutes what they get, what it
costs and what is excluded, and has no question left before signing.
**Fails** (example criterion): a deliverable is in scope but not in the price, or priced but out
of scope.
**Reader:** a sceptical buyer who must defend the spend.
**Attacks:**
- a claim about our past work that names no engagement: no client, no year, no piece of work

## Boundary & Related Skills

**This skill OWNS:** producing the **proposal + SoW**, and the **scope-boundary (in/out)
discipline** — including, where the package is a fixed frame, the stop/extend mechanics that keep
the frame honest.

**This skill DELEGATES:**
- Effort, contingency and exclusions where the basis needs effort → `estimation` (the entry flow
  invokes it; it also stands alone). Never the price of a package.
- Executive framing and voice (SCQA, Minto pyramid, answer-first) →
  `executive-communication`.
- The decision deliverable's definition, when the package names one → `decision-package`.
- Finding the package in the package document, coaching whether/how to run it and holding the
  free→paid boundary → `semantic-consulting-coach`.
- The adversarial reader's brief → `guardrails`; this skill's own check is its *Review profile*.

**Related:** `estimation`, `decision-package`, `sales-qualification` (hands over the qualified deal and its dossier), `sales-conversations`, `executive-communication`, `semantic-consulting-coach`, `writing-antipatterns` (Contract/specification genre failure modes for the SoW half of this skill's output), `contract-practice` (the contract that follows an accepted offer).

Answers `VAL, VER, ROB, RSK` in `test-strategy`'s matrix (`references/generic-writing.md`).
