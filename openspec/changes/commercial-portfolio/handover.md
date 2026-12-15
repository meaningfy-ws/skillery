# Hand-over: commercial-portfolio, written 2026-12-15 after tasks 3.1 and 3.2

## Done

- Stage 1 (1.1 to 1.7) and stage 2 (2.1 to 2.6), with C-1 recorded 2026-12-14
  (`inputs/c1-document-1-placed-2026-12-14.md`).
- 3.1: restated package facts in `skills/`, `docs/` and `use-cases/` became pointers to the package
  document; the `xfail` of `tests/test_no_package_facts.py` is removed and its regression strings
  use synthetic figures. `tests/test_generic_task_profiles.py` now pins the `proposal-writing`
  read step at 6 (stage 2 added a step).
- 3.2: `docs/practice/ai-sales/` (services index, runbook, presales playbook,
  `semantic-layer-services.md`) points to `commercial-offerings.md` and `offering-template.md`.
- Gates on the branch: `make validate` exit 0 and `make validate-spine` 60 passed, 0 failed.
- Branch `feature/commercial-portfolio-stage-2`. Stage 1 never reached `develop`, so the one PR
  carries stages 1 and 2 and tasks 3.1 and 3.2 (13 commits).

## Open

- 3.3 to 3.5 (below).
- 0.2, the Luxembourg SME package, from the owner; it blocks stage 4 only.
- Scenario sign-off of `tests/features/commercial-portfolio.feature` before stage 4. The
  `review-restructure` change may have retired it: check at stage 4 start.
- `make lint` does not check heading anchors; two stale `#…-two-depths` anchors passed it. A
  `skillery-feedback` request is worth filing (not filed).
- GitNexus index is stale; no code symbols changed, so `impact` and `detect_changes` were not run.

## Next

1. 3.3: re-check `specs/engagement-model/spec.md` and `specs/sales-method-ownership/spec.md`
   against the swept files; `openspec validate commercial-portfolio --strict` green. The follow-up
   issue for `openspec/specs/build-lifecycle/spec.md:34` is outward-facing: show the owner the
   text before filing.
2. 3.4: offer catalogue to portfolio index (D-10, DEC-13), including the other readers of the
   price ranges. `sales-conversations/references/selling-method.md:44,65` belongs to R2: send it
   as a coordination item, do not edit. `sales-operations` has about 5 bytes left: offset in the
   same PR.
3. 3.5: CHANGELOG line and the Quick Start worked example in `commercial-offerings.md`.
4. Stage 4 once 0.2 lands.

## Prompt

Continue the `commercial-portfolio` EPIC at task 3.3 on branch `feature/commercial-portfolio-stage-2`
(worktree `.worktrees/commercial-portfolio`). Read `tasks.md` and this note first. Run `make lint`,
`make skill-inventory` and `make bundles` while editing and `make validate` before every push.
Commits: `type: summary`, Why, What, Trace, no AI attribution.
