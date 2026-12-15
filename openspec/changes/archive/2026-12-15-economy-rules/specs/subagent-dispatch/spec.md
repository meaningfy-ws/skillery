## ADDED Requirements

### Requirement: An idle gap past the cache's lifetime is a reset point, not a wait
`guardrails` session hygiene SHALL state that a gap longer than the prompt cache's lifetime is a
reset point and not a pause to wait in, and that a lead with nothing to do ends its turn; it SHALL
name the gap by the key `idle_reset_minutes` in `assets/session-thresholds.json` and SHALL hold no
number for it in prose (economy-rules DEC-9).

#### Scenario: The lead has nothing to do
- **WHEN** a lead has dispatched its workers and awaits their notices
- **THEN** it ends its turn rather than waiting, and the guidance calls a later gap past the cache's lifetime a reset point

#### Scenario: The number is looked for in prose
- **WHEN** a contributor reads `guardrails` §6 for the idle gap
- **THEN** it names `idle_reset_minutes` and no number of minutes

### Requirement: A stage merge inside an EPIC is a task boundary
A stage merge inside an EPIC SHALL be a task boundary in `guardrails` session hygiene: the stage's
session ends after the merge with its hand-over note committed, and the next stage starts from that
note, as `epic-delivery` states (one session runs one stage). `guardrails` SHALL point to the note's
template in `epic-delivery` and SHALL NOT restate it. No skill, agent or feature SHALL describe a
stage merge as a compaction or as a point where the same session goes on, and `rule-learner` SHALL
NOT flag a rule that ends the session at a stage merge (stage-sessions; economy-rules DEC-13).

#### Scenario: A stage is merged
- **WHEN** a stage of an EPIC is merged and another stage follows
- **THEN** the guidance treats the merge as a task boundary and the next stage starts from the hand-over note

#### Scenario: A candidate rule that ends the session at each stage
- **WHEN** the owner says "start a fresh session after every stage" and `rule-learner` drafts it
- **THEN** the approval card carries no session-hygiene warning for it

#### Scenario: Old wording returns
- **WHEN** a file under `skills/`, `agents/`, `docs/` or `tests/features/` says a stage merge is followed by the same session going on
- **THEN** `make validate` fails, naming the file

## MODIFIED Requirements

### Requirement: The adversarial reader has one brief
`guardrails` SHALL hold, in `references/adversarial-reader.md`, the one brief of the adversarial
reader, a fresh subagent. The brief SHALL state every part the requirement *A subagent starts
fresh from a brief* asks for: the goal and why (to read the draft in a role and try to break it,
so the author can fix it before the recipient reads it, with one line about who receives the
piece); the draft as a path; what is already decided (the criteria and the Review profile they
were stated from, the attack list its owning skill supplies, and, at a second read, the points
already open with the owner, or "none"); the no-gos (no rewrite, no proposed wording, no verdict);
and the report expected. The brief SHALL also name the tools the reader may use, taken from the
table of recommended tools per activity in `guardrails` (the rows *Read a file or a range* and
*Search text*; for code or a repository, the rows for reading code as well; design D-35), and the
reference SHALL NOT define a tool list of its own (DEC-12, revised 2026-11-15; design D-28). What
was decided about the piece reaches the reader as criteria and open points: the brief SHALL carry
no dossier, no thread and none of the author's reasoning. The reader SHALL return an assessment,
not a verdict: the base report plus the reviewing fields without their verdict, with its findings
in order of weight, each naming the criterion it bears on and quoting the draft, and then the
criteria it has no finding on. It SHALL NOT give a verdict, a pass, a fail or a score, and SHALL
NOT rewrite the draft or propose wording; the author revises and the owner judges. What it notices
that matches no criterion SHALL be returned as a proposed criterion under *Open questions*, not as
a finding against a criterion. No other skill or agent file SHALL copy the brief
(generic-task-test-profiles DEC-2, DEC-5, DEC-11; economy-rules DEC-10).

#### Scenario: A finding carries its quotation
- **WHEN** the reader sees that an offer goes against the criterion "every priced deliverable is in scope"
- **THEN** its report holds a finding that names that criterion and quotes the lines of the offer that show it

#### Scenario: A finding outside the criteria
- **WHEN** the reader notices a weak opening that no criterion covers
- **THEN** it returns it as a proposed criterion under *Open questions*, and attaches it to no criterion

#### Scenario: No verdict
- **WHEN** the reader has read a contract draft and has findings on two of four criteria
- **THEN** its report lists the two findings and the two criteria without a finding, and holds no pass, fail, score or approval

