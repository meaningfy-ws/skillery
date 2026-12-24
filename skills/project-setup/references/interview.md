# Interview

One grouped question call per group, in order. No silent assumptions. A `library` skips datastores, framework and `architecture/model/`; a `doc-only` runs Q2.2 and skips
groups 3 to 6.

| Group | Ask (recommended first) |
|---|---|
| 1 Identity | name; slug (kebab-case of the name); package (snake_case of the slug; one more per deployable unit, e.g. `<pkg>_dags`) |
| 1b Style | `development-style`'s questions; *Style* below |
| 2 Archetype | Q2.1 product, library or doc-only: no default, it gates every later group |
| 3 Assurance (product, library) | `assurance-profile`'s five questions (lighter: *Style*); the derived tier → `--assurance` |
| 4 Runtime | Python 3.12, 3.11, 3.13 |
| 5 Product | flavour service, pipeline or cli; FastAPI, Starlette, Flask; Airflow, Prefect, none; Typer, Click, argparse; model source LinkML, model2owl, other, never defaulted silently; UI tool: Playwright, Cypress, none |
| 6 Datastores (product) | MongoDB, PostgreSQL, Redis, Neo4j (with LinkML: `--neo4j`), none; external systems |
| 7 Pillars | docs yes (library: reference only); infra yes for service and pipeline; CI unless Script; deployable no (product only); tiers no, start single |
| 8 Governance | Apache-2.0; GitHub org; branch `develop` |

**Style.** Ask everyone, before any technical question; the data is in `development-style`'s
`assets/`.

- Propose the yes of lowest rank; only on the person's yes, pass `--style <name>`. With the
  proposal, list the chosen style's phases in order, each with its owner from `phases.tsv`, the
  planned ones marked.
- A lighter style gets only the `critical` assurance questions, whatever the archetype (doc-only
  and `--minimal` too); all no: no `--assurance`. A yes: propose `engineered`; staying lighter needs
  `--style <name>:<decision-id> --assurance critical` (doc-only and `--minimal` take no
  `--assurance`). Offer no later flag its tier refuses.
- `prototype-first`: a build asked before the fate decision is refused; ask for the decision.

**Q2.2, doc-only, mandatory.** Ask its purpose (knowledge base, doc site, ADR log, spec corpus,
glossary), the elements it needs (docs buckets, `openspec/`, a published site) and what "good"
means (which link, build and structure checks become its gates).

**Echo back** the resolved profile (every answer, the gate profile with the clarity gate marked
"human/agent, not CI", the pinned spine) and the file tree; how to echo is `live-conversation`'s.
