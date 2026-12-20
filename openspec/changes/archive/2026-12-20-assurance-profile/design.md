> Derives from: `assurance-profile` (EPIC, `proposal.md`)

## Context

`scaffold.sh` renders in two `sed` passes (whole-line placeholders, then `<<NAME>>`);
`Makefile.tmpl` hard-codes nine `CHECKS`; `project-setup` prose is 24,503 of 24,576 bytes.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-14. **Non-Goals:** EPICs 4, 6, 8, 9's scripts; overrides read at scaffold
time; migrating repositories.

## Decisions

### D-1 The registry (DEC-4)
Tab-separated; `#` lines and blank lines ignored; every other line has seven fields:
`id by target script standard critical concept`. `id` unique kebab-case; `by` is `make`, `tester`
or `method`; `target` a make target exactly when `by` is `make`, else `-`; levels `off`,
`advisory`, `enforced`; `concept` the seed's words. Row order is list order; no test pins another. Rows (E enforced,
A advisory, o off; script/standard/critical):

```text
make:   ruff lint EEE · strict-types typecheck EEE · layers check-architecture oEE ·
        bindings check-bindings EEE · semgrep check-semgrep AEE · layout check-layout oEE ·
        makefile check-makefile oEE · spine validate-spine oEE · tests test AEE
method: done-statement EEE · gherkin-first oEE · inv-properties oEE · integrity-guard oEE ·
        model-invariants AEE · contracts oAE · port-contract-tests oAE · inv-traceability oAE
tester: mutation ooE · symbolic ooA
```
File order: done-statement, the `make` rows, the rest, each as listed.

### D-2 Rendering (DEC-6)
`scaffold.sh` reads `${ASSURANCE_TIERS:-$SCRIPT_DIR/../../assurance-profile/assets/tiers.tsv}` (a
test seam) with one `awk` program: validate each line against D-1, print the tier column's `make`
targets at `enforced` and at `advisory`. The second `sed` pass fills `<<CHECKS>>`, `<<ADVISORY>>`,
`<<ASSURANCE_TIER>>`, `<<ARCHETYPE>>`. `Makefile.tmpl`: `CHECKS = <<CHECKS>>`, `ADVISORY = <<ADVISORY>>`,

```make
check-all: ## Full local gate: CHECKS block, ADVISORY reports (quality-profile.toml)
	@ $(MAKE) -k -O -j$(JOBS) $(CHECKS)
	@ $(if $(strip $(ADVISORY)),$(MAKE) -k -O -j$(JOBS) $(ADVISORY) || echo "$(ICON_WARNING) advisory checks failed: $(ADVISORY) (not blocking)")
	@ echo -e "$(BUILD_PRINT)$(ICON_DONE) Full verification suite passed$(END_BUILD_PRINT)"
```

Advisory runs after the blocking checks pass. `--dry-run` prints both lines and writes nothing.

### D-3 The profile (DEC-5)
`root/quality-profile.toml.tmpl`:

```toml
# Assurance profile: which checks block, report or are off. Rules: the assurance-profile skill.
archetype = "<<ARCHETYPE>>"
tier = "<<ASSURANCE_TIER>>"
# [[override]]   at most three; check is an id of scripts/quality/assurance-tiers.tsv
# check = "port-contract-tests"
# level = "enforced"
# reason = "the payment adapter is the riskiest port"
# decision = "DEC-4"   # required when level is below the tier's
```

A row's effective level is its override's `level`, else the tier column's.

### D-4 The flag (DEC-7)
`--assurance TIER`, default `standard`; `ASSURANCE_SET=1` when given, so the default never triggers
a refusal. Refusals are rows of the error matrix.

