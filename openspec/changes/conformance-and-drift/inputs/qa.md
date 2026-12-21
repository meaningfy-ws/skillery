# Q&A record: conformance-and-drift

Secondary record, never groomed or deleted; `proposal.md` is the primary truth. Shaped on
2026-12-19 by a planner subagent that could not ask the owner. Three kinds of entry:

- **Owner decision**: made by the owner in conversation on 2026-12-19 (shared brief of the
  coding-contracts initiative, *Decisions already made*). Fixed.
- **Adopted**: drafted by the planner from the seed's "Done when" column and the files read, and
  adopted by the lead for the owner, 2026-12-19 (round 2, decision 15): the planner's
  recommendation is the answer.
- **Round 2**: owner decisions 10 to 16 of 2026-12-19, at the end of this record.

## Inputs read

- `inputs/seeds/handover.md` (the seed, verbatim): WP 11 *Conformance at every stage*, WP 12
  *Setup drift at every EPIC start*, the tier table, the Martin row of *Ideas from the source
  literature*, the work-package table rows 11 and 12.
- The shared brief of the initiative (nine EPICs, file owners, economy rules, no-gos).
- `skills/project-setup/references/modernizing-existing-projects.md`: the Assess step rates 13
  dimensions by hand (layout, pyproject, root tool configs, lint, tests, architecture, agent files,
  spine, memory, docs, infra, CI, versions); upgrade is "raise `QUALITY_VERSION` and copy the
  newer `scripts/quality/` templates in one commit".
- `skills/project-setup/scripts/scaffold.sh --dry-run`: reports per standard file `+ create`
  (missing) or `= keep` (present), flags an `AGENTS.md` or `CLAUDE.md` symlink, and the pinned
  schema's presence. It reports presence only, never content, pins or config strength. It runs
  from the toolkit, not from inside the project.
- `skills/project-setup/assets/templates/root/Makefile.tmpl`: `QUALITY_VERSION = v4.4.0`, synced
  to `VERSION` by `make bundles` (`tools/bundle_gen/gen.py`, `_version_errors`; release step 2 of
  `docs/development/releasing.md`). `quality-fetch` downloads the skillery tarball at that tag and
  keeps only `quality/`. `CHECKS` lists the targets `check-all` runs.
- `skills/project-setup/assets/templates/agentic/AGENTS.md.tmpl`, line 2:
  `<!-- meaningfy-template-version: 3.1.0 -->`. Set by hand; not synced to `VERSION` (4.4.0);
  `CLAUDE.md.tmpl` carries 3.0.0. Nothing reads either comment today except a lint test.
- `skills/stage-check/SKILL.md` (*Read*, *Check* item 1); `skills/epic-delivery/references/stage-loop.md`
  (Prepare, the check ledger); `openspec/specs/epic-delivery/spec.md` (*The lead holds the grant by
  default and building asks nothing*); `openspec/specs/drift-detection/spec.md` (the navigator's
  process and plan drift).

## Owner decisions (fixed)

## Q: Where do the conformance and setup-drift rules live?
- Asked because: the seed puts them in `project-setup`; the brief settles the anatomy.
- Answer: owner decision 1, option B. The new skill `assurance-profile` (created by
  `assurance-profile`, EPIC 3) owns conformance and setup drift; `project-setup` stays a scaffolder
  and installs the scripts as templates.
- → DEC-1

## Q: Does the check ledger move?
- Asked because: the profile check and the setup check each need a moment and an owner.
- Answer: owner decision 8. The ledger stays in `epic-delivery` (`references/stage-loop.md`); a row
  cites the new skill in one line.
- → DEC-1

## Q: What is the recorded failure case?
- Asked because: AGENTS.md, *Failure-first*.
- Answer: owner decision 7, the seed's gap table counts. The gap table has no `G-` row for WP 11
  or WP 12; their failure cases are the *Closes* cells of the seed's work-package table, rows 11 and
  12. Adopted (decision 15): cite those cells, plus the finding of this intake that the `AGENTS.md`
  template version (3.1.0) and the toolkit version (4.4.0) are compared by nothing.
- → Why of `proposal.md`; question Q1 of the round

