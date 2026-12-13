# Delivery log: orchestrate-external-skills

**Status:** history, moved out of [`../design.md`](../design.md) on 2026-12-05 so that the PLAN holds
only its current text. Nothing here is a rule for the stages still open; where an entry still
binds, `design.md` restates it in its current form and names it.

## Stage 1 as planned (delivered)

### The read (D-5, as planned)

The read was split across seven readers so that each held at most about 310 KB:

| Reader | Skills | Bytes |
|---|---|---|
| A | the 8 book sets | 223,914 |
| B | `negotiation`, `hundred-million-offers`, `monetizing-innovation` | 278,711 |
| C | `mom-test`, `jobs-to-be-done`, `predictable-revenue` | 269,923 |
| D | `influence-psychology`, `obviously-awesome` | 294,375 |
| E | `storybrand-messaging`, `one-page-marketing`, `scorecard-marketing` | 305,271 |
| F | `made-to-stick`, `crossing-the-chasm` | 284,811 |
| G | `good-strategy-bad-strategy`, `high-output-management`, `technical-documentation` | 303,539 |

Each reader wrote one record per skill, `evidence/reading/<skill>.md`, with a file table (every
file, its bytes, what it adds), the goals it serves, a conflict table against the Meaningfy rules
(owning skills by bundle, the overrides of DEC-7, DEC-19, DEC-20, the PoEAA rule, `docs/rules/`), the
trigger overlap and a draft fallback sentence. Three rules for every record: paraphrase and cite
file, heading and line, copying no sentence; name files in backticks and link none; list every
file of the folder, checked by the lead against the fork tree. Reader B's three skills had a second
reader.

### The algorithm of stage 1 (as planned)

1a: check the installer in scratch folders (`evidence/install-check.md`); the lint and the tables,
test first; reader A on the book sets; the record check (file tables against the fork, a
throwaway 12-word overlap script); the owner round on conflicts not named; the two entries, the
setup docs, the sync paragraph, `make skill-inventory`, `make validate`, the pull request. 1b
repeated the read, check and owner round for readers B to G and added the three wondel entries.

### Error-matrix rows that guarded stage 1 only

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A fork lacks one of the 24 names | `--list` in task 1.1 | Stop for that skill; ask the owner |
| A short commit in `#<ref>` is rejected | the installer's clone fails | Use the full 40-character commit |
| The CLI rejects even the full commit | task 1.1 | `pin` becomes `unpinned: …`; RISK-10 |
| The CLI flags differ from 1.8.1's help | task 1.1 | Write the commands as the scratch install proved them |
| `DO_NOT_TRACK=1` does not stop the telemetry event | task 1.1 | RISK-6; the owner told in the 1.6 round |
| A second-CLI user runs both commands (retired 2026-11-29) | — | The setup heading said to run only the claude-code command |
| A record links to a fork file | `make lint` | Backticks, no links |
| A reader stops before its last file | the file table is short | Split the unfinished skills across two new readers |
| A reader skipped a file | tasks 1.5, 1.11 | That reader completes the record |
| A record copies text of the fork | the 12-word script | The reader rewrites the passage |
| The owner drops a skill | task 1.6 or 1.12 | Not registered; DEC-6 amended as a logged re-shape |
| The second CLI's install fails (retired 2026-11-29) | task 1.1 | Recorded as unverified |

## Attack record (2026-11-15)

A fresh subagent tried to break the PLAN on 2026-11-15, against the code, the installer's 1.8.1
source and both forks. Fifteen findings, all folded in: the short-commit pin (D-2, D-4, error
matrix); the missing trigger sets (D-16, task 3.4); the Vale timing (D-10, RISK-13); the table
renderer (D-7, tasks 1.2, 1.3); the pilot waiting on the wondel read (D-1, stage 1a/1b); the budget and
the generated install file (D-10, RISK-9); the stale budget exemption (D-14, error matrix); the
register spec's "one entry" (D-15, MODIFIED delta); the isolation of stage 4 runs (D-16); the
PoEAA rule and the engineering trigger set (D-10, D-16); `ALL_CHECKS` (D-11); the telemetry
opt-out (D-7, RISK-6); the bundles' `requires` (Context, RISK-12); the double load on the second
CLI and the plugin copies (D-2, D-4, RISK-14); links in records (D-5). Clean: the inline `skills:`
lists pass the lint and TC-16; no name shadows a `skills/` folder or another entry; the fork counts
match; every frontmatter name matches its folder; `--skill` takes several values.

