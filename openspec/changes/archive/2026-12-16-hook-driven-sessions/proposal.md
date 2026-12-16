# EPIC: hook-driven-sessions

**Starts after:** stage-sessions archived (done, 2026-12-14)

Golden-thread parents: `stage-sessions` (archived; its no-go "No Orca binding, triggers or runtime
field" is the line this EPIC picks up) and the Skillery token economy handbook (*Role of Orca*,
*Iteration contract*, *Hooks: inside a session and between sessions*). The seeds and the shaping
record are in `inputs/`.

## Appetite

SMALL. One capability touched in a few places: two behaviours in the navigator and one binding page.
The structure (hand-over note, stage branch, `merge-ready.sh`, the Orca bot and its automations) is
reused as it is.

## Why

Failure case, recorded: under `stage-sessions` a stage merges and its `handover.md` is committed, but
the next session is started by hand (stage 1 of that EPIC forced a fresh session at each merge). The
next stage then waits for the developer, and a session can end with no valid hand-over because nothing
checks it at the end.

## Solution outline

Orca starts the sessions; two Claude Code hooks in the bot's own settings feed the coordinator and gate
its end. Outcome: a stage coordinator begins from the hand-over alone, cannot end without a valid one,
and the next stage starts without the developer typing a prompt. The coordinator runs in the bot's
folder (`~/.orca/bots/skillery-lead`), not on a stage branch, and the builders it starts run in
worktrees of the repository; the hooks therefore belong to the bot (DEC-9).

1. **Start (Orca, already built).** The `skillery-lead` bot's `github.pr_merged` automation starts a
   fresh coordinator when a stage PR merges. This EPIC documents that binding; it builds no hook that
   launches a session.
