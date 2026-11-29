<!-- Secondary input: the shaping Q&A record. Never deleted or groomed. -->

# Q&A: retire-opencode-distribution (2026-11-29)

## Round 1

| # | Question | Options offered | Answer | Becomes |
|---|---|---|---|---|
| 1 | How far does "retire" go for the installer code? | delete + revival tag (rec.); freeze in place; attic folder | Delete, tag to revive | DEC-1 |
| 2 | Which CLI-neutral habits stay enforced? (multi) | AGENTS.md canonical; strict YAML frontmatter; agnostic skill bodies; single VERSION + manifest | All four | DEC-2 |
| 3 | How does the release treat the removal? | MAJOR + note (rec.); MINOR, no one uses it | MINOR, no one uses it | DEC-3 |
| 4 | What could go wrong around it? (risk, multi) | someone still uses opencode; revival gets expensive; Claude install regresses; vault on opencode | Claude install regresses | RISK-1; the others are accepted (see proposal) |

Confirmed in round 2's preamble, no objection: appetite LARGE; drop `opencode_*` fields from
`dependencies.yaml` with their lint and inventory tables; delete `vault-setup`'s opencode assets;
archived changes and past CHANGELOG entries untouched; the agent `type:` vocabulary moves out of
`opencode-agent-map.json`.

## Round 2

| # | Question | Options offered | Answer | Becomes |
|---|---|---|---|---|
| 5 | What happens to the two dual-CLI specs? | merge into one neutral spec (rec.); keep names, strip; mark suspended | Merge into one neutral spec | DEC-4 |
| 6 | What happens to `docs/environment/dual-cli/`? | flatten, keep Claude pages (rec.); delete all but a note | Flatten, keep Claude pages | DEC-5 |
| 7 | What does P-0007 become? | supersede: Claude Code only (rec.); retire, no rule | Supersede: Claude Code only | DEC-6 |
| 8 | What must the EPIC prove? (multi) | Claude outputs identical; validate needs no node; no live opencode mention; neutral habits still bite | All four | Proof list in proposal |

## Re-shape (2026-11-29, while deriving the PLAN)

The owner said "go ahead, plan and get ready for implementation". The PLAN found that `make mods`
needs node, and that `typescript` comes from `package.json`. DEC-1 (delete `package.json`) and P2
(validate needs no node) were therefore wrong on one fact. Logged as DEC-7: `package.json` keeps its
mods role, and P2 becomes "no opencode node work". The bet is unchanged.
