# The close: own-code-shipped-scripts

Measured on 2026-12-27 on the head of stage 13 (83edf3b7 and the commit that adds this file), with
the gate's pinned Ruff, against the baseline of 2026-12-26 in `baseline.md`.

## The success measure

| Measure | Baseline | At the close | Command |
|---|---|---|---|
| Files under `skills/` with a key in the Ruff list | 60 of 70 | 21 of 70, each named below with its codes and reasons | `grep -c '^"skills/' ruff.toml`; `git ls-files 'skills/**/*.py' \| wc -l` |
| Findings those keys hide | 596 | 34: 20 of `TID251`, 7 of `BLE001`, 2 of `N802`, 3 of `PLR0913` (a signature a test or another file calls), 2 of `SIM115` (D-14) | `ruff check <the 21 files> --config <ruff.toml without the keys of skills/> --output-format concise` |
| `PLR2004` in a key under `skills/` | 54 keys, 399 findings | 0; no stage was left unreached | `grep '^"skills/' ruff.toml \| grep -c PLR2004` |
| Ports of the two packages with a contract suite that every adapter and fake inherits | 0 of 7 | 7 of 7: 7 classes `<Port>Contract` in `tests/portfolio_contracts.py` and `tests/platform_contracts.py`, inherited by 18 test classes (6 and 12) | `grep -cE '^class Test\w+\(\w+Contract\)' tests/test_portfolio_contracts.py tests/test_platform_contracts.py` |
| Imports from outside the standard library, per script | today's set | the same set: the Imports row of each of the thirteen `compare-<n>.md` holds | D-4's Imports command, per stage |
| Shipped files: path, name and command line | today's | the same: the rows Shipped paths and Help text of each `compare-<n>.md` hold | D-4's two commands, per stage |
| Tests passed in the full suite | the count at each stage's base | the same or more at each stage's head (stage 13: 7,562 at the base; at the head 7,607 in the run and one more that failed for the temporary folder's disk and passes alone, `compare-13.md`); no test removed, and none changed but the one line of DEC-7 (`assert listed`, task 13.2) | D-4's Tests and Existing tests commands, per stage |

With the keys as they are, `ruff check skills/` reports nothing. Not used to reach it: no `noqa`,
`type: ignore` or `Any` was added under `skills/` (the row List and silencers of each stage), no
key was added, and no code was added to a key.

## The keys that stay

Every key of `ruff.toml` that starts with `skills/`, 21 in all. "Findings" is what the key hides
today. The reasons are those of the stage's comparison file; D-5 is the decision of `design.md`.

| File under `skills/` | Code | Findings | Reason | Stage |
|---|---|---|---|---|
| `epic-delivery/scripts/lead-automation.py` | `TID251` | 1 | an environment read; a single-file script has no module to read the environment through (D-5) | 12 |
| `epic-delivery/scripts/lead-precheck.py` | `BLE001` | 1 | `except Exception` in `main`: a narrower clause lets through what is caught today (D-5) | 13 |
| `epic-delivery/scripts/lead-precheck.py` | `TID251` | 2 | two environment reads in a single-file script (D-5) | 13 |
| `epic-delivery/scripts/stage-feed.py` | `BLE001` | 1 | `except Exception` in `main` (D-5) | 9 |
| `epic-delivery/scripts/stage-feed.py` | `TID251` | 2 | environment reads in a single-file script (D-5) | 9 |
| `epic-delivery/scripts/stop-gate.py` | `BLE001` | 1 | `except Exception` in `main` (D-5) | 9 |
| `epic-portfolio-review/scripts/portfolio/adapters/git.py` | `TID251` | 1 | the environment read of `_run`, which hands git the caller's environment; no module is added to a shipped package (D-5) | 3 |
| `epic-portfolio-review/scripts/portfolio/adapters/roadmap.py` | `BLE001` | 1 | `position` turns whatever `skillery_roadmap` raises into `Unavailable` (D-5) | 3 |
| `meaningfy-git-workflow/scripts/closeout.py` | `PLR0913` | 1 | `plan` takes eleven arguments and the tests call it by keyword: its signature is kept (D-5) | 9 |
| `meaningfy-git-workflow/scripts/worktree_claim.py` | `PLR0913` | 1 | `decide` takes nine arguments and two test files call it: its signature is kept (D-5) | 10 |
| `meaningfy-git-workflow/scripts/worktree_claim.py` | `TID251` | 3 | environment reads in a single-file script (D-5) | 10 |
| `platform-realisation/scripts/platform_state/adapters/appsmith.py` | `TID251` | 1 | an environment read; no module is added to a shipped package (D-5) | 4 |
| `platform-realisation/scripts/platform_state/adapters/n8n.py` | `TID251` | 1 | the same | 4 |
| `platform-realisation/scripts/platform_state/adapters/nocodb.py` | `TID251` | 1 | the same | 4 |
| `platform-realisation/scripts/platform_state/cli.py` | `BLE001` | 1 | the last clause of `main` (D-5) | 4 |
| `platform-realisation/scripts/platform_state/secrets.py` | `TID251` | 1 | the environment read of `Gitleaks._run` (D-5) | 4 |
| `platform-realisation/scripts/platform_state/services.py` | `PLR0913` | 1 | `load` takes seven arguments, and `cli.py` and a test file call it: its signature is kept (D-5) | 4 |
| `project-setup/assets/settings/config_resolver.py` | `N802` | 2 | the method names are the template's interface in scaffolded projects; no stage edits the file (D-5, D-7) | none |
| `project-setup/assets/templates/quality/check_fit.py` | `TID251` | 1 | an environment read in a single-file script (D-5) | 5 |
| `rulebook/scripts/rules.py` | `TID251` | 5 | environment reads in a single-file script (D-5) | 8 |
| `service-reliability/scripts/decide_action.py` | `BLE001` | 1 | `except Exception` in `main` (D-5) | 1 |
| `session-retrospective/scripts/session_digest.py` | `TID251` | 1 | the environment read of `git_root_of` in a single-file script (D-5) | 2 |
| `stack-operations/scripts/check_stack.py` | `BLE001` | 1 | stays by D-5's cell | 1 |
| `test-suite-care/scripts/phase_times.py` | `SIM115` | 2 | by none of D-5's three routes, accepted as delivery decision D-14: the plugin's two files stay open from `pytest_configure` to `pytest_unconfigure`, and no form keeps that and passes Ruff; the file is unchanged | 1 |

Against the proposal's forecast: it named 18 files with a code that stays; there are 21. The three
more are the files that keep `PLR0913` alone or `SIM115` alone (`closeout.py`, `services.py`,
`phase_times.py`). No exception name stays for being printed (`N818` left every key), and no fix
was forbidden by a script's lowest Python. The template's lasting line
`"**/config_resolver.py" = ["TID251"]` is no key of `skills/` and was not touched.

## Scripts held back

None. No comparison file names a script held back for an open pull request of other work (D-7);
the files of stages 5, 6 and 9 to 13 say so in words. RISK-7's cut was not used: every stage was
reached.

## Not done

- No type check of `skills/` (RISK-6, DEC-1): the gate type-checks `tools/` only, and this EPIC
  added none.
- The 34 findings above stay hidden by their keys.
- The findings below Critical of the thirteen stages are kept, not fixed, in issue #1119.
- The comparison of D-9 never reached the choice of an item: at stages 10 and 13 the precheck
  held this change back as live, for the release and the checkout alike (`compare-10.md`,
  `compare-13.md`).

The acceptance demo follows `epic-delivery`, in the close.
