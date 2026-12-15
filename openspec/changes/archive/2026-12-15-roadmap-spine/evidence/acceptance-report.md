# Acceptance report: roadmap-spine

Repository meaningfy-ws/skillery, worktree on `feature/roadmap-spine`, checked 2026-12-15.
The branch had been squash-merged, so a rebase conflicted; its tree is identical to `origin/develop`, so I reset it to `origin/develop` (nothing lost, the commits stay on the remote branch).
`evidence/acceptance.md` does not exist yet, as expected. Nothing was committed or archived.

## 1. In short

Skillery's status page, `docs/development/roadmap.md`, was typed by hand and drifted from the work it described (one hand-over had to list "the roadmap row still says LARGE" as an open item). Now one hand-edited file, `openspec/roadmap.yaml`, lists the EPICs (planned units of work), their groups and what each starts after. Where each EPIC stands (candidate, shaped, planned, delivering stage n of m, delivered, archived) is read from its change folder, never typed. Someone using skillery runs `make roadmap` to write the page, with a status table, a dependency graph and a dateless "Gantt-style" view per group. A test fails when the page is stale, so the page cannot quietly go wrong.

## 2. What was done

- **Stage 1, [PR 545](https://github.com/meaningfy-ws/skillery/pull/545):** the file's schema (`jsonschema` added as a dev dependency), the loader and checks (duplicate ids, unknown dependency, cycles) and the position rules, each pinned by tests on the real prose forms found in existing changes.
- **Stage 2, [PR 551](https://github.com/meaningfy-ws/skillery/pull/551):** the page renderer, the drift check and `make roadmap`; the real `roadmap.yaml` (one entry per open change and candidate); the method text in the `spec-stewardship` and `epic-planning` skills; a register row in `docs/development/README.md` and a CHANGELOG line.

## 3. How it was done

Test first, in two stages, each reviewed (correctness and design) and checked by a verifier; `make validate` and CI were green on each. The generator reads only the working tree (no git, clock or network), so the same tree always gives the same page. It follows the pattern of the existing skill-inventory generator.

## 4. Decisions to vet

All taken by recommendation while you were present; none is validated yet (open todo OT-1).
- **DEC-1** The roadmap is a repository file read by `tools/roadmap.py`, not part of the OpenSpec schema. Consequence: OpenSpec stays unpatched. Recommend: accept.
- **DEC-2** `roadmap.yaml` is the order of record; a proposal's `Starts after:` line is a checked copy. Consequence: a mismatch fails the test. Recommend: accept.
- **DEC-3** Dependencies run EPIC to EPIC only, never stage to stage (the living spec forbids it). Recommend: accept.
- **DEC-4** Waves (rounds of parallel work) are derived, not typed. Recommend: accept.
- **DEC-5** The Gantt view has no dates; bar length is a display scale of appetite. Consequence: it shows order, not time. Recommend: accept, pending OT-2.
- **DEC-6** `spec-stewardship` owns the format and schema; `epic-planning` writes entries. Recommend: accept.
- **DEC-7** The `initiative-flow` EPIC owns the branching method; this one owns the file and the `branch` field. Recommend: accept.
- **DEC-8** Freshness is a test in `make test`, not a lint check. Consequence: the lint contract is untouched. Recommend: accept.
- **DEC-9** Real dates, projection into other projects and per-phase bars are cut to later EPICs (`roadmap-dates`, `roadmap-projection`). Recommend: accept.
- **DEC-10** The page shows the stage, not a task count. Consequence: fewer merge conflicts across parallel branches. Recommend: accept.
- **D-12** The stage 2 review found no critical issue; warnings and nits go to issue 547 (below). Recommend: accept.
- **Design-budget exemptions** (commit 380e4de5 exempts two designs over the MEDIUM size budget after delivery decisions): the two are `roadmap-spine` (its design grew past the 12 KB MEDIUM budget once delivery decisions D-8 to D-12 were recorded; the gated PLAN was 12,268 bytes) and `initiative-flow` (12,636 bytes after its stage 1 decisions). Consequence: the size check skips them until archive. Recommend: accept; cutting the design would lose recorded decisions.
- **Four group names** (`token-economy-mvp`, `token-economy-next`, `spine`, `other-open`; shown as "Token economy, MVP", "The spine of the roadmap and the initiative flow" and so on). Recommend: accept; renaming later is a one-line edit plus `make roadmap`.

## 5. Demo and assessment

The EPIC changes a use case (keeping the roadmap current), so I ran the demo. Success measure ("Succeeds when"): one file says what the EPICs are, positions are read from their folders, one command writes the page, a test fails when it is stale.
- `make roadmap` wrote the page (189 lines); a second run left the working tree clean (no-op confirmed).
- Drift: I added a stray word to the page; the test failed with `docs/development/roadmap.md: stale — fix: run make roadmap`. Regenerating restored it and the suite passed (90 tests). The tree is clean again.
- Page content: header says generated, do not edit; per group a table (wave, EPIC, appetite, starts after, position, branch, summary) with links; positions look right, for example `roadmap-spine` shows "delivered", `initiative-flow` "delivering stage 2 of 2", `economy-rules` "delivering stage 1 of 3".
- Not claimed: **OT-2, whether the dependency graph and Gantt render on GitHub, is your own check** (the one `@manual` scenario, "The views render on GitHub"). If the Gantt does not render, the planned fallback is a Markdown table.
- Assessment: the success measure is met on everything I can check locally.

## 6. Measurements

No measure defined in the PLAN.

## 7. Left open

- **OT-1** your validation of section 4; **OT-2** the GitHub rendering; **OT-4** dates, only when you supply them (opens `roadmap-dates`); **OT-5** your read of the spec scenarios.
- **Issue 547** (open): small follow-ups, including the cycle message printing `a -> b -> a` instead of `A → B → A`, and the "gate log unread" note being built but never shown on the page.
- **Risk:** when develop ticks a change before a merge, run `make roadmap` (parallel branches may conflict on the page; regenerate to resolve).
- The later EPICs `roadmap-dates` and `roadmap-projection` start after the archive.

## 8. Your answer

Reply `accept roadmap-spine` or `reject roadmap-spine: <what is wrong>`.
