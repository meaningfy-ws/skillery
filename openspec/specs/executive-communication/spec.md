# executive-communication Specification

## Purpose
How `executive-communication` chooses the register of what it writes (teach, decide or bind), and
where it stops for contractual documents.

## Requirements

### Requirement: The register is chosen by purpose, including binding text

`executive-communication` SHALL select the register by the purpose of the artefact, stated before
drafting: teach (technical register), decide (executive register) or bind (formal and contractual
register, for quotations, offers, statements of work and tenders).

#### Scenario: A board paper is requested

- **WHEN** the user asks for a board recommendation
- **THEN** the skill states the decide register and applies the answer-first structure

### Requirement: The bind register is formal and plain

The bind register SHALL use full
sentences, defined terms and neutral commitment verbs, SHALL route to the Contract/specification genre
of `writing-antipatterns` for its defects, and SHALL state that plain vocabulary does not mean casual
tone.

#### Scenario: Binding text is drafted

- **WHEN** the skill writes in the bind register
- **THEN** it uses full sentences, defined terms and neutral commitment verbs

### Requirement: Contractual and client-facing documents

For a contractual document, the skill SHALL write only the cover message or the executive
summary; the document's structure belongs to the offer skill. A client-facing document SHALL use the
company brand assets, named by their location in the company resources and never by a local path. The
worked examples SHALL span at least two service lines, so that no single domain becomes an implicit
default.

#### Scenario: A quotation is requested

- **WHEN** the user asks for help with a formal quotation
- **THEN** the skill states the bind register, writes only the cover message or summary, and does not
  impose the pitch structure on the quotation

### Requirement: A message is written against stated criteria and read by a busy recipient
`executive-communication` SHALL hold the message profile in a `## Review profile` section, for
decision requests, client messages (sales emails and follow-ups included, design D-38), and
internal messages: what makes the message succeed and fail, the reader's role (a busy recipient)
and what that reader attacks. The criteria SHALL be stated from the profile after the diagnosis and
before drafting, without waiting for a confirmation.

#### Scenario: A recommendation for a client
- **WHEN** the user asks for a recommendation email to a client's head of data
- **THEN** the skill states the criteria after the diagnosis, drafts at once, and a busy-recipient reader reports against them before the message goes to the owner with the criteria

### Requirement: A reader runs for a recipient outside Meaningfy
When the recipient is outside Meaningfy, the reader SHALL run by the brief of `guardrails`
before the message is handed over, and the criteria
SHALL go to the owner with the draft.

#### Scenario: A message leaves the company
- **WHEN** the recipient of a message is outside Meaningfy
- **THEN** the reader runs before the message is handed over, and the criteria go to the owner with the draft

### Requirement: Internal messages and offer messages
For an internal message the reader SHALL run only on
request. A message that states scope or price is an offer and takes the profile of
`proposal-writing` (plugin `meaningfy-sales`, marketplace `vaultsmith`); when that skill is not
installed, the message profile applies and the agent says that the offer profile is missing. A
scheduled run reads its own sales drafts and sends nothing (generic-task-test-profiles DEC-1, DEC-3,
DEC-5; economy-rules DEC-10).

#### Scenario: A proposal email
- **WHEN** the user asks for an email that states the price and the scope of an engagement
- **THEN** the offer profile of `proposal-writing` applies, with its sceptical-buyer reader, and no second reader runs

#### Scenario: A proposal email without the sales plugin
- **WHEN** the user asks for the same email and `proposal-writing` is not among the available skills
- **THEN** the agent says once that it is in the plugin `meaningfy-sales` of a private repository, offers no install, and applies the message profile

#### Scenario: An internal status note
- **WHEN** the user asks for a status note to the team
- **THEN** the skill states the criteria in one or two lines, drafts without waiting, and starts no reader

#### Scenario: An internal note the owner wants read
- **WHEN** the user asks for an internal decision request and says "have it read"
- **THEN** the busy-recipient reader runs and reports against the stated criteria
