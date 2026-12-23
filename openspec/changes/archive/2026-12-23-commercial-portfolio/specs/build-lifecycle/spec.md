## MODIFIED Requirements

### Requirement: Requirements & UC is documented as one capability at two depths, not a pipeline stage
The doc SHALL present Requirements & UC elicitation as a single capability invoked at two depths
(deep: White + Blue, feeding ADLC; shallow: White only, feeding the paid decision stage of the
package in hand) rather than as a sequential pipeline stage, and SHALL cite the shallow invocation to
`skills/semantic-consulting-coach/references/engagement-lifecycle.md` rather than restate its
commercial framing.

#### Scenario: Deep invocation is documented in this doc
- **WHEN** a reader looks for the deep Requirements & UC invocation
- **THEN** the doc describes White + Blue use-case elicitation feeding ADLC, owned by `architecture`

#### Scenario: Shallow invocation is a citation, not a restatement
- **WHEN** a reader looks for the shallow (White-only) invocation
- **THEN** the doc points to `engagement-lifecycle.md` for the commercial framing and does not
  restate Discovery & Onboarding packaging content
