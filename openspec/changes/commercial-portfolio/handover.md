# Hand-over: commercial-portfolio, written 2026-12-21 after task 3.5

## Done

- Stages 1 to 3 are complete: tasks 1.1 to 3.5 are ticked. Stages 1 and 2 and tasks 3.1 to 3.4
  reached `develop` in PRs 593 and 605; this PR carries 3.5 (CHANGELOG line for the installer,
  the placeholder-only worked example in `commercial-offerings.md`, 3021 bytes of the 3072 target).
- Gates on the branch: `make lint` green and `tests/test_no_package_facts.py` 22 passed (builder).
  The full `make validate` was started but its result was not read: the next session runs it once
  on the head commit (`make worktree-setup` first, to link the `.venv`) and merges under
  `merge-on: local-gates` when it is green.

## Open

- 0.2, the Luxembourg SME package, from the owner. It blocks the whole of stage 4 (4.1 to 4.4).
- Scenario sign-off of `tests/features/commercial-portfolio.feature` before stage 4. The
  `review-restructure` change may have retired it: check at stage 4 start.
- `make lint` does not check heading anchors; a `skillery-feedback` request is worth filing (not filed).

## Next

1. Stage 4, once 0.2 lands: 4.1 run `proposal-writing` with document 1 and the Luxembourg package;
   4.2 run `decision-package` against both kinds of package; 4.3 propose template field changes for
   the owner's approval; 4.4 acceptance demo to the owner, `make validate` green.
2. Then the close: acceptance report, docs, archive (`spec-stewardship`).

## Prompt

Continue the `commercial-portfolio` EPIC at stage 4 (task 4.1) on a new branch off `develop`,
after the owner has supplied the Luxembourg SME package (task 0.2). Read `tasks.md` and this note
first. Run `make lint`, `make skill-inventory` and `make bundles` while editing and
`make validate` before every push. Commits: `type: summary`, Why, What, Trace, no AI attribution.
