# PLAN tables: workflow-engine

Reference tables of [`design.md`](design.md), part of the PLAN. The decisions are in `design.md`;
this file holds only their rows.

## T-1: Guarded actions (D-5)

Every row is recognised after the normaliser of D-5. "Tree" is the tree whose gate results count.

| Action | Recognised as | Tree | Required |
|---|---|---|---|
| commit | `git commit` | none | no open process drift or gate warning of the current phase (as today) |
| ship | `gh pr create` without `--draft`; `gh pr ready`; a `git push` whose destination is `main`, `master`, `develop` or the remote's default branch, or `--all`, `--mirror` | the pushed ref's commit (default `HEAD`); for `gh pr ready`, the PR head | gates with `guards: ship` |
| merge | `gh pr merge`; `gh api` with a write method on `pulls/<n>/merge`; an MCP tool whose name holds `merge_pull_request` | the PR head (`gh pr view <n> --json headRefOid`) | gates with `guards: merge` |
| publish | `gh release create`; a push of a `v…` tag or `--tags`, `--follow-tags`; `gh api` with a write method on `releases`; an MCP tool whose name holds `create_release` | the tag's commit, else `--target`, else the remote default branch | gates with `guards: publish` |
| archive | `openspec archive`; `mv` or `git mv` into `openspec/changes/archive/`; the `Skill` tool with `openspec-archive-change` or `opsx:archive` | `HEAD` | gates with `guards: archive`, and no open plan or process drift |
| consent | a command matching a consent gate's `before` | none | the person answered the card (D-4); each run uses the answer up |
| spawn | the `Agent` (or `Task`) tool | none | no over-spawn; no explicit model above the caller's (DEC-13) |

Not guarded: a push of any other branch, a draft PR (DEC-15), a local `git tag` (living spec
*A local tag is not a release*).

## T-2: Gates of the eleven workflow files (D-3, D-5)

Nine defaults (in their host skills) and two overrides in `docs/navigator/`. "Trigger" = a `command`
or `file` gate that records an event and advances the phase, and guards nothing.

| File | Gate | Today | After | Guards |
|---|---|---|---|---|
| release | `cut`, `merged`, `published`, `back` | command | trigger | none |
| release | `bumped` | file | trigger | none |
| release | `validated` | command | `check`, run `make validate` | ship, merge, publish |
| release | `approved` (new, phase `merge`) | none | `check`, `inline`, run `test "$(gh pr view {pr} --json reviewDecision -q .reviewDecision)" = APPROVED` | merge |
| epic-delivery | `clarity` | skill | unchanged | none |
| epic-delivery | `full-gates` | command | `check`, run `make check-all` | ship, merge |
| epic-delivery | `acceptance` | file | file, glob `openspec/changes/{change}/evidence/acceptance.md` | archive |
| epic-delivery | `openspec` | command | `check`, `inline`, run `openspec validate {change} --strict` | archive |
| documentation | `owed`, `cold-read` | file | trigger | none |
| documentation | `docs-gate` | command | `check`, run `make build-docs` | ship |
| documentation | `published` | command | trigger | none |
| modelling | `schema`, `examples`, `review` | file | trigger | none |
| modelling | `generate` | command | `check`, run `make generate-models` | ship |
| devops | `dry-run` | command | trigger | none |
| devops | `consent` | consent | unchanged; now denies (DEC-14) | its `before` commands |
| architecting | five file gates | file | trigger | none |
| epic-shaping | `inputs`, `qa`, `clarity` | file, skill | unchanged, plus the phase `deny` rule (D-9) | none |
| contract, sales | none | none | unchanged | none |
| `docs/navigator/epic-delivery` | `full-gates` | command | `check`, run `make validate`; the other gates as in the default | ship, merge |
| `docs/navigator/documentation` | `docs-gate` | command | `check`, run `make validate`; the other gates as in the default | ship |

`acceptance` and `openspec` guard only the archive, because a delivery ships and merges one pull
request per stage before the demo. The `reviews` block of epic-delivery does not change (DEC-9).

### What each file's test proves (task 4.2)

In a building workflow (epic-delivery, documentation, release), "refused" for a ship or an archive
reads "warned" in strict mode (DD-32); a merge and a publish are refused. Shaping and operating
workflows refuse.

