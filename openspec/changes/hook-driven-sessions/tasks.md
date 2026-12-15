> Derives from: EPIC `hook-driven-sessions` (`proposal.md`, DEC-1 to DEC-9). Each task: tests first, at most three files (generated files aside), one behaviour. `· small <n>` marks a task for bundling. Impact (GitNexus, upstream, index 65 commits behind, indicative): `check_handover` 0 direct, risk UNKNOWN; `headings` 0 direct; `section` 0 direct. No other task edits a code symbol. Scenarios: `tests/features/stage-automation.feature`; each test named below names its scenario in its docstring.

## 1. Stage 1: one hand-over check and the two bot hooks (DEC-2, DEC-3, DEC-9)

- [x] 1.1 `skills/epic-delivery/scripts/check-handover.py` and `tests/test_handover.py`: the content rules and `HEADINGS`, `headings`, `section`, `check_handover` move from the test into the script, plus the `Accept` rule for the last stage's `Next`; `check-handover.py <change-dir>` prints one problem per line, exits 0, 1 or 2; the test imports the script by path, keeps every existing case, adds the `Accept` note and the CLI-agrees-with-function property (`design.md#d-1`, D-12, INV-2) · small 60
- [x] 1.2 `skills/epic-delivery/scripts/check-handover.py`, `tests/test_check_handover_pr.py` and `tests/gh_fake.py` (a recording fake `gh` put first on PATH, serving canned PR, files, contents and commit answers): `--pr <n> --repo <r>` mode, `fetch_pr_change`, `check_pr`, the stage-PR definition, the last-commit rule, exit 2 on zero or several change folders or a `gh` failure (`design.md#d-1`, D-12)
- [x] 1.3 `skills/epic-delivery/scripts/stage-feed.py` and `tests/test_stage_feed.py`: the `UserPromptSubmit` feed: acts only on the `pr merged` marker and a `Link:` of `--repo`, injects Prompt, Next and Open of a merged stage PR's note (60 lines at most), adds the failure line on problems, otherwise prints nothing; exit 0 always (`design.md#d-2`, INV-3, INV-5)
- [x] 1.4 `skills/epic-delivery/scripts/stop-gate.py` and `tests/test_stop_gate.py`: the `Stop` gate: arms on the session's last `merge-ready.sh` call in the transcript, checks the stage PR with `check_pr`, blocks once per session (marker plus `stop_hook_active`), `systemMessage` after the block and on any unreadable input; exit 0 always. Riskiest task: its own builder (`design.md#d-3`, INV-1, INV-3, INV-4, INV-5)

## 2. Stage 2: the binding and the docs (DEC-1, DEC-5, DEC-6, DEC-7, DEC-8)

- [ ] 2.1 `hooks.yaml`: entries `stage-feed` and `stage-gate`, `mechanism: agent`, triggers `UserPromptSubmit (bot skillery-lead)` and `Stop (bot skillery-lead)`, provenance `epic-delivery`; `make lint` green (`design.md#d-6`) · small 10
- [ ] 2.2 `skills/epic-delivery/SKILL.md` *Sessions*: a valid hand-over is one `check-handover.py` passes; where the Orca bot runs the stages, its hooks feed and gate the coordinator (pointer to `docs/environment/orca-bot.md`); no stage-loop change (`design.md#d-1`) · small 5
- [ ] 2.3 `docs/environment/orca-bot.md` and `README.md`: the binding page of D-7 (purpose, `SOUL.md` verbatim, app settings, connectors, the settings `hooks` block with the D-5 commands, the three automations as `orca automations create` commands copied from `orca automations list --json`, re-creating the settings, install after the release, no secret); `README.md` links it (`design.md#d-7`, `#d-5`)
- [ ] 2.4 `docs/environment/navigator.md` *Keeping the session lean*: a stage merge inside an open EPIC offers a fresh session, and with the bot the next stage starts by itself; the old paragraph goes (`design.md#d-8`) · small 5
- [ ] 2.5 `skills/epic-planning/SKILL.md` step 4 and the shaping-session close: the session ends with `proposal.md` and `inputs/` committed and pushed and a draft PR whose title holds `EPIC`, made by the session's owner (`design.md#d-9`) · small 10
- [ ] 2.6 `CHANGELOG.md` *Unreleased* line for the installer (the hooks, the page, install after this release); `make skill-inventory` (`design.md#d-11`) · small 5

## Open todos

- [ ] Q1 to Q6 of `design.md` *Open Questions*, answered in the closing decision round (owner)
- [ ] After the release: install the hooks from `orca-bot.md` and run `tests/manual/merge-starts-next-stage.feature`; record the run in `evidence/acceptance.md` (owner, D-11)

## Roadmap

- [ ] 1.1 · 1.2 · 1.3 · 1.4 · 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 2.6

## Verification

`make validate` green on each stage's head commit (local gates), `openspec validate hook-driven-sessions --strict`, the clarity gate at 9/10 or above, and the `@manual` feature after the release. Tests that move: `tests/test_handover.py` keeps every case and still runs in the `validate` CI lane (pytest), now proving the script's rules instead of a test-local copy.
