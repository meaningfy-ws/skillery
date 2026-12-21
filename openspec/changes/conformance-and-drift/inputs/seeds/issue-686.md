# Seed: GitHub issue #686 (secondary)

Secondary record, never groomed or deleted; `proposal.md` is the primary truth. Copied verbatim on
2026-12-21 from `gh issue view 686` (meaningfy-ws/skillery; opened 2026-12-17 by the owner; label
`bug`; state open; no comments). Merged into this EPIC by the owner's decision of 2026-12-21; what
was absorbed and what stays in the issue is in `inputs/qa.md`, *Merge of issue #686*.

## [defect] project-setup: OpenSpec version pinned in conflicting places

Kind: content · Where: Claude Code · Version: 4.2.1

What you asked: "update this repo setup, install the building and modelling plugins here and its dependencies" (a brownfield `project-setup` gap check of an existing spine repository)

What came out: four different OpenSpec versions, with no single source to follow:
- `docs/environment/setup.md`, `openspec/openspec-version.txt` and `project-setup` SKILL.md step 6: `1.4.1`
- `dependencies.yaml` (OpenSpec row): `pin: 'unpinned: installed from the source head'`
- the CLI installed from the source head: `2.4.1`
- the repository's own `check-spec` target: `1.13.2`

Moving `check-spec` to 2.4.1 then fails: 2.4.1 `validate --strict` treats "Requirement text is very long (>500 characters)" as a failure, and 37 of the repository's 43 specs and changes fail (246 requirements). The same items all pass on 1.13.2. Shortening the requirements was tried and changed their meaning; the repository instead accepts the existing long requirements in a baseline file and fails any new one.

What should have come out: a split between installing and checking.
- **Install:** `setup.md`, `setup-claude.md`, `dependencies.yaml` and `project-setup` say to install the latest OpenSpec, with no hard-coded version.
- **Check:** each repository pins the OpenSpec version its `check-spec` (strict validation) runs, and raises it deliberately in its own PR, so a new OpenSpec release never turns its CI red on its own. `project-setup` scaffolds that pin.
- **Upgrade notes:** one note per major OpenSpec version listing what breaks. For 2.x: strict validation rejects requirement text over 500 characters (shorten, or accept the existing ones in a baseline and fail new ones), and `openspec update` replaces `.claude/commands/opsx/*` with skills under `.agents/skills/`, linked from `.claude/skills/`.

Anything else: `setup-claude.md` Step 6 still describes registering `/opsx:*` commands.