### D-5 What each tier writes (DEC-8, DEC-9, DEC-10)
Product and library without `--minimal`: `quality-profile.toml`, `scripts/quality/assurance-tiers.tsv`
(a copy of the registry), the lists, the `AGENTS.md` line. Script also skips `scaffold_openspec`,
`.importlinter`, the layer and `commons` folders, `model/`, `tests/unit|feature|e2e|integration|manual`,
`MEMORY.md` and CI (guarded by `SCRIPT=1`), writes `tests/test_smoke.py` and prints one `NOTE:`
naming them. doc-only and `--minimal`: no profile, copy or tier line; Standard lists.

### D-6 Existing files
An existing profile's tier (`sed -n 's/^tier = "\(script\|standard\|critical\)"$/\1/p'`) is used
when no flag is given; unreadable or differing from the flag exits 2. `[[override]]` present prints
a `NOTE:` to move their targets. A kept `Makefile` or `AGENTS.md` that disagrees prints a `WARNING:`.

### D-7 `AGENTS.md.tmpl` (DEC-1)
A whole-line `<<ASSURANCE_LINE>>` after the *Archetype* bullet renders `- **Assurance tier:** <tier>
(\`quality-profile.toml\`); levels and changes → **assurance-profile**`, deleted when no profile is
written. Marker lines `<<NOT_SCRIPT>>` and `<</NOT_SCRIPT>>` wrap `## The spine`, the `.claude/`
index section and the layering bullet: the first pass deletes each range for Script, else only the
markers. `--minimal` output stays byte-identical to today's.

### D-8 `project-setup` prose (DEC-2, DEC-13)
Added (187 bytes): interview row ``| 3 Assurance (product, library) | `assurance-profile`'s five
questions; the derived tier → `--assurance` |``; Pillars "CI always" → "CI unless Script"; step 3's
"; flags: `scaffold.sh --help`."; Delegates "; tiers → `assurance-profile`". Deleted (198): step
3's flag list from ", with `--deployable`" to "`--force|--skip-existing`." (`--help` lists them) and
"always". Renumbering (groups 4 to 8, "skips 3 to 6", "eight groups") adds none. Task 3.1 measures.

### D-9 The skill (DEC-1, DEC-2, DEC-12, DEC-15)
Type `policy`; facets `software-development`, `coding`, `python`, `build`, `experimental`; body
under 4 KB, no `references/`. `assets/questions.tsv`: `n question if_yes`, five rows, `if_yes`
`standard` (1, 2, 4) or `critical` (3, 5); the tier is the highest `if_yes` answered yes, else
Script. Prose: levels and orders, the four rules, effective level, changing a level, adding a check
(DEC-11), one line each. Moved out of prose: the tier table (`tiers.tsv`), the questions and
derivation (`questions.tsv`), the profile format (the template), the hand-over checks and override
limits (EPIC 9's `check-profile`, EPIC 4's guard). Kept as prose: changing a level, since a script
is new scope and `check-profile` catches drift. Common mistakes: a lowering without a decision id;
levels copied elsewhere; `--minimal` taken for Script. Boundary: `project-setup`, `epic-delivery`,
`test-strategy`, `stage-check`, `clarity-gate`; it names the gap-assessment rubric as an expected
arrival from `conformance-and-drift`. Description: `Use to choose or change a project's assurance tier (Script, Standard,
Critical) and its quality-profile.toml: which checks block, report or are off. Not scaffolding
(project-setup).`

### D-10 Interfaces for later EPICs (the lead's six points)
1. Map as data: D-1, installed by D-5. Config limits per tier: not covered, EPIC 9's own file in
   this skill's `assets/`, since which keys loosen is its judgement.
2. Outside `CHECKS`: `by` = `tester` or `method` (INV-3). 3. Archetype: the profile (D-3).
4. Advisory reporting: D-2. 6. Orders and override fields: D-3.
5. DEC-11: EPIC 4 sets `integrity-guard` to `make check-integrity`; EPIC 6 sets
   `port-contract-tests` to `make check-port-contracts` and may edit the table; EPIC 9 adds
   `profile make check-profile enforced enforced enforced`.

