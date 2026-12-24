> Derives from: the EPIC `low-code-realisation` (`proposal.md`, DEC-1..DEC-12)

## Records touched

`openspec/specs/development-styles/spec.md` (delta), the new delta `specs/platform-realisation/spec.md`,
`skills/development-style/assets/phases.tsv`, rule P-0013.

## Context

`phases.tsv` marks `platform/1`, `platform/2`, `platform/4` and `discovery/5` `planned`. Scripts in
skills are stdlib Python. `gitleaks` is already a required check for infrastructure repositories
(`skills/infrastructure-operations/references/repo-checks.md#required-checks`).

## Goals / Non-Goals

**Goals:** the two spec deltas. **Non-Goals:** the No-gos.

## Decisions

### D-1 One skill, one reference per platform
`skills/platform-realisation/`: `SKILL.md` (setup, build, operation, workflow prototype, the change
cycle, safety), `references/{appsmith,nocodb,n8n}.md`, `assets/platform.toml`,
`scripts/platform_state/`. Bundle `meaningfy-building`; facets as `development-style`'s. Because:
DEC-1. So: body plus references stay within the 24576-byte prose budget.

### D-2 What a target repository holds

| Path | Content |
|---|---|
| `platform/platform.toml` | per target: `name`, `kind` (`test` or `live`), per platform `url`, the NAME of the environment variable holding its key, `version`; for n8n also `cli` (command prefix) |
| `platform/appsmith/<app>.json` | one file per application |
| `platform/nocodb/schema.json` | tables, fields, links, views |
| `platform/n8n/workflows/<name>.json`, `platform/n8n/active.json` | one file per workflow; the active names per target |
| `platform/demo/<table>.json` | demo rows, converted from the model's example instances with `linkml-convert`; each file names its `key`, the instance identifier; `capture` never touches this folder |
| `platform/secret-exceptions.toml` | a false positive of D-6 rule 1: file, key path, reason |
| `platform/connections.md` | name and type of each connection whose secret the person supplies |
| `platform/limits.md` | what git cannot recreate, and the hand steps |
| `platform/seen.toml` | per target: digest of the normalised state last captured or loaded, and the git commit `HEAD` then |
| `development-progress.toml` (root) | `phase = "<block>/<n>"`, `not_applicable = []` |

Because: DEC-2. So: `capture` writes only `platform/{appsmith,nocodb,n8n}`, `connections.md` and `seen.toml`.

### D-3 The tool: layers and commands
`scripts/platform_state/`: `models.py` (Target, Snapshot: relative path → bytes, Report), `port.py`
(`PlatformTool`: `export(target) -> Snapshot`, `apply(target, snapshot, destroy: set, activate: set)
-> Report`; `RowStore`, NocoDB only: `insert_missing(target, table, key, rows) -> int`, which skips
keys already there), `adapters/{appsmith,nocodb,n8n}.py`, `services.py`, `cli.py`. Commands, each
with `--target`:

| Command | Does | Exit |
|---|---|---|
| `capture` | refuse uncommitted changes in the captured folders, and a target that is only behind `HEAD` (`drift` exit 3); export all, filter and scan (D-6); refuse to remove any file unless `--allow-removal <path>` names it; replace in one step; record digest and commit | 0; 1 refused; 2 setup or platform error |
| `drift` | export and compare the target and `platform/` at git `HEAD` with `seen.toml`; write nothing | 0 target equals `HEAD`; 1 the platform changed (differs from `HEAD` and from `seen.toml`): capture first; 3 the target is only behind `HEAD` (equals `seen.toml`): load; 2. Paths listed on 1 and 3 |
| `load` | apply `platform/` to the target (D-7), then capture | 0; 1 refused or not kept; 2 |
| `demo` | insert the demo rows into a `test` target's NocoDB | 0; 1 on a `live` target; 2 |

Because: P-0013. So: standard library only; services depend on the port, tests use a fake tool.
Every command is safe to run again: `apply` matches objects by their logical name and makes the
target equal the files. An adapter reads every page of a list and checks the platform's total count
where it gives one; a short read is exit 2.

