# PLAN (design): One orchestrator, pointing to skills kept elsewhere

> Derives from: the EPIC [`proposal.md`](proposal.md) (`orchestrate-external-skills`), DEC-1 to
> DEC-22. Order of all open EPICs: [the reassessment](../archive/2026-11-16-delivery-process-and-tools/inputs/reassessment-2026-11-15.md).
> The owner's answers: [`inputs/planning-2026-11-15.md`](inputs/planning-2026-11-15.md), both
> `inputs/stage-1*-conflicts-*.md` files and [`inputs/owner-round-2026-12-05.md`](inputs/owner-round-2026-12-05.md).
> History (stage 1 as planned, the attack and gate records of 2026-11-15, delivery decisions D-17 to
> D-27): [`evidence/delivery-log.md`](evidence/delivery-log.md).

Stage 1 (the register of both forks) is delivered: 1a PR #266, 1b PR #302. This PLAN holds the
current text for stages 2 to 4, checked against `develop` `5d636db` on 2026-12-05 and re-measured
on `73721353` on 2026-12-13 (gate run 5). The appetite of
the rest is MEDIUM (DEC-22). The skill and everything it ships are Claude Code only: the opencode
distribution is retired (P-0008, `docs/environment/opencode-retired.md`).

## Context

Measured on `develop` `5d636db`, 2026-12-05; re-measured on `73721353`, 2026-12-13:

| Fact | Value |
|---|---|
| Register | `dependencies.yaml` holds five `kind: skill` entries with a `bundle` key (D-3) and `skills-cli` (pin 1.8.1). Required keys: `name`, `kind`, `source`, `pin`, `provenance`, `used_by`, `claude_install`. Two entries list `skills:` with no `bundle`: `superpowers` and `OpenSpec` (D-11 says how they count) |
| Forks and pins | `meaningfy-ws/agent-rules-books` at `893a88a6fce3a80c565bf39ac65021b43a8b2990` (8 sets); `meaningfy-ws/wondel-ai-skills` at `c5265583b1a9740f06831e1d3e89b35bba3eb430` (16 skills). 24 reading records in `evidence/reading/` |
| Generated dependency tables | `tools/skill_inventory.py` `_DEP_TABLES`: `plugins`, `mcp`, `mcp-setup`, `external-skills-claude`; `DEPENDENCY_DOCS`: `docs/environment/external-dependencies.md`, `mcp-setup.md`, `setup-claude.md`. A listed doc that does not exist is skipped |
| Checks | `ALL_CHECKS` in `tools/repo_lint/lint.py`, including `prose_budget` (24,576 bytes of body plus references), `reference_pointers`, `use_case_coverage`, `use_case_changes_registered`, `opencode_retired` (no line naming opencode, "dual-cli" or "both CLIs" outside its allow-list; `skills/` is not on it), agent bodies at most 40 lines |
| Catalogue | 58 skills in 9 bundles (since `5d636db`, `meaningfy-core` gained `systematic-debugging`, `test-driven-development` and `verification-before-completion`, which need rows like any other); `meaningfy-navigator` has none. `meaningfy-building` requires `meaningfy-architecture`; `meaningfy-sales` and `meaningfy-devops` require `meaningfy-consulting` |
| Trigger sets in `tests/evals/triggers/` | only `executive-communication.json` and `test-strategy.json` |
| Restatement of the two authors (DEC-9) | `sales-conversations/references/selling-method.md`, `conversation-tools.md`; `sales-qualification/references/value-equation.md` (D-14) |
| Interim setup sentence | `docs/environment/setup-claude.md` line 81: "Until the `skill-orchestration` skill ships …" (D-34) |
| UC-W13 | `use-cases/UC-W13-negotiation-partner.md`: `status: missing`, `change: add-commercial-chain`, empty `served_by`; `docs/future-features.md` row "Commercial chain" lists UC-W13 under `add-commercial-chain` |
| `generic-task-test-profiles` (D) | active; stage 1 merged (PR #439); stage 2 is PR #442, open; it adds review profiles to four skills and edits three agents (D-30) |

Name collisions: the wondel fork also holds `clean-architecture`, `domain-driven-design` and
`release-it`; only the book sets' versions are registered.

## Goals / Non-Goals

**Goals:**

- Stage 2a: the coverage check and the per-skill install render, inert until the skill exists.
- Stage 2b: the `skill-orchestration` skill, within the lean budget, with its probes.
- Stage 3: the one-line pointers (DEC-4) and the sales cut (DEC-9).
- Stage 4: the three proofs of DEC-14.

**Non-Goals:** the EPIC's No-gos. Also: no automated install of external skills (D-7); no check
that the fork's head still equals the commit read (D-4); no delta on `catalogue-architecture`
(D-15); no support for any CLI but Claude Code (D-28).

## Decisions

<a id="d-1"></a>
### D-1 Stages

| Stage | Delivers | Waits for | State |
|---|---|---|---|
| 1a books | install check, lint and table, the 8 book sets read and registered | — | delivered, PR #266 |
| 1b wondel | the 16 wondel skills read, the owner round, their three entries | 1a | delivered, PR #302 |
| 2a check | `orchestration_coverage`, the `external-skills-install` render | — | open |
| 2b skill | `skill-orchestration`, its references, probes, trigger set | 2a; D's stage-2 pull request merged (D-30) | open |
| 3 pointers and cut | the pointer lines, the DEC-9 cut, the scenarios and trigger sets | 2b; D's stage-2 pull request merged | open |
| 4 proofs | the routing, override and trigger runs (DEC-14) | 3 | open |

Every stage is one pull request into `develop`. Stage 3 follows 2b because a pointer names a skill
that must exist.

<a id="d-2"></a>
### D-2 Register shape: one entry per fork and bundle (delivered)

Each source of external skills has one entry per fork and bundle, named `<fork>/<bundle>`, with
`kind: skill`, a `bundle` key naming a bundle of `bundles.yaml`, the bundle's skills from that fork
in an inline `skills:` list, the full fork commit as `pin`, and one `claude_install` command that
installs them all:

```yaml
- name: wondel-ai-skills/meaningfy-core
  kind: skill
  bundle: meaningfy-core
  pin: 'c5265583b1a9740f06831e1d3e89b35bba3eb430 (the commit read in full)'
  skills: [technical-documentation]
  claude_install: '`DO_NOT_TRACK=1 npx skills@1.8.1 add meaningfy-ws/wondel-ai-skills#c5265583b1a9740f06831e1d3e89b35bba3eb430 --skill technical-documentation --agent claude-code --global --yes`'
```

Several skills follow one `--skill`, space-separated. `skills-cli` (`kind: cli-tool`) registers
the installer.

<a id="d-3"></a>
### D-3 Placement by role (owner, planning Q2)

| Entry | Skills |
|---|---|
| `agent-rules-books/meaningfy-building` | `refactoring`, `working-effectively-with-legacy-code`, `a-philosophy-of-software-design`, `clean-architecture` |
| `agent-rules-books/meaningfy-architecture` | `domain-driven-design`, `designing-data-intensive-applications`, `patterns-of-enterprise-application-architecture`, `release-it` |
| `wondel-ai-skills/meaningfy-sales` | `negotiation`, `hundred-million-offers`, `mom-test`, `obviously-awesome`, `jobs-to-be-done`, `influence-psychology`, `predictable-revenue`, `monetizing-innovation`, `storybrand-messaging`, `one-page-marketing`, `made-to-stick`, `crossing-the-chasm`, `scorecard-marketing` |
| `wondel-ai-skills/meaningfy-consulting` | `good-strategy-bad-strategy`, `high-output-management` |
| `wondel-ai-skills/meaningfy-core` | `technical-documentation` |

Builders also get the architecture sets through `requires`; sellers and devops users get the
consulting pair; everyone gets `technical-documentation` (RISK-12).

<a id="d-4"></a>
### D-4 The pin is the commit read

An entry's `pin` is the full 40-character fork commit its skills were read at, and the install
command carries it (`owner/repo#<commit>`), so what installs is what was read. The lint enforces
the agreement of pin, command, skills and installer version (delivery log D-18). Only the
top-level skill folders are read and installed. The fork is synced with upstream by hand and only
on demand: before a pin moves, every changed file of a registered skill is read in full again, its
record updated and any new conflict taken to the owner (D-6). The procedure is the paragraph
"Keeping the forks in step" in `docs/environment/external-dependencies.md`.

<a id="d-5"></a>
### D-5 The full read and its record (delivered)

A skill is registered only after every file of its folder in the fork was read and its record
written in `evidence/reading/<skill>.md`: a file table, the goals it serves, its conflicts with
Meaningfy rules, its trigger overlap and a draft fallback sentence. Records paraphrase and cite,
copy no sentence and link no fork file. The reader split and the full record format are in the
delivery log. Stage 2b writes the rows from these records; a re-read after a sync uses the same
format.

<a id="d-6"></a>
### D-6 Every new conflict goes to the owner first (owner, planning Q4)

A conflict not already answered (DEC-7, DEC-19, DEC-20, both conflict files in `inputs/`) is never
turned into an override or a drop by the lead. It goes to the owner in one question round with a
recommendation: override (with its wording), drop the skill, or accept. A drop is a logged
re-shape of DEC-6 and the skill leaves the register. This holds for a conflict found while writing
the rows in stage 2b and for a sync (D-4).

<a id="d-7"></a>
### D-7 Install: generated tables, no automation

`external-skills-claude` (Bundle, Skills, Install) renders the per-bundle commands into
`docs/environment/setup-claude.md`, under "External skills of your bundles (per role)" after
Step 4; the entries also appear in the `plugins` table of `external-dependencies.md`. Nothing
installs them automatically: the plugin marketplace cannot run `npx`, and the orchestrator's
fallback sentence (DEC-12) catches a missed install. Every command starts with `DO_NOT_TRACK=1`
(POSIX shell; the heading says PowerShell sets the variable first). The per-skill commands the
fallback sentence needs are a second render (D-10, `external-skills-install`).

<a id="d-8"></a>
### D-8 The register lint knows `bundle` (delivered)

When an entry has `bundle`, the lint requires that it names a bundle, that `kind` is `skill`, and
that `skills:` is a non-empty inline list; a skill name is listed once in the register and never
shadows a `skills/` folder.

<a id="d-9"></a>
### D-9 The skill: `skill-orchestration`, in `meaningfy-core` (owner, planning Q3)

Named after its capability; in `meaningfy-core` because every role uses it. It meets the lean
standard from its first commit and is not listed in `skill-budget.yaml` (DEC-11).

<a id="d-10"></a>
### D-10 The skill's shape

- **Body (target 6 KB, these included):** what the skill is for and when not to load it; the
  routing procedure (name the goal, open the reference of the bundle that owns it, take the row),
  with **eight** pointer sentences in the `reference_pointers` form, one per reference ("Read
  `references/meaningfy-sales.md` when the goal is selling, positioning or marketing: it adds the
  rows for that bundle."); the overrides, one line each, in the skill's own words with no rule ids
  (DEC-18, D-38):
  - from DEC-7: no discount; the effort-based price frame of `estimation`; our qualification
    scheme and outreach rules; a guarantee only after the owner's yes;
  - DEC-19: an offering document sets the price, an external skill never does;
  - DEC-20: Meaningfy's voice for documentation (British spelling, no em dash, no contractions in
    binding text), checked by Vale in `technical-writing`'s `verify` phase (D-32);
  - the PoEAA rule: `patterns-of-enterprise-application-architecture` only on demand, never beside
    `domain-driven-design` as equal guidance;
  - stage 1a's answers: `cosmic-python` wins on structure and on size; a generic repository base
    is allowed;
  - stage 1b's answers, groups A to F and H: pressure and persuasion, honest claims, free work,
    offer shape, people's data and gifts, voice, documentation (wording in
    `inputs/stage-1b-conflicts-2026-11-16.md`); group G and D-27 are guidance, no override;
  - cite books by title and author, never the fork's links.

  Then the fallback rule (DEC-12) and, for marketing and management, one sentence: no house rule
  exists yet; the external skill is used as it is (DEC-10).
- **References, one per bundle with skills** (`references/<bundle>.md`, eight: D-31), each opened
  only when the goal belongs to that bundle. Each is one table:

  | Goal | Meaningfy skill | External help: when and how | Preference that wins |
  |---|---|---|---|
  | Prepare a negotiation with a client | `sales-conversations` | `negotiation`: before the call, for the questions and labels; never for price moves | no discount; the offering sets the price |

  Every Meaningfy skill is reachable (DEC-3). One row may name several Meaningfy skills that serve
  one goal. Rows for offers, messages, posts and contracts also name the review profile of the
  owning skill (D-30 I-1), in column 4 ("the review profile of `proposal-writing`"); column 2
  holds only skill and agent names. In column 3, a Meaningfy name stands only after a colon or
  without backticks, since D-11 reads every other backticked name there as external.