### D-11 The scenario folder exceeds three files
The baseline scenario needs the loader's five entries; task 3.3 is the one exception.

## Algorithm / approach

Flags → refusals → existing profile (D-6) → registry → render → warnings; idempotent. Script gives
`CHECKS = lint typecheck check-bindings`, `ADVISORY = check-semgrep test`. Anti-pattern: levels
copied out of `tiers.tsv`.

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Per tier, `CHECKS` = the `make` rows enforced, `ADVISORY` = those advisory, in row order | holds: Script as above; breaks: `test` in Script's `CHECKS` | create: scaffold per tier; update: a level edited; replace: `--force` re-run; delete: a row removed; bulk or import: none; internal: none | `test_lists_follow_the_registry[tier]`, `test_edited_row_moves_list`, `test_force_rerun_renders_same_lists`, `test_removed_row_leaves_lists` |
| INV-2 | No flag renders the Standard column: `CHECKS` and `ADVISORY` are its `make` rows at enforced and at advisory, in row order | breaks: Standard loses `check-makefile` | create: scaffold without flag; update: a Standard cell edited; replace: `Makefile.tmpl` rewritten; delete: a row removed; bulk or import: none; internal: none | `test_check_all_runs_separate_targets_in_parallel`, its expected lists derived from `tiers.tsv` |
| INV-3 | Levels never fall Script → Standard → Critical; a target exactly when `by` is `make` | holds: `mutation tester -`; breaks: `mutation make mutate-changed` | create: a row added; update: a cell edited; replace: file rewritten; delete: none; bulk or import: none; internal: none | `test_registry_rows_are_well_formed` on the committed file |
| INV-4 | One run names one tier in the profile, the lists and `AGENTS.md` | breaks: an existing Script profile beside Standard lists | create: fresh scaffold; update: re-run with another flag; replace: `--force` re-run; delete: profile deleted, re-run; bulk or import: none; internal: none | `test_one_tier_everywhere[tier]`, `test_conflicting_flag_is_refused`, `test_deleted_profile_is_rewritten_with_warning` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Unknown `--assurance` value | `case` | exit 2, `ERROR:` naming the three tiers |
| `--assurance` with doc-only, or with `--minimal` | flag check | exit 2, one `ERROR:` line |
| Script with `--ui-tool`, `--test-queue`, `--neo4j` or `--deployable` | flag check | exit 2, `ERROR:` naming the flag, "needs Standard or Critical" |
| Registry missing | `-f` | exit 1, `MISSING: <path> (reinstall meaningfy-building)` |
| Registry line malformed | `awk` | exit 1, `tiers.tsv:<n>: <field>: <reason>`; nothing written |
| Existing profile: tier unreadable; other tier than the flag | `sed` empty; compare | exit 2, naming the expected line; naming both tiers |
| Existing profile with overrides; kept Makefile or `AGENTS.md` | `grep` | one `NOTE:` or `WARNING:`; continues |
| An enforced check fails | sub-make exit | `check-all` fails; advisory does not run |
| An advisory check fails | `|| echo` | one warning; `check-all` exits 0 |

The rewritten `test_check_all_runs_separate_targets_in_parallel` stays in the pytest lane.
`test_questions_derive_a_tier`: five rows; yes to 1 only → Standard, to 5 → Critical, none → Script.

## Risks / Trade-offs

- **RISK-1** `project-setup` is full; EPICs 1, 2, 9 edit it. High. D-8 nets −11 bytes.
- **RISK-2** The scaffold reads a sibling skill's file. Low. One bundle (1.3).
- **RISK-3** Lists drift from overrides until EPIC 9. Medium. Accept.
- **RISK-4** EPICs 1 and 2 edit the same files. High. Second to land rebases.
- **RISK-5** Script has no CI. Medium. Accept.
- **RISK-6** The baseline costs model spend. Task 3.3 is shown to the owner first.

## Open Questions

None: round 2 (decisions 13, 15) answered them.