### D-4 Normalised snapshots
JSON with sorted keys, two-space indent, one object per file; each adapter drops the volatile fields
the trial lists (timestamps, instance ids) and refers to a connection by name. The digest is SHA-256
over the sorted paths and bytes. Two objects of one kind with one name are refused (exit 2, both
named). So: a capture repeated on an unchanged target changes no file.

### D-4a References survive a new instance
In the files, an address or id of another object is a placeholder by logical name:
`${n8n.url}`, `${nocodb.url}`, `${nocodb.base:<name>}`, `${nocodb.table:<base>/<name>}`,
`${nocodb.view:<base>/<table>/<name>}`, `${connection:<name>}`. `capture` writes them from the
target's ids; `apply` fills them with that target's ids, in the order NocoDB, n8n, Appsmith. An id
that no object resolves is exit 1, named. Per-target values never enter the object files. Because:
empty instances issue new ids, and `test` and `live` share one set of files. So: the trial lists
where each id occurs.

### D-5 Mechanism per platform, fixed by the trial
Candidates in order; the first that passes is used and written in the platform's reference.

| Platform | 1 | 2 | 3 |
|---|---|---|---|
| n8n | CLI `export:workflow` / `import:workflow` through the `cli` prefix | public REST API with a key | none: stop |
| Appsmith | the instance's HTTP export and import of an application | Appsmith's Git sync into the repository | none: stop |
| NocoDB | meta API: read and recreate tables, fields, links, views | a schema-only dump of NocoDB's database without its secret and user tables | none: stop |

**Pass rule.** Per platform: capture instance A holding the fixture; load into an empty instance B;
capture B; the two snapshots are equal. Then **wired**, all three together, because B issues new
ids: an Appsmith page with a table widget querying a NocoDB view of two linked tables with a select
field, and an n8n workflow with a webhook (called by a button on the page) and a NocoDB node. Passed
when the page reads rows and the button's workflow writes one on B. A gap the fixture still works
without goes to `limits.md`. No candidate passes, or the wired run fails: the lead stops the
delivery and returns to shaping (DEC-4); a hand export is not a candidate, because it cannot keep
INV-2. Appsmith's candidate 2 writes its own file layout, which then replaces `<app>.json` in D-2.

### D-6 The secret gate
Adapters keep an allow-list of fields per object type; credential and data source values are never
requested, and data carried inside a definition is dropped (n8n `pinData`, `staticData`, and what
the trial adds). Then, on a temporary folder outside the repository: (1) refuse a literal,
non-expression **string** under a key, header or parameter whose name matches
`password|passwd|secret|token|api[-_]?key|authorization|cookie` (case-insensitive), unless
`secret-exceptions.toml` names that file and key path with a reason the person gave; (2) refuse a URL
with `user:password@`; (3) run `gitleaks dir <tmp>`, which no exception overrides. A refusal names
the file, object and rule, never the value, and changes nothing. `gitleaks` absent: exit 2. Demo
rows come from the model's instances, never from a platform. Because: DEC-5.

### D-7 What `load` refuses, and what it leaves
In this order, each with exit 1 and one line saying what to do:

1. The target is not empty and its live digest differs from `seen.toml`: capture and commit first.
2. `platform/` has uncommitted changes: commit first, so git holds what is loaded.
3. The target is `live` (or has no `kind`) and `--yes-live <name>` does not equal its name.
4. A step removes an object (table, field, view, page, workflow, application) or changes a field's
   type, and `--destroy <kind>/<logical name>` does not name it. A rename is a removal and a new
   object.
5. A connection in `connections.md` does not exist on the target: it lists the names to create.

A load makes the target equal the files: after rule 1, whatever the target holds beyond them is a
removal the change asks for. It never writes or deletes a record.

**Workflow activity.** A workflow active before the load is active after it, else exit 1 naming it. A
new workflow stays inactive on a `live` target unless `--activate <name>` names it, and is listed;
on an empty target the names in `active.json` are listed for the person to confirm.

**A failure part way** leaves the files untouched, records the target's digest as it now is, names
what was applied and runs no capture; the same load run again passes rule 1.