| File | Refused | Allowed |
|---|---|---|
| release | merge with `validated` failed, stale or missing; merge not approved | the same after both pass; the phase moves validate → merge → publish → back-merge |
| epic-delivery, both files | `gh pr ready` on a failed check; archive without `acceptance.md` | a feature-branch push and a draft PR at any time; the ship after the pass |
| documentation, both files | `gh pr create` on a failed `docs-gate` | the same after the pass |
| modelling | `gh pr create` on a failed `generate` | the same after the pass |
| devops | `terraform apply` with no answered card, and a second run on one answer | one run after the answer; `terraform plan`; `grep "terraform apply" notes.md` |
| epic-shaping | `Write` on a source file in each of the six phases | `Write` under `openspec/` and `docs/` |
| architecting, contract, sales | a write to a protected path (they guard no result) | a commit and a ship; every phase is reached as before |

## T-3: Where each signal comes from in the hook adapter (D-2)

"Main" is the session's main transcript, "acts" the log of D-4. "None" means the hook adapter never
raises the signal; the in-app module still may.

| Signal | Source | Consequence when absent |
|---|---|---|
| `Started` | main: first entry (`sessionId`, `timestamp`); `interactive` is true unless the entrypoint is `sdk-cli` | no state: D-7 |
| `WorkflowsRead`, `ThresholdsRead` | files, at each hook call | defaults |
| `ChangeRead`, `AcceptedRead` | followed change folder and `deviations.md`, at each hook call | no change followed |
| `SkillLoaded` | main: a `Skill` tool use whose result is no error, or a `<command-name>` entry that names a skill | the skill counts as not loaded |
| `SkillLoaded` inside a subagent | `subagents/*.jsonl` beside main: `Skill` tool uses | the lead's commit needs the skill itself |
| `ToolRan` | main: a `Bash` tool use and its result (`is_error` false = ok) | no trigger fires |
| `FileTouched`, `RootFollowed` | main: results of `Edit`, `Write`, `NotebookEdit`; the git root of the path | the phase and the root stay |
| `AnswerShown` | main: assistant text | no consent card seen: denied |
| `UserPrompted`, `SetMode`, `Accepted` | acts | nothing changes |
| `SpawnAsked`, `SpawnStarted`, `SubagentSpawned`, `SpawnResolved` | main: an `Agent` tool use and its result; the caller's model from the entry's `message.model` | over-spawn and model not judged |
| `SubagentFinished` | main: the `Agent` result | token figures missing from the report |
| `AgentRooted` | the subagent hook's stdin `cwd` | the lead's root |
| `TurnEnded` | main: the last assistant `usage`; `git status` at `Stop` | no hygiene offer |
| `Compacted` | main: the compact boundary entry | no hygiene reset |
| `PlanRead` | `git diff` at `Stop` and before an archive | archive denied (D-7) |
| `PrMerged` | `gh pr view` after a successful merge command | the change files decide the phase |
| `GatePassed` (new) | results folder, when it holds a file newer than the last look | the phase stays; the guard still reads results itself |
| `SkillCallStarted`, `SkillCallEnded` | main: raised around each skill the lead loads (DD-22) | a pending spawn gets the lead's skill |
| `AgentCalled`, `ToolUsed` | none | unpaid-spawn and unused-skill heuristics stay in the module |
| `SetPending` | none | a module action |
| `ToggleBand`, `SetBand`, `ToggleLine`, `SetLine` | removed (D-13) | |

## T-4: Moved and rewritten tests

| Test | Lane that still runs it | What it proves after the change |
|---|---|---|
| `mods/navigator/lib/*.test.ts` except band and line tests | `make mods` (in `make validate`, CI) | core decisions, now with check gates and the strict default |
| `view.test.ts` band and line cases | removed with the display (D-13) | nothing; the `lineText` cases stay for the progress line |
| `strict` cases on the loose default, fail open, way-out text and the model rewrite | rewritten in `make mods` | strict default, fail closed, way out only to the person, spawn denied |
| `tests/features/navigator-follows-the-work.feature` band scenarios | rewritten, feature lint in `make validate` | progress report and guarded actions |
