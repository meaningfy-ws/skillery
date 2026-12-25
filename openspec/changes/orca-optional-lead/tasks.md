> Derives from: `orca-optional-lead` (`proposal.md`)

Impact: GitNexus does not index `lead-automation.py`; by text search only its test runs it.

## 1. Headless run

- [x] 1.1 Run the headless card once and record the verdict · D-1 · D-5 · small 20
  Files: `openspec/changes/orca-optional-lead/evidence/headless-spike.md`
  Steps: 1. Run the card as written. 2. Fill in its results. 3. On a fail, stop as D-1 says.
  Done when: the card holds a verdict.

## 2. Cron form and wording

- [x] 2.1 Print the start script for `--form cron` · D-2 · D-3 · D-4 · INV-1 · INV-2 · small 90
  Files: `skills/epic-delivery/scripts/lead-automation.py`, `tests/test_lead_automation.py`
  Steps: 1. Write the tests of INV-1 and INV-2; the first runs the script with stub plugins and a stub
  harness, for precheck exits 0, 1 and 2. 2. Add `render_cron` and the settings.
  Keep: the existing tests unedited (DEC-6). Done when: the test file passes.
- [x] 2.2 Refuse the cron form without its settings · D-3 · DEC-9 · small 20
  Files: `skills/epic-delivery/scripts/lead-automation.py`, `tests/test_lead_automation.py`
  Steps: 1. Test each missing setting and relative path. 2. Add the checks.
  Done when: each case exits 2 with one stderr line.
- [x] 2.3 Name the GitHub channel in the lead's loop · D-6 · DEC-5 · small 30
  Files: `skills/epic-delivery/references/roadmap-lead.md`, `tests/features/roadmap-lead.feature`
  Steps: 1. Move the scenarios of `features/orca-optional-lead.feature` there. 2. State D-6 once in
  *A blocked EPIC*.
  Keep: Orca's Needs-you item. Done when: `make lint` passes.
- [x] 2.4 Name Orca as one way, not the rule · DEC-6 · small 6
  Files: `skills/epic-planning/SKILL.md`, `skills/guardrails/assets/requirements.yaml`, `tests/test_plan_method_text.py`
  Steps: 1. Pin "the roadmap lead or the owner merges it once gated and marked ready". 2. Reword step 4
  to match. 3. End C5 with "and a binding for its triggers". 4. Run `make bundles`.
  Keep: who merges a proposal alone. Done when: the test file passes.

## 3. Page

- [x] 3.1 Write the page for the lead without Orca · D-5 · DEC-3 · DEC-7 · small 110
  Files: `docs/modules/ROOT/pages/development/lead-without-orca.adoc`, `docs/modules/ROOT/nav.adoc`, `docs/modules/ROOT/pages/development/index.adoc`
  Steps: 1. Write set-up, a check of `gh`, `git push --dry-run` and the script under
  `env -i HOME="$HOME"`, and switching off. 2. Add the list and D-5's limits, Windows by hand, no
  failed-CI fixer, macOS untried, and releasing a dead claim. 3. Add the nav and index rows.
  Keep: no command that turns permissions off. Done when: `make build-docs` passes.
- [x] 3.2 Label the Orca pages optional · DEC-6 · small 6
  Files: `docs/modules/ROOT/pages/development/orca-bot.adoc`, `docs/modules/ROOT/pages/development/orca-bot-guide.adoc`, `docs/modules/ROOT/pages/development/orca-bot-new-project.adoc`
  Steps: under each title add one sentence that links the new page.
  Done when: `make build-docs` passes.
- [ ] 3.3 Update the README and the changelog · DEC-6 · small 6
  Files: `README.md`, `CHANGELOG.md`
  Steps: 1. Mark the two bot rows optional; add the new page. 2. Add a changelog line.
  Done when: `make validate` passes.

## Roadmap

- [x] 1.1
- [x] 2.1
- [x] 2.2
- [x] 2.3
- [x] 2.4
- [x] 3.1
- [x] 3.2
- [ ] 3.3

## Verification

`make validate` per stage. Acceptance (DEC-8): the owner runs the `@manual` scenarios once.