**Both sides changed** (rule 1 refuses while a committed change waits): first list
`git log <seen commit>..HEAD -- platform/`, leaving out a commit whose `platform/` digest equals the
seen digest; then capture the target, commit, and re-apply the listed commits with
`git cherry-pick`, oldest first; a conflict goes to the person. With no seen commit (a target never
seen), the person chooses the commits.

Because: DEC-3, DEC-6. So: the skill passes `--yes-live`, `--destroy` and `--activate` only after
the person's yes in that session, and loads into a `test` target first where one exists. A capture
after a `test` load rewrites the shared files, and the person sees that difference before `live`.

### D-8 The change cycle
`drift` first. Exit 1: `capture`, show the difference, commit. Exit 3: `load`. Then change the files,
or the platform by hand → `load` → the person checks on the screen → `capture` → commit. A target is
empty when it has no NocoDB base, no Appsmith application and no n8n workflow of the repository's
names. A target never seen and not empty is captured first. Which objects the agent changes as files
and which it asks the person to change on screen is listed per platform in its reference, from the
trial: a way not proven there is not offered. Because: DEC-3.

### D-9 Owners, and the low-code order
`phases.tsv`: `platform/1`, `platform/2`, `platform/4`, `discovery/5` → `platform-realisation`.
The order is data: `skills/development-style/assets/within.tsv`, rows `style, phase, done_inside`,
`low-code discovery/4 platform/2` and `low-code discovery/5 platform/2`. `progress.py` never shows
such a phase as next; `development-style` states the rule and points to the file. Screens and
workflows are done screen by screen and workflow by workflow under
`skills/product-discovery/SKILL.md#rules` and
`skills/product-discovery/SKILL.md#4-on-approval-only-on-their-yes-the-fate-decision`, without the
`prototype/` folder or the fate question. In `prototype-first`, `discovery/5` uses
`platform-realisation` with an n8n `test` target. Because: DEC-7; prose alone would let the status
name screens after the model. So: `styles.tsv` is unchanged.

