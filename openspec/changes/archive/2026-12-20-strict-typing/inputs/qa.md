# Q&A record: strict-typing

Secondary record, never groomed or deleted; `proposal.md` is the primary truth. Shaped on
2026-12-19 by a planner subagent that cannot ask the owner. Answers come from three sources, each
marked: **owner** (decisions the owner made in conversation on 2026-12-19, from the initiative's
shared brief), **seed** (the handover in `seeds/handover.md`) and **adopted** (the planner's
recommendation, adopted by the lead for the owner, 2026-12-19, brief round 2 decision 15). Two
inputs stay open: Q3 and Q4.

Files read for intake: the seed; the shared brief; `project-setup` (`SKILL.md` D-table,
`references/config-files.md`, `references/modernizing-existing-projects.md`, templates
`root/mypy.ini.tmpl`, `root/pyproject.toml.tmpl`, `root/ruff.toml.tmpl`, `root/Makefile.tmpl`,
`root/dot-pre-commit-config.yaml`, `agentic/AGENTS.md.tmpl`, `tests/*.py`, `scripts/scaffold.sh`);
`epic-delivery` (`references/stage-loop.md` step 2 and the check ledger,
`references/team-and-briefs.md` item 5, `assets/templates/builder-brief.md`); `agents/implementer.md`;
`test-strategy` (`references/software.md` gate ladder, `references/inventory.md` CHK-20);
`session-retrospective/SKILL.md` and `scripts/epic_report.py`;
`quality/semgrep/suppressions/mfy-suppression-without-reason.{yaml,py}`; the living specs
`lean-project-templates`, `quality-checks`, `epic-delivery` ("Builders own their quality"),
`test-strategy` ("The gate ladder"); `tests/test_project_setup_templates.py`.

Seed references verified against the worktree: `mypy.ini.tmpl` is "strict-ish" with `pretty = True`
and no plugin (true); `make typecheck` runs `mypy $(PACKAGE_NAME)` only (true); pyright is `basic`
in `pyproject.toml.tmpl` (true); pre-commit runs Ruff only (true). Not in the seed and found here:
the `[tool.pyright]` table exists because Serena's `get_diagnostics_for_file` reads it, and the
`implementer` agent calls that tool after every Python edit (`agents/implementer.md` line 37); the
narrow check's content is owned by `test-strategy`'s gate ladder, which `meaningfy-core` holds.

## Q: Which failure case does this EPIC answer?
- Asked because: failure-first (`AGENTS.md`).
- Answer (owner, brief decision 7): the seed's gap table is the recorded failure case; this EPIC
  cites G1, "Types are not strict".
- → DEC-10

## Q: Which mypy settings does the scaffold take?
- Asked because: the seed gives a config block; the current template has lines the block omits.
- Answer (seed, WP 1): `strict`, the Pydantic plugin with its three settings, `warn_unreachable`,
  the four extra error codes, `pretty = False`, `show_error_context = False`, and
  `[mypy-tests.*] disallow_untyped_defs = False`. Adopted by the lead for the owner, 2026-12-19: the template keeps its no-src lines
  (`python_version`, `mypy_path`, `explicit_package_bases`, `namespace_packages`) and
  `warn_unused_configs`; the lines `strict` already implies are dropped.
- → DEC-1

## Q: Are tests type-checked?
- Answer (seed): yes; `make typecheck` checks the package and `tests/`, test functions may stay
  unannotated.
- → DEC-2

## Q: What happens to the pyright table?
- Asked because: the seed says "removed or moved to strict"; it did not know that Serena reads the
  table and that the implementer calls Serena's diagnostics after each edit. Removing the table
  leaves pyright at its default, `standard`, a second type answer; `strict` is a second strict
  checker whose rules differ from mypy's.
- Answer (Q1, adopted by the lead for the owner, 2026-12-19): keep the table, set `typeCheckingMode = "off"`.
  Pyright then still reports syntax errors, unresolved imports and undefined names to Serena, and
  gives no type verdict. Options: (a) `off` (recommended); (b) remove the table; (c) `strict`.
- → DEC-3

## Q: Where is the type check named as a narrow check?
- Asked because: the narrow check's content is the gate ladder of `test-strategy` (core), restated
  in `epic-delivery`'s stage loop, and the owner decided that only two `test-strategy` rows change
  (brief decision 2), neither of them this one. The brief reaches the builder through the
  project's `AGENTS.md` Checks block (`team-and-briefs.md` item 5).
- Answer (Q2 option (a), adopted by the lead for the owner, 2026-12-19, brief decision 12; RISK-6
  accepted): only the `AGENTS.md.tmpl` Narrow checks row changes; it already
  says "the cheap static checks" and gains `uv run mypy <edited modules>` as its example. The
  ladder, the stage loop, the builder brief template and the `epic-delivery` spec stay as they
  are. Options: (a) template row only (recommended); (b) also the stage loop's step 2 and ledger
  cell, and the ladder's narrow-check cell in `test-strategy`, as a third core row the owner allows.
- → DEC-4

