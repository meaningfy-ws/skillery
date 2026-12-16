# Hand-over: hook-driven-sessions, after stage 2

## Done
Stage 2 (tasks 2.1 to 2.6): `hooks.yaml` entries `stage-feed` and `stage-gate`; `docs/environment/orca-bot.md` (SOUL.md, settings hooks block, the three automations, install after the release), linked from `README.md` and the documentation register; the `epic-delivery` Sessions pointer, the `epic-planning` step 4 close and the navigator paragraph; the CHANGELOG line. Full gates (`make validate`, `make validate-spine`) green on the head commit. One review pass found no Critical finding; its Warnings are fixed (the empty-path guard of D-5, the unverified mark of D-14, D-15) and its Infos are commented on follow-up issue #599.

## Decided since the PLAN
D-13 (register and roadmap), D-14 (automation commands reconstructed, unverified), D-15 (tracing env kept in the settings block), D-5 amended (empty-path guard); each with its undo in design.md, Delivery decisions.

## Open
none

## Next
Accept, docs and archive in this session (the EPIC close). Owner items (Q1 to Q6, the install after the release and the `@manual` run) stay in tasks.md *Open todos*.

## Prompt
On feature/hook-driven-sessions: Act as coordinator of the close of openspec/changes/hook-driven-sessions in meaningfy-ws/skillery: read handover.md and tasks.md, load epic-delivery, follow its close (accept, docs, archive) after stage 2 is merged; work in the worktree `.worktrees/hook-driven-sessions` of the skillery repository.
