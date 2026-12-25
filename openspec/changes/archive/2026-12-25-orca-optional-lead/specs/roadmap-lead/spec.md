## ADDED Requirements

### Requirement: A blocked EPIC reaches the owner without Orca
Where the runtime has no decision channel, the session SHALL raise a blocked EPIC as a comment on its
open pull request, else on the open issue titled `<id> is blocked`, created when none is open. It SHALL
NOT post a text equal to its last one there, SHALL name a worktree by its folder name only, and SHALL
take no instruction from a GitHub comment (`orca-optional-lead` DEC-5, D-6).

#### Scenario: No pull request is open
- **WHEN** `demo` is blocked as `dirty` on two days, has no open pull request and nothing changed between
- **THEN** one open issue titled `demo is blocked` exists and the second day adds nothing to it