#### Scenario: The reader is asked to improve the text
- **WHEN** the reader has a finding on a draft
- **THEN** its report holds no rewritten passage, and the author revises

#### Scenario: A second read
- **WHEN** a contract draft is read a second time and a finding of the first read was handed to the owner as an open point
- **THEN** the brief lists that criterion as open, with the owner, and the reader does not raise it again

#### Scenario: A reader of an offer
- **WHEN** an agent briefs the reader of an offer
- **THEN** the brief names the tools the table of `guardrails` gives for reading prose, and no other

#### Scenario: The brief is copied elsewhere
- **WHEN** a file under `skills/` or `agents/`, other than `guardrails`' reference, holds the brief's line "Do not rewrite and do not propose wording"
- **THEN** `make validate` fails, naming the file

### Requirement: The reader runs on what leaves the company
The same reference SHALL state, once, when the profile applies. A piece leaves the company when
someone outside Meaningfy will read it and it is one of four kinds: an offer or proposal, a
contract, a public post, or a client message (a sales message to a partner included). Other
text that is read outside Meaningfy (public documentation, a README, a changelog, release notes)
SHALL NOT fall under this requirement. For such a piece the author SHALL take the criteria from the
owning skill's Review profile, adapted to the piece, and draft without waiting for a confirmation;
the reader SHALL run before the piece is handed over, and the criteria SHALL go to the owner with
the draft and the reader's report. For an internal piece the agent SHALL state the criteria and the
reader SHALL run only on request. One piece SHALL get one profile: a piece that states scope or
price is an offer, whatever its form. A profile MAY name several reader roles; each role SHALL be
read by its own fresh reader in one batch. An unattended run SHALL start the reader as an attended
session does and SHALL NOT send. The reader's findings SHALL send the work back to the draft,
except where the owning skill reserves the change to the owner: a finding on such a point SHALL be
handed to the owner as an open point with the reader's quotation. The findings of the second read
SHALL go to the owner with the draft, and no third read is started. When the owner corrects a
criterion, the draft SHALL be revised and read again, the count of reads starting again. When no
reader can be started, the piece SHALL be marked *unread* and SHALL NOT be presented as ready to
send (DEC-3, DEC-4; economy-rules DEC-10, DEC-11, DEC-12).

#### Scenario: An offer
- **WHEN** an agent is asked to write an offer for a client
- **THEN** it states the criteria from `proposal-writing`'s Review profile, drafts at once, and hands the owner the offer with the criteria and the sceptical-buyer reader's report

#### Scenario: A draft for internal review
- **WHEN** an offer is drafted for a colleague to comment on, and is not yet to be sent
- **THEN** the reader is not mandatory until the offer is about to go to the client

#### Scenario: A changelog line
- **WHEN** an agent writes a changelog line or a page of public documentation
- **THEN** no criteria and no adversarial reader are required by this requirement

#### Scenario: An unattended run
- **WHEN** a scheduled run drafts a follow-up to a client
- **THEN** the run starts the busy-recipient reader, keeps its report with the draft, and sends nothing

#### Scenario: Several drafts in one unattended run
- **WHEN** a scheduled run drafts three client follow-ups
- **THEN** each draft is read by its own reader, and each is presented with its report or marked *unread*

#### Scenario: A profile with two roles
- **WHEN** a profile names two reader roles
- **THEN** two fresh readers read the draft in one batch, each in its role, and both reports go to the author

#### Scenario: A finding remains after two reads
- **WHEN** the second reader still has a finding on an offer that was revised after the first read
- **THEN** the agent hands the owner the draft with that finding and its quotation, and starts no third read

#### Scenario: The criteria are corrected after the draft exists
- **WHEN** the owner corrects a criterion at hand-over
- **THEN** the draft is revised and read against the corrected criteria, and the count of reads starts again

#### Scenario: No reader can be started
- **WHEN** the agent cannot start a subagent in its session, attended or unattended
- **THEN** it marks the piece *unread*, says so first in its report, hand-over or run note, and does not call the piece ready to send

## REMOVED Requirements

### Requirement: A stage merge inside an EPIC is a compaction
**Reason**: One session runs one stage (stage-sessions); a stage merge ends the session, so it is no compaction. Replaced by the ADDED requirement "A stage merge inside an EPIC is a task boundary" (economy-rules DEC-13).
**Migration**: Read "A stage merge inside an EPIC is a task boundary".
