# Acceptance report: a commercial portfolio of packages

2026-12-23. An *epic* is one planned piece of work; this one is called `commercial-portfolio`. A *skill*
is a set of written instructions an AI assistant follows. A *package* is one commercial offer of
Meaningfy, described in its own document with its stages, price and terms. A *pull request* (PR) is a
proposed change to the repository.

## In short

The sales and consulting skills carried one offer's stages, durations and price basis as if it were the
only thing Meaningfy sells, so an assistant could describe the wrong offer to a client. They now carry
only the general commercial rules. For each piece of work the assistant reads the document of the
package you name, takes the price and terms from it, names that source, and says what is missing
instead of inventing it. Package documents stay outside the repository; each installation says where
they are.

## What was done

- **Template, general rules and the three skills** that coach a sale, write a proposal and produce a
  client's decision document were changed to read a package ([PR 593](https://github.com/meaningfy-ws/skillery/pull/593)).
- **The offer catalogue** (the sales assistant's list of offers) became an index of packages, with no
  price ranges ([PR 605](https://github.com/meaningfy-ws/skillery/pull/605)), with a worked example and
  a release note ([PR 780](https://github.com/meaningfy-ws/skillery/pull/780)).
- **The other sales texts** now take the price from the package document
  ([PR 861](https://github.com/meaningfy-ws/skillery/pull/861)).
- **Set-up on installation** and four rounds of fixes from trial runs
  ([PR 889](https://github.com/meaningfy-ws/skillery/pull/889)). You rejected that result.
- **A fix stage:** the decision-document skill must read the package first, a missing price stops the
  proposal, and the proposal is re-read for missing sources
  ([PR 901](https://github.com/meaningfy-ws/skillery/pull/901)).
- **Your verdict on the trial runs** was recorded ([PR 902](https://github.com/meaningfy-ws/skillery/pull/902)).

## How it was done

Each fact has one home: general rules in the skills, package facts in the package document. An
automatic check fails if a skill file states a duration or an amount. Behaviour was tried with
unattended assistant runs on invented packages; a second reader, who had not written the fixes, counted
the results from the third round on.

## Decisions to vet

Already settled by you and not repeated here: the changes to the sales texts, that the two roadmap
ideas merged into this epic add only the postponed work steps below, and that a recommendation sentence without a source is not a
commercial fact.

- **Where packages are listed.** The offer catalogue was assumed to be the place an installation names;
  if you want another place, set-up and the skills change. Recommendation: keep it.
- **Two design rules were proposed, not stated by you:** the repository holds a template and general
  rules but never a package's price or terms; and services are described once, with packages naming
  them. Recommendation: confirm both.
- **The "document read" line.** Before writing a decision document the assistant should say which
  package document it read. In one of two trial runs on the same text it read the document but did not
  say so. Recommendation: accept, and fix only if you see it in real use.
- **How finely a source is given.** The trial counts accept one source line under a table or list. The
  written rule asks for a source on each sentence, line or cell, and by that reading only one of the five
  final proposal drafts passes. Recommendation: change the written rule to match what you accepted.
- **Length of the reading rules.** The plan capped their file at 3 KB; it is 3.7 KB, because fixes
  needed the words. Recommendation: accept.

## Demo and assessment

**Run:** proposals for two invented packages (the second three times), four cases that must stop or
ask (terms missing, price missing, a free deliverable, no known location), and the decision document
for a package that names one and a package that names none. **Success measure:** the assistant works
from the named package and names the source of every commercial fact.

**Seen in the last round:** all six proposal and refusal cases pass, under your ruling that the
recommendation sentence is not a commercial fact; the decision document is produced for the first
package and declined for the second. **Verdict so far: you accepted these runs on 2026-12-23.**

Limits: one run per case except the second package; no real package and no real installation was used.
The last round did not repeat the other written manual scenarios (price below our own estimate, a term
written in words, the location taken from the offer catalogue). Details, including all earlier rounds,
are in [`acceptance.md`](acceptance.md).

## Measurements

| Target in the plan | Measured |
|---|---|
| Six proposal and refusal cases pass | 6 of 6, under your ruling (4 of 6 by the earlier count) |
| Decision document produced when named, declined when not | 2 of 2 |
| No skill file states a duration or amount; the template's fields are listed once | the automatic check passes |
| Reading rules at most 3 KB | 3.7 KB, missed |

## Left open

- **Eleven sales and contract work steps still lack a named challenger** (a role that argues against a
  draft). You postponed them inside this epic, so it cannot be archived until they are done or moved.
  Recommendation: move them to their own roadmap entry, so this epic can close.
- The proposal-writing agent's own text still says it returns a draft when the price is missing, while
  the skill now writes none. It was not run. It and the other minor review findings are listed in
  [issue 862](https://github.com/meaningfy-ws/skillery/issues/862).
- The decision document leaves its heading line (package and stage) without a source.
- One planned requirement text is too long for the strict specification check; it is shortened at
  archiving.
- Practice documents and sales pipelines still use today's stage names; to revisit when a second real
  package is sold.
- Whether the template fits a real package is shown only by your first real use.

## Your answer

Reply `accept commercial-portfolio` or `reject commercial-portfolio: <what is wrong>`. On accept, this
PR is merged, any owed user documentation is written, the epic is archived when the postponed steps
allow it, and its branch is closed.