2. **Feed (`SessionStart`, in the bot's settings).** A script injects the stage's hand-over Prompt,
   Next and Open, so a fresh coordinator starts on the right stage with nothing from a previous
   conversation.
3. **Gate (`Stop`, in the bot's settings).** The coordinator may not end until the stage worktree's
   `handover.md` is the last commit and passes the hand-over check. The gate names what is missing and
   blocks once. Both scripts live in the repository (`epic-delivery`) so the check has one definition.
4. **Guard.** Before it starts a stage the coordinator checks that the stage has no open or merged PR.

## Key decisions

- **DEC-1** Orca starts sessions, hooks feed and gate them. No hook launches a session. Reason: the
  `pr_merged` automation already starts the next stage; rejected: a hook calling `orca agent launch`,
  a second trigger that would start the stage twice.
- **DEC-2** (amended by DEC-9) The bot's `SessionStart` hook injects the stage's hand-over (Prompt,
  Next, Open) into the coordinator, and nothing into any other session. Reason: no code reads
  `handover.md` at session start; rejected: injecting it in every session.
- **DEC-3** (amended by DEC-9) The bot's `Stop` hook gates the coordinator's end: the stage worktree's
  `handover.md` committed last and valid, else one block that names the gap, never a second. Reason:
  the session must leave its state in the repository; rejected: advice only (navigator today), and an
  unlimited block (a possible loop).
- **DEC-4** No git hook in version 1 (owner, 2026-12-14). Reason: a git hook cannot see the GitHub
  merge, and `merge-ready.sh` already refuses a merge when more than the note changed after the gated
  commit; rejected: a `pre-push` hook (needs installing in every clone and worktree).
- **DEC-5** A merge while Orca is closed is accepted for version 1 (owner, 2026-12-14). The next stage
  starts when Orca is back, or by hand from the hand-over; rejected: a daily catch-up automation.
- **DEC-6** The coordinator checks `gh pr list` for the Next stage before it starts (bot `SOUL.md`).
  Reason: a hand-over can be stale; rejected: trusting the hand-over alone.
- **DEC-7** The binding is one page, `docs/environment/orca-bot.md`: the bot's `SOUL.md` text, its
  connectors and settings, and the two automations as commands. Reason: the setup lives outside the
  repository today and cannot be recreated; rejected: a bundle asset or a new skill (no second user yet).
- **DEC-8** Shaping ends by opening a draft PR (owner, 2026-12-14; a logged re-shape, the bet is
  unchanged). The last step of a shaping session is to commit and push `proposal.md` and `inputs/`
  and open a draft PR whose title holds `EPIC`; that PR wakes the bot's "Plan shaped EPICs"
  automation (`github.pr_opened from=me`), which starts the planning. Reason: shaping's done condition
  had no trigger for the next session, and the PR is an existing event; rejected: a scheduled check
  with a precheck (a delay, a pushed branch needed; a later option if PRs are forgotten), a webhook
  from a hook (a second trigger, DEC-1's no-go, unverified), shaping inside an Orca chat (not
  interactive).
- **DEC-9** The two hooks live in the bot, not in the navigator (owner, 2026-12-15; a logged re-shape,
  the bet is unchanged). The coordinator's session runs in the bot's folder and the navigator acts only
  inside a git repository on a branch that names a change, so a navigator hook would never fire for the
  session that ends a stage; it would fire only in the workers. The hooks are two entries in the bot's
  `.claude/settings.json` that call scripts kept in the repository (`skills/epic-delivery/scripts/`),
  one definition of a valid hand-over shared with `tests/test_handover.py`. DEC-2 and DEC-3 keep their
  behaviour and change their home. Rejected: navigator hooks (wrong session), running the coordinator on
  a stage branch (Orca runs a bot's chats in the bot's folder; code goes to workers in worktrees).

## Rabbit-holes

- The hand-over check exists only as a test helper (`check_handover` in `tests/test_handover.py`). Move
  its rules into one script the test and the hook both run; do not write a second definition of a valid
  hand-over.
- The coordinator is not in the stage worktree, so the hooks must learn the change id and the worktree
  path without a guess. How (a pointer the coordinator writes, a read-only `orca worktree` call, or the
  automation's prompt) is a design question; it must not put epic state in the bot's `MEMORY.md`.
- The bot's settings point at scripts in the repository. An installed plugin path changes with each
  version, so the path must be stable or the setup must say how it is refreshed.
- The bot's folder holds files Orca rewrites (`AGENTS.md`, `CLAUDE.md`, `bot.json`); `.claude/settings.json`
  is not among them, but Orca could change that, so the docs page says how to re-create it.
- Workers in worktrees are Claude Code sessions and run the repository's own hooks (navigator included);
  the bot's hooks do not apply to them, and they must not.
- `docs/environment/navigator.md` still says a stage merge offers no fresh session; `stage-sessions`
  DEC-2 changed that. Correct the page while writing the new one.

## No-gos

- No hook that launches, resumes or kills a session; a hook may read Orca (read-only) but never write to it.
- No change to the navigator mod or its tests (DEC-9); the release session's `io.ts` work is not touched.
- No git hook (DEC-4).
- No new automation, no catch-up schedule (DEC-5), no second CI or webhook trigger.
- No Remote Orca Server, second agent engine or off-hours run: those are later decisions.
- No change to the workflow schema, no `next` field, no skill type field, no linter extension.
- No change to the stage loop, the review set, the clarity gate or the merge policy.
- No epic state in the bot's `MEMORY.md`, and no secret (webhook URL, token) in the repository.

---

## What Changes

- `skills/epic-delivery/scripts/`: a hand-over check (the rules of `check_handover`, one definition, the
  test imports it) and the two hook entry points, the feed and the `Stop` gate (DEC-2, DEC-3, DEC-9).
  As delivered (PR #598, PR #600): the feed runs on `UserPromptSubmit`, not `SessionStart`, because only
  the first prompt carries the merge event (`design.md` D-2); the gate arms on the session's
  `merge-ready.sh` call (D-3). Not got: the `@manual` run, which waits for the release (D-11).
- The bot's `.claude/settings.json` (owner's machine, outside the repository): the two hook entries,
  recorded on the docs page.
- `hooks.yaml`: two entries for these behaviours, each citing its owning skill (`epic-delivery`), if the
  file's model holds a bot-level hook.
- `docs/environment/navigator.md`: the stage-merge paragraph corrected to the fresh-session advice of
  `stage-sessions`. No navigator code changes.
- `docs/environment/orca-bot.md`: new page, the binding (DEC-7), listing the three automations.
- `epic-planning` `SKILL.md`, step 4 and the shaping-session close: the session ends by committing,
  pushing and opening the draft PR (DEC-8). Wording only; no description change, no boundary moves.
- Tests: Gherkin scenarios under `tests/features/` for the feed and the gate; a `@manual` feature for the
  merge-to-next-session path, which only a real Orca run can show.
- CHANGELOG line for the installer.

## Capabilities

### New Capabilities

- `stage-automation`: the Orca binding of a stage session: who starts it, what it is told at the start,
  what it must leave at the end, and the guard against a stale hand-over.

### Modified Capabilities

None. The navigator's `session-navigation` is untouched (DEC-9).

## Impact

The `meaningfy-building` bundle (`epic-delivery` scripts and docs) and the Orca bot setup of the owner's
machine. No navigator change, no other bundle, no new dependency.

**Success measure.** On the first EPIC delivered with the bot, every stage after the first starts with no
prompt typed by the developer, and no stage session ends with a missing or invalid hand-over. Measured by
reading the bot's run history and the stage PRs; a figure, not a limit given to any session.
