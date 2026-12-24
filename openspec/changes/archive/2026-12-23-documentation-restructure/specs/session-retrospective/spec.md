## MODIFIED Requirements

### Requirement: Usage reports form a comparable series
Every usage report SHALL be a dated page `docs/development/usage-reports/<date>.md`, produced
by the reference procedure, with a `README.md` in the folder that names the series and how to add a
page. The first two pages SHALL be `2026-11-22.md` from this change's seed and `2026-11-09.md`
linking the `lean-delivery` evidence, not copying it. A page SHALL state its window and work mix
(sessions, repositories, appetites) and SHALL hold numbers only, never prompts, reports or
commands. For stages 2 to 5 of this change, a page taken within seven days of the stage's release,
over the traces tagged `skillery:<version>` with that release's version, SHALL carry a `§Stage n`
section comparing the stage's proxy (D-17) and the gates passed with the baseline; only the stage-6
page SHALL be taken after fourteen days and SHALL carry the four numbers of DEC-2 and the gates
passed (D-11, D-17, DEC-2, DEC-6, DEC-7).

#### Scenario: The series starts
- **WHEN** stage 1 is merged
- **THEN** `usage-reports/` holds `README.md`, `2026-11-09.md` and `2026-11-22.md`, and the 2026-11-09 page links the archived evidence file

#### Scenario: A stage is measured
- **WHEN** stage 2 has been released as version `v` and seven days or fewer have passed since that release
- **THEN** a new dated page carries `§Stage 2` with the median main-thread context over the traces tagged `skillery:v` and the gates passed, next to the baseline's 199 k

#### Scenario: The stage-6 page
- **WHEN** fourteen days have passed since the stage-5 release
- **THEN** a new dated page carries `§Stage 6` with the four numbers of DEC-2 and the gates passed, next to the baseline

#### Scenario: Gates passed drop
- **WHEN** a stage page shows fewer gates passed than the baseline
- **THEN** the stage's PR is reverted and the stage re-planned with one question round

#### Scenario: A page with a prompt in it
- **WHEN** a draft page quotes a prompt or a subagent report
- **THEN** the pre-PR review rejects it until only numbers remain
