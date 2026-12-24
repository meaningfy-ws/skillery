> Derives from: the EPIC `head-to-tail-flow` in `proposal.md`

Stage 1 reads neither `prototype-first-workflow` nor `low-code-realisation`. **Stages 2 to 4 start
only when both are merged and archived**; the EPIC's `Starts after:` still governs when delivery
begins. No release is needed: the walks run on a pinned `develop` commit (D-1). Impact: stages 1, 2
and 4 change no code; fix tasks carry their own impact lines. One PR per stage. `EV` is
`openspec/changes/head-to-tail-flow/evidence`.

## 1. Stage 1: the fixed case

- [x] 1.1 Write and commit the case · D-2 · D-3 · D-4 · DEC-8 · small 30
  Files: `EV/cases.md`
  Steps: copy D-2's table, D-3's answers and D-4's three checks; name no style, phase or skill in the story.
  Keep: unchanged after this commit. Done when: all three are in the file.

## 2. Stage 2: the baseline walk and the fix plan (riskiest: 2.1)

- [ ] 2.1 Pin the commit, run the baseline walk and measure it · D-1 · D-3 · D-4 · D-5 · D-6 · DEC-2 · DEC-5 · DEC-9
  Files: `EV/measure.md`, `EV/walk-baseline.md`
  Steps: pick D-1's pin and check it lists both `openspec/changes/archive/*-<id>` folders; run D-1
  with D-3's operator and D-5's counter; write `measure.md` (pin, model, CLI version, commands, the
  measures per segment) and `walk-baseline.md` (each turn: segment, what was asked, what was answered).
  Keep: `cases.md`. Done when: the walk has one of D-4's end states and every measure has a number.
- [ ] 2.2 Record the breaks · D-8 · DEC-1 · DEC-3 · RISK-4
  Files: `EV/breaks.md`
  Steps: one row per break of `walk-baseline.md` and of the low-code trial, each with one outcome.
  Keep: no row without evidence. Done when: every non-zero count of `measure.md` has its rows.
- [ ] 2.3 Plan the fixes and gate them · D-9 · DEC-6 · DEC-7
  Files: `openspec/changes/head-to-tail-flow/tasks.md`, `openspec/changes/head-to-tail-flow/specs/development-styles/spec.md`, `EV/clarity-gate.md`
  Steps: append the `3.<n>` tasks and roadmap lines; complete the delta spec; gate the added tasks.
  Keep: stages 1, 2 and 4. Done when: every `fix` break is in a task, `openspec validate
  head-to-tail-flow --strict` passes and the gate run is logged at 9 or more.

## 3. Stage 3: the fixes

The tasks `3.<n>` are appended by task 2.3 in D-9's form; none exists before the baseline walk. With
no `fix` break this stage is dropped.

## 4. Stage 4: the second walk and the close

- [ ] 4.1 Run the second walk and measure it · D-1 · D-4 · D-7 · DEC-5 · DEC-8
  Files: `EV/measure.md`, `EV/walk-after.md`
  Steps: build D-7's ref and `diff -r`; move the baseline folder (D-3); run as 2.1; on a failed walk,
  do D-7's one rework and one more walk. Dropped when no break is `fix`.
  Keep: `cases.md` and D-1's values. Done when: the second row and D-7's pass or fail are written.
- [ ] 4.2 Compare and report · D-7 · D-8 · DEC-3 · DEC-7 · RISK-6 · RISK-8
  Files: `EV/acceptance-report.md`, `CHANGELOG.md`
  Steps: both rows side by side; each break with what fixed it or why not; the DEC-3 candidates not
  done; the low-code fixes named as proven by scenario only; the INV-3 update and delete paths as
  "not exercised"; where the built application and its architecture page are.
  With no `fix` break: one row, delete `specs/` and set `skip_specs: true` in `.openspec.yaml`.
  Keep: numbers as measured. Done when: `make validate` passes.

## Roadmap

- [x] 1.1
- [ ] 2.1
- [ ] 2.2
- [ ] 2.3
- [ ] 4.1
- [ ] 4.2

## Verification

`make validate` green and D-7's verdict in `EV/measure.md`.
