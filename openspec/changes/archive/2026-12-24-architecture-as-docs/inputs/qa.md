# Intake and question round

Secondary input, never deleted.

**Read:** the seed `seeds/owner-feedback-2026-12-23.md`; `analysis.md` and the files it cites; the released
`documentation-restructure` proposal; the specs `documentation-site`, `user-documentation`,
`catalogue-architecture`, `catalogue-model`, `catalogue-governance`.

fit: 4 · development · consulted: none (no drivers or decision records exist in this repository)

**Invariants and risks:** not yet asked; the PLAN's round asks them.

## Round 1, sent to the owner 2026-12-23, answered 2026-12-23

## Q: Should the architecture section be light (Markdown pages on today's site) or the full record format?
- Asked because: the architecture skill keeps records in tables checked by `make check-records` and publishes with Antora; skillery has neither.
- Recommendation: light now; the full format as a later EPIC if still wanted.
- Answer: "Yes, all six (recommended)" (owner, 2026-12-23)
- → DEC-1

## Q: To free devops from consulting, may `executive-communication` move to `meaningfy-core`, which changes its full name?
- Asked because: devops uses only its decision card; the move renames `meaningfy-consulting:executive-communication`.
- Recommendation: yes. The other way (move only the card) keeps names and splits the skill.
- Answer: "Yes, all six (recommended)" (owner, 2026-12-23)
- → DEC-2

## Q: Is devops on the technical side, and is one site with two labelled groups enough?
- Asked because: the feedback names "operations guys" among business users.
- Recommendation: yes to both. Technical: architecture, building, devops, navigator. Business: consulting, sales, legal, vault-assistant. Core: both.
- Answer: "Yes, all six (recommended)" (owner, 2026-12-23)
- → DEC-3

## Q: May the Future features page be deleted and its open items kept in `openspec/roadmap.yaml`?
- Asked because: it is out of date, and a lint rule depends on it. GitHub issues are the other home.
- Recommendation: yes, `roadmap.yaml`.
- Answer: "Yes, all six (recommended)" (owner, 2026-12-23)
- → DEC-4

## Q: May the nine engineering standards pages become one page that points to the skills, worked examples included in the deletion?
- Asked because: most restate the skills or recommend tools the skills replaced.
- Recommendation: yes; git history keeps the old pages.
- Answer: "Yes, all six (recommended)" (owner, 2026-12-23)
- → DEC-5

## Q: Should the glossary stay, moved under Bundles and out of the top menu?
- Asked because: the released documentation made it required reading from every bundle page.
- Recommendation: keep and move.
- Answer: "Yes, all six (recommended)" (owner, 2026-12-23)
- → DEC-6

## Re-shape, 2026-12-23

**Read:** the seed `seeds/owner-request-2026-12-23-upgrade.md`; `analysis-upgrade.md` and the files it
cites; `docs/development/upgrading-to-5.md`; `docs/bundles/meaningfy-building/architecture-records.md`;
the specs `architecture-records`, `living-specification`, `documentation-site`; the OpenSpec release
notes 1.16.1 to 2.4.2.

fit: 4 · development · consulted: none (no drivers or decision records exist in this repository)

The answer to round 1's first question (→ DEC-1) is superseded by round 2's second question.

## Round 2, sent to the owner 2026-12-23, answered 2026-12-23

## Q: Should the OpenSpec upgrade be its own EPIC that lands first, or sit inside this one?
- Asked because: together with the records and the site the work is HUGE, which the method splits.
- Recommendation: its own EPIC, first.
- Answer: "Inside architecture-as-docs" (owner, 2026-12-23)
- → DEC-9, DEC-10

## Q: How should skillery's architecture be published: records with a Markdown rendering, Antora for the architecture only, or the whole site on Antora?
- Asked because: the records spec publishes through Antora and the 5.1.0 site is MkDocs.
- Recommendation: records with a Markdown rendering on the MkDocs site.
- Answer: "Move the whole site to Antora" (owner, 2026-12-23)
- → DEC-1, DEC-11

## Q: How much of the 5.x project setup does skillery adopt beyond the architecture folder?
- Asked because: the upgrade guide also asks for a tier file, the Standard check list and `uv_build`.
- Recommendation: the architecture and its checks only.
- Answer: "Architecture and its checks (Recommended)" (owner, 2026-12-23)
- → DEC-15

## Q: Does the site reshape of 2026-12-23 (DEC-2 to DEC-8) stay in the merged EPIC?
- Asked because: the EPIC grows from LARGE to VERY LARGE.
- Recommendation: keep all, one EPIC.
- Answer: "Keep all, one EPIC (Recommended)" (owner, 2026-12-23)
- → DEC-2 to DEC-8 unchanged

## Round 3, sent to the owner 2026-12-23, answered 2026-12-23

## Q: How do the 103 Markdown pages convert to AsciiDoc?
- Asked because: the pages and every link to them move at once.
- Recommendation: a converter run once, a link-fix pass, a strict build.
- Answer: "Scripted, one pass (Recommended)" (owner, 2026-12-23)
- → DEC-12

## Q: What do the generators produce after the move?
- Asked because: they write Markdown pages today, each under a drift test.
- Recommendation: AsciiDoc directly.
- Answer: "AsciiDoc directly (Recommended)" (owner, 2026-12-23)
- → DEC-13

## Q: What happens to site versions and to today's addresses?
- Asked because: mike versions per release; Antora versions from git.
- Recommendation: Antora from the next release, 5.1.0 kept as it is, no redirects.
- Answer: "Antora from the next release (Recommended)" (owner, 2026-12-23)
- → DEC-14

## Q: Which facts must stay true during and after delivery?
- Asked because: the PLAN writes each as an invariant with a test.
- Answer: all four offered (owner, 2026-12-23): no spec meaning changes; `make validate` green per
  stage; scaffolded projects unaffected; one source per fact.
- → INV-1 to INV-4 in `design.md`

**Test scenarios:** the four cold-reader tasks of round 1 stand; the re-shape adds the checks in the
proposal's Success measure.

**Risks:** not asked in a round (three of four rounds used); the PLAN proposes them and the closing
round asks the owner to accept each.
