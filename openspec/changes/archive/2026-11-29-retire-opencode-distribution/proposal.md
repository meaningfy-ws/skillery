<!-- Parents: rule P-0007 (docs/rules/), skillery-performance-improvement DEC-10, specs
     dual-cli-distribution and dual-cli-generation, AGENTS.md "Dropping those gates or that spec is
     a spine change: an EPIC". Seeds: inputs/seeds/owner-request.md. Q&A: inputs/qa.md. -->

# EPIC: Retire the opencode distribution until further notice

**Golden-thread parents:** rule `P-0007` (Claude Code first); `skillery-performance-improvement`
DEC-10 (opencode evolution dropped); specs `dual-cli-distribution` and `dual-cli-generation`, whose
gates `AGENTS.md` says only an EPIC may drop.

## Appetite

**LARGE.** Two durable specs merge into one and lose most of their requirements. The installer,
its node test and its CI job go. The generator, lint and inventory lose their opencode outputs and
fields. About 130 files are touched, most of them by deleting a sentence. No new capability.

## Why

Developing skills should be lighter and faster. P-0007 dropped opencode *parity* on 2026-11-22,
but every opencode gate still runs. `make bundles` renders an opencode catalogue, the lint wants
two opencode fields on every external dependency, CI runs a separate node job, and the authoring
docs still tell a writer to think about two CLIs. Nobody at Meaningfy installs on opencode, so
this cost buys nothing.

## Solution outline

1. **Retire, don't freeze.** Delete the opencode installer, plugin, agent map, generated catalogue,
   node test, `.opencode-version`, the opencode fields of `package.json` (DEC-7), the
   `opencode-installer` CI job and the `opencode-report` target. One short page, `docs/environment/opencode-retired.md`, says what was
   removed, why, and that the last release before this change (v3.24.0 at shaping time) is the
   point to revive from.
2. **Keep the cheap, neutral habits** that make skillery portable to any agent CLI and keep a
   revival cheap: `AGENTS.md` canonical with `CLAUDE.md` a pointer, strict-YAML frontmatter,
   CLI-agnostic skill bodies, one `VERSION` and one `bundles.yaml` manifest. Their gates stay.
3. **One neutral spec.** The surviving requirements of `dual-cli-distribution` and
   `dual-cli-generation` merge into one spec, `distribution`. Every opencode requirement is
   removed by delta. The PLAN sorts each of the 26 requirements into keep, rewrite or remove.
4. **Lighter tooling.** `make bundles` renders the Claude outputs only. `dependencies.yaml` drops
   `opencode_status` and `opencode_install`, and the lint and the inventory drop them too. The two
   vocabularies that Claude-side checks read from the agent map move into the generator: the agent
   `type:` values (`delegated`, `lead`, `scheduled`) and the model aliases (`opus`, `sonnet`,
   `haiku`).
5. **Lighter docs and rule.** `docs/environment/dual-cli/` is flattened: the Claude setup, the MCP
   setup and the external-dependency list move up to `docs/environment/`. The opencode pages,
   the mapping page and the body-agnosticism audit are deleted. `AGENTS.md`, `CLAUDE.md`, the
   development docs and the skills that mention opencode lose those sentences. P-0007 is
   superseded by a rule that says skillery targets Claude Code only.

**Success:** a skill author reads no opencode instruction, and `make bundles` and `make validate`
do no opencode work. The Claude install is unchanged.

**Proof** (signed off by the owner in round 2):

- **P1 — Claude outputs identical.** `.claude-plugin/marketplace.json` and `bundles/` are
  byte-identical before and after, except the version.
- **P2 — no opencode node work.** CI has no opencode job, and no test or make target runs opencode
  code. Node stays only for the Claude mods (`make mods`) and the spine gate (DEC-7).
- **P3 — no live opencode mention.** A lint fails on the word `opencode` outside an allow-list:
  the spine, past CHANGELOG entries, `opencode-retired.md` and the rules (exact pattern and list:
  design.md D-3).
- **P4 — neutral habits still bite.** The kept lints (strict YAML, the `AGENTS.md`/`CLAUDE.md`
  pointer, the agent `type:` vocabulary, the drift gate) still fail on a bad fixture.

## Key decisions

- **DEC-1**: Delete the opencode code, tests, CI job and generated catalogue. Revival starts from
  the last release that had them, which `opencode-retired.md` names. Reason: frozen code rots
  silently and still costs readers. Rejected: freezing in place, or an attic folder.
- **DEC-2**: Four neutral habits stay enforced: `AGENTS.md` canonical, strict-YAML frontmatter,
  CLI-agnostic skill bodies, and a single `VERSION` with a single manifest. Reason: they cost
  little, they help any agent loader, and they keep a revival cheap. Rejected: dropping the
  agnostic-body rule to write faster.
- **DEC-3**: Release the change as a MINOR version, with a CHANGELOG *Removed* entry that names the
  revival release. Reason: no Meaningfy user installs on opencode. Rejected: a MAJOR bump.
- **DEC-4**: Merge the surviving requirements of both dual-CLI specs into one spec, `distribution`,
  and remove the rest by delta. Reason: the specs keep describing the truth, under a name that
  fits it. Rejected: keeping both names with the opencode parts stripped (the names would
  mislead), or a "suspended" banner (the specs would stop describing the truth).
- **DEC-5**: Flatten `docs/environment/dual-cli/`. The Claude setup, the MCP setup and the
  external-dependency list move up to `docs/environment/`. The opencode setup, mapping and audit
  pages are deleted, and `opencode-retired.md` is added. Rejected: deleting the whole folder and
  leaving only a note.
