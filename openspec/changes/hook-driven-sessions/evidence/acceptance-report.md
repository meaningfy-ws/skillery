# Acceptance report: hook-driven-sessions

Skillery is the company catalogue of skills and agents for Claude Code. An EPIC is one planned piece of work, kept as a folder in `openspec/changes/`. This report covers `openspec/changes/hook-driven-sessions`. A hook is a small program that Claude Code runs automatically at a set moment. The "bot" is `skillery-lead`, the Orca (the multi-agent editor) assistant that coordinates delivery.

## 1. In short

Delivering an EPIC in stages used to depend on the owner typing a prompt to start each stage. A session could also end without leaving a note for the next one. This EPIC adds two hooks for the bot. One tells the bot's new session what the last merged stage left to do. The other holds the session once if the stage ends without a valid hand-over note (`handover.md`). One shared checker defines "valid" for the hooks and for the tests. A new page, `docs/environment/orca-bot.md`, records how to set the bot up. For someone using skillery nothing changes until the owner installs the hooks after the next release. After that, a merged stage should start the next one without a typed prompt.

## 2. What was done

- **Shaping, [PR #537](https://github.com/meaningfy-ws/skillery/pull/537).** Wrote the EPIC: the problem, nine decisions (DEC-1 to DEC-9) and the success measure.
- **Stage 1, [PR #598](https://github.com/meaningfy-ws/skillery/pull/598).** Built the checker `skills/epic-delivery/scripts/check-handover.py`, which also checks a stage's pull request on GitHub. Built the start-of-stage hook (`stage-feed.py`) and the end-of-turn hook (`stop-gate.py`), with tests.
- **Stage 2, [PR #600](https://github.com/meaningfy-ws/skillery/pull/600).** Declared both hooks in `hooks.yaml`. Wrote the setup page and linked it from `README.md`. Pointed the `epic-delivery` and `epic-planning` skills and the navigator page at the new behaviour. Added a CHANGELOG line.

## 3. How it was done

Test first, in two stages, with one review pass per stage. The reviews found no Critical finding. Their minor points are logged in issue #599. `make validate` and `make validate-spine` were green on each stage's last commit. Choices made along the way are recorded in `design.md` under *Delivery decisions*.

## 4. Decisions to vet

None of the six questions (Q1 to Q6) has been answered by the owner yet. These decisions are therefore unvalidated:

- **D-2:** the start hook runs on the first prompt, not at session start, because only the prompt carries the merge event. A session start would be too early. Consequence: it works only while Orca keeps that header. I recommend accepting.
- **D-3:** the end-of-turn gate acts only after the session ran `merge-ready.sh`, and blocks once. Consequence: a merge made another way is not checked. I recommend accepting.
- **D-5 (amended):** the hooks find the newest installed plugin folder by name, so a plugin update needs no settings edit. Consequence: a leftover newer folder would win. I recommend accepting.
- **D-9:** the shaping session's owner, not the planner agent, commits and opens the draft PR. I recommend accepting.
- **Q4 / RISK-4:** the gate can fire after the merge, so the note must be committed first. I recommend accepting, as the stage loop already orders it that way.
- **D-12:** a last stage's `Next` may start with `Accept`. Hooks act on stage PRs only. I recommend accepting.
- **D-13:** the setup page is listed in the docs register, which the register check requires. I recommend accepting.
- **D-14:** the three automation commands on the setup page were reconstructed and are not verified against Orca. Consequence: they may need a small correction at install. I recommend you confirm them at install.
- **D-15:** the bot's tracing environment variables (no secrets) stay in the settings block. I recommend accepting.

## 5. Demo and assessment

The EPIC changes a use case (a stage starts and ends by itself), so a demo applies. Its size is SMALL, so the demo is offered rather than mandatory. **It has not been run.** The `@manual` scenarios in `tests/manual/merge-starts-next-stage.feature` need the hooks installed from a release. The latest release, v4.1.3, does not contain `stop-gate.py`. Against the success measure the result is therefore "not yet shown". Automated tests of the hooks pass (see section 2), but they use a fake `gh` and cannot show a real Orca chat.

## 6. Measurements

No measure defined in the PLAN. The EPIC's success measure is a reading of the bot's run history and stage PRs on the first EPIC delivered with the bot, not a figure the PLAN sets.

## 7. Left open

- Owner: answer Q1 to Q6 of `design.md`.
- Owner: after the next release, install the hooks from `docs/environment/orca-bot.md`, run the `@manual` feature and record the run in `evidence/acceptance.md`.
- Risk: Orca may change its event header or the transcript format. The hooks then stay silent, and tests pin the formats.
- Follow-up: the minor review points in issue #599.

## 8. Your answer

Reply `accept hook-driven-sessions` or `reject hook-driven-sessions: <what is wrong>`.
