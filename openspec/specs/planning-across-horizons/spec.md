<!-- generated from architecture/use-cases/planning-across-horizons/spec.md sha256:47402b8f70e02efc8f5463d30530943f38994b652a347a3cc1d18c43327e4b20; edit the use case -->
# UC-W4 Planning across horizons

## Purpose

**Brief Description:**

Planning across horizons: daily grooming, weekly, monthly, quarterly, a life planner "including how I want to die". Day and week exist today. `vault-planning` now plans and reviews the year, quarter, month and week; the life horizon is not built.

**Trigger:** a planning moment comes due: the day, week, month, quarter or a life review

**Stakeholders and Interests:**

- **The owner:** each day and week serving what the longer horizons set, and an honest look back.
- **Colleagues on shared work:** commitments that match the owner's capacity.

**Out of Scope:**

Turning raw ideas into objectives (UC-W2), scheduling meetings and writing to the calendar (UC-W3),
filing work sessions (UC-W1), and creating work folders (`vault-project`).

**Artefacts:**

- `05 To Do/Objectives YYYY.md` (`kind: objectives`) with its change log; read by the owner and by
  `vault-daily`.
- `04 Daily/reviews/<period>.md` (`kind: review`); read by the next planning session.
- `04 Daily/YYYY-MM-DD.md`, the private morning note; read by the owner.
- Planned: the life plan, form and place to decide (`add-personal-assistants`).

**Evidence:**

- `tests/trigger_probes.yaml`: the `vault-planning` and `vault-daily` probes.
- Planned: `tests/features/agents/planner.feature` (`add-personal-assistants`) and an outcome suite
  under `tests/evals/vault-assistant/` (`evaluate-catalogue`).

**Feedback Loop:**

The review session is the loop: misses and their reasons feed the next plan. Friction with the method
becomes a `kind: skill-change` note in `00 Inbox/proposed/`, and a person opens the skillery pull
request against `vault-planning` or `vault-daily`.

**Slices:**

1. Year, quarter, month and week planning and review: released (`vault-planning` in
   `vault-assistant`).
2. The day: released (`vault-daily` in `vault-assistant`).
3. The life planner: planned (`add-personal-assistants`).
4. A `planner` agent that prompts each planning moment when it comes due: planned
   (`add-personal-assistants`).

**Open Points:**

**Confidence:** high for slices 1 and 2, which restate the released skills; low for the life planner
and the agent.

- What shape has the life horizon ("including how I want to die"), and how often is it reviewed?
- Does the life plan stay private in `07 Perso/`, or sit with the year plans?
- Should a scheduled run open each planning moment (for example the weekly review), or only the owner?

## Requirements

### Requirement: UC-W4 Planning across horizons
The catalogue SHALL ensure that a plan for that horizon exists that follows the longer horizon's direction and reports back up to it.
**Level:** White · **Primary actor:** the owner · **Scope:** the catalogue

#### Scenario: UC-W4.MS Main success
- **GIVEN** The vault exists (`vault-setup`). For the day, the mail and calendar connectors are in the owner
  profile.
- **WHEN** 1. A planning moment comes due and the owner asks to plan a horizon.
- **AND** 2. The planner loads the plans file, the horizon above and the latest review of the same horizon
  (`vault-planning`).
- **AND** 3. The planner puts the review's next focus and carried-over items to the owner first.
- **AND** 4. The planner offers candidates from the vault (active work, open tasks) as questions.
- **AND** 5. **[human]** The owner states the objectives, key results or outcomes for the horizon.
- **AND** 6. The planner writes the new period's section, marks the previous items and appends one change-log
  line per change.
- **AND** 7. The planner reports the plan in five lines or fewer.
- **AND** 8. Each morning, `vault-daily` copies this week's objectives into the day's note.
- **THEN** a plan for that horizon exists that follows the longer horizon's direction and reports back up to it

#### Scenario: UC-W4.E1a The horizon is the life plan
- **WHEN** at step 1 the horizon is the life plan
- **THEN** not built; the use case ends with that said (planned).
- **AND** Every objective, key result and outcome is the owner's; none is invented. The change log is
  append-only; a previous period's items are marked done, dropped or carried over, never deleted.

#### Scenario: UC-W4.E2a The plans file is missing
- **WHEN** at step 2 the plans file is missing
- **THEN** the planner offers to create it and asks for the year's objectives,
  or plans the shorter horizon if the owner prefers.
- **AND** Every objective, key result and outcome is the owner's; none is invented. The change log is
  append-only; a previous period's items are marked done, dropped or carried over, never deleted.

#### Scenario: UC-W4.E3a The finished period has no review
- **WHEN** at step 3 the finished period has no review
- **THEN** the planner offers one first (`review <horizon>`);
  **[human]** the owner confirms wins, misses, carry-over and next focus; if the owner declines,
  planning continues without it.
- **AND** Every objective, key result and outcome is the owner's; none is invented. The change log is
  append-only; a previous period's items are marked done, dropped or carried over, never deleted.

#### Scenario: UC-W4.E3b A weekly review
- **WHEN** at step 3 a weekly review
- **THEN** the planner lists inbox items, active work without a session and old to-dos;
  **[human]** the owner decides each one.
- **AND** Every objective, key result and outcome is the owner's; none is invented. The change log is
  append-only; a previous period's items are marked done, dropped or carried over, never deleted.

#### Scenario: UC-W4.E5a An item serves no longer-horizon objective
- **WHEN** at step 5 an item serves no longer-horizon objective
- **THEN** it is marked "unplanned".
- **AND** Every objective, key result and outcome is the owner's; none is invented. The change log is
  append-only; a previous period's items are marked done, dropped or carried over, never deleted.

#### Scenario: UC-W4.E5b The owner wants no plan for this horizon
- **WHEN** at step 5 the owner wants no plan for this horizon
- **THEN** none is written.
- **AND** Every objective, key result and outcome is the owner's; none is invented. The change log is
  append-only; a previous period's items are marked done, dropped or carried over, never deleted.

#### Scenario: UC-W4.E6a The owner raises friction with the method
- **WHEN** at step 6 the owner raises friction with the method
- **THEN** it becomes a `kind: skill-change` note.
- **AND** Every objective, key result and outcome is the owner's; none is invented. The change log is
  append-only; a previous period's items are marked done, dropped or carried over, never deleted.