### D-10 The status block
`skills/development-style/scripts/progress.py`: `set <block>/<n> [--skip <block>/<n>]` writes
`development-progress.toml`; `show` reads it with `development-style.toml`, `styles.tsv`,
`phases.tsv` and `within.tsv` and prints exactly four headed parts: **Where you are** (style, phase, n of m), **Done**
(the earlier applicable phases, or "nothing yet"), **Next** (the following applicable phase and its
owner; after the last, the gate), **Options** (continue; go back to a finished phase; stop here, the
state is saved; on `reassessment`, the gate's outcomes from `gate.tsv`). A planned phase says no skill
owns it and offers go back or stop. No progress file: the first phase. An unknown phase or an
unreadable file: exit 2 with the line to fix. The rule in `development-style`: in a `low-code`
repository, every message that waits for the person ends with this block, and after a `drift` that
exits 1 it adds "the platform has changes not yet in git". Because: DEC-8, INV-1.

### D-11 Measurement
`evidence/cases.md` holds the neutral trial case before any skill file exists; `evidence/measure.md`
holds, per lifecycle, elapsed time (first to last transcript timestamp of the run, pauses for the
person included and also listed apart) and operations (tool calls, person messages, approvals),
counted from the session transcripts. One run per lifecycle: a measurement, not a statistic.
Because: DEC-10.

### D-12 Scenarios and tests
The `.feature` files are written here in `features/` and moved to `tests/features/` by task 5.3. The
round trip needs containers: `tests/platform/` with a compose file and `make platform-roundtrip`,
not collected by `make test`; it runs by hand before each stage PR that touches an adapter. No CI
lane. Unit tests with the fake tool run in `make test`.

## Algorithm / approach

A worked example. The owner edits an Appsmith page by hand. Next session: `drift --target main`
exits 1 naming `appsmith/requests.json`. The agent captures, shows the difference, commits. The person
asks for a new field: the agent edits `nocodb/schema.json`, commits, loads into `test`, commits what
the capture after it wrote, the person looks, then says yes for `main`;
`load --target main --yes-live main`, commit, status block.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Load without a drift check | D-7 rule 1 | erases hand edits (RISK-2) |
| Export everything, then delete secrets | allow-list, then scan (D-6) | a new field leaks by default (RISK-1) |
| Call git a full backup | state `limits.md` to the person | data and secrets are not in it (DEC-2) |
| Offer an unproven way to change a platform | D-8 | a change that cannot be reloaded is lost (RISK-3) |
| Put platform rules into `product-discovery` or `ui-testing` | `platform-realisation` | one owner per fact |

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | For every style and phase, the status block has a non-empty current phase, next step and options | state | holds: `platform/2` shows 'Next: end-to-end checks'; breaks: the last phase shows an empty Next | create: first `set`; update: `set`; replace: a gate changes the style and the stored phase is not in its path; delete: the file removed; bulk or import: none; internal: none | service (`progress.py`) | `test_status_complete_property` over every style, phase, skip set, stale phase and missing file |
| INV-2 | After a `capture` or `load` that exits 0, `platform/` equals a fresh normalised export of that target; a later hand change makes `drift` exit 1 | state | holds: capture, then drift on the committed files exits 0; breaks: a workflow removed on the platform stays as a file | create: `test_first_capture_equals_export`; update: `test_load_then_files_equal_export`; replace: `test_renamed_object_replaces_file`; delete: `test_removed_object_removes_file`; bulk or import: `test_load_into_empty_target`; internal: `test_hand_change_is_drift` | service (`services.py`) | the named tests, on the fake tool |

INV-2 speaks of the files; the skill commits them (D-8), and `drift` compares with `HEAD`, so an
uncommitted capture still shows as not in git.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A secret in an export | D-6 rules or `gitleaks` | exit 1, nothing written, object and rule named |
| `gitleaks` or the n8n `cli` missing | start of the command | exit 2 with the install or setting line |
| Platform down or bad key | the adapter's first call | exit 2, nothing written |
| Other version than `platform.toml` | the adapter's first call | `drift`, `capture`, `demo`: warn and continue; `load`: exit 1 |
| One platform fails during `capture` | adapter error | nothing replaced for any platform; old files stay |
| `load` fails part way | adapter error | D-7: files kept, digest recorded, same load again |
| A literal secret inside an expression or code step | `gitleaks` only | residual of RISK-1; the person sees each capture's difference |
| Data typed into a widget travels in the application file | not detectable | named in `limits.md` |
| Platform drops or rewrites a loaded setting | the capture after `load` differs from the loaded files beyond D-4 | files hold the platform's truth, exit 1, paths listed, the agent tells the person |
| A platform returns an empty or partial list | page count or total differs; or a file would be removed | exit 2; or exit 1 listing the files, `--allow-removal` after the person confirms |
| Two targets, one edited | digest per target | D-7 rule 1 on each |
| Two objects with one name | D-4 | exit 2, both named; rename on the platform |
| Stored phase not in the style's path | `progress.py show` | says so, shows the first phase of the path not done, and Options |
| A person asks for live records to be copied into git | skill rule | refused with DEC-2; the platform's own backup is named as theirs |

## Risks / Trade-offs

- **RISK-1** secrets in git: medium, high. D-6. Residual: a secret under an unrevealing name that `gitleaks` misses.
- **RISK-2** live data damaged: medium, high. D-7. Residual: a change made by hand on the platform, or a workflow that itself writes data once loaded active; so a new workflow stays inactive on a `live` target (D-7).
- **RISK-3** an export does not load back: high, high. D-5, stage 1 first.
- **RISK-4** size: high, medium. Stages; each stage ends usable; DEC-11.
- **RISK-5** a platform upgrade or edition changes the export: medium, medium. `version` in `platform.toml`, `make platform-roundtrip` before moving it.
- **RISK-6** the failure record holds no real session (A-1): medium, medium. The trial of task 5.4 records one.
- **RISK-7** hand edits are in git only after the next capture: certain, low. Drift at each session start; accepted.
- **RISK-8** one measured run per lifecycle can mislead: medium, low. Reported as such.

## Open Questions

None for the builder. The closing round's answers are logged in `evidence/decisions-log.md`.