## Q: Which core changes are allowed?
- Asked because: owner decision 2, core stays as it is.
- Answer: none for this EPIC; no `test-strategy` row is its.
- → No-gos

## Adopted by the lead for the owner, 2026-12-19 (the planner's recommendations)

## Q: Where does `make check-setup` get the current standard to compare with?
- Asked because: `scaffold.sh --dry-run` runs from the toolkit, not from the project; inside the
  project only its own pin is known, so "pins behind" needs a reference outside the repository.
- Options: (a) a setup manifest generated in skillery from `scaffold.sh --dry-run` per archetype
  and tier (the standard files, `QUALITY_VERSION`, the template version), shipped in `quality/`, read
  at the newest release with the download `quality-fetch` already uses; (b) the lead runs the
  installed `scaffold.sh --dry-run` itself and passes its toolkit version to the target; (c) compare
  only with the repository's own pin, so no "behind".
- Answer, adopted: (a). One reference, generated, checked in `make validate`; the project needs no
  toolkit installed. Offline, the check exits 2 and reports it cannot read.
- → DEC-8

## Q: What does the lead do when the setup check finds drift?
- Asked because: the seed says "a person is asked only when it finds drift"; the living spec says
  building asks only for a scope change or a breaking public interface.
- Options: (a) ask the developer; (b) record the report lines in the stage's PR body and the close
  report as follow-ups, fix nothing inside the EPIC, ask nobody; (c) fix the drift in stage 1.
- Answer, adopted: (b). Keeps the living spec; fixing drift is a scope change the EPIC never bet on.
- → DEC-10

## Q: Is the fan-in and fan-out figure printed on every run?
- Asked because: the seed asks for the figure and also for "nothing on a current repo".
- Options: (a) always, in a separate block; (b) only on request (`FAN=1`); (c) never, a separate target.
- Answer, adopted: (b). The default output of a current repository stays empty.
- → DEC-9

## Q: What is a component for fan-in and fan-out?
- Asked because: Martin's metrics are per component; the scaffold has layers.
- Answer, adopted: each direct subpackage of the package (the containers of `.importlinter`); the
  import graph read with the standard library's `ast`, like `check_contracts.py`, no new
  dependency; a repository without subpackages prints one line saying so.
- → DEC-9

## Q: Which gate configs can be "looser than the tier requires"?
- Asked because: the seed names no list; EPIC 4's integrity guard lists `mypy.ini`, `ruff.toml`,
  `.coveragerc`, `.importlinter`, `pytest.ini` and `CHECKS`.
- Answer, adopted with the lead's interface ruling: a closed list of keys, in this EPIC's own data
  file `assurance-profile/assets/limits.tsv` (not in the registry, `assurance-profile` D-10 point 1),
  read by `check_profile.py`. A key not on the list is never judged.
- → DEC-5

## Q: Does `check-setup` judge loosened configs itself?
- Asked because: the seed gives both checks "loosened config"; two judges disagree.
- Answer, adopted: no. `check-setup` runs `check_profile.py` and repeats its lines; one judge.
- → DEC-7

## Q: Who makes `make check-all` report the advisory concepts?
- Asked because: the seed puts it under WP 11; EPIC 3 renders `CHECKS` from the profile.
- Answer, adopted by the lead's ruling: `assurance-profile` owns it (its D-2); this EPIC only
  verifies that every enforced `make` concept has its `CHECKS` target.
- → DEC-3, DEC-4

## Q: Are stale `scripts/quality/*.py` copies a pin behind?
- Asked because: upgrading copies the newer scripts by hand; a stale integrity guard silently
  guards less. The seed names only `QUALITY_VERSION` and the template version.
- Answer, adopted: yes, compared by content hash against the manifest; one line per stale script.
- → DEC-7

## Q: Which name for this drift?
- Asked because: `drift-detection` already names the navigator's process and plan drift.
- Answer, adopted: "setup drift" throughout; the navigator is not touched.
- → DEC-12

## Test-scenario interview (drafted from the seed's "Done when")

