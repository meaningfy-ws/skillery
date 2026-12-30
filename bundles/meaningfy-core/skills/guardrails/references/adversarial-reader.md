# The adversarial reader

Open this when a piece may leave the company (section 1) or a methodology skill places a phase read (section 7). It adds the criteria step, the reader's
brief and its report; the dispatch rules are `SKILL.md` §5, the base report is `subagent-reports.md`.

## 1. When it applies

Will someone outside Meaningfy read it? Only four kinds count: an offer or proposal, a contract, a
public post, a client message (a sales message to a partner included). Public documentation, a
README, a changelog and release notes do not. A draft for internal review counts once it is about
to be sent. One piece takes one profile: a piece that states scope or price is an offer, whatever
its form; any other message takes the message profile. The profile is the `## Review profile`
section of the owning skill; the offer's is `proposal-writing`. If `proposal-writing` is not among
your available skills, it is not installed: it is in the plugin `meaningfy-sales` of the marketplace
`vaultsmith`, whose repository is private. Say so once, offer no install, take the message profile of
`executive-communication` and say what is lost: the offer's own criteria and attacks. A profile may name several roles: each is read by its own fresh reader,
in one batch, and the findings are merged by quotation.

## 2. The steps

The author takes the criteria from the owning skill's Review profile, adapts them to the piece and
drafts at once; the criteria travel with the draft. The reader runs before hand-over, in unattended
runs too: it reads each piece that leaves the company and never sends. The owner corrects the
criteria on receipt, which restarts the reads (§5). An internal piece needs no reader unless asked.
Then the existing checks (`rulebook check`, `writing-antipatterns`); `test-strategy` holds the loop.

## 3. The brief

The reader starts fresh from this brief and the draft, never from the dossier, the thread or the
author's reasoning. The draft is a path; a mail draft is first saved to a scratch file. The tools
come from the table `references/activity-tools.md`: for prose, the rows *Read a file or a range*
and *Search text*. The recipient line is one sentence: role, relationship, what they last asked.

```text
Goal: read <draft path> as <role> and try to break it, so its author can fix it before
<recipient, one line> reads it.
Work from this brief, the draft and the inputs below only; open no other file.
Inputs: <path: what it is>, one per line
Tools: <the tools the table gives for this read>, and no other.
Criteria (stated by the author from <skill>'s Review profile; a phase read: the phases' own,
from <workflow>.workflow.json, one <phase>: block each):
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

## 4. The report

An assessment, not a verdict: the base report and the *reviewing* fields, less the verdict. The
author revises; the owner judges.

## 5. The loop's end

At most two reads. The author revises on each finding or says in one line why not; a fresh reader
then reads the revised draft against all criteria, and its findings go to the owner with the draft.
Corrected criteria restart the count. The author never revises what the owning skill reserves to
the owner (for a contract, a number or a term that changes what a party can claim or must do): the
finding becomes an open point with its quotation, and the second brief lists that criterion as open.

## 6. No reader

When no reader can be started (tool absent, scope refusing it, depth limit), the piece is *unread*:
say so first in the hand-over or report, never call it ready to send; the session that receives it
runs the reader.

## 7. A workflow phase's read

A methodology skill's line places the read at a default workflow phase (`` `adversarial-reader` `` at
the exit of `<phase>`); the phase data alone never starts it, and documentation's `cold-read` is not
this reader. It runs once per run, at the exit of the named phase, or at the last phase the run
reaches when it ends earlier. The criteria are each covered phase's `succeeds` and `fails`, quoted,
plus the owning skill's Review profile attacks when one exists. The inputs are paths; the author saves
any command output to a file first. The brief is §3's, with the three lines of the phase read. The
findings go to the phase's proponent; §5 and §6 apply.
