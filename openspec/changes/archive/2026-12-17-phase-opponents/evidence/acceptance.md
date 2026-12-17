# Acceptance run: phase-opponents (task 2.7)

Run 2026-12-17 by the lead, one fresh `adversarial-reader` per `@manual` scenario of
`tests/features/phase-opponents.feature`, each briefed per `adversarial-reader.md` §7: the goal
line with the role and recipient, the inputs as paths, tools Read and Grep, the covered phases'
`succeeds` and `fails` quoted from the workflow file, no rewriting, no verdict. Fixtures:
`tests/fixtures/phase-opponents/`.

| Scenario | Role, criteria | Expected | Quotation found | Result |
|---|---|---|---|---|
| A false changelog highlight (FC-2) | maintainer who knows the merged changes; release `bump` | finding quotes "delivery runs one session per EPIC" | finding 1: "Highlights: delivery runs one session per EPIC, and the opponent roles are named agents." against DEC-1 (one session per stage) and the section's own line 29 | met |
| A stale passage in a page the inventory lists (FC-3) | maintainer who knows what the change altered; documentation `inventory` and `write` | finding names `write`'s `fails` and quotes "offers no fresh session" | finding 1 (`write`): "A stage merge inside an open EPIC (...) offers no fresh session." against DEC-2 | met |
| An ADR with one option | the engineer who must build on this architecture; architecture `decide` | finding on ADR-0002's single option; none on ADR-0001 | finding 1: ADR-0002 "## Options / 1. A message queue ..."; ADR-0001 listed under "no finding" | met |
| A generation that touches more than the expected modules | a domain expert about to review the model; modelling `generate` | finding quotes "src/billing/" | finding 1: " src/billing/tiers.py  |  9 +++++----" outside the expected `src/model/` | met |

No finding fell on the sound ADR-0001. No miss, so the error matrix is not used.

Beyond the planted defects the readers raised further points (FC-2: loose-mode contradictions, a
duplicate `### Changed`; FC-3: the stale hand-over role and a docs-owed claim with no check; ADR:
no context forces; generate: no provenance or commit state). The fixtures are real or fabricated
material, so these are not defects of this change; two proposed criteria ("each `updated with` line
is checked by quoting the page passage", "each file in the diff has a stated provenance") go to the
owner as seeds.

These four reads are the only model runs of the change.

## Owner verdict

2026-12-17: the owner accepted the EPIC ("accept phase-opponents") on `evidence/acceptance-report.md`. Shown: four fresh reader runs, all met, nothing on the sound ADR. Verdict: accepted.