| # | What must be proven | Edge or error case |
|---|---|---|
| S1 | Removing an enforced check from `CHECKS` fails `check_profile.py`, one line, exit 1 | — |
| S2 | An advisory or off concept with no check gives no finding | Override down with a reason in the profile |
| S3 | A gate config looser than the tier's floor fails, one line naming file and key | A stricter config passes |
| S4 | No profile file, or an unreadable `Makefile`: exit 2, one line | — |
| S5 | The checker marks a brief item unmet when the PR body's `Results` lacks the profile check line | — |
| S6 | On a repository scaffolded at an older toolkit release, `check-setup` prints one line per outdated pin and one per missing standard file | A stale `scripts/quality/` script |
| S7 | On a current repository `check-setup` prints nothing, exit 0 | — |
| S8 | Offline, `check-setup` exits 2 with one line and the lead goes on | — |
| S9 | `FAN=1` prints fan-in and fan-out per component and never changes the exit code | No subpackages |
| S10 | A repository without the target (skillery itself, an unscaffolded repo): the lead skips the step with one line | — |
| S11 | The modernisation rubric rates sixteen dimensions; the three new ones are named | — |

Manual check: none; every scenario is a pytest test on fixtures (owner decision 13).

## Invariants interview (drafted)

- **INV-1 Enforced means checked.** `check_profile.py` exits 1 exactly when a concept enforced by
  the tier after overrides has no target in `CHECKS` or a listed config key looser than its floor.
  Holds: Standard, `check-architecture` removed, exit 1. Breaks: an advisory concept missing gives exit 1.
- **INV-2 Raising never fails.** Adding checks or tightening a listed key never adds a finding.
  Holds: `fail_under` 90 under Standard, clean. Breaks: flagged as a mismatch.
- **INV-3 Setup drift never gates.** `check-setup` is in no `CHECKS` list and no gate. Holds: a red
  `check-setup` leaves `check-all` green. Breaks: `check-all` fails on a pin behind.
- **INV-4 Quiet on success, one line per finding.** Both scripts print nothing on a clean run and
  `file:line: what: reason` per finding; output is sorted, so the same inputs give the same output.
- **INV-5 One judge of looseness.** Only `check_profile.py` decides a config is looser; `check-setup`
  repeats its lines. Breaks: the two disagree on one key.

## Risk interview (drafted)

| Id | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-1 | EPIC 3 keeps the concept-to-check map in Bash or prose, so `check_profile.py` must copy it | Medium | High: two sources drift | Mitigate: DEC-5; checked when the PLAN is derived; a copy is a re-shape |
| RISK-2 | No network in Prepare | Medium | Low | Accept: exit 2, one line, the lead goes on (DEC-10) |
| RISK-3 | The template version comment is bumped by hand and lags its template | High (3.1.0 vs 4.4.0 today) | Medium: a changed template reads as current | Accept: compare comment to comment, never to `VERSION`; no auto-bump (no-go) |
| RISK-4 | Customised repositories report noise | Medium | Medium | Mitigate: presence, pins and listed keys only; no content diff of any file but `scripts/quality/` |
| RISK-5 | Shared files edited by other EPICs (`Makefile.tmpl`, `stage-loop.md`, `stage-check/SKILL.md`, `modernizing-existing-projects.md`) | High | Low | Mitigate: `Starts after: integrity-guard` archived; the rest rebase on landing |

RISK-1 is closed by the lead's interface ruling below (the registry is data). The PLAN's risks are
in `design.md`.

## Round 2 (owner decisions 10 to 16, 2026-12-19, relayed by the lead)

## Q: Where does the gap-assessment rubric live?
- Asked because: `project-setup` has 73 bytes of prose budget left (decision 10).
- Answer: owner decision 10. The rubric moves from `modernizing-existing-projects.md` to
  `assurance-profile` and grows from thirteen to sixteen dimensions there; `project-setup` keeps a
  pointer and ends shorter; the byte sum is stated in the PLAN. By decision 11 the rubric is a data
  file under `assets/` that `make check-setup` reads, not prose.
- → DEC-11

## Q: How is the EPIC proven?
- Answer: owner decision 13. Pytest on fixtures, no paid scenario run; the description and triggers
  of `assurance-profile` do not change, so no probe is owed.
- → DEC-13

