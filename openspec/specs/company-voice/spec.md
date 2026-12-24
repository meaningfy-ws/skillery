# company-voice Specification

## Purpose
What the Meaningfy company voice holds for a public post: the post profile in `meaningfy-voice`'s
channel files, with criteria confirmed before drafting and an adversarial reader before hand-over,
and the trigger that finds it.

## Requirements

### Requirement: A public post is drafted against confirmed criteria and read by a stranger
`meaningfy-voice` SHALL hold the post profile in the LinkedIn channel file
(`references/channels/linkedin.md`), in a `## Review profile` section: what makes a public post
succeed and fail, the reader's role (a stranger scrolling), what that reader attacks, and the two
step lines (criteria from the profile before drafting, the reader before hand-over). The blog
channel file SHALL point to that section and state only what differs for an article.

#### Scenario: A blog article
- **WHEN** an agent is asked for a blog article
- **THEN** it follows the LinkedIn profile through the blog channel file, with the differences that file states

### Requirement: A post is drafted at once and read before hand-over
For a post or an article the author SHALL take the criteria from the profile and draft without
waiting for a confirmation, and the reader SHALL read the draft by the brief of `guardrails` before
it is handed over, in an attended session or an unattended run, and return an assessment: findings
with quotations, for the author to revise on and the owner to judge; the criteria SHALL go to the
owner with the draft, and a corrected criterion SHALL restart the reads.

#### Scenario: A LinkedIn post
- **WHEN** an agent is asked to write a LinkedIn post announcing a new service
- **THEN** it states the criteria from the profile, drafts at once, and a stranger-scrolling reader reports against them before the post goes to the owner with the criteria

#### Scenario: A claim with nothing behind it
- **WHEN** the draft says a service "is trusted across the EU" and a criterion says every claim names real work
- **THEN** the reader raises a finding on that criterion and quotes the sentence, and the author revises or the owner decides

#### Scenario: The owner corrects a criterion
- **WHEN** the owner, reading the post and its criteria, corrects one criterion
- **THEN** the post is revised and read again against the corrected criteria, and nothing is published

### Requirement: A post is assessed, not tested, and not published by the agent
A post SHALL be assessed and reviewed, not tested: skillery SHALL hold no test case or fixture for
posts or articles (DEC-11). The agent SHALL NOT publish or post.

#### Scenario: A finished post
- **WHEN** a post or an article is ready
- **THEN** it has been assessed and reviewed, skillery holds no test case or fixture for it, and the agent does not publish or post it

### Requirement: Channel files point to the default voice until their tone is written
Until their tone is written, both channel files SHALL keep pointing to the default voice profile
(generic-task-test-profiles DEC-1, DEC-3, DEC-5, DEC-8; economy-rules DEC-10, DEC-11).

#### Scenario: A channel with no tone yet
- **WHEN** the tone of the LinkedIn and blog channel files is not yet written
- **THEN** both files keep pointing to the default voice profile

### Requirement: A request for a post finds the profile
The description of `meaningfy-voice` SHALL name LinkedIn posts and blog articles published under
Meaningfy's name, so that a request to write one loads the skill. `tests/trigger_probes.yaml` SHALL
hold a positive probe for it and a near-miss that expects `explanatory-writing`. The skill SHALL
stay a profile holder: it SHALL gain no writing method (DEC-8; Q-13).

#### Scenario: A post request
- **WHEN** the probe "write a LinkedIn post announcing our new SHACL validation service" is evaluated
- **THEN** it expects `meaningfy-voice`

#### Scenario: An explainer request
- **WHEN** the probe "write a blog-style explanation of how SHACL validation works" is evaluated
- **THEN** it expects `explanatory-writing`, as a near-miss of `meaningfy-voice`