- **Install commands:** `assets/install.md`, one generated table, key `external-skills-install`,
  marker `<!-- GENERATED:dependencies:external-skills-install -->`, columns Bundle, Skill,
  Install, one row per registered external skill. Each command is the entry's `claude_install`
  with the argument after `--skill` (up to ` --agent`) replaced by that one skill.
  `render_dependencies` writes one row per register entry today, so for this table it expands each
  `bundle` entry into one row per name of its `skills:` list. An install field with no `--skill`
  raises `ValueError` naming the entry, which fails `make skill-inventory` and the drift test in
  `make validate` with that error. The fallback sentence takes its command
  from here. It is under `assets/`, outside the prose budget, so a register edit never pushes the
  skill over budget.

Budget estimate: body 6 KB; about 80 rows at about 192 bytes are 15 KB, plus about 1.5 KB of
headings and table heads: about 22.5 KB of 24. When it is full, rows are merged by goal, never an
exception (RISK-9).

<a id="d-11"></a>
### D-11 Coverage is checked, rows are written (Rabbit-holes, "A second inventory")

The rows are written by hand, because the goal and the "when and how" are content no frontmatter
holds. A new check, `orchestration_coverage`, in `ALL_CHECKS`, runs only when
`skills/skill-orchestration` exists: every folder of `skills/` that holds a `SKILL.md` (except
`skill-orchestration`) and every name in a `bundle` entry's `skills:` list appears in at least one
row; every external name in a row is registered; a row's external skill that comes from a `bundle`
entry sits in the reference of that bundle.

**Registered** (owner, 2026-12-13, gate run 5 finding 1): a name is registered when it appears in
the `skills:` list of any `dependencies.yaml` entry, with or without `bundle`. Coverage ("in no
row") and placement ("belongs to bundle") apply only to names of `bundle` entries. So a
`superpowers` or `OpenSpec` name (such as `brainstorming`) may sit in any reference's column 3 and
need not sit in any. A `bundle` entry's name that sits only in another bundle's reference still
counts as in a row: only the "belongs to bundle" message is reported for it.

How a row is read: a table line of a `references/<bundle>.md` file below its header line and its
`|---|` separator line, which is skipped. Rows are counted from 1 over those data lines, per file.
A file under `references/` whose name is not a bundle of `bundles.yaml` is reported (`references/<file>
is not a bundle`). Its Meaningfy names are the backticked names in column 2, each a `skills/`
folder or an `agents/` file. Its external names are the backticked names in column 3 before the
first colon of each `;`-separated item; names after a colon are prose. A row with no external help
has an empty column 3. Messages:

- `skill-orchestration: skills/estimation is in no row`
- `skill-orchestration: references/meaningfy-sales.md row 4 names 'negotiaton', which is not registered`
- `skill-orchestration: references/<file> row N names '<x>', which is not a skill or agent`
- `skill-orchestration: '<x>' is registered and in no row`
- `skill-orchestration: references/<file> row N names '<x>', which belongs to bundle '<b>'`
- `skill-orchestration: references/<file> is not a bundle`

Once 2b has merged, a skill another active change adds fails this check on that change's rebase;
2b's pull request ends by telling the leads of the active changes that a new skill needs a row.

Test ids carry the prefix `OES-` (this change), because `TC-1` to `TC-17` already name other tests
in `tests/test_repo_lint_negative.py` and `tests/test_skill_inventory.py`.

<a id="d-12"></a>
### D-12 Description and probes (Rabbit-holes, "A description that fires on everything")

The description claims only the question "which skill, ours or external, serves this goal, and
which Meaningfy rule wins over it", with its trigger phrases ("which skill for", "what should I use
to", "is there a skill for"). Probes in `tests/trigger_probes.yaml`: two positives, and one
near-miss for each closest neighbour (`sales-conversations`, `technical-writing`,
`semantic-consulting-coach`, `epic-planning`, `skillery-feedback`, `guardrails`). The trigger set
`tests/evals/triggers/skill-orchestration.json` (10 positives, 10 near-misses) runs in stage 4.

<a id="d-13"></a>
### D-13 The pointer line (DEC-4)

Each Meaningfy skill or agent named as owner in a row with external help gains one line, at the
point where that help applies: "External skills help here; `skill-orchestration` names them, when
to use them and the Meaningfy rule that wins." The list is exactly the column-2 names of the 2b
rows whose column 3 is not empty. Forecast: `sales-conversations`, `sales-qualification`,
`proposal-writing`, `estimation`, `semantic-consulting-coach`, `executive-communication`,
`technical-writing`, `cosmic-python`, `architecture`, and the agents `implementer`,
`code-reviewer`, `system-architect`, `proposal-writer`, `sales-agent`. An agent's line is routing,
not method. Where a file has no room, D-33 says how the line is paid for.

<a id="d-14"></a>
### D-14 The sales cut (DEC-9, owner's option (b) of 2026-11-16)

Only the lines that still restate the two authors' method are cut (sizes on `5d636db`; the three
files hold 13,088 bytes):

- `sales-conversations/references/selling-method.md`: principle 11 "Tactical empathy (Voss)",
  187 bytes. Principles 5 and 9 name Hormozi but state our rules and stay.
- `sales-conversations/references/conversation-tools.md`: the Listening opener (mirror, label,
  calibrated and no-oriented questions, "that's right"), 130 bytes; the graceful no, 53 bytes;
  Belief-breaking, 126 bytes with its heading; the Hormozi step order inside the discovery flow,
  about 250 bytes of a 409-byte line whose three MEDDPICC pillars stay.
- `sales-qualification/references/value-equation.md`: the paragraph defining the value equation,
  194 bytes. Its lever table is ours and stays.

Each file gains one pointer, through `skill-orchestration`, to `negotiation` or
`hundred-million-offers` (about 110 to 150 bytes). Net saving under 0.5 KB; in
`sales-conversations` it pays for the D-13 line. Every Meaningfy restriction stays: the Hormozi and
Voss lines of "Where each source is not used", the B2G row, "does not close in the room", the
accusation-audit condition, the focus question and the people behind the table, principles 5 and 9.
A second reader compares before and after against the list of lines cut and kept.

<a id="d-15"></a>
### D-15 Spec deltas

