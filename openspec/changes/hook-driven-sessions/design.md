> Derives from: EPIC `hook-driven-sessions` (`proposal.md`, DEC-1 to DEC-9). Exact behaviour: `specs/stage-automation/spec.md`.

## Context

Verified 2026-12-15:
- Bot chats run in `~/.orca/bots/skillery-lead`; `SessionStart` hooks run before the prompt
  (transcript `75524598…`, lines 6–11, prompt line 12), so they cannot know the event.
- The prompt carries `[Orca event: GitHub · pr merged …]` and `Link: https://github.com/<repo>/pull/<n>`.
- Transcripts record Bash calls (`tool_use`, `input.command`); stages merge via `merge-ready.sh`.
- Plugin versions sit side by side in `~/.claude/plugins/cache/meaningfy-skillery/meaningfy-building/`.
- Workers run in repository worktrees; the bot's settings never reach them.
- GitNexus `impact`: `check_handover`, `headings`, `section` 0 direct (index 65 commits behind).

## Goals / Non-Goals

**Goals:** the EPIC's four outcomes and DEC-8's wording. **Non-Goals:** the no-gos; changes to
`mods/navigator`, `merge-ready.sh`, the stage loop; installing the hooks (owner, D-11).

## Decisions

- **D-1 One check script (DEC-9).** `skills/epic-delivery/scripts/check-handover.py`, standard library
  only. `<change-dir>`: the rules moved from `tests/test_handover.py`. `--pr <n> --repo <r>`: reads
  `gh pr view --json headRefOid,state`, `gh api --paginate repos/R/pulls/<n>/files` (name, status), the
  three files at the head (raw `contents` API) and `repos/R/commits/<sha>` (last-commit rule); 15 s a call. API: `check_handover`,
  `fetch_pr_change -> PrChange(change, state, is_stage, has_note, head)`, `check_pr -> (PrChange,
  problems)`, imported by path.
- **D-2 Feed on the first prompt (amends DEC-2's event, keeps its behaviour).** `stage-feed.py` binds to
  `UserPromptSubmit`, which carries the prompt; it takes the first `Link:` after the `pr merged` marker.
  Rejected: `SessionStart` with a pending-stage lookup (injects into every bot chat), a pointer (stale). Q1.
- **D-3 Gate armed by the merge command (DEC-3).** A coordinator ends many turns waiting for workers;
  `stop-gate.py` checks only after the session's last `merge-ready.sh` call, on that PR. "The stage
  worktree's note committed last" is read as the PR head, the commit the merge takes. Once per session:
  a marker `<tempdir>/stage-gate-<uid>/<session_id>` plus `stop_hook_active`, which resets each turn.
  Rejected: a worktree pointer (new state), every Stop (blocks waiting turns). Q2.
- **D-4 No guess, no state.** The PR comes from what the session received or ran, the change from its
  files; only the D-3 marker is written; no `orca` call.
- **D-5 Stable path.** The settings run
  `sh -c 'd=$(ls -d "$HOME"/.claude/plugins/cache/meaningfy-skillery/meaningfy-building/*/ | sort -V | tail -n 1); exec python3 -I "${d}skills/epic-delivery/scripts/stop-gate.py" --repo meaningfy-ws/skillery'`
  (likewise `stage-feed.py`); timeouts 60 s feed, 120 s gate. Rejected: a version path, a checkout
  (release sessions switch it), a hand-kept symlink. Q3.
- **D-6 hooks.yaml.** `stage-feed`, `stage-gate`: `agent` bindings, triggers naming the bot.
- **D-7 Binding page (DEC-7).** `docs/environment/orca-bot.md`, contents in task 2.3; also says how to
  re-create `settings.json` if Orca drops it.
- **D-8 Navigator page.** A stage merge offers a fresh session (stage-sessions D-3); the bot starts the next.
- **D-9 DEC-8 wording.** The session's owner commits, pushes and opens the draft PR titled with `EPIC`;
  the `epic-planner` agent keeps refusing commits, so no agent changes. Q5.
- **D-10 Scenarios.** `tests/features/stage-automation.feature`, `tests/manual/merge-starts-next-stage.feature`.
- **D-11 No hooks for this EPIC.** They ship with the release; the `@manual` run follows.
- **D-12 Plan-attack fixes.** (a) A last stage's note names the acceptance (stage-sessions' did), so
  `Next` may start with `Accept`. (b) Plan and archive PRs have no note: hooks act on stage PRs only.

