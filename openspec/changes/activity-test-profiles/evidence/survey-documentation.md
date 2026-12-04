# Survey, stage 1: `documentation.md` (design.md#d-5)

Run 2026-12-04 on `8d9b738`.

## The gap rows

Copied from `skills/test-strategy/references/documentation.md`, lines 11, 12, 16 and 17:

| ADQ | whether the docs checks would catch a bad page | none yet | none yet | none yet | the checker | gap → C |
| ROB | how the docs hold when the code changes or the reader strays | none yet | none yet | none yet | the adversary | gap → C |
| CLR | a prose style check on docs (Vale) | `technical-writing` | none yet | none yet | the cold reader | gap → C |
| RSK | what outside the docs can make them false or unsafe | none yet | none yet | none yet | the adversary | gap → C |

## Failures

### F-documentation-1: GitHub issue #414

- **What:** `spec-stewardship` told the agent to run `make fix-spec-links` after an archive; the
  consuming repository has no such target. The agent fixed one broken relative link by hand (from
  another open change into the archived change's `proposal.md`). The repository's own `check-spec`
  and `check-docs` passed and did not flag that link.
- **Source:** skillery issue #414, "spec-stewardship: "run make fix-spec-links" fails where the
  target does not exist" (open).
- **Question it raises:** would the docs checks fail a page that holds a broken relative link, or
  an instruction that names a command the repository does not have?
- **What would have caught it:** a planted bad page run through the docs checks, which must fail
  on it (ADQ); a link check that covers links into a moved or archived file.

### F-documentation-2: GitHub issue #261, fixed by commit `5f7f6d6`

- **What:** a delivery stage moved the GitNexus rules from `CLAUDE.md` into the `AGENTS.md` block
  and changed them to "once per task". `hooks.yaml` and `docs/development/hooks.md` still said
  "before editing a symbol" and cited the removed `CLAUDE.md` rules. `make validate` passed; the
  stage's L1+L2 review found it.
- **Source:** skillery issue #261 (closed); commit `5f7f6d6` "fix(hooks): GitNexus intents say once
  per task, as AGENTS.md does".
- **Question it raises:** when a rule or behaviour changes, which pages still state the old one?
- **What would have caught it:** at the docs-owed inventory, a search of `docs/` (and other
  binding text) for the old wording of every changed rule, each hit fixed or listed.

### F-documentation-3: commit `362710a`

- **What:** a stage changed the review default from five lenses to grouped runs and dropped
  GitNexus from builders. Fourteen mentions of the old behaviour stayed in docs and bindings
  (`docs/environment/navigator.md`, `docs/environment/setup.md`,
  `docs/environment/dual-cli/mcp-setup.md`, the `AGENTS.md` block, its template, `hooks.yaml`)
  until the stage's one fix pass.
- **Source:** commit `362710a` "fix(review): validate the review sets, harden the mark revive,
  align the docs" (Refs: skillery-performance-improvement D-35 D-37 D-38 D-39).
- **Question it raises:** same as F-documentation-2: the docs do not follow a behaviour change
  unless someone looks for the old wording.
- **What would have caught it:** the same search of the old wording at the docs-owed inventory.

### F-documentation-4: commit `0f79a64`

- **What:** the navigator's code changed how a skill gate goes stale; `docs/development/mods.md`,
  `docs/development/workflows.md` and `docs/environment/navigator.md` described the old behaviour
  and were "corrected against the code" in the stage's fix pass.
- **Source:** commit `0f79a64` "fix(navigator): stale a skill gate only for an edit after it;
  close the docs findings" (D-29).
- **Question it raises:** do the docs that describe a behaviour change in the same change as the
  code?
- **What would have caught it:** the docs-owed inventory listing every page that names the
  changed behaviour, from a search of the diff's terms.

### F-documentation-5: commit `433afc9`

- **What:** `docs/development-method.md` and
  `docs/engineering-standards/documentation-standard.md` still named `metadata.category` after the
  six facets replaced it, pointed at an outdated validator list, and restated facts owned
  elsewhere. A later docs re-check found them; the gates had passed.
- **Source:** commit `433afc9` "docs: fix stale and restated facts found by the docs re-check".
- **Question it raises:** both ROB (a page went false when the code changed) and ADQ (the docs
  checks passed a page with stale facts).
- **What would have caught it:** the old-wording search at the docs-owed inventory.

### F-documentation-6: GitHub issue #383

- **What:** in a product repository, model reviews used exported diagrams that had drifted from the
  generated LinkML, and the model page and glossary lagged model changes.
- **Source:** skillery issue #383, "linkml-engineering / conceptual-modelling: generated diagrams
  are the reference; architecture docs follow the model in the same change" (closed).
- **Question it raises:** do the architecture docs change in the same change as the model they
  describe?
- **What would have caught it:** docs generated from the source of truth, or the docs-owed
  inventory naming the model pages for every model change. (The issue was answered in the
  modelling skills; it is recorded here as a ROB case, not a new request.)

### F-documentation-7: commit `962e89b`

- **What:** a usage-report page under `docs/practice/ai-coding/usage-reports/` named client
  projects and their server names in a public repository. The stage review found it; the fix
  replaced the names with counts.
- **Source:** commit `962e89b` "docs(usage-reports): fix the stage-1 review findings" (D-24,
  "client and server names become counts").
- **Question it raises:** what in a page makes it unsafe to publish, regardless of whether it is
  true?
- **What would have caught it:** a check before publishing that a docs page names no host,
  address, client, person or secret path (as D-17 asks of this change's own evidence).

### F-documentation-8: GitHub issue #176

- **What:** the install instructions were followed exactly on Windows; every install reported
  success but loaded no skills, because the `releases` branch stored bundle entries as symlinks,
  which git checks out as text files there. The page was false for that platform because of
  packaging, not because of its text.
- **Source:** skillery issue #176, "install / docs: releases v3.12.0 ships bundle skills as
  symlinks, so Windows installs load no skills" (closed); fixed by commits `f56cdbe`, `40fd0cd`
  and `80ba076` (real files on `releases`).
- **Question it raises:** what outside the docs (packaging, platform, install scope) makes a
  correct page false for its reader?
- **What would have caught it:** running the documented install steps on each supported platform
  before release.

### F-documentation-9: archived input of `restructure-and-evaluate-catalogue`

- **What:** `explanatory-writing` (bundle `meaningfy-core`) linked to a file in another bundle; a
  colleague who installs only `meaningfy-core` gets a broken link. The link was valid in the
  repository and broken by the install scope.
- **Source:** `openspec/changes/archive/2026-10-26-restructure-and-evaluate-catalogue/inputs/2026-10-27-reshaping-qa.md`,
  lines 82 to 85; it led to the foundation-skill rule (design D-15 of that change) and its lint
  check.
- **Question it raises:** same as F-documentation-8.
- **What would have caught it:** a link check run on the installed bundle, not on the repository;
  the lint check now does this for skills.

## Survey searches (design.md#algorithm--approach, step 3)

| Technique owner | Command | Hits |
|---|---|---|
| `technical-writing` | `gh issue list --state all --search "technical-writing" --limit 200` | 1 |
| `technical-writing` | `gh pr list --state all --search "technical-writing" --limit 200` | 11 |
| `technical-writing` | `grep -ril "technical-writing" openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs` | 30 files |
| `documentation` (workflow) | `gh issue list --state all --search "documentation" --limit 200` | 3 |
| `documentation` (workflow) | `gh pr list --state all --search "documentation" --limit 200` | 24 |
| `documentation` (workflow) | `grep -ril "documentation" openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs` | 67 files |
| `vale` | `gh issue list --state all --search "vale" --limit 200` | 1 |
| `vale` | `gh pr list --state all --search "vale" --limit 200` | 1 |
| `vale` | `grep -ril "vale" openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs` | 13 files |
| `ls-lint` | `gh issue list --state all --search "ls-lint" --limit 200` | 1 |
| `ls-lint` | `gh pr list --state all --search "ls-lint" --limit 200` | 5 |
| `ls-lint` | `grep -ril "ls-lint" openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs` | 3 files |
| docs defects | `gh issue list --state all --search "docs" --limit 200` | 29 |
| docs defects | `gh pr list --state all --search "docs" --limit 200` | 175 |
| docs defects | `grep -ril "docs" openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs` | 141 files |
| docs history | `git log --oneline --no-merges -- docs/ \| grep -i -E "fix\|stale\|wrong\|broken"` | 38 of 240 commits |
| docs history | `git log --oneline --no-merges -i -E --grep="em dash\|em-dash\|spelling\|british\|voice"` | 10 |
| docs history | `git log --oneline --no-merges -i -E --grep="rename\|kebab\|file name\|filename" -- docs/` | 7 |
| archive | `grep -rli` for "broken link", "dead link", "stale", "cold read", "leak", "client name" in the archive's `evidence` and `inputs` | 2, 0, 43, 16, 14, 1 files |

Hits read for a docs failure:

- Issues: #414, #261, #383 and #176 are F-documentation-1, 2, 6 and 8. #382 (`technical-writing`
  restated spec content, rewrote good passages, invented a second example) is a docs craft
  failure, already answered in the skill and closed; it is not tool-catchable prose style and not a
  page made false, so it is not a failure for these four rows. #212 (Meaningfy-own Vale rules) and
  #216 (ls-lint in the stacks repositories) are follow-ups of this EPIC, not failures. The other
  "docs" issues (#211, #410, #210, #214, #388, #361, #407, #391, #374, #213, #215, #265, #187,
  #148, #186, #360, #177, #272, #390, #389, #393, #132) concern method, tools, hooks or tests;
  their titles and, where unclear, bodies show no page that went false, a docs check that missed,
  a prose-style defect or an outside cause.
- Pull requests: the `vale`, `ls-lint` and `technical-writing` hits are the shaping and delivery
  PRs of this EPIC, of `harden-checks-and-tests`, `lean-delivery` and earlier catalogue work; none
  records a Vale-style or naming defect. The 175 "docs" PRs were read by title only; the fixes
  among them are covered by the `git log` search of `docs/`, which reaches the commits directly.
- `docs/` history: of the 38 matching commits, `433afc9`, `5f7f6d6`, `362710a`, `0f79a64` and
  `962e89b` are F-documentation-5, 2, 3, 4 and 7. `f5c1875` (setup pages brought in line with a
  lighter implementer, D-28) is one more page that lagged a method change, the same kind as
  F-documentation-3; `e7339b3` and `a902590` are review wording fixes; `80ba076`, `f56cdbe`,
  `40fd0cd` are the fix of F-documentation-8; `5ad1fc5` fixes dead pointers in a skill, not in
  `docs/`. The rest fix code, lint or skills and touch `docs/` only through generated files.
- Style: `d3d1264` ("the em dashes left in two agents go", D-48) is the one prose-style defect a
  tool would catch. It is in agent files, not docs, and the em dash rule is a house rule from
  `meaningfy-voice`, which #212 keeps out of the first Vale set. It is recorded here as a near
  miss, not a failure for `CLR` Vale. No commit or archived finding records a British spelling,
  word-choice or sentence-length defect in `docs/`.
- Naming: the rename commits under `docs/` are deliberate renames, not naming defects; no file
  naming defect in `docs/` is recorded.
- Archive: "vale" matches by substring; the 13 files are plans and touch maps that mention Vale as
  a candidate, none a run or a finding. The two "broken link" files are F-documentation-9 and a
  vault-skill verification run (a note's link, not docs). The "leak" files are assessments that use
  the word in other senses. The "stale" and "cold read" files were matched by word, not read in
  full; the ones opened are planning inputs and cold-read records that passed.

Further documentation failures found: `f5c1875` (same kind as F-documentation-3, not given its own
id). None for `CLR` Vale.

## Owner round (task 1.4)

Held by the lead, 2026-12-04 (design D-65).

- **Kind 1:** no failure beyond F-documentation-1 to 9.
- **Kind 2, Vale:** the six rules with most findings, deduplicated across packages and with
  `Microsoft.Terms` dropped as house-term-only, were marked against Meaningfy's voice. The
  developer marked three "would fix", each a failure by D-5's unit:
  - **F-documentation-10:** `Google.EmDash`, 201 findings; the voice bans the em dash.
    The rule catches only a spaced em or en dash (`\s[—–]\s`), not `word—word`; the full "no em
    dash" rule goes to #212.
  - **F-documentation-11:** `Google.Acronyms`, 468 findings.
  - **F-documentation-12:** `Google.Passive`, 447 findings.

  Not marked: `Google.Parens` and the two semicolon rules (the voice names parentheses and
  semicolons as the em dash's replacements), `write-good.E-Prime`, `write-good.Adverbs`.
- **Kind 2, ls-lint on docs:** 0 findings, no rule to mark; not adopted.
- **Kind 3:** the decision table below, confirmed by the developer, and the new requirement *The
  docs stage checks for stale, unproven and unsafe pages*, signed off
  (`evidence/acceptance.md`).

## Decision table

Decided by the developer at task 1.4, 2026-12-04.

| Row | Decision | Failure | Technique |
|---|---|---|---|
| `documentation.md` `ADQ` (whether the docs checks would catch a bad page) | `fill` | F-documentation-1, F-documentation-5 | a planted bad page (a broken link, a stale fact) run through the project's docs gate at `verify`, once per project and when the gate changes (`technical-writing` `references/docs-checks.md`) |
| `documentation.md` `ROB` (how the docs hold when the code changes or the reader strays) | `fill` | F-documentation-2, F-documentation-3, F-documentation-4, F-documentation-5, F-documentation-6 | at `inventory`, a search of the docs and the bindings for the old wording of every changed rule, behaviour or command; each hit is owed |
| `documentation.md` `CLR` (a prose style check on docs, Vale) | `fill` | F-documentation-10, F-documentation-11, F-documentation-12 | Vale at `verify`, report-only, with `Google.EmDash`, `Google.Acronyms` and `Google.Passive` from the Google package at its release tag |
| `documentation.md` `RSK` (what outside the docs can make them false or unsafe) | `fill` | F-documentation-7 | at `publish`, a scrub of each changed public page for a client, host, address, person or secret path. F-documentation-8 and F-documentation-9 are already answered (real files on `releases`; the foundation-skill lint check) and need no new check |
| candidate: ls-lint on docs | `accept` | none | 0 findings on `docs/` and no recorded naming failure; not adopted (spec *A candidate tool with only noise* in spirit: nothing to mark) |
