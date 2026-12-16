# Q&A record: hook-driven-sessions

Inputs read: `seeds/token-economy-handbook.md` (owner's handbook), `seeds/owner-request.md`, the archived
`stage-sessions` EPIC (its no-go: "No Orca binding, triggers or runtime field; that is a later EPIC"),
`hooks.yaml` (`session-start-context`, `agent-stop-validate`), `docs/environment/navigator.md`
(*Keeping the session lean*: "there is no button"), `skills/epic-delivery/assets/templates/handover.md`,
`mods/navigator/` (no code reads `handover.md` at session start), the Orca CLI (`automations`,
`orchestration`, `agent hooks`) and the Orca docs for bots and automations.

Rounds used: 1 of 2 (SMALL). Decisions marked *recommended* were taken on the recommendation (rule
R-0027) and are shown to the owner for validation at the end.

## Q: Which part of "start sessions" do hooks own?
- Asked because: the owner asked for hooks to start and close sessions; Orca already starts them.
- Answer: recommended, not asked. Orca starts a session (the `github.pr_merged` automation exists);
  Claude Code hooks feed a session at its start and gate its end. A hook never launches a session.
  Rejected: a hook calling `orca agent launch` (a second trigger beside the automation, so a double start).
- → DEC-1

## Q: Where does a session get its stage from?
- Asked because: `session-start-context` surfaces the active EPIC, but nothing reads `handover.md`.
- Answer: recommended. At `SessionStart` on a stage branch of an open change, navigator injects the
  hand-over's Prompt, Next and Open sections.
- → DEC-2

## Q: What closes a stage session?
- Asked because: navigator only advises a fresh session; "there is no button".
- Answer: recommended. At `Stop` on a stage branch the session may not end until `handover.md` is the
  last commit and passes the hand-over check; the gate blocks once and never loops.
- → DEC-3

## Q: Should version 1 include a git hook?
- Asked because: the owner asked for "git hooks too"; a git hook cannot see the GitHub merge and
  `merge-ready.sh` already refuses a merge when anything but the note changed after the gated commit.
- Answer: **no git hook in v1** (owner, 2026-12-14).
- → DEC-4

## Q: Should version 1 cover a merge while the laptop is off?
- Asked because: the bot runs on the owner's computer; an event may arrive while Orca is closed.
- Answer: **accept for v1** (owner, 2026-12-14); the always-on machine is a later decision.
- → DEC-5

## Q: What stops a stale hand-over from starting a stage twice?
- Asked because: a hand-over can name a stage whose PR is already open or merged.
- Answer: recommended. The coordinator checks `gh pr list` for the Next stage before it starts; the
  rule is in the bot's `SOUL.md`.
- → DEC-6

## Q: How does the end of a shaping session start the planning session?
- Asked because: shaping's done condition (`proposal.md` committed) had no trigger; the "Plan shaped
  EPICs" automation wakes on `github.pr_opened from=me`, which nobody opened by hand.
- Answer: **option A, shaping ends by opening a draft PR** (owner, 2026-12-14), over a scheduled check
  with a precheck (B), a hook calling a webhook (C) and shaping inside an Orca chat (D). Taken into this
  EPIC as a logged re-shape; the EPIC's bet is unchanged.
- → DEC-8

## Q: Do the hooks belong in the navigator or in the bot?
- Asked because: the owner asked "but hooks are in the bot?". The coordinator's session runs in
  `~/.orca/bots/skillery-lead` (verified from the session transcript's `cwd`), where the navigator
  does nothing: it acts only in a git repository, on a branch that names a change.
- Answer: **in the bot** (owner, 2026-12-15, "yes, re-shape the EPIC"): two entries in the bot's
  `.claude/settings.json` calling scripts kept in `skills/epic-delivery/scripts/`; the navigator stays
  untouched. A logged re-shape; the EPIC's bet is unchanged.
- Left open for the PLAN: how the hook learns the change id and the stage worktree path.
- → DEC-9

## Q: Which facts must stay true?
- Answer: recommended, none waived. (1) A stage coordinator never ends with a stage ready to merge and
  no valid `handover.md`. (2) No hook starts a session. (3) The `Stop` gate blocks at most once per
  session. (4) A hook decides nothing when it cannot name an open change and its stage worktree.
  (Restated for DEC-9; the bot's hooks, not the navigator's.)

## Q: What could go wrong?
- Answer: a `Stop` block that loops (mitigated: once only, DEC-3); a duplicate start from a stale
  hand-over (DEC-6); a missed event while Orca is closed (accepted, DEC-5); an unattended wrong merge
  (the bot's `SOUL.md` allows admin merges only after local gates are green; the stage-sessions
  `merge-ready.sh` guard stays).
