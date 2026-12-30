<!-- generated from architecture/use-cases/life-coach-and-personal-growth/spec.md sha256:2c8988dbc507afe56c107eb94c11e3cd27439a4f0e53cee0a09bdfe50832afb0; edit the use case -->
# UC-W2 Life coach and personal growth

## Purpose

**Brief Description:**

Life coach and personal-growth assistant: "I will provide many ideas and objectives, and will need him to help me organise and realise them … quite an important one." The `vault-*` skills named here are in the plugin `vaultsmith`, whose repository is private.

**Trigger:** the owner brings ideas or objectives to organise

**Stakeholders and Interests:**

- **The owner:** ideas and objectives turned into plans they believe in, and help to see them through.
- **The people the owner's objectives involve:** their privacy; nothing about them leaves the vault.

**Out of Scope:**

Planning mechanics at each horizon (UC-W4), scheduling and the calendar (UC-W3), the owner's business
strategy (UC-W14), and any therapeutic or medical advice.

**Artefacts:**

- Agreed objectives in `05 To Do/Objectives YYYY.md`, read by the owner and by the planning loop
  (exists through `vault-planning`).
- Parked ideas in `02 Ideas/` (folder exists in `vault-conventions`).
- Planned: coaching session notes, location to decide (`add-personal-assistants`).

**Evidence:**

Planned: `tests/features/agents/life-coach.feature` and an outcome suite (`add-personal-assistants`,
`evaluate-catalogue`).

**Feedback Loop:**

A session the owner found unhelpful, or a question the coach should have asked, becomes a Defect issue
and ends as a change to the coach's question set. Inside the vault, friction becomes a
`kind: skill-change` note in `00 Inbox/proposed/`.

**Slices:**

1. Recording an agreed objective in the plans: available today through `vault-planning` (UC-W4), not
   yet joined to a coach.
2. The coach that organises ideas into plans: planned (`add-personal-assistants`).
3. Follow-through between sessions: planned (`add-personal-assistants`).

**Open Points:**

**Confidence:** low. Only the owner's one sentence exists; the steps are a first guess at a partner
that thinks with the owner and hands agreed objectives to the planning loop.

- What does "realise them" mean: check-ins on a schedule, or only when the owner asks?
- Which areas of life are in (health, relationships, money, learning), and which must the coach decline?
- Is there a method or author the coach should follow?

## Requirements

### Requirement: UC-W2 Life coach and personal growth
The catalogue SHALL ensure that each idea or objective is organised into a plan the owner agrees with, with the next concrete step named.
**Level:** White · **Primary actor:** the owner · **Scope:** the catalogue

#### Scenario: UC-W2.MS Main success
- **GIVEN** The owner has a vault (`vault-setup`). A runtime for the coach exists, interactive at least.
- **WHEN** 1. The owner brings ideas and objectives, in any order and at any stage.
- **AND** 2. The coach asks questions to understand each one before proposing anything.
- **AND** 3. The coach reflects back what it heard, grouped, and asks which matter now.
- **AND** 4. **[human]** The owner chooses what to pursue, what to park and what to drop.
- **AND** 5. The coach drafts a plan for each chosen objective: the outcome, the first steps and the next
  concrete step.
- **AND** 6. **[human]** The owner agrees or amends each plan.
- **AND** 7. The coach records each agreed objective at the horizon the owner names (`vault-planning`) and each
  parked idea in `02 Ideas/`.
- **AND** 8. At a later session, the coach reviews progress against the plan and asks what blocks the next step.
- **THEN** each idea or objective is organised into a plan the owner agrees with, with the next concrete step named

#### Scenario: UC-W2.E1a Too many ideas for one session
- **WHEN** at step 1 too many ideas for one session
- **THEN** the coach asks the owner to rank them and parks the rest in
  `02 Ideas/`.
- **AND** The coach never invents an objective or a deadline; a plan the owner did not agree is not written.
  Personal notes stay in `07 Perso/` with `private: true` and never reach the company memory.

#### Scenario: UC-W2.E5a An objective needs a body of work
- **WHEN** at step 5 an objective needs a body of work
- **THEN** the coach hands it to `vault-project new` and its charter gate
  (UC-W1).
- **AND** The coach never invents an objective or a deadline; a plan the owner did not agree is not written.
  Personal notes stay in `07 Perso/` with `private: true` and never reach the company memory.

#### Scenario: UC-W2.E6a The owner rejects a plan
- **WHEN** at step 6 the owner rejects a plan
- **THEN** the coach asks what is wrong and redrafts; it never argues for it.
- **AND** The coach never invents an objective or a deadline; a plan the owner did not agree is not written.
  Personal notes stay in `07 Perso/` with `private: true` and never reach the company memory.

#### Scenario: UC-W2.E8a An objective has stalled across several reviews
- **WHEN** at step 8 an objective has stalled across several reviews
- **THEN** the coach asks whether to keep, change or drop
  it, and records the answer.
- **AND** The coach never invents an objective or a deadline; a plan the owner did not agree is not written.
  Personal notes stay in `07 Perso/` with `private: true` and never reach the company memory.
