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
