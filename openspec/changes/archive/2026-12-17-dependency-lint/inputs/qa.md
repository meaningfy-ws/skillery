# Q&A record: dependency-lint

Secondary, preserved, never groomed. The owner was away ("ask me nothing, I trust your decisions");
under R-0027 every question below was answered by the planner's recommendation, to be validated by
the owner (`tasks.md`, Open todos). Cross-cutting decisions X-1 to X-10
(`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and are cited, not re-asked.

## Inputs read (2026-12-15)

- `proposal.md` (SLICED, "Open for shaping"); `specs/skill-dependencies/spec.md` (stub).
- `../economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md`: *The deterministic linter*
  (dependency layer, l.281-284), *Anatomy view of Skillery* (l.292-300), SY-1, SY-4, C1, SK-4, CO-1,
  LI-1 to LI-7; `seeds/audit-findings-2026-12-14.md` F-7 (l.35), CO-1 (l.46);
  `reaudit-2026-12-15.md` (3.4 OPEN: no `requires` in any `plugin.json`); `cross-cutting-decisions.md`;
  `../economy-rules/design.md` D-1, D-2 (ids SY-4, CO-1, BU-2, SK-4, LI-6 exist; no id for the
  layer rule).
- `../lint-contract/design.md#the-check-contract`, D-1, D-3, D-7 (legacy ratchet), OQ-4.
- `../skill-types/design.md` D-1 (`skill_facets.type`), D-2 (15 methodologies, 0 templates), D-4
  (`metadata.type`, `skill_type_declared`).
- `../workflow-contract/proposal.md` DEC-3 (`loads`; externals through `dependencies.yaml` only),
  DEC-13; `design.md` D-5 (`workflow_refs_resolve`, SK-4), D-6 (`loads` = owner, `expect`, skill gates).
- `../agent-contract/design.md` (shares `registry.yaml`, `requirements-dev.txt`).
- `docs/development/roadmap.md`; `openspec/specs/catalogue-governance/spec.md` ("Bundles declare
  the bundles they require", l.246-270).
- Code: `tools/repo_lint/lint.py` (`bundle_requirements` l.632-681, blocking, legacy;
  `EXTERNAL_SKILLS` l.58; `wip_isolation`; `_primary_skill`), `tools/skill_inventory.py`
  (`_DELEGATES`, `_RELATED`, `_BACKTICKED`, `_depends_on`, `_related`, `CORE_BUNDLE`),
  `tools/bundle_gen/gen.py` (`load`, `plugin_manifests`, `gate_errors`), `bundles.yaml`,
  `dependencies.yaml`, `bundles/meaningfy-building/.claude-plugin/plugin.json`, `Makefile`,
  `tests/test_repo_lint_negative.py` (six `bundle_requirements` tests, l.950-980).
- Claude Code docs, fetched 2026-12-15: `https://code.claude.com/docs/en/plugins-reference`
  (`dependencies`: "Plugins that must be enabled for this one to work. Each entry is `"name"`,
  `"name@marketplace"`, or `{ "name": "...", "marketplace": "...", "version": "..." }`. Bare names
  resolve against this plugin's own marketplace"; an unrecognized top-level key is stripped) and
  `https://code.claude.com/docs/en/plugins/dependencies.md` (a missing dependency installs on
  `claude plugin install`, `/reload-plugins` and marketplace auto-update; for a claude.ai synced
  copy, "a dependency entry that names a marketplace" is met by the same plugin from its marketplace
  or a claude.ai plugin of the same name). Local CLI: Claude Code 2.1.347.

## Measurements at HEAD (2026-12-15, scratch script, indicative)

- Cross-bundle backticked mentions of a skill whose bundle is neither the source's, nor core, nor
  required: 39 skills (the audit's count reproduced); 78 occurrences on `**Related:**` lines, 0 on
  `**Delegates:**` lines, 68 elsewhere in `SKILL.md`, 115 in `references/`. 16 of the 39 are core.
- Agent preloads into a bundle not required: 0. Phase `loads` proxy (owner, `expect`, skill gates)
  into a bundle not required: 0.
- The `requires` graph (building → architecture, sales → consulting, devops → consulting) has no
  cycle; the audit's two "cycles" are mentions, not hard edges.
- Delegates edges from a non-methodology into a methodology (15 methodologies of skill-types D-2):
  14 (`project-setup` 6, `cosmic-python` 2, others 1 each).
- Coverage proxy: 40 of 50 phases load no practice or policy; 18 non-methodology skills loaded by no
  phase and preloaded by no agent (9 of them `vault-*`).

## Round 1 (decided by recommendation)

| # | Question | Decision | Reason | Rejected |
|---|---|---|---|---|
| Q1 | What does the manifest do with a dependency field? | It exists: `dependencies`, auto-installed (docs above). The spike shrinks to a local `claude plugin validate` in task 3.1 | Named source | A separate spike task |
| Q2 | Entry form | `<bundle>@meaningfy-skillery`, core first, then `requires` in file order; no version range | The documented form met on both the marketplace and the synced path; one `VERSION` for all bundles, tags are `vX.Y.Z` | Bare names (synced path undocumented); ranges |
| Q3 | Core explicit where? | Rendered into every non-core `plugin.json`, navigator included (SY-1); `bundles.yaml` keeps core implicit | One fact, one place; the living requirement says core is not listed | Core in each `requires` |
| Q4 | Which references are hard? | Delegates line, phase `loads`, agent `skills:` | The three a session acts on; already parsed | All prose hard; a verb heuristic |
| Q5 | And prose? | A mention: advisory unless own bundle, core, required, or on a Related line (SK-4) | F-7: a session tries to load what it reads | Ignoring prose |
| Q6 | How do the cycles break? | Not in this EPIC: they are mentions; `reference-sorting` softens them | R-0022; 183 occurrences | Sorting here |
| Q7 | Legacy `bundle_requirements` | Moves onto the contract as three blocking checks | `lint-contract` D-7, OQ-4 | Extending it |
| Q8 | Layer rule edges | Hard edges only; methodology to methodology allowed | 14 findings, not 200 | Mentions too |
| Q9 | Layer rule id | `SY-4` until the owner assigns one | No id in economy-rules D-2 | Inventing an id |
| Q10 | LI-6 scope | One advisory check, both halves; hidden procedures exempt | LI-5; procedures start by owner command | Two checks |
| Q11 | Where the view lives; drift | `docs/development/anatomy.md`, Mermaid, by `make skill-inventory`; a drift test fails CI | Same habit as `docs/skill-inventory.md` | Graphviz (needs a tool); no drift test |
| Q12 | Advisory `due` | Commit date plus 14 days, owner `epic-planner` (superseded by DEC-14, round 2) | `workflow-contract` A-2 precedent | A date the owner never gave |

## Round 2: plan attack, folded

Plan attack 2026-12-15 (`plan-attacker`, via the lead): no sinks, 7 serious, 6 minor.

| # | Finding | Fold |
|---|---|---|
| 1 | Path-keyed graph cache can go stale | `graph_for` memo keyed on path and input-file hash; test case (design Algorithm) |
| 2 | Core outward edge flagged twice | `hard_refs_declared` skips core sources; `core_independent` owns them (D-2, 1.4) |
| 3 | Delegates parity with `_depends_on` | first span, `SKILL.md` only, line from `match.start()` (D-1) |
| 4 | `<bundle>:<skill>` cannot match `_BACKTICKED` | new `_QUALIFIED` regex (D-1, 1.1) |
| 5 | Stage-merge rationale wrong | restated per stage (tasks Roadmap) |
| 6 | Advisory `due` circular; no promotion | lead decision DEC-14: owner's `due` at the stage-2 merge; promotion by `reference-sorting`, `phase-coverage` |
| 7 | Two docs name the retired check | task 1.6; repo-wide grep |
| 8 | `dependencies` unverified; strip case | RISK-3 rewritten |
| 9 | Renderer takes unknown `requires` | unknown names skipped (D-5, 3.1 case) |
| 10 | "About 260 notes" unsupported | figure dropped; LI-6 note (RISK-4) |
| 11 | Default workflow glob unnamed | named (D-1) |
| 12 | `_DELEGATES` ambiguous | module-qualified (D-1) |
| 13 | SK-4 shared | noted in both rows (D-2, 2.1) |
| 14 | One fail tree per check | fixtures and INV-1 reworded |

## Test scenarios (owner sign-off pending)

1. A Delegates line into a bundle not required fails, naming skill, target and missing entry.
2. A phase `loads` entry into a bundle not required fails, naming file, phase, skill.
3. An agent preload into a bundle not required fails.
4. A Related mention passes; the same name in the body gives an advisory note.
5. A cycle in `requires` fails naming the cycle; core listed in `requires` fails; core requiring a
   bundle fails.
6. A practice delegating to a methodology gives an advisory note; a methodology to a methodology none.
7. A phase loading only methodologies is an orphan phase; a practice nobody loads is an orphan
   skill; a hidden procedure is exempt.
8. Each non-core `plugin.json` carries `dependencies` with core first; core carries none.
9. A bundle's `requires` edited without `make skill-inventory` makes the anatomy drift test fail.
10. External skills (`stream-coding`) are exempt, never a finding.

## Invariants (answered by recommendation)

INV-1 hard edges declared; INV-2 acyclic graph rooted at core; INV-3 rendered `dependencies` equal
core plus `requires`; INV-4 the committed view equals the render of the tree (`design.md#invariants`).

## Risks (answered by recommendation)

Install behaviour changes (certain); synced desktop copies (possible); older CLIs (unknown); note
volume (certain); false positives on backticked words (likely); predecessors landing differently;
sibling rebases (`design.md#risks--trade-offs`).
