<!-- generated from architecture/use-cases/vault-work/spec.md sha256:c62db415e2a69f67f141a8a246098e8548118ddfed980ed2e3700c7bbb559a8a; edit the use case -->
# UC-W1 Vault work

## Purpose

**Brief Description:**

Vault work with a renamed structure ("not projects but works/tasks"); colleagues' local variations anchored in one shared spine. The `vault-*` skills named here are in the
plugin `vaultsmith`, whose repository is private; skillery serves the owner's rules in the vault
(`rulebook`, `rule-learner`, `rule-steward`).

**Trigger:** the colleague opens a work session in the vault

**Stakeholders and Interests:**

- **The colleague:** a vault that resumes where the last session stopped, in their own words.
- **Other colleagues:** the same note shapes in every vault, so skills and shared notes work for all.
- **The company:** only what a person opted in reaches the company memory.

**Out of Scope:**

Planning across horizons and the morning note (UC-W4), the calendar and task secretary (UC-W3), quick
capture away from the desk (UC-W5), software EPICs and repository scaffolding (UC-W18), and the
ingestion pipeline that carries opted-in notes into the company memory.

**Artefacts:**

- The work folder (`01 Projects/YYYY-MM-DD Name/`, or `07 Perso/` for personal work) with its five
  standing files; read by the colleague and by the next `vault-resume`.
- Meeting notes (`kind: meeting`) in the folder's `artefacts/`; shared with the company only when the
  colleague sets `memory: common`.
- Staged notes and `kind: skill-change` notes in `00 Inbox/proposed/`; read by the colleague.
- The vault's `AGENTS.md` and per-CLI permission settings; read by every vault skill at run time.

**Evidence:**

- `tests/trigger_probes.yaml` and `tests/test_rulebook.py`: the three rule skills.
- For the vault skills: kept in `vaultsmith`.

**Feedback Loop:**

A fault of a `vault-*` skill is fixed in `vaultsmith`; a fault of a rule skill comes back as a skillery
issue through `skillery-feedback`.

**Slices:**

1. The owner's rules in the vault: released (`rulebook`, `rule-learner`, `rule-steward`).
2. The shared spine (setup, conventions, the work lifecycle, resume, capture, promote and tidy), its
   structure and its local variations: served by `vaultsmith`, not by skillery.

**Open Points:**

**Confidence:** medium. The steps restate the vault skills as skillery last shipped them (5.6.0); folder
names and note kinds are `vaultsmith`'s to change.

## Requirements

### Requirement: UC-W1 Vault work
The catalogue SHALL ensure that the vault follows the shared spine (works and tasks, not projects), the colleague's local variations are kept, and the session's changes are saved in place.
**Level:** White · **Primary actor:** a Meaningfy colleague working in a personal vault · **Scope:** the catalogue

#### Scenario: UC-W1.MS Main success
- **GIVEN** The vault exists with its owner profile in the vault's `AGENTS.md` and its permission settings
  (`vault-setup`); the external `obsidian@obsidian-skills` plugin is installed; the company memory's MCP
  server is configured for recall.
- **WHEN** 1. The colleague names the work to resume.
- **AND** 2. The assistant reads its charter, latest session entries, decisions and tasks, makes at most one
  memory recall naming it, and summarises where things stand and what is next (`vault-resume`).
- **AND** 3. The colleague works with the assistant; every note it writes follows the shared shape
  (`vault-conventions`).
- **AND** 4. **[human]** At the end, the colleague says what was done or decided outside the conversation.
- **AND** 5. The assistant files the session: a dated session entry, and only what applies to tasks,
  decisions, the charter and resources (`vault-capture`).
- **AND** 6. The assistant reports every file changed and the questions the session left open.
- **AND** 7. **[human]** The colleague promotes staged notes (`vault-promote`), approves a tidy plan
  (`vault-tidy`), or sets `memory: common` on a note to share it.
- **THEN** the vault follows the shared spine (works and tasks, not projects), the colleague's local variations are kept, and the session's changes are saved in place

#### Scenario: UC-W1.E1a No vault, or the owner profile is incomplete
- **WHEN** at step 1 no vault, or the owner profile is incomplete
- **THEN** `vault-setup` creates what is missing and reports
  each prerequisite; the use case restarts at 1.
- **AND** Nothing is moved, merged, renamed, deleted or archived without the colleague's yes. The company
  memory is never written from a vault session (recall only). A claim nobody asked for lands in
  `00 Inbox/proposed/`, never in a project. A hedge stays a hedge; a rationale the notes do not give is
  written "not stated".

#### Scenario: UC-W1.E1b The work does not exist yet
- **WHEN** at step 1 the work does not exist yet
- **THEN** `vault-project new` runs the charter gate; **[human]** the
  colleague answers its five questions; the use case continues at 3.
- **AND** Nothing is moved, merged, renamed, deleted or archived without the colleague's yes. The company
  memory is never written from a vault session (recall only). A claim nobody asked for lands in
  `00 Inbox/proposed/`, never in a project. A hedge stays a hedge; a rationale the notes do not give is
  written "not stated".

#### Scenario: UC-W1.E2a The memory server does not answer
- **WHEN** at step 2 the memory server does not answer
- **THEN** the recall is skipped and the summary says so in one line.
- **AND** Nothing is moved, merged, renamed, deleted or archived without the colleague's yes. The company
  memory is never written from a vault session (recall only). A claim nobody asked for lands in
  `00 Inbox/proposed/`, never in a project. A hedge stays a hedge; a rationale the notes do not give is
  written "not stated".

#### Scenario: UC-W1.E3a The vault's `AGENTS.md` clashes with a shared convention
- **WHEN** at step 3 the vault's `AGENTS.md` clashes with a shared convention
- **THEN** the vault wins for that vault, and the
  clash becomes a `kind: skill-change` note in `00 Inbox/proposed/`.
- **AND** Nothing is moved, merged, renamed, deleted or archived without the colleague's yes. The company
  memory is never written from a vault session (recall only). A claim nobody asked for lands in
  `00 Inbox/proposed/`, never in a project. A hedge stays a hedge; a rationale the notes do not give is
  written "not stated".

#### Scenario: UC-W1.E7a The work is finished
- **WHEN** at step 7 the work is finished
- **THEN** `vault-project close` writes the final entry and moves the folder to
  `06 Archive/` only after the colleague's yes.
- **AND** Nothing is moved, merged, renamed, deleted or archived without the colleague's yes. The company
  memory is never written from a vault session (recall only). A claim nobody asked for lands in
  `00 Inbox/proposed/`, never in a project. A hedge stays a hedge; a rationale the notes do not give is
  written "not stated".
