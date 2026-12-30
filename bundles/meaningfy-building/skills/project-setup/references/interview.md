# Interview

One grouped question call per group, in order. No silent assumptions. A `library` skips datastores, framework and `architecture/model/`; a `doc-only` runs Q2.2 and skips
groups 3 to 6.

| Group | Ask (recommended first) |
|---|---|
| 1 Identity | name; slug (kebab-case of the name); package (snake_case of the slug; one more per deployable unit, e.g. `<pkg>_dags`) |
| 1b Style | *Style* below |
| 2 Archetype | Q2.1 product, library or doc-only: no default, it gates every later group |
| 3 Assurance (product, library) | `assurance-profile`'s five questions (lighter: *Style*); the derived tier → `--assurance` |
| 4 Runtime | Python 3.12, 3.11, 3.13 |
| 5 Product | flavour service, pipeline or cli; FastAPI, Starlette, Flask; Airflow, Prefect, none; Typer, Click, argparse; model source LinkML, model2owl, other, never defaulted silently; UI tool: Playwright, Cypress, none |
| 6 Datastores (product) | MongoDB, PostgreSQL, Redis, Neo4j (with LinkML: `--neo4j`), none; external systems |
| 7 Pillars | docs yes (library: reference only); infra yes for service and pipeline (library, doc-only: only with `--infra`); CI unless Script; deployable no (product only); tiers no, start single |
| 8 Governance | Apache-2.0; GitHub org; repository private, or public → `--public`; branch `develop`; mail address for conduct reports, no default → `--conduct-contact` |

**Style.** Ask everyone, before any technical question; the data is in `development-style`'s
`assets/`.

- Propose the yes of lowest rank; pass `--style <name>` only on the person's yes. With it, list the
  chosen style's phases in order, each with its owner (`phases.tsv`), planned ones marked.
- A lighter style gets only the `critical` assurance questions, whatever the archetype; all no: no
  `--assurance`. A yes: propose `engineered`; lighter needs `--style <name>:<decision-id>`,
  with `--assurance critical` where taken. Offer no later flag its tier refuses.

**Q2.2, doc-only, mandatory.** Ask its purpose (knowledge base, doc site, ADR log, spec corpus,
glossary), the elements it needs (docs buckets, `openspec/`, a published site) and what "good"
means (which link, build and structure checks become its gates).

**Echo back** the resolved profile (every answer, the gate profile with the clarity gate marked
"human/agent, not CI", the pinned spine) and the file tree; how to echo is `live-conversation`'s.