## Q: Which Ruff codes and which suppression rule?
- Answer (seed): Ruff gains `PGH003` and `ANN401`; the suppression rule extends to
  `# type: ignore[code] -- reason`, checked by `mfy-suppression-without-reason`.
- → DEC-5

## Q: How is generated code treated?
- Answer (seed): typed by its generator, or excluded by a per-module override that carries a
  decision id. Verified: today's scaffold generates no Python into the package (the `model/` folder
  holds only the LinkML source), so the rule is a comment in `mypy.ini.tmpl` (brief decision 11).
- → DEC-6

## Q: How does an existing repository adopt strict typing?
- Answer (seed): by ratchet: per-module overrides listing the modules not yet clean, a list that
  may only shrink; new modules strict from day one. Adopted by the lead for the owner, 2026-12-19:
  the ratchet is an asset, `mypy-ratchet.ini`, and one plan-step clause numbered after the step 1
  that `test-setup-lanes` adds (brief decisions 11, 16); mypy refuses `strict` as a per-module
  option, so the override relaxes the strict flags one by one; the "only shrinks" rule is enforced
  by `integrity-guard`, which treats `mypy.ini` as a gate config, not by this EPIC.
- → DEC-7

## Q: What does the ty spike decide, and on which repositories?
- Answer (seed): a spike inside this EPIC, not a commitment; ty becomes the single checker only if
  it is clean on two real repositories. Adopted by the lead for the owner, 2026-12-19: the spike
  reports and names the checker to pin; a switch to ty is a later change the owner decides, never
  delivered here. Which two repositories stays an open input, Q3 (brief decision 15).
- → DEC-8

## Q: How and on what is the token baseline taken?
- Answer (owner, brief economy rule 4): one real EPIC, with `session-retrospective`, before
  `strict-typing` lands; this EPIC owns the task; this EPIC and `rules-to-checks` name the
  before-and-after figure. Adopted by the lead for the owner, 2026-12-19: the figure is per
  delivery stage, from `epics.tsv` and `phases.tsv`; stage 2 merges after it. Which EPIC stays an
  open input, Q4 (brief decision 15).

## Q: Is a paid scenario run planned?
- Answer (owner, brief decision 13; Q6 adopted): no. Templates and config are proven by pytest on
  fixtures; the acceptance probe (2.10) runs on fresh skeletons at no model cost.

## Q: How many prose bytes may `project-setup` gain?
- Answer (owner, brief decisions 10 and 11): none net. Net -7 bytes (`design.md` D-8); the ratchet,
  plugin and generated-code text live in assets.
- → DEC-9

## Q: Does the tier change anything here?
- Answer (owner, brief decision 3, seed tier table): the strict type check is enforced in all three
  tiers, so this EPIC has no tier logic; `assurance-profile` may cite this config as the level every
  tier requires.

## Q: Does pre-commit gain mypy?
- Answer (seed, config-files.md): no. Hooks stay Ruff only; the type check runs in the narrow
  check, `check-quality` and the full gates. Recorded as a no-go.

## Test-scenario interview (drafted from the seed's "Done when")
- A scaffolded skeleton passes `make check-all` (product and library archetypes).
- A function without annotations fails `make typecheck`, and mypy prints one line for the error.
- A type error in a test module fails `make typecheck`; an unannotated test function does not.
- Pyright, through Serena, reports no type error on the same function.
- A bare `# type: ignore` fails lint (`PGH003`); `# type: ignore[arg-type]` without a reason fails
  `check-quality`; with ` -- <reason>` it passes.
- A signature with `Any` fails lint (`ANN401`).
- The ratchet: a listed legacy module passes with an unannotated function; a new, unlisted module
  with one fails.
- The spike report names the checker to pin with the measured figures.
- The baseline file holds the figures and no transcript text.

## Invariant interview
- Answer (seed, the owner's handover): two facts the seed states as what must hold. WP 9: "With
  `pretty = False` an error is one line" gives INV-1, every mypy error in a scaffolded repository
  prints as one line (breaks: a template edit sets `pretty = True`). WP 1 and the cost table: "two
  checkers at two strengths give the agent two answers", "One type checker" gives INV-2, one
  checker gives a type verdict (breaks: pyright back at `basic`, or its table removed).

## Risk interview (from the seed's Risks, plus what intake found)
- Strict typing floods an existing repository with errors: likely, bad; mitigated by the ratchet.
- Generated code is not strictly typed: unlikely today, mitigated by DEC-6.
- ty reports more than mypy and runs no mypy plugins: likely; mitigated by the spike gate.
- The Pydantic plugin fails to import when pydantic is absent from the environment: possible;
  today pydantic arrives through `linkml` in the dev group.
- Untyped third-party packages in the skeleton's test group fail strict mode: possible; the probe
  finds them, each gets a narrow override with a reason.
- Edits to files other EPICs own (`Makefile.tmpl`, `modernizing-existing-projects.md`,
  `AGENTS.md.tmpl`): certain; the second to land rebases.
- RISK-6 (the ladder says "lint") and RISK-8 (`QUALITY_VERSION` and reasonless ignores): accepted,
  Q5 adopted by the lead for the owner, 2026-12-19.