## Gate record (2026-11-15)

The full clarity gate ran twice on 2026-11-15, each time in a fresh subagent. Run 1: 8.6; its
twelve gaps were folded in (row reading of D-11, the install-table key, the pointer sentences, the
readers' rule list, the provenance path, the routing pass rule, test ids and messages, exact
commands and links). Run 2: **8.8** (Actionability 9.0, Specificity 8.5, Consistency 8.0,
Structure 9.5, Disambiguation 8.5, Reference clarity 9.5); stage 1 alone was scored about 9.2. By
the owner's rule that 8.8 is good enough (fold the small gaps in, no third run), its ten gaps were
folded in without a new run: the trigger runs' isolation (D-16), the coverage edge cases and their
tests (D-11, TC-13, TC-14), the spec's exemption of the skill itself, the per-skill command rule
and the multi-skill form (D-10, D-2, task 1.1), the missing-skill configuration and the login
(D-16), the list of cut headings (D-14, task 3.2), and the expected table rows (task 1.2). One
gap was declined: the inline `skills:` form is enforceable, by the line check in
`dependencies_register`.

## Delivery decisions D-17 to D-27

<a id="stage-1a"></a>
### Stage 1a, PR #266

Five lenses and the tester; no reviewer labelled a finding Critical. The lead re-labelled four,
each with its reason, and fixes only those (the floor).

<a id="d-17"></a>
- **D-17** *(Critical, re-labelled; L3 W1, L4 W1 W2 W3, L5 W1, L1 S2, L2 S1, tester finding 1)*.
  `_dep_bundle` reads `bundles.yaml` itself and crashes on a non-string `bundle` or a wrongly
  shaped file. Reason for Critical: an exception there stops every lint check, so the guardrail
  goes down on one bad value. Fix: `dependencies_register` reads the names once through
  `_bundle_list` (the one validator); when it returns `None` the membership rule is skipped,
  because `bundle_gates` already reports the invalid file; a `bundle` that is not a string is
  reported as `'bundle' must be a bundle name`. The tester's bad-shape tests expect no crash and
  the `bundle_gates` message, not the membership message.

<a id="d-18"></a>
- **D-18** *(Critical, re-labelled; L1 W2, L5 W2)*. Nothing checks that the pin, the install
  commands and the skill list agree. Reason: the spec requirement "the pin is the commit that was
  read" is otherwise unenforced, and an edit to one copy installs unread text (RISK-10). Fix: for
  an entry with `bundle`, the lint requires a `pin` that starts with a 40-character commit, both
  install fields to carry `#<that commit>`, the names after `--skill` to equal `skills`, and the
  `skills@<version>` of each command to equal the `skills-cli` pin.

<a id="d-19"></a>
- **D-19** *(Critical, re-labelled; L1 W1, L2 W3)*. The setup docs offer the book sets before any
  override exists (stage 2), and the sets call themselves binding; and they tell a builder to skip
  the architecture row it needs. Reason: what an installer does by the doc today would make agents
  follow the books against `cosmic-python`. Fix: both setup sections and the CHANGELOG line say
  that until `skill-orchestration` ships the sets inform reasoning only and `cosmic-python` wins on
  a conflict, and that a bundle's rows include the bundles it requires.

<a id="d-20"></a>
- **D-20** *(Critical, re-labelled; L1 S1)*. `evidence/install-check.md` names a local scratch path
  with a user name and a session id, in a public repository. Reason: private details published.
  Fix: replace it with "a session scratch folder".

