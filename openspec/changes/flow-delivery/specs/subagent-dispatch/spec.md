## ADDED Requirements

### Requirement: A stage merge inside an EPIC is a compaction
At a stage merge inside an EPIC the lead SHALL offer a compaction in one line, with the hand-over
note as the focus, SHALL NOT wait for it, and SHALL go on in the same session; the compaction is the
developer's command, and the automatic compaction is the fallback, acceptable here because the state
is committed; a fresh session SHALL start only after the EPIC's archive, or
from the note when the session ended. `guardrails` session hygiene SHALL point to the note's template
in `epic-delivery` and SHALL NOT restate it. `rule-learner` SHALL flag a candidate rule that ends the
session at each stage merge inside an EPIC as conflicting with session hygiene, on its approval card,
before the owner decides (flow-delivery DEC-3, D-8).

#### Scenario: A stage is merged
- **WHEN** a stage of an EPIC is merged and another stage follows
- **THEN** the guidance is an offered compaction on the hand-over note and the next stage in the same session, not a fresh session

#### Scenario: The EPIC is archived
- **WHEN** the EPIC's change is archived
- **THEN** the next task starts in a fresh session

#### Scenario: A candidate rule that restarts at each stage
- **WHEN** the owner says "start a fresh session after every stage" and `rule-learner` drafts it
- **THEN** the approval card flags the candidate as conflicting with session hygiene before the owner decides

## REMOVED Requirements

### Requirement: A stage boundary is a fresh session
**Reason**: inverted by flow-delivery DEC-3: one session runs an EPIC to its archive.
**Migration**: replaced by *A stage merge inside an EPIC is a compaction* (ADDED above).