## Algorithm / approach

Stage PR merged → Orca opens a bot chat → feed injects the note → coordinator checks `gh pr list` (DEC-6)
and runs the stage → commits the note, runs `merge-ready.sh`, merges → gate checks the PR head.
Example: `merge-ready.sh local-gates 541 a1b2c3d demo`, PR #541's last commit changes `skills/x/SKILL.md`:
one block naming the missing note and the file; the coordinator pushes the note; its next Stop passes.
Idempotent: reads only, plus a temp folder and the marker; a retry never blocks twice.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Copy the rules into a hook | Import the script | One definition |
| Block every turn end | Arm on `merge-ready.sh` | Waiting turns |
| Block when GitHub fails | Allow, say so | INV-5 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | After the session's `merge-ready.sh`, the first Stop blocks iff the PR is a stage PR and `check_pr` finds problems, naming each | missing note blocks; a plan PR blocked | create: no note; update: note broken; replace: commit after note; delete: note removed or archived; bulk: force-push, plan PR; internal: rule change | `tests/test_stop_gate.py`: one property over PR kind × note × content × last commit, fake `gh` |
| INV-2 | Test helper, CLI, feed and gate agree on every note | `D-7` fails in all; a hook's own heading list | create: second rule set; update: one consumer edited; replace: a hook stops importing; delete: script removed; bulk: none; internal: template headings | `tests/test_handover.py`: one property over the note mutations and the `Accept` note |
| INV-3 | Hooks run `gh` reads only, never start or write a session | `gh pr view` only; `orca agent launch` | create: new call; update: `-X`, `-f`, `-F`; replace: `orca` for `gh`; delete: none; bulk: none; internal: none | feed and gate tests: a recording fake `gh` alone on PATH, checked after each case |
| INV-4 | Blocks per session ≤ 1 + marker deletions | later turn gives a message; a block each turn | create: first Stop; update: later Stops; replace: none; delete: marker cleaned; bulk: none; internal: flag reset per turn | `tests/test_stop_gate.py`: one property over event sequences of one session (Stops, flag either way, marker deletions) |
| INV-5 | No change and PR named, no decision | `gh` offline, nothing; a block on two changes | create: no marker or call; update: malformed `Link:` or PR; replace: other repo; delete: no transcript; bulk: zero or two folders; internal: `gh` timeout | feed and gate tests: one example per path, no context, no block |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Bad stdin or transcript, non-digit PR, `gh` failure | exception, exit, timeout | No output that decides; feed: stderr line; gate: `systemMessage` |
| Not a stage PR (shaping, plan, archive, release) | `is_stage` false | Feed and gate silent |
| Merged stage PR without a valid note | `check_pr` problems | Feed adds "start no stage"; gate blocks once |
| Note committed, not pushed | PR head lacks it | Gate blocks; reason says push |
| Still invalid after the block | marker or flag | `systemMessage`, no block |
| Re-plan PR merged through `merge-ready.sh` | counts as a stage | One block; accepted (re-plans use `gh pr merge`) |

## Risks / Trade-offs

- **RISK-1** Transcript format changes (low; gate silent) → tests pin it; `@manual` after updates.
- **RISK-2** Glob picks a non-active version (low; downgrades) → the page says delete newer folders.
- **RISK-3** Orca changes its event header (low; feed silent) → accept.
- **RISK-4** Gate runs after the merge (medium; next stage stalls visibly) → note first; Q4.
- **RISK-5** Merge with `gh pr merge` alone (low; gate unarmed) → stage loop requires the script.
- **RISK-6** Injected PR text (low) → merged PRs of `--repo`, three sections, 60 lines.
- **RISK-7** GitHub latency (medium; 60 s worst) → accept.
- **RISK-8** This EPIC runs without its hooks (certain) → D-11.

## Open Questions

Q1 D-2, Q2 D-3, Q3 D-5, Q4 RISK-4, Q5 D-9, Q6 the risks: the closing round.

## Delivery decisions

- **Stage 1 review (PR #598):** no Critical finding; the nine Warnings and two nits are rejected under
  the floor and listed in the EPIC's follow-up issue, #599 (undo: none needed, nothing changed).