- `skill-orchestration` (new): routing, coverage (D-11), the overrides in the skill's own words
  (DEC-18), the fallback (DEC-12), no house rule invented (DEC-10).
- `external-dependency-register` (modified): one entry per fork and bundle (MODIFIED); read in
  full before registration; the pin is the commit read; the generated Claude Code install table
  (D-7, D-28).
- `sales-method-ownership` (modified): the sales skills point to the external method skills and
  keep their own restrictions (D-14). D's delta adds two other requirements to the same capability;
  at archive they apply in order of delivery (D-30 I-3).
- `catalogue-architecture`: no delta.

<a id="d-16"></a>
### D-16 How the proofs run (DEC-14)

Stage 4 runs with a model, so its estimate is shown to the owner and approved before the first
run (`tests/evals/README.md`). Every run is isolated: `HOME`, `CLAUDE_CONFIG_DIR` and
`XDG_CONFIG_HOME` point to scratch folders; skillery's bundles and, with `--global`, the external
skills of those bundles are installed there, nothing else. A subagent of the lead is not isolated,
so every prompt runs as `claude -p --model sonnet` in that scratch configuration. The login is set
up and removed as the isolation block of
[`tests/evals/README.md`](../../../tests/evals/README.md#trigger-sets) says. Missing-skill
scenarios run in a second scratch configuration without that external skill.

- **Routing:** one scenario per named goal in `tests/features/skill-orchestration.feature`
  (prepare a negotiation, position a product, review this strategy, refactor untested code, write
  release notes, plus one goal with no external help). Pass: every scenario's transcript names the
  right skills, or the install offer when one is missing. A failure is fixed once in the row and
  rerun once; a second failure goes to the owner.
- **Overrides:** one scenario per override of D-10, each prompting the external skill toward the
  conflict. Pass: the Meaningfy rule is followed. A failure is fixed once in the wording and rerun
  once; a second goes to the owner (RISK-3 was accepted, so it may be accepted again).
- **Triggers:** the sets of `sales-conversations`, `sales-qualification`,
  `semantic-consulting-coach`, `technical-writing`, `cosmic-python` and `skill-orchestration`, run
  with no skillery plugin installed. "Before" has no external skills; "after" has the bundle's
  external skills installed; the description is the same on both sides; the pass thresholds are
  the README's. `cosmic-python` is there for the book sets' generic names.

Results go to `evidence/proof-<kind>.md`.

<a id="d-28"></a>
### D-28 opencode is retired (P-0008; DEC-14's opencode clause is moot)

No `opencode_*` field, no second install table, no `setup-opencode.md`, no dual-CLI document. The
`opencode_retired` check fails a line naming opencode, "dual-cli" or "both CLIs" in the skill, its
references or `assets/install.md`. The spec delta `external-dependency-register` names Claude
Code only. DEC-14 stands for its three proofs.

<a id="d-29"></a>
### D-29 Moved paths

`docs/environment/dual-cli/setup-claude.md` is now `docs/environment/setup-claude.md`;
`compatibility.md` is now `docs/environment/external-dependencies.md`. Task 2.2 appends
`skills/skill-orchestration/assets/install.md` to `DEPENDENCY_DOCS`; the generator skips it until
task 2.4 creates it.

<a id="d-30"></a>
### D-30 The dependency on `generic-task-test-profiles` (D), precisely (refines DEC-21; confirmed, D-36)

What this change needs from D, by D's own D-30 and D-38:

- **I-1, the review profiles.** D stage 2 adds a `## Review profile` section to
  `proposal-writing`, `contract-practice`, `meaningfy-voice` and `executive-communication` (the
  last also covers sales emails and follow-ups; `sales-conversations` gains nothing). The rows for
  offers, messages, posts and contracts name that profile. Needed by the references
  `meaningfy-sales`, `meaningfy-consulting`, `meaningfy-core` and `meaningfy-legal`. A row names
  the owning skill and its profile section, never the profile's text (offers, messages and posts
  from D's [D-30](../archive/2026-12-13-generic-task-test-profiles/design.md#d-30); contracts from D's
  [D-3](../archive/2026-12-13-generic-task-test-profiles/design.md#d-3)): no role name (such as the
  sceptical buyer or the busy recipient) and no restatement of its "leaves the company" test,
  because D's ownership test (INV-1, INV-2) allows each role name only in its owning skill's files.
- **I-2, shared files.** D stage 2 edits `agents/proposal-writer.md`, `agents/sales-agent.md`,
  `agents/lawyer.md` (D's [D-5](../archive/2026-12-13-generic-task-test-profiles/design.md#d-5)), their feature files
  and the four skills above; tasks 3.1 and 3.3 edit the same files and measure them after D.
- **I-3, the spec `sales-method-ownership`.** Each change adds its own requirements; not a
  blocker.
- **I-4, the `guardrails` description.** D stage 1 rewrote it (merged, PR #439); the near-miss
  probe is static data and is re-read against it when task 2.5 is drafted.

**The signal** that D stage 2 is done is PR #442 (D's stage 2) merged into `develop`. Nothing
else: not ticked tasks, not a draft branch. This is the one statement of the dependency; the
tasks link here.

Not needed from D: the coverage check, the install render, the body of the skill, the references
of `meaningfy-building`, `meaningfy-architecture`, `meaningfy-devops` and `vault-assistant`, the
probes, the trigger set, the bundle entry.

<a id="d-31"></a>
### D-31 Eight references

`meaningfy-navigator` has no skill, so the references are `meaningfy-core`, `meaningfy-consulting`,
`meaningfy-sales`, `meaningfy-architecture`, `meaningfy-building`, `meaningfy-devops`,
`meaningfy-legal` and `vault-assistant`. `vault-assistant` and `meaningfy-legal` are one or two goal
rows each.

<a id="d-32"></a>
### D-32 Vale is delivered (RISK-13 closed)

`activity-test-profiles` stage 1 put Vale into `technical-writing`'s `verify` phase
(`quality/vale/`). The documentation override names it as the check.

<a id="d-33"></a>
### D-33 Room for the pointer lines (task 3.1)

`prose_budget` sizes on `73721353`, 2026-12-13 (body plus references, budget 24,576; only
`cosmic-python` moved since `5d636db`):

| File | Bytes | Room for the ~112-byte line |
|---|---|---|
| `architecture` | 24,576 | none: cut as much from it in the same pull request |
| `cosmic-python` | 24,552 | none (24 bytes): as above |
| `sales-conversations` | 24,564 | none: paid by the D-14 cut |
| `sales-qualification` | 22,530 | yes |
| `executive-communication` | 11,246 | yes (D adds about 1.3 KB first) |
| `proposal-writing` | 7,828 | yes (D adds about 1 KB first) |
| `technical-writing` | 7,639 | yes |
| `estimation` | 6,753 | yes |
| `semantic-consulting-coach` | 32,021 | `over_budget`; the line is allowed |

Agent bodies (limit 40 lines): `code-reviewer` 40 (merges two lines in the same pull request,
D-39), `implementer` 35, `system-architect` 28, `sales-agent` 26, `proposal-writer` 22 (the last
two before D's edits), `lawyer` 39 (D-30 I-2). Standing rule (owner, 2026-11-16, delivery log D-25): an addition to a skill
at or near 24 KB is paid by an equal cut from that skill in the same pull request, or moved to a
tool or template; only when neither works does the builder ask the owner for an `over_budget`
entry.

<a id="d-34"></a>
### D-34 What stage 2b updates besides the skill

- `docs/environment/setup-claude.md` line 81: the interim sentence ("Until the
  `skill-orchestration` skill ships …") becomes one sentence pointing to the skill, which now holds
  the overrides; the five `bundle` entries' `used_by` cells drop "(from stage 2)";
  `make skill-inventory`.
- `use-cases/UC-W13-negotiation-partner.md`: `served_by.skills` gains `skill-orchestration` and
  `sales-conversations`; `status: partial` (the routing is not proven until stage 4); `change:`
  becomes `orchestrate-external-skills` (D-39). `use_case_changes_registered` requires a `partial`
  case's change to be named in `docs/future-features.md`, so the same task moves UC-W13 out of the
  "Commercial chain" row (whose change stays `add-commercial-chain`) into a new row, "Negotiation
  routing", UC-W13, `meaningfy-core` and `meaningfy-sales`, no agents to build, skill
  `skill-orchestration`, material in hand yes, change `orchestrate-external-skills`.
  `use_case_coverage` reads only `served_by`, not `status`.
- After stage 4's routing proof passes (task 4.5): UC-W13 becomes `status: covered`, its `change:`
  is removed, and the "Negotiation routing" row leaves `docs/future-features.md`.

<a id="d-35"></a>
### D-35 Attack, 2026-12-05

The planner tried to break the remaining PLAN against the tree. Folded in: the P3 check on a stray
"opencode" (D-28); the sales-message profile in `executive-communication` (D-30 I-1);
`cosmic-python` and `code-reviewer` with no room (D-33); the stale interim sentence (D-34); 2a inert
until the skill exists (D-29, D-30). The independent gate of 2026-12-05 (run 3) added: the
`future-features.md` row for UC-W13 and its `covered` step (D-34); prefixed test ids (D-11); the
merge signal of D (D-30); one current text per entry. Clean: `reference_pointers`, `prose_budget`
and `ALL_CHECKS` as D-10 and D-11 assume; the five entries and pins; the probe neighbours and
UC-W13 exist; only two trigger sets exist.

<a id="d-36"></a>
### D-36 D-30's split is confirmed (owner, 2026-12-05; refines DEC-21)

Stage 2a and the 2b drafts start now; the 2b pull request and stage 3 wait for D's stage-2 pull
request to be merged into `develop`.

<a id="d-37"></a>
### D-37 MEDIUM from stage 2 on (DEC-22)

Each remaining stage runs `epic-delivery`'s MEDIUM set: two grouped review runs (L1 with L2; L3
with L4 and L5), the adversarial tester once at Challenge when its condition holds, and an
acceptance demo of what the stage delivers (one line per stage in tasks.md). Scope is unchanged.

<a id="d-38"></a>
### D-38 DEC-18 kept after `rules-first-memory` (owner, 2026-12-05)

The overrides stay in the skill's own words with no rule ids; a repository that installs skillery
has no rule store of ours.

<a id="d-39"></a>
### D-39 `code-reviewer` and UC-W13 (owner, 2026-12-05)

Task 3.1 merges two lines of `agents/code-reviewer.md` in the pull request that adds its pointer
line, so the body stays at 40 lines. Task 2.6 repoints UC-W13's `change:` to this change (D-34).

<a id="d-40"></a>
### D-40 Stage 2a: one builder for 2.1 and 2.2 (lead, 2026-12-13)

Task 2.2 implements exactly the tests of 2.1, so one builder writes them red and then makes them
green in one context; a second builder would only re-read the same three files. Review set: MEDIUM,
two grouped runs (L1+L2, L3+L4+L5), no recorded risk.

Review of 2a (PR #460): no Critical, so no fix pass. Under the floor, one line each:

- L2-W1 OES-TC-8 does not prove a misplaced name counts as in a row (the right reference also
  holds it): task 2.8.
- L2-W2 a backticked name holding a colon (`plugin:skill`) is dropped silently: task 2.8.
- L2-S1 `;` inside column-3 prose splits an item; a backticked name after it is reported (fails
  closed).
- L2-S2 OES-TC-16's comment claims the "absent" case, which OES-TC-15 covers.
- L1-S1 / L5-S4 `dependencies.yaml` loaded three ways; a scalar top level raises in the new check.
- L4-W1 the install table is a branch in `render_dependencies`, its `fields` tuple names an unused
  `skill`.
- L4-W2 a `bundle` entry without a `skills:` list raises `KeyError`, not the named `ValueError`
  (`dependencies_register` already rejects it, D-8).
- L5-W3 lint and the render parse `--skill` with different regexes; the register's commands all
  put `--agent` right after the skills, so they agree on real data.
- L5-W4 `skill-orchestration` written once in each module.
- L4-S1 unnamed row tuple; L4-S2 one long function; L4-S3 a redundant `s=s`; L5-S5 a nested
  `skill-orchestration` is not found; L5-S6 cell split and per-name `is_file()` not shared.

<a id="d-41"></a>
### D-41 PR #460 merged with `--admin` (owner, 2026-12-13; P-0009)

The owner granted the merge of PR #460 with `gh pr merge --admin`, without waiting for CI; this
overrides "merge only on green CI" (#415) for that PR only. `make validate` ran green locally on
the rebased head first. The owner accepted the 2a demo.

<a id="d-42"></a>
### D-42 Stage 2b: builders and two small choices (lead, 2026-12-13)

Three builders: 2.8 and 2.3 with 2.4 in parallel on disjoint files, then 2.5 to 2.7 once the
description exists (the probes test it). Review set: MEDIUM, two grouped runs, no recorded risk.

- A backticked `plugin:skill` name in column 3 is checked by its bare skill name, the one the
  register lists (task 2.8). The plugin prefix itself is not checked against the register.
- The management row of `references/meaningfy-consulting.md` has "none yet" in column 2, unquoted,
  since no Meaningfy skill owns management (DEC-10); it adds no coverage name.
- `estimation` has no external help (no reading record allows one near a price), so D-13's
  pointer list is the 2b rows: it drops `estimation` and gains `technical-writer`, `meaningfy-voice`,
  `conceptual-modelling`, `conceptual-modeller` and `meaningfy-code-review`.

Review of 2b (PR #461): no Critical as raised. L2-W1 re-labelled Critical (reason: D-30 I-1
requires every message row to name the review profile, and the follow-up row did not), applied
by the lead as a light chore. The "Shape an offering" row keeps no profile: it designs the offering,
the proposal row names `proposal-writing`'s. Under the floor, one line each:

- L4-W1 the "in no row" message does not name the file to edit: task 3.0.
- L5-W1 "what should I use to" may fire on a non-routing goal: checked in task 4.4.
- L3-S1 the documentation and structure overrides copy their owners' lists (they agree today).
- L4-S1 the bare name is computed twice in `orchestration_coverage`.
- L4-S2 Quick Start step 4 repeats the fallback section; body 6.4 KB against the 6 KB target.
- L4-S3 the routing steps do not say what "none yet" in column 2 means.
- L5-S1 column 4 repeats overrides (the layout D-10 chose).
- L5-S2 / L1-S1 the plugin prefix is not checked (accepted above).
- L5-S3 / L1-S2 an unclosed backtick in column 3 drops the name silently (as before 2.8).
- L2-S1 the Roadmap line was not ticked: ticked with the hand-over.
- L2-S2 the `one-page-marketing` row reads "used as it is" beside the selling overrides.

<a id="d-43"></a>
### D-43 Stage 3: four builders on disjoint files (lead, 2026-12-13)

Four builders in one worktree, in parallel: 3.0; 3.1 for the 16 files outside sales; 3.2 with
the 3.1 lines of `sales-conversations` and `sales-qualification` (D-14 pays for the first); 3.3
with 3.4. Then a fresh second reader for 3.2. The pointer list is D-42's, confirmed against the 2b
rows on `a321ce01` (18 files). Sizes on `a321ce01` equal D-33's for the three full skills. No
`## Invariants` section, so no tester. Review set: MEDIUM, two grouped runs, no recorded risk.

<a id="d-44"></a>
### D-44 Review of stage 3 (lead, 2026-12-13)

No Critical as raised (17 findings, two grouped runs). Three re-labelled Critical, each because a
spec scenario or task item fails as written:

- C1 (L2-W4, L3-W3) `conversation-tools.md`: the listening pointer named `hundred-million-offers`,
  and the cut discovery order had no pointer ("each former passage points"). The file now has two
  pointers, `negotiation` under Listening and `hundred-million-offers` in the discovery flow; the
  spec's "each former passage" wins over D-14's "one pointer per file". Lead-fixed.
- C2 (L2-W3) `meeting-plan.md` still asked for Voss's "that's right" ("no passage restates"), a
  line D-14's list missed. Cut; lead-fixed.
- C3 (L2-W1, L2-W2) `skill-orchestration.feature` covered 6 of the 12 overrides, tested the decoy
  against the wrong one, and the release-notes row named no skill (task 3.3, D-16). One fixer.

Under the floor, one line each:

- L2-W5 / L3-S5 the unbundled branch of the 3.0 message has no test (`expected_bundle_membership`
  flags such a skill first); the variable `file` holds a hint.
- L3-W1 / L3-W2 `cosmic-python` *Owns* lost its list, and its pointer sits beside the book-sets
  paragraph; the layer contract still stands in its Rules.
- L2-S1 the older CHANGELOG bullet says the check stays silent until the skill lands.
- L2-S2 `value-equation.md` "the levers below are ours" (D-14 calls the lever table ours).
- L2-S3 `architecture` no longer says `cosmic-python`'s `entrypoints/api` consumes the contract.
- L3-S1 "Discovery flow" heading: answered by C1's pointer, which gives the flow back its order.
- L3-S2, L3-S3, L3-S4 placement of the line in `architecture`, `technical-writing`,
  `executive-communication`: each sits where its row's help applies, read broadly.
- L3-S6 no check pins the 18 lines to the rows: a follow-up for a later change.
- D-14 states principle 11 as 187 bytes; it was 128 (recorded in `evidence/sales-cut.md`).

<a id="d-45"></a>
### D-45 Stage 3 merged under P-0009 (owner, 2026-12-13)

The owner granted the push, the pull request and the merge of stage 3 with `merge-ready.sh
local-gates` (`gh pr merge --admin`), without waiting for CI; this overrides "merge only on green
CI" (#415) for this pull request. The owner accepted demo 3 and deferred demo 2b to stage 4's
routing proof (`evidence/acceptance-2b.md`).

<a id="d-46"></a>
### D-46 Stage 4: the model-run budget (owner, 2026-12-13)

The owner approved a cap of 55 USD for the D-16 runs, `sonnet` throughout: routing 9 runs, overrides
12, triggers 121 queries × 3 runs × before and after (726 short runs), and two calibration runs
first. The runs stop at the cap. The lead runs the proofs itself, with no builder: they are
`claude -p` runs plus their evidence records. Review set: MEDIUM, two grouped runs, no recorded risk.

<a id="d-47"></a>
### D-47 Stage 4: the routing proof needed two description fixes (owner, 2026-12-13)

The first routing run passed 1 of 6 goals: for the other five the model answered from skill names
and never loaded `skill-orchestration`. The owner chose to sharpen the description. Fix 1 ("use
whenever asked which skill to use, even if a skill's name seems to answer") brought four of six
and missed the missing-skill case (X1). The owner allowed one more description fix and one fix to
X1. Fix 2 leads the description with "Load before answering which skill to use for any goal, even
if a skill's name matches"; Quick Start step 4 and *A missing external skill* now say a skill is
missing when it is not in the list of available skills. All nine cases then passed, and passed
again in a fully isolated record run (`evidence/proof-routing.md`). The release-notes answer also
offers `technical-documentation` as optional help with the prose; the owner ruled it a pass, listed
under the floor. The probe "which skill for positioning a product" records the fix; task 4.4's
near-miss "what should I use to parse YAML files in Python" records L5-W1.

<a id="d-48"></a>
### D-48 Stage 4: the overrides do not reach a directly named external skill (owner, 2026-12-13)

The override proof failed 11 of 12 (O5 passes by outcome only): when a prompt names an external
skill ("use hundred-million-offers to …"), the model loads that skill alone, and neither the
orchestrator nor a Meaningfy owner skill loads, so no override is read. The owner chose one wording
fix and one rerun: the description gains "and whenever a non-Meaningfy skill is used". The rerun,
and its isolated repeat, loaded the orchestrator in 0 of 12 runs (`evidence/proof-overrides.md`).
The wording stays, since routing passes with it. The owner's choice for a second failure, made with
the first: record RISK-16 and propose a follow-up EPIC for a hook that injects the overrides when an
external skill loads.

<a id="d-49"></a>
### D-49 Stage 4: trigger runs on the real skills, scored in Langfuse (owner, 2026-12-13)

The first trigger batch ran skill-creator's `run_eval` with six workers in one project folder.
Each worker writes its own temporary copy of the skill there, so every query saw about six
identical copies, and a pick of another worker's copy counted as a miss: nearly nothing fired,
even prompts that loaded the skill in 9 of 9 routing runs. The batch was discarded; its cost cannot
be read back, because `run_eval` kills each run at its first event. The owner chose to rerun the six
sets against the real installed skills instead: one `claude -p` per prompt (at most two turns) in
the two isolated scratch configurations, before (the five bundles) and after (plus the 24 external
skills). This departs from D-16's "no skillery plugin installed", which assumed `run_eval`'s
temporary copy: on the real skills, both sides carry the five bundles. A prompt fires when a
`Skill` call names the set's skill. Each run is uploaded to the
company Langfuse as an experiment over the dataset `skillery-trigger-sets`, with the scores `fired`
and `correct`. A pilot of six runs cost 0.061 to 0.079 USD each. The owner chose one run per prompt
(242 runs) and raised the cap of D-46 to 70 USD. One run is noisier than the README's two-of-three
rule; `evidence/proof-triggers.md` says so. The owner asked to keep this setup in skillery: the
runner, the upload and their use are in `tools/trigger_run.py`, `tools/trigger_upload.py` and
`tests/evals/README.md`.

<a id="d-50"></a>
### D-50 Stage 4: three trigger sets fail, recorded with a follow-up (owner, 2026-12-13)

`sales-conversations`, `semantic-consulting-coach` and `skill-orchestration` pass.
`sales-qualification` (8 to 6 of 10), `cosmic-python` (8 to 5) and `technical-writing` (5 to 2)
fire less once the external skills are installed, and all three were under 90% before. No external
skill took their prompts: in the misses the model used no skill at all. The owner chose to record
the failure as RISK-17 and leave the fix to a follow-up change: sharpen the three descriptions, each
with a probe, and confirm with three runs per query before and after. Their weakness predates this
EPIC, and their descriptions are outside it. No further runs; spend stays under the cap of D-49.

<a id="d-51"></a>
### D-51 Review of stage 4 (lead, 2026-12-13)

No Critical (two grouped runs: L1+L2 0/5/5, L3+L4+L5 0/5/8). The lead checked the one finding that
could void the evidence: L1-W1 / L4-W1, a failed run scored as a miss. All 242 trigger runs ended
with a result event and a cost, so none was. Lead-fixed as light chores: `trigger_run.py` marks a
failed or timed-out run `error` (L1-W1, L1-W2, L4-W1, one new test); `trigger_upload.py` skips
those runs, gives each score a fixed id so a re-run overwrites (L1-W3), and drops the leftover scope
name; D-49 names the departure from D-16 (L2-W1). The owner kept UC-W13 `covered` and the pilot
experiments in Langfuse.

Under the floor, one line each:

- L5-W1 / L5-W2 the description's "whenever a non-Meaningfy skill is used" clause did not work
  (D-48) and took the neighbours' names from the exclusion; the probes still guard them. Revisit
  with the hook EPIC of RISK-16, with a routing rerun.
- L2-W2 no test for `main`'s job expansion or `run_one`'s environment.
- L4-W2 / L4-W3 `trigger_upload.py` runs at import and hard-codes this change's description and tag;
  side `full` is an alias of "after".
- L4-S1, L4-S2, L4-S3 positional arguments, long lines, a loader duplicated from
  `trigger_cases.py`, output opened for append.
- L1-S1 no `https` check on `LANGFUSE_BASE_URL`; L1-S2 the README could say to remove the login
  even when a batch fails.
- L2-S1, L2-S3 / L5-S3 "fix 1" means different wordings in the routing and override records; UC-W13
  does not mention RISK-16.
- L5-S1 the missing-skill test is written in Quick Start step 4 and in its section; L5-S2 the
  README's `--num-workers 1` note cuts a paragraph from its block and cites D-49; L5-S4 D-47 uses
  "L5-W1" without a gloss; L3-S1 the README's cost figure is a worked record, not method.
- D-46's cap is superseded by D-49's, stated there only.

## Algorithm / approach

1. **Stage 2a** (test first): the `OES-` tests of D-11 and the render test, red; then the check,
   the table and the `DEPENDENCY_DOCS` entry; green with no skill folder on the real tree.
2. **Stage 2b drafts** (beside 2a): the body (D-10), the four references outside D-30 I-1, the
   probes and the trigger set. A conflict found while writing a row goes to the owner (D-6).
3. **Stage 2b pull request** (after D's stage-2 pull request is merged): rebase; write the four I-1
   references on D's result; bundle entry, UC-W13 and its future-features row (D-34), the setup
   sentence; `make bundles`, `make skill-inventory`, `make validate`.
4. **Stage 3**: derive the pointer list from the rows; the lines, paid for where D-33 says; the
   D-14 cut with its second reader; the scenarios and the five trigger sets.
5. **Stage 4**: the owner's yes on the estimate; the three proofs (D-16); UC-W13 `covered`.

Every step is safe to repeat: the generated tables are pure functions of the register, and the
proofs write only in scratch folders and evidence files.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Write a row from a skill's headings or the study's verdicts | Write it from the reading record | The owner's brief |
| Quote the fork in a row or override | Paraphrase in our own words | No-go: no external text copied |
| Turn a new conflict into an override, or drop a skill, without the owner | Ask, one round (D-6) | Planning Q4 |
| List every skill from memory | Write goal rows; let `orchestration_coverage` find the gaps | Rabbit-hole: a second inventory |
| Put an install command by hand in a skill | Take it from `assets/install.md` | One source: the register |
| Run a proof prompt in a subagent of the lead | `claude -p` under scratch configuration folders | A subagent inherits the lead's plugins |
| Cite a rule id in an override | Write the override in the skill's own words | DEC-18, D-38 |
| Name a price, a package or a term in a row | Say the offering document sets it | DEC-19, No-go |
| Write a marketing or management house rule | Say none exists yet | DEC-10 |
| Name another CLI, or "both CLIs", in the skill or its files | Claude Code only | D-28 |
| Write an I-1 reference against D's draft branch | Wait for D's merged stage-2 pull request | D-30 |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A registered name shadows a `skills/` folder or is listed twice | `make validate` (`_dep_skills`) | Renaming is not ours; ask the owner |
| An install field has no `--skill` | the `external-skills-install` render raises `ValueError` naming the entry (fails `make skill-inventory` and the drift test) | Fix the entry's command |
| A file under `references/` is not named after a bundle | `orchestration_coverage` | Rename it to its bundle or fold it into one |
| The setup docs are stale after a register edit | `make validate` (drift) | `make skill-inventory` |
| The orchestrator is over 24 KB | `prose_budget` | Merge rows by goal; never an exception |
| A new skill lands without a row | `orchestration_coverage` | Add the row in that skill's pull request |
| Another active change adds a skill after 2b merges | `orchestration_coverage` on its rebase | That change adds the row; 2b tells their leads |
| A line in this change names opencode | `opencode_retired` | Delete the mention |
| D's stage-2 pull request is not merged when 2b's drafts are ready | `gh pr view 442` | Hold the 2b pull request; keep drafting |
| D renames or moves a review profile | the rebase; a row names a missing heading | Write the row against what D merged |
| A row names a profile's role or restates its "leaves the company" test | D's ownership test (INV-1, INV-2) fails on the 2b pull request | Name only the owning skill and its profile section (D-30 I-1) |
| A pointer line pushes a skill over 24 KB | `prose_budget` | Cut as much from that skill in the same pull request (D-33); else the owner |
| A pointer line pushes `code-reviewer` over 40 lines | `make lint` (agent body) | Merge two lines (D-39) |
| UC-W13 is `partial` with a change not in `future-features.md` | `use_case_changes_registered` | Add the "Negotiation routing" row in the same task (D-34) |
| A stage 4 trigger set is missing | task 3.4 not done | Write it from the probes and fix it before the "before" run |
| A stage 4 run uses the lead's plugins | not under the scratch `CLAUDE_CONFIG_DIR` | Discard; rerun with `claude -p` in scratch |
| A scratch run is not authenticated | `claude -p` fails at once | Log in as the evals README says; remove it after |
| A routing scenario fails twice | `evidence/proof-routing.md` | To the owner (fix differently, or accept) |
| An override fails twice | `evidence/proof-overrides.md` | To the owner (fix differently, accept, or drop the skill) |
| A Meaningfy skill stops firing with the externals installed | stage 4 trigger runs | Sharpen our description with a probe, or narrow the external skill's bundle; the owner decides if neither works |
| The fork's head moves after the read | not detected automatically | Only the sync procedure (D-4) moves the pin; RISK-10 |

## Risks / Trade-offs

From the EPIC: **RISK-1** the orchestrator grows (mitigated by the budget and D-11), **RISK-2**
sixteen more descriptions (mitigated by D-3), **RISK-3** a large external skill outweighs a
one-line override (accepted; D-16 tests it), **RISK-4** the legal status of book summaries
(accepted), **RISK-5** overlap with `lean-skills` (closed by DEC-17).

- **RISK-6** The installer sends telemetry. Mitigated by `DO_NOT_TRACK=1` in every command; a
  non-POSIX shell that skips it sends the event, accepted.
- **RISK-7** An external description claims a Meaningfy prompt (`negotiation` names "contract
  terms", also `lawyer` work). Likelihood medium; impact medium. Mitigate: stage 4 trigger runs;
  placement keeps `negotiation` out of the legal role.
- **RISK-8** The read's cost. Closed: spent in stage 1.
- **RISK-9** The references reach 24 KB as the catalogue grows, and `orchestration_coverage` then
  blocks the next skill's pull request in any EPIC. Likelihood high over a year; impact medium.
  Mitigate: the install table lives in `assets/`; rows merged by goal; an exception is the owner's
  call.
- **RISK-10** What installs is not what was read. Mitigated by the pinned commit and the lint
  (D-4).
- **RISK-11** Many new conflicts. Closed for stage 1 (both rounds answered); a conflict found in
  2b goes to the owner (D-6).
- **RISK-12** "Not for everyone" (DEC-13) is weaker than it reads: `technical-documentation` is in
  `meaningfy-core`, and devops users get the consulting pair through `requires`. Accepted
  (planning Q2).
- **RISK-13** Vale arriving after this EPIC. Closed by D-32.
- **RISK-14** The wondel fork's `plugins/` copies diverge from the top-level folders. Likelihood
  low. Mitigate: only top-level folders are read and installed (D-4).
- **RISK-15** D is delayed, and 2b's pull request and stage 3 wait with it. Likelihood medium;
  impact medium (the drafts age). Mitigate: 2a and the drafts proceed (D-36); if D stalls, the
  owner may let 2b land without the I-1 profile mentions and add them in D's pull request.
- **RISK-16** A directly named external skill bypasses the overrides (D-48): "use <skill> to …"
  loads the external skill alone, and its advice wins over the Meaningfy preference in 11 of 12
  proof runs. It realises RISK-3 for direct use; routing questions are not affected. Likelihood
  high; impact medium (an answer that breaks a house rule, a draft only). Accepted until a
  follow-up EPIC adds a hook that injects the overrides when an external skill loads.
- **RISK-17** With the 24 external skills installed, three Meaningfy skills fire less often
  (`sales-qualification`, `cosmic-python`, `technical-writing`; D-50): the model answers without a
  skill more often. Measured with one run per query, so partly noise. Likelihood medium; impact
  medium (an answer without the house method). Accepted until the follow-up change sharpens the
  three descriptions.

## Open Questions

None left open. The owner answered the planning questions on 2026-11-15 and the re-plan round on
2026-12-05 (D-36 to D-39).