## Q: Which interface of `assurance-profile` does the PLAN build on?
- Answer: the lead, from `assurance-profile` D-10, DEC-10 and DEC-11: the registry `assets/tiers.tsv`
  installed as `scripts/quality/assurance-tiers.tsv` with a `by` column; `CHECKS` entries are
  required only for `make` rows; the archetype is in `quality-profile.toml`; advisory reporting in
  `check-all` is `assurance-profile`'s; this EPIC adds the row `profile`, `make check-profile`,
  enforced in all three tiers.
- → DEC-3, DEC-4

## Q: How does this EPIC relate to `integrity-guard`?
- Answer: the lead. The guard blocks a gate-config change in a diff; this EPIC judges the current
  state. Both edit *Read* of `stage-check/SKILL.md`; this EPIC lands second and rebases.
- → DEC-6

## Merge of issue #686 (2026-12-21, a planner subagent that could not ask the owner)

Seed: `inputs/seeds/issue-686.md`. Owner decision, 2026-12-21: "start planning the open issues into
epics, group them into minimal number of epics or merge into already existent ones as they are
related. do the shaping and (re)planning in subagents"; the owner approved "#686 into
`conformance-and-drift`".

Read on branch `docs/shape-issue-backlog`, 2026-12-21 (the issue is not stale):

| Place | What it says |
|---|---|
| `openspec/openspec-version.txt` | `1.4.1`; read by the root `Makefile` (`validate-spine`) and `.github/workflows/validate.yml` |
| `skills/project-setup/scripts/scaffold.sh` | `OPENSPEC_PIN="1.4.1"`, "kept in sync" by a comment only |
| `skills/project-setup/assets/templates/root/Makefile.tmpl` | `OPENSPEC_VERSION = 1.4.1`, used by `validate-spine`; so the scaffold already gives a project its check pin |
| `skills/project-setup/SKILL.md` step 6 | "OpenSpec 1.4.1 with `--profile core`" |
| `docs/environment/setup.md` | "(currently `1.4.1`)" |
| `dependencies.yaml`, OpenSpec row | `pin: 'unpinned: installed from the source head'`; install `npm i -g @fission-ai/openspec` |
| `docs/environment/setup-claude.md` | `npm i -g @fission-ai/openspec` unpinned; step 6 registers `/opsx:*` commands |
| `tests/`, `tools/`, `quality/` | no test or check compares any of these |

## Q: What of #686 does this EPIC absorb?
- Asked because: a merge is a cut; the EPIC's contract is a reference and a drift check against it.
- Answer: the check half. The check pin has one value in the toolkit (a test over the three
  machine-read places), the manifest carries it, and `check-setup` prints one line when a project's
  `OPENSPEC_VERSION` is behind or absent; ahead is quiet, as for the other pins, so a project that
  raised its pin on purpose (the issue's 1.13.2) is not reported. `check-setup` never gates, so a
  new OpenSpec release never turns a project's CI red, as the issue asks.
- → DEC-14, INV-6

## Q: What stays in #686?
- Answer: the install half (`setup.md`, `setup-claude.md`, `dependencies.yaml` and `project-setup`
  step 6 saying "install the latest", with no number), the upgrade notes per major OpenSpec version
  (2.x: the 500-character rule, the baseline file, skills replacing `/opsx:*` commands) and
  `setup-claude.md` step 6. Because: documents of `docs/environment/` and install prose, which no
  script of this EPIC reads, and a judgement on OpenSpec 2.x the EPIC never bet on.

## Q: Which fact must stay true (invariant)?
- Answer: from the issue's own words, "four different OpenSpec versions, with no single source to
  follow": the check pin has one value. Holds: the file, `OPENSPEC_PIN` and the template all say
  1.4.1. Breaks: the file is raised and the template is left.
- → INV-6

## Q: Are `scaffold.sh` and `Makefile.tmpl` edited for the pin?
- Asked because: the EPIC `scaffold-fixes`, shaped at the same time, edits `project-setup` templates.
- Answer: no. The three values already agree; a test holds them equal. Rendering the two copies
  from the source file is the alternative, not taken: an edit to both shared files for no finding.
