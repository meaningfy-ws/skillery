<!-- generated from architecture/use-cases/vault-work/spec.md sha256:0c6a60395a0f332c92203665261d1066c34e39d2f3f6bbf99c33746e9519b601; edit the use case -->
# UC-W1 Vault work

## Purpose

**Brief Description:**

Vault work with a renamed structure ("not projects but works/tasks"); colleagues' local variations anchored in one shared spine.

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
- Staged notes and `kind: skill-change` notes in `00 Inbox/proposed/`; read by the colleague, and by
  the skillery maintainers when a person opens the pull request.
- The vault's `AGENTS.md` and per-CLI permission settings; read by every vault skill at run time.
- Planned: the colleague's local variation file over the shared spine (`add-vault-local-config`).

**Evidence:**

- `tests/trigger_probes.yaml`: a positive probe for each of the nine `vault-*` skills and near-miss
  probes between `vault-promote`, `vault-tidy` and `vault-conventions`.
- The final check of `vault-setup` reports each prerequisite as present or missing.
- Planned: an outcome suite under `tests/evals/vault-assistant/` (`evaluate-catalogue`).

**Feedback Loop:**

Friction the colleague meets becomes a `kind: skill-change` note in `00 Inbox/proposed/`; a person
turns it into a Defect issue or a skillery pull request against the owning `vault-*` skill. A miss in
triggering becomes a probe row in `tests/trigger_probes.yaml`.

**Slices:**

1. The shared spine: setup, conventions, the work lifecycle, resume, capture, promote and tidy:
   released (the nine `vault-*` skills in `vault-assistant`).
2. The renamed structure, works and tasks instead of projects: planned (`add-vault-local-config`, to
   confirm).
3. Colleagues' local variations anchored in the shared spine: planned (`add-vault-local-config`).

**Open Points:**

**Confidence:** medium. Slice 1 restates the released skills; slices 2 and 3 extrapolate from one
line of the brief, and the skills still use "projects" throughout.

- Does "works and tasks, not projects" rename `01 Projects/` and the project files for every vault,
  or is it one colleague's local name for the same shape?
- What may a colleague vary locally (folder names, kinds, templates, write rules), and what is fixed by
  the spine?
- Is the rename part of `add-vault-local-config`, or a change of its own?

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
