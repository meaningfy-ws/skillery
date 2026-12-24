> Derives from: EPIC one-session-discovery (`proposal.md`)

Impact lines: none; the tasks edit prose and a manual feature, no code symbol.

## 1. One-session discovery

- [x] 1.1 Write the trial case card · D-4 · DEC-6 · small 40
  Files: `openspec/changes/one-session-discovery/evidence/trial-case.md`
  Steps: a made-up feature of two screens (no client, project or person name); the person's answer
  to every topic of D-1; one correction per screen; the two measures, operations (one per message the
  person sends) and elapsed time (first message to last screen accepted), and the round count; the
  records expected (EPIC DEC-2).
  Keep: no skill file touched. Done when: committed before any commit under `skills/`.

- [x] 1.2 Add the manual scenarios · D-4 · INV-1 · small 40
  Files: `tests/manual/product-discovery.feature`
  Steps: move the scenarios of this change's `features/one-session.feature` into the file, with its
  trace line.
  Keep: the existing scenarios. Done when: every scenario of the draft is in the file.

- [x] 1.3 Make steps 1 and 2 one round, one read-back, one go · D-1 · D-2 · DEC-1 · small 30
  Files: `skills/product-discovery/SKILL.md`
  Steps: replace the topic list with D-1's groups; state the read-back, the go, the story file and
  the write order; update the Quick Start and *Owns*.
  Keep: nothing written before the go; nothing invented; the description. Done when: `make lint` green.

- [x] 1.4 Make the screen loop one screen per turn · D-3 · DEC-5 · small 20
  Files: `skills/product-discovery/SKILL.md`
  Steps: add D-3's status, correction and resume rules.
  Keep: gates, row rules, step 4, the delivery subagent paragraph. Done when: `make lint` green.

- [x] 1.5 Route the discovery phases to the one session · D-5 · DEC-3 · small 5
  Files: `skills/development-style/SKILL.md`
  Steps: add D-5's sentence to *One owner per phase*.
  Keep: `assets/`. Done when: `tests/test_development_style.py` passes.

- [x] 1.6 Update the docs row and the changelog · D-1 · small 5
  Files: `docs/modules/ROOT/pages/bundles/meaningfy-building/index.adoc`, `CHANGELOG.md`
  Steps: edit the "Say what a product must do" row outside the generated blocks; one line under
  Unreleased; run `make bundles`.
  Keep: generated blocks. Done when: `make validate` green.

- Open todo (owner 2026-12-24: merge without the trial, run it after) 1.7 Run the trial and the manual scenarios with a business or engineering user · D-4 · DEC-6
  Files: `openspec/changes/one-session-discovery/evidence/trial.md`, `openspec/changes/one-session-discovery/evidence/acceptance.md`
  Steps: one person in a business or engineering role runs the card on the released 5.2.0, then on
  the branch's bundles, each in a fresh copy of one sample project, with only the run's catalogue
  loaded (branch: `claude --plugin-dir bundles/<bundle>`, installed ones off); record the role,
  operations, elapsed time, rounds and records; run the manual scenarios.
  Keep: the card unchanged after the baseline. Done when: the EPIC's success measure is met on both
  measures, or the miss is reported to the owner with the figures.

## 2. Fix stage after rejection (D-8)

- [ ] 1.8 Give added screens and answered open items a home in the story file · D-2 · D-6 finding · small 30
  Files: `skills/product-discovery/SKILL.md`, `tests/manual/product-discovery.feature`
  Steps: state where a screen added in the session and an open item answered in it are written, and
  when (at the turn it happens, not at the end); state that a resumed session reads both back before
  the next screen; add one manual scenario for the resume.
  Keep: the other two D-6 findings untouched; gates, row rules, the description. Done when: `make lint`
  and `make validate` green.

## Roadmap

- [x] 1.1
- [x] 1.2
- [x] 1.3
- [x] 1.4
- [x] 1.5
- [x] 1.6
- [ ] 1.8

## Verification

`make validate` and `make validate-spine` green; trial and manual scenarios recorded in `evidence/`.
