> Derives from: `living-specification` (proposal.md)

No impact lines (`design.md` Context). `small <n>`: estimated added lines outside tests and docs.

## 1. Stage 1: the skill

- [x] 1.1 Run the before cold read · D-4 · DEC-9
  Files: `openspec/changes/living-specification/evidence/cold-read.md`
  Steps: dispatch D-4's reader with the before file set and the six questions; score against D-4's key.
  Keep: no skill file exists yet. Done when: the reply, six scores and the date are under `## Before`.
- [x] 1.2 Write `living-specification` · D-1 · D-2 · D-3 · DEC-1 · DEC-3 · DEC-4 · DEC-5 · DEC-6 · small 110
  Files: `skills/living-specification/SKILL.md`
  Steps: run the INV-2 grep first (it exits 2: no file; after writing it prints nothing): `grep -nE "openspec/architecture|specs-project|make index|docs-generate|pages-owed|generated from|flips? at archive|source folder|merges the (use cases|records)" skills/living-specification/SKILL.md`; write D-1 with D-2 and D-3; a line matching each D-6 pattern; `wc -c` the body.
  Keep: no rule of `test-strategy`, `clarity-gate`, `conceptual-modelling` restated. Done when: body at most 6,144 bytes, the grep prints nothing, `make lint` green.
- [x] 1.3 Register and route the skill · D-1 · DEC-2 · small 3
  Files: `bundles.yaml`, `skills/skill-orchestration/references/meaningfy-architecture.md`
  Steps: add it to `meaningfy-architecture`; routing row "Decide where a fact lives, read back what an agent derived, test a new requirement for fit"; `make bundles`, `make skill-inventory`.
  Keep: other bundles. Done when: `make validate` green.
- [x] 1.4 Add the probes and the manual feature · D-1 · DEC-9 · small 6
  Files: `tests/trigger_probes.yaml`, `tests/manual/living-specification.feature` (from `features/`)
  Steps: positive "a new requirement came in: does it fit our architecture or does it need an architecture shape first?"; near miss of `spec-stewardship` "archive this change and groom the merged specs"; near miss of `epic-planning` "write the EPIC for this seed and derive its plan".
  Keep: other probes. Done when: `make validate` green.
- [x] 1.5 Add the tripwire · D-6 · DEC-1 · small 4
  Files: `tests/ownership.yaml`
  Steps: add D-6's tag; run `make lint` and `grep -lE "fit test asks|ride-along|draft, planned (and|or) present|four lifetimes" skills/*/SKILL.md skills/*/references/*` (no scripts: INV-1).
  Keep: other tags. Done when: no `living-specification-rules` line, and the grep lists only `skills/living-specification/SKILL.md` (INV-1).
- [x] 1.6 Add the user docs · DEC-2 · small 3
  Files: `README.md`, `CHANGELOG.md`
  Steps: the skill in the `meaningfy-architecture` cell; "46 skills" (line 30) set to the `bundles.yaml` total; CHANGELOG "you can now ask where a fact lives, record a read-back and test a new requirement for fit (`living-specification`, in `meaningfy-architecture`)".
  Keep: other rows. Done when: `make validate` green.
- [x] 1.7 Run the after cold read · D-4 · DEC-9
  Files: `openspec/changes/living-specification/evidence/cold-read.md`
  Steps: the same reader with only the new skill and the same questions; score as in 1.1.
  Keep: `## Before`. Done when: six of six under `## After`.

## 2. Stage 2: the neighbours cite

- [x] 2.1 Point seed intake to the fit test · D-5 · DEC-4 · DEC-10 · small 2
  Files: `skills/epic-planning/references/seed-intake.md`
  Steps: `wc -c`; D-5's rewording and cut; `wc -c`.
  Keep: every elicitation rule, the Q&A format. Done when: not larger (INV-3), `make lint` green.
- [ ] 2.2 Point the architect to the read-back · D-5 · DEC-7 · DEC-10 · small 2
  Files: `skills/architecture/SKILL.md`
  Steps: `wc -c`; D-5's rewording, addition and cut; `wc -c`.
  Keep: every rule and pointer. Done when: not larger (INV-3), `make lint` green.
- [ ] 2.3 Replace the memory line · D-5 · DEC-8 · DEC-10 · small 2
  Files: `skills/technical-writing/SKILL.md`
  Steps: `grep -c MEMORY.md` (1); D-5's sentence; grep (0); `wc -c` before and after.
  Keep: the rest of the overview. Done when: grep 0, not larger (INV-3), task 1.5's checks still pass.

## Roadmap

- [ ] 1.1 → 1.2 → 1.3 → 1.4 → 1.5 → 1.6 → 1.7 (stage 1, one PR)
- [ ] 2.1 → 2.2 → 2.3 (stage 2, one PR, after stage 1 merges)

## Verification

`make validate` and `openspec validate living-specification --strict` green; `evidence/cold-read.md`
shows the before score and 6 of 6 after; acceptance passes when a real change's `inputs/qa.md`
holds a `fit:` and a `read-back:` line written by the planner unprompted: the `@manual` feature
`features/living-specification.feature` (DEC-9), run by the lead, recorded in `evidence/acceptance.md` before archive (RISK-4).
