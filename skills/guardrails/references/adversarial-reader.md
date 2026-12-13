# The adversarial reader

Open this when a piece may leave the company (section 1). It adds the criteria step, the reader's
brief and its report; the dispatch rules are `SKILL.md` §5, the base report is `subagent-reports.md`.

## 1. When it applies

Will someone outside Meaningfy read it? Only four kinds count: an offer or proposal, a contract, a
public post, a client message (a sales message to a partner included). Public documentation, a
README, a changelog and release notes do not. A draft for internal review counts once it is about
to be sent. One piece takes one profile: a piece that states scope or price is an offer, whatever
its form; any other message takes the message profile. The profile is the `## Review profile`
section of the owning skill.

## 2. The three steps

Criteria before drafting, the reader before hand-over, then the existing checks (`rulebook check`,
`writing-antipatterns`); `test-strategy` holds the loop.

## 3. Who confirms

For a piece that leaves the company, the owner confirms the criteria before drafting. For an
internal piece nobody does: the author states them, and the reader runs only on request.

## 4. Unattended runs

A scheduled run does neither step. Both run at pick-up: the owner asks an agent, in an attended
session, to finish, revise or make ready to send a draft that an unattended run made.

## 5. The brief

The reader starts fresh from this brief and the draft, never from the dossier, the thread or the
author's reasoning. The draft is a path; a mail draft is first saved to a scratch file. The tools
come from the table `references/activity-tools.md`: for prose, the rows *Read a file or a range*
and *Search text*. The recipient line is one sentence: role, relationship, what they last asked.

```text
Goal: read <draft path> as <role> and try to break it, so its author can fix it before
<recipient, one line> reads it.
Work from this brief and the draft only; open no other file.
Tools: <the tools the table gives for this read>, and no other.
Criteria (<confirmed by the owner on DATE | stated by the author>):
  Succeeds: <…>
  Fails: <…>
Attack along:
  <the Attacks bullets of the owning skill's Review profile, quoted>
Open, with the owner (second read only): <criteria already handed over as open points, or none>
Do not rewrite and do not propose wording.
Report: the base report plus the reviewing fields, without a verdict. Give your findings in order of weight; each
names the criterion it bears on. Every finding quotes the draft. Then list the criteria you have
no finding on. Give no verdict and no score. Anything you notice that matches no criterion goes
under Open questions as a proposed criterion. A point on an attack line the draft meets goes under
Open questions, not Findings.
```

## 6. The report

An assessment, not a verdict: the base report and the *reviewing* fields, less the verdict. The
author revises; the owner judges.

## 7. The loop's end

At most two reads. The author revises on each finding or says in one line why not; a fresh reader
then reads the revised draft against all criteria, and its findings go to the owner with the draft.
Corrected criteria restart the count. The author never revises what the owning skill reserves to
the owner (for a contract, a number or a term that changes what a party can claim or must do): the
finding becomes an open point with its quotation, and the second brief lists that criterion as open.

## 8. No reader

When no reader can be started (tool absent, scope refusing it, depth limit), the piece is *unread*:
say so first in the hand-over or report, never call it ready to send; the session that receives it
runs the reader.
