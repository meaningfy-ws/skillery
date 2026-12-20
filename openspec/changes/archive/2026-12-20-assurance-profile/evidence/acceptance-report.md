# Acceptance report: assurance-profile

Change: `openspec/changes/assurance-profile`. Written 2026-12-20 by the close builder, for the lead and the owner.

## 1. In short

Every new project made by the `project-setup` skill used to get the same heavy set of nine blocking
checks, the spec folder, four code layers and four test tiers, whether it was a one-off script or a
critical service. Later work adds more checks that only some projects should run. Now each project
declares an assurance tier (Script, Standard or Critical) in a file, `quality-profile.toml`, and the
scaffold script (`scaffold.sh --assurance <tier>`) builds the Makefile's blocking list (`CHECKS`) and
reporting-only list (`ADVISORY`) from one table of checks. A Script project is now light and has no
`openspec/` folder.

## 2. What was done

- Stage 1, [PR #714](https://github.com/meaningfy-ws/skillery/pull/714): the new `assurance-profile` skill, its two data files (the check table `tiers.tsv` and the five questions `questions.tsv`), registration in the bundles and README, and trigger probes.
- Stage 2, [PR #734](https://github.com/meaningfy-ws/skillery/pull/734): the scaffold: the `--assurance` flag with its refusals, the profile and registry copy, the rendered lists, the light Script skeleton, the tier line in `AGENTS.md` (the agent's instruction file), and a dry run.
- Stage 3, [PR #738](https://github.com/meaningfy-ws/skillery/pull/738): the interview question group in `project-setup`, the behaviour feature file and CHANGELOG line, and the baseline scenario folder (written, not run).

## 3. How it was done

Policy and data live in the new skill; `project-setup` only holds the flag, one interview row and the
templates, and states no tier fact. The scaffold reads the table once and renders the lists into the
Makefile, so `make` never reads the profile at run time (a failed read would give an empty, passing
gate). Work went test first, three stages, each reviewed and checked before merge.

## 4. Decisions to vet

- **D-10** (interfaces for later work, EPICs 4, 6, 8, 9 build on the registry and profile): fixes their contract early; recommend accept.
- **D-11** (task 3.3 touches five files, over the three-file limit, because the scenario loader needs the whole folder): recommend accept.
- **D-12** (stage 1 review: three minor findings, no fix pass): recommend accept, they are cosmetic.
- **D-13** (stage 2 review: three minor findings plus a Script footer that still mentions `openspec`, no fix pass): the footer wording is the one worth a follow-up; recommend accept and fix on a later edit.
- **D-14** (stage 3 review: minor findings dropped; the paid baseline run deferred to you): recommend accept.
- **DEC-1 to DEC-15**: owner decisions 1, 3, 9 and rounds 2 (decisions 10, 11, 13, 15) validated the key ones. DEC-4 to DEC-6, DEC-9, DEC-10 and DEC-11 (registry as the one source, lists rendered once, install path, later EPICs add a row) were taken by recommendation: recommend accept.

## 5. Demo and assessment

Run: the real `scaffold.sh -p demo -n Demo --assurance <tier> --no-lock` once per tier, into a temporary folder outside the repo (deleted after). All three exited 0.

| Tier | `tier` in profile | `CHECKS` | `ADVISORY` | `openspec/` |
|---|---|---|---|---|
| script | `script` | `lint typecheck check-bindings` | `check-semgrep test` | absent |
| standard | `standard` | the nine: lint, typecheck, check-architecture, check-bindings, check-semgrep, check-layout, check-makefile, validate-spine, test | empty | present |
| critical | `critical` | same nine | empty | present |

Against the spec scenarios: "Script blocks only the cheap checks" PASS (exact lists above); "One tier
everywhere" PASS for the profile and Makefile (profile `archetype = "product"`); "Script has no spine
and no test tiers" PASS for the absent `openspec/` and `tests/unit/`; the Standard column matches the
nine checks of before, PASS. Not seen in this demo, but proved by the automated tests of stage 2
(`tests/test_assurance_profile.py`): the refusals, the existing-profile conflict, malformed-table
stop, `tests/test_smoke.py` and the `AGENTS.md` wording. Not run: `make install && make check-all` per
tier (the `@manual` outline), which needs network. Critical and Standard lists are equal today by
design, since no Critical-only check exists yet.

## 6. Measurements

- **DEC-13** (`project-setup` edits delete at least as many bytes as they add): measured on `interview.md` and `SKILL.md` in commit `f03af4d0`: 1,087 deleted, 1,077 added: PASS (the PLAN's 198 and 187 were estimates for the net effect).
- **Skill body under 4 KB**: `skills/assurance-profile/SKILL.md` is 2,967 bytes: PASS.
- **PLAN size against the change budget** (22,528 bytes for a MEDIUM change): proposal 6,527 + design 10,788 + tasks 5,206 = 22,521: PASS, 7 bytes spare.
- **`make validate`**: not re-run; the stage 3 gate was PASS `make validate` @6bbcc5c.

## 7. Left open

- Criterion 3.3, the paid choose-tier baseline scenario: **FAIL once, then pass.** Run 391616e7d42f (A-1) scored 0.5 (0.09 USD) and kept no work folder, so the failing check is unknown (D-15). Re-run d1123e4f61ef (A-2) scored 1.0 (0.14 USD): profile says `script`, no `openspec/`. One pass in two runs: the skill can choose Script, but not shown to do so every time. No fix was made, since no cause was found.
- `make check-all` has not been run on each tier's generated project (the `@manual` outline).
- Minor findings in D-12 and D-13 have no follow-up issue; the Script footer wording is the most visible.
- Existing repositories get warnings only; migration belongs to the modernisation path and a later EPIC.

## 8. Your answer

Reply `accept assurance-profile` or `reject assurance-profile: <what is wrong>`.