Under the floor (not fixed in this stage): the table-name prefix test and the cell expression in
`render_dependencies` (L4 W4, S1; L5 S1); the stale docstring (L4 S2); the test fixtures (L4 S3,
L5 S2); loading per entry (L4 S4, answered by D-17); the second CLI's command for
`agent-rules-books` not run (L2 W2); the telemetry check read from source, not the network (L2
S2); the installer's floating transitive dependencies (L1 S3; accepted with RISK-6); unescaped
pipes in free-text cells (tester finding 2); empty cells for an invalid entry (tester finding 3).
The tester's file is kept and committed (L2 W1). The checker passed the stage and agreed with all
four re-labels. Its two suggestions were left under the floor: D-18 rejects a pin of the form
`unpinned: …`, which D-4 still allows (moot while the full commit installs); and a command with no
`--skill` part passes `_dep_commands` (stage 2's `external-skills-install` render rejects it).

<a id="lean-revision"></a>
### Revised 2026-11-16, after EPIC `lean-skills`

Every open task of stages 2 to 4 was checked against `develop` `7d85edd`.

<a id="d-21"></a>
- **D-21 The lean standard is complete.** `skill-budget.yaml` has no `pending` key any more; only
  `over_budget` remains.

<a id="d-22"></a>
- **D-22 Room for the pointer lines (task 3.1), as measured on `7d85edd`.** `architecture` 24,576,
  `sales-conversations` 24,564, `sales-qualification` 22,530, `cosmic-python` 20,676,
  `executive-communication` 11,246, `proposal-writing` 7,828, `estimation` 6,753,
  `technical-writing` 5,574, `semantic-consulting-coach` 32,021 (`over_budget`). Superseded by
  design D-33.

<a id="d-23"></a>
- **D-23 D-14's size facts were stale.** `sales-conversations` was 24,564 bytes, not 27,977, and
  not pending; the `skill-budget.yaml` step of task 3.2 was moot.

<a id="d-24"></a>
- **D-24 DEC-9 after lean-skills (owner, 2026-11-16).** The three files held 13,088 bytes; what was
  left that restates the two authors was about 0.7 to 0.9 KB. Options: (a) keep task 3.2 as
  written; (b) cut only the lines left, one pointer per file, paying for the pointer line in
  `sales-conversations`; (c) drop DEC-9 as done. Owner's answer: **(b)**. Its current form is
  design D-14.

<a id="d-25"></a>
- **D-25 A skill with no room (owner, 2026-11-16).** A planned addition to a skill at or near
  24 KB is paid for in the same pull request by an equal cut from that skill, or the prose moves to
  a tool or a template; only when neither works does the builder ask the owner for an
  `over_budget` entry. Restated in design D-33.

<a id="stage-1b"></a>
### Stage 1b, PR #302

Five lenses, no tester (no code changed), 1,062 added lines (over the small-stage limit). No
reviewer labelled a finding Critical; the lead re-labelled one and took a missed conflict to the
owner. The lead wrote the three register entries itself instead of briefing a builder (data copied
from D-3 and the stage-1a entries); recorded as a deviation.

<a id="d-26"></a>
- **D-26** *(Critical, re-labelled; L1 W2, L2 W1, L3 W1, L4 W1, L5 W1)*. The setup-doc sentence
  named which Meaningfy skill wins, incompletely. Fix: the sentence keeps the general rule, names
  `cosmic-python` for the book sets only, says the strategy and management pair may guide
  executive writing, and points to the owner's recorded answers (the overrides' one home is stage
  2, DEC-18). Replaced in stage 2b (design D-34).

<a id="d-27"></a>
- **D-27** *(owner, 2026-11-16; L1 W1)*. A conflict the readers missed: `scorecard-marketing`
  sends a visitor's email and partial answers before submission or consent
  (`references/technical-implementation.md`, "Abandonment Recovery"). **Accepted**, no override.
  Added as a row of its record and to `inputs/stage-1b-conflicts-2026-11-16.md`.

Under the floor (not fixed in stage 1b): the install commands repeat what `source`, `pin` and
`skills` hold (L5 W2, S1); the records' fallback drafts carry full commands (L3 S1, L5 S2; stage 2
takes the command from `assets/install.md`); the free-text forms of the "Named in" column (L4 S1);
the fork's reading lists carry an affiliate tag (L1 S1; stage 2's overrides add "cite books by
title and author, never the fork's links").