- **DEC-6**: Supersede P-0007 with a rule that says: skillery targets Claude Code only, opencode is
  retired until further notice, the DEC-2 habits stay, and a revival is an EPIC from the named
  release. The rule is written through `rulebook`, never by hand. Rejected: retiring P-0007 with
  no replacing rule.
- **DEC-7** (re-shape, logged 2026-11-29 while deriving the PLAN): `package.json` and node stay.
  `make mods` runs `node --test` and `tsc`, and `typescript` and `@types/node` are devDependencies
  in `package.json`. The Claude mods need them. So DEC-1 does not delete `package.json`: it strips
  the opencode fields (`main`, `bin`, `files`, `test:opencode-installer`, the description). P2 is
  restated as "no opencode node work". The bet holds; only one fact about it was wrong. Rejected:
  moving the mods off node, which is outside this EPIC.

## Risks

- **RISK-1 — the Claude install regresses.** `gen.py` builds the Claude outputs and the opencode
  catalogue together, so removing shared code can change `marketplace.json` or `bundles/`.
  Likelihood medium, impact high: every installer breaks. Mitigation: P1, checked by a
  before-and-after diff at every stage that touches the generator.
- **Accepted, not mitigated** (the owner did not pick them in round 1):
  - Someone still installs on opencode. They pin the release that `opencode-retired.md` names.
  - A revival gets more expensive as Claude-only drift builds up. The revival is a future EPIC.
  - `vault-setup` users on opencode lose their permission templates. The templates are still in
    the revival release.

## Rabbit-holes

- **`gen.py`.** Remove the catalogue and agent-map paths only. No refactor of the Claude rendering
  (RISK-1).
- **`package.json`.** It stays for the mods (DEC-7). Strip only the opencode fields. Its version
  sync and its place in the CI drift list stay.
- **The P3 allow-list.** Keep it short and in one place in the lint. Do not turn it into a general
  word-ban mechanism.
- **`hooks.yaml`.** Its per-CLI projection intents lose their opencode side. The hook mechanism
  itself is not redesigned.
- **Skill mentions.** Delete or neutralise each opencode sentence. Do not rewrite a skill to use
  Claude-only features, because that breaks DEC-2.
- **Order.** The lint and generator changes come before the doc sweep, so P3 can be switched on
  last against a clean tree.

## No-gos

- No change to the Claude install outputs other than the version (P1).
- No opencode shim, compatibility layer or "suspended" code path.
- No editing of `openspec/changes/archive/`, past CHANGELOG entries, or the release tags and
  history of the `releases` branch.
- No rewriting of skills to rely on Claude-only features. That is a separate decision, not part of
  this retirement.
- No MAJOR version bump (DEC-3).
- No change to other repositories. Projects that `project-setup` scaffolded keep their files until
  their own next modernisation.

---

## What Changes

- Delete `tools/skillery-opencode.mjs`, `tools/opencode-bundle-lib.mjs`, `tools/opencode-plugin.mjs`,
  `tools/opencode-agent-map.json`, `tools/opencode-catalogue.json`, `tools/opencode_gen/`,
  `.opencode-version`, `tests/opencode-bundle-installer.test.mjs`, and the `vault-setup` opencode
  permission assets and their reference page. Strip the opencode fields from `package.json`
  (DEC-7).
- `.github/workflows/validate.yml`: drop the `opencode-installer` job, and drop the catalogue from
  the drift diff. Fix the `releases.yml` comment.
- `Makefile`: drop `opencode-report`. `make bundles` renders only the Claude outputs and the schema
  copy.
- `tools/bundle_gen/gen.py`, `tools/repo_lint/lint.py`, `tools/skill_inventory.py` and their tests
  drop the opencode outputs, fields and tables. The lint gains the agent `type:` vocabulary and
  the P3 check.
- `dependencies.yaml`: drop `opencode_status` and `opencode_install`.
- Specs: add `distribution`. **REMOVED**: `dual-cli-distribution` and `dual-cli-generation` (their
  surviving requirements move into `distribution`). Strip the opencode mentions from
  `rules-first-routing`.
- Docs: flatten `docs/environment/dual-cli/` and add `docs/environment/opencode-retired.md`. Edit
  `AGENTS.md`, `CLAUDE.md`, `README.md`, `docs/development/*`, `docs/environment/setup.md`,
  `docs/environment/vault-assistant.md` and `hooks.yaml`.
- Skills: remove the opencode sentences from `vault-setup`, `guardrails`, `project-setup`
  (including the `AGENTS.md` template), `rulebook`, `rule-steward`, `skillery-feedback`,
  `test-strategy` and `epic-delivery`.
- Rule: P-0007 is superseded (DEC-6). CHANGELOG: a *Removed* entry (DEC-3).
- **BREAKING for opencode users only.** `skillery-opencode` and the opencode plugin are gone.

## Capabilities

### New Capabilities

- `distribution`: how skillery is versioned, generated, gated and installed (Claude Code, from the
  `releases` branch), and the CLI-neutral authoring habits it keeps (DEC-2).

### Modified Capabilities

- `dual-cli-distribution`: removed. Its surviving requirements move to `distribution`.
- `dual-cli-generation`: removed. Its surviving requirements move to `distribution`.
- `rules-first-routing`: the opencode wording is removed; no requirement changes meaning.

## Impact

The gates (`make validate`, CI) and the authoring path (docs and lint) get lighter. Claude users
see nothing: P1 holds the Claude outputs fixed. opencode users, of whom none are known, must pin
the revival release. Downstream repositories are untouched.
