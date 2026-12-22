# Seed: the method compared with arc42, 2026-12-22

Secondary input, kept as received; never groomed. The EPIC (`proposal.md`) is the primary truth.

**Produced by:** a read-only search subagent, on `develop` of 2026-12-22, against the needs listed
in `arc42-requirements.md`. **Checked by the lead:** only the record-table claims, against
`docs/development/architecture-records.md`. **Checked by the shaping session:** the lines marked
"verified" in the last section; nothing else. Two edits to the report as received: the path
prefixes are relative to the repository root, and the four gaps the EPIC takes are marked.

Status letters: P, present (a template, table or check exists); G, guidance only (prose, no
artefact or check); PL, only planned in an open change; N, none found.

Path prefixes: `SK/` is `skills/`; `T/` is `skills/project-setup/assets/templates/`; `IDX` is
`T/architecture/modules/architecture/pages/index.adoc`; `REC` is
`quality/architecture-records/records.yaml`; `OC/` is `openspec/changes/`.

## Three facts that qualify many rows

- **Record tables:** the schema has seven kinds, but the scaffold ships only `drivers.csv` and
  `decisions.csv` (`docs/development/architecture-records.md:30`). The index page includes only
  those two (`IDX:34`, `IDX:80`). Contracts, components, risks and rules can be recorded but are
  shown on no page.
- **Generic home for cross-cutting rules:** `rules.csv` (`XC-<n>`, `REC:177-182`, "A rule that holds
  across components") can hold one sentence on any section 8 topic. It has no topic column, prompt
  or prose page.
- **Infrastructure templates** (marked "infra repo") live in the infrastructure repositories, not in
  the scaffolded project.

## Sections 1 to 7

| Need | Status | Home | Evidence | Note |
|---|---|---|---|---|
| 1 Requirements overview | P | Requirements page; index page Scope table; use cases | `T/docs/modules/ROOT/pages/requirements/index.adoc:8`; `IDX:18-26` | PL: functional table replaced by a pointer (`OC/use-case-requirements/proposal.md`) |
| 1 Top 3 to 5 quality goals (**gap 4**) | G | Drivers checklist | `SK/architecture/references/business-requirements-to-architecture.md:52` "Drivers prioritised" | `drivers.csv` has no priority column and no top-N rule |
| 1 Stakeholder table (**gap 4**) | N at system level | Only a section inside each use case | `SK/architecture/assets/use-case-template-white.adoc:15` "Stakeholders and Interests" | No contact field; driver `source` names who said it |
| 2 Technical constraints | P | `drivers.csv` | `REC:128` "A quality, constraint or goal the design must meet" | No column separates constraints from quality goals |
| 2 Organisational and political constraints | G | Drivers question table; same `drivers.csv` | `SK/architecture/references/business-requirements-to-architecture.md:18` | "Political" is never named |
| 2 Conventions | P | `CONTRIBUTING.md`; import-linter | `T/project/CONTRIBUTING.md.tmpl:14`; `T/root/Makefile.tmpl:159` | Covers code conventions only |
| 3 Business context: partners | P | Index page, C4 level 1 diagram and table | `IDX:37`, `IDX:56` | Table has no inputs or outputs column |
| 3 Business inputs and outputs | G | Drivers question table | `SK/architecture/references/business-requirements-to-architecture.md:15` | Diagram labels only |
| 3 Technical context: channels, protocols | P, partial | Context diagram labels; `contracts.csv` | `IDX:49-51` "HTTPS/API"; `REC:149-158` | L1 checklist forbids protocols (`SK/architecture/references/diagram-checklists.md:12`), contradicting the template |
| 3 Mapping of domain I/O to channels | N | None | none | Blue use cases may name a contract, but no mapping table exists |
| 4 Strategy: overview of fundamental decisions | P | Index page Summary; Decisions table | `IDX:13-16` | A comment prompt, three to five sentences |
| 4 Technology choices | P | Container table prompt; ADRs | `IDX:65` | Comment only; no table skeleton |
| 4 Top-level decomposition | P | Index page Containers | `IDX:63` | Empty section with a prompt |
| 4 How quality goals are reached | P | `shapes` relation, driver to decision | `REC:63-66`; `SK/architecture/references/architecture-index-page.md:17` | `check-records` checks ids, not completeness |
| 4 Organisational decisions | G | ADR in general | `SK/architecture/SKILL.md:64` | Not named as a kind |
| 5 Decomposition in levels | P | Index sections 5 and 6; `components.csv` | `IDX:63`, `IDX:68`; `REC:160-168` | L4 is guidance only (`SK/architecture/SKILL.md:49`) |
| 5 Black box: purpose, code location | P | `components.csv` | `REC:76-81` | Purpose is one title sentence |
| 5 Black box: interfaces | P, partial | `contracts.csv` | `REC:149-151` | No relation from component to contract |
| 5 Black box: quality attributes, fulfilled requirements | N | None | `REC:160-168` has only `package`, `depends_on` | No relation from component to driver or use case |
| 5 Black box: open issues | N per block | Whole-page line only | `IDX:83` "Open questions: none" | Not per block |
| 5 White box | P | Component view prompt; layer checks | `IDX:70`; `T/root/Makefile.tmpl:159` | PL: `.importlinter` generated from components (`OC/generated-views/proposal.md`) |
| 6 Important scenarios | P | Index page Key flows; use cases | `IDX:72-74` | Prompt only, no example diagram |
| 6 Error and exception scenarios | P | Key flows; use case Extensions and Minimal Guarantees | `IDX:74`; `use-case-template-white.adoc:42,61` | Sequence checklist requires a failure path |
| 6 Start-up and shut-down | N | None as a runtime view | none | Only compose health and `depends_on`, `T/infra/compose.yaml.tmpl:50` |
| 7 Deployment view (**gap 1**) | G | `architecture` step 7 | `SK/architecture/SKILL.md:56-57` "the deployment view places the containers" | No index section, diagram checklist or record kind |
| 7 Infrastructure | P | Local compose; stack README (infra repo) | `T/infra/compose.yaml.tmpl:44`; `SK/stack-operations/assets/templates/stack/README.md:7-9` | The project itself describes only the local stack |
| 7 Environments | G | `infrastructure-operations` | `SK/infrastructure-operations/references/environments.md:8` | No environments table |
| 7 Mapping blocks to infrastructure (**gap 1**) | P, infra repo | Stack README Services table | `SK/stack-operations/assets/templates/stack/README.md:9` "Service \| Image \| Reached at \| Data" | Maps services, not `C-<n>` components |

## Section 8: cross-cutting concepts

| Topic | Status | Home | Evidence | Note |
|---|---|---|---|---|
| Domain terminology | P | `model/schema.yaml` | `SK/project-setup/scripts/scaffold.sh:476-496`; `SK/conceptual-modelling/SKILL.md:92` | Products only, not Script tier |
| Domain processes | G | BPMN checklist | `SK/architecture/references/diagram-checklists.md:70` | No page, file or record kind |
| Domain (data) models | P | `model/`, LinkML seed | `scaffold.sh:475` | PL: move to `architecture/model/` |
| Architecture patterns | P | Layers; import-linter | `SK/cosmic-python/SKILL.md:50`; `SK/assurance-profile/assets/tiers.tsv:9` | Enforced at Standard and Critical |
| Design and coding patterns | P | Code catalogue; Ruff, Semgrep | `SK/cosmic-python/references/principles-and-anti-patterns.md:18` | Strongest-covered topic |
| Authentication and authorisation, application (**gap 3**) | N | Fragments only | `SK/architecture/references/architecture-index-page.md:42` "with which access check"; `SK/project-setup/assets/settings/config_resolver.py:48` | No design guidance or artefact |
| Access (infrastructure) | P, infra repo | Access rules; offboarding checklist | `SK/infrastructure-security/references/access.md:11-14` | People's access, not application users |
| Information security | P | `SECURITY.md`; `security` review lens | `T/root/SECURITY.md.tmpl:3`; `SK/meaningfy-code-review/SKILL.md:73` "OWASP top 10" | No security concept page |
| Safety (harm to people) | N | None | none | "Security and safety" lens lists security matters only |
| Security-standards compliance | G | Drivers question; GDPR incident clock | `business-requirements-to-architecture.md:16`; `SK/service-reliability/references/incident-response.md:25` | ISO 27001 and NIS2 never named |
| Threat analysis (**gap 3**) | N | None | "threat" has no match in the named skills | Security lens reviews code, not design |
| Build | P | Makefile; Dockerfile | `T/root/Makefile.tmpl:108`; `T/infra/docker/Dockerfile.tmpl:65` | |
| Test | P | Test tiers, coverage, testing page | `Makefile.tmpl:170`; `T/docs/modules/ROOT/pages/develop/testing.adoc` | PL: mutation, Critical only |
| Deployment and release | P for release, stub for deployment | `release.yml` (library); deploy stub; release skill | `T/ci/deploy.yaml.stub.tmpl:1`; `SK/meaningfy-release/SKILL.md:58` | Deploy waits for DevOps ratification |
| Configuration | P | `.env.example`; reference table; resolver | `T/infra/env.example:6`; `T/docs/modules/ROOT/pages/reference/index.adoc:37` | |
| Software evolution | P | `CHANGELOG.md`; deprecation rule; `supersedes` | `SK/meaningfy-release/SKILL.md:108`; `REC:72` | No evolution or roadmap section in architecture |
| Provisioning and setup | P | `INSTALL.md`; VM templates (infra repo) | `T/project/INSTALL.md.tmpl:6`; `SK/infrastructure-operations/SKILL.md:84` | |
| High availability | G | Drivers question; availability target | `business-requirements-to-architecture.md:14`; `SK/service-reliability/references/monitoring-standard.md:20` | No design pattern |
| Disaster recovery | P, infra repo | Backup decision block; backup role | `SK/stack-operations/assets/templates/stack/README.md:23-29` | Full exercises excluded |
| Clustering and scaling | G | Drivers question only | `business-requirements-to-architecture.md:12` | Clustering: none found |
| Observability and monitoring | P, infra repo | Monitoring standard; alert template | `SK/service-reliability/references/monitoring-standard.md:10` | Project has only a health probe and OTEL variables |
| Logging and tracing | G | `cosmic-python` Observability | `SK/cosmic-python/SKILL.md:97-99`; `T/infra/env.example:49` | Distributed tracing is "Not now" |
| Persistence: CRUD | G | Repository adapters | `SK/cosmic-python/SKILL.md:27,59` | No concept page |
| Persistence: schema evolution | G | Expand, then contract; monotonic versions | `SK/stack-operations/references/upgrades-with-data.md:30-32`; `SK/architecture/SKILL.md:76` | No migration tool scaffolded |
| Persistence: read/write optimisation | N | Neo4j index generation only | `SK/linkml-engineering/references/generation-and-templates.md:85-86` | No CQRS, caching or indexing guidance |
| UI: user experience, ergonomics | G | Optional UX review lens | `SK/meaningfy-code-review/SKILL.md:61` | PL: prototype and screen records (`OC/product-discovery/proposal.md`) |
| UI: accessibility | P | Accessibility check, UI-8 | `SK/ui-testing/SKILL.md:50`; `T/ui/e2e-conftest.py.tmpl:34` | When a UI tool is chosen |
| UI: internationalisation and localisation | N | None | no match | Not planned either |
| Process control | G | Activity and BPMN checklists | `diagram-checklists.md:65-68` | Services orchestrate |
| Plausibility checks and validation | P | Strict models; INV- table; boundary rule | `principles-and-anti-patterns.md:23,31` | Code contracts are blocking at Critical only |
| Integration and communication | P | `contracts.csv`; contract-first workflow | `REC:149`; `SK/architecture/SKILL.md:45` | `make openapi` is documented but not in `Makefile.tmpl` |
| Exception and error handling | P | Exceptions rule and check; PLAN error matrix | `principles-and-anti-patterns.md:27` | Error matrix is per change, not system-wide |
| Parallel processing | G | Sequence checklist | `diagram-checklists.md:61` | No concurrency or locking design rule |
| Business rules | P | Use case section; model invariants | `use-case-template-white.adoc:73`; `SK/linkml-engineering/references/authoring-mechanics.md:96` | |
| Reporting | N | None | no relevant match | |
| Batch processing | G | Interview question; DAG package rule | `SK/project-setup/references/interview.md:13`; `SK/project-setup/references/architecture-guardrails.md:13` | Where code goes, not how to design it |

## Sections 9 to 12

| Need | Status | Home | Evidence | Note |
|---|---|---|---|---|
| 9 Recorded decisions | P | `decisions.csv`, ADR pages, `make check-records` | `REC:136-147`; `tiers.tsv:16` | Off at Script tier |
| 9 Rationale and alternatives | P | ADR template | `SK/architecture/assets/ADR_TEMPLATE.md:9` "Considered Options" | Scaffolded ADR-0001 has no options |
| 10 Quality list | P | `drivers.csv`; non-functional table | `REC:126-128`; `requirements/index.adoc:19` | Two homes; no quality tree or categories |
| 10 Measurable quality scenarios | P, partial | Driver `confirmation`; vague-quality rule | `REC:58-60`; `business-requirements-to-architecture.md:24` | No stimulus, response and measure form |
| 11 Risks (**gap 2**) | P | `risks.csv` | `REC:170-175` "A standing risk the design carries" | Not shipped; no likelihood, impact, priority or measure |
| 11 Risk measures (**gap 2**) | P per change only | PLAN Risks | the `design.md` template, "RISK-n: likelihood, impact, mitigation or acceptance" | Archived with the change |
| 11 Technical debt (**gap 2**) | N | None | "technical debt", "tech debt": no match | `make check-setup RUBRIC=1` rates scaffold gaps only |
| 12 Glossary: domain terms | P | The model's class descriptions | `SK/conceptual-modelling/references/terminology-management.md:3,37` | No glossary page |
| 12 Glossary: technical terms | N | None | same files | Libraries and documentation-only projects have no model |

## Needs with no home, as the subagent listed them

A system-level stakeholder table; the mapping of domain inputs and outputs to channels; per-block
quality attributes, fulfilled requirements and open issues; start-up and shut-down scenarios;
application authentication and authorisation; safety; threat analysis; read and write optimisation;
internationalisation and localisation; reporting; technical debt; a technical-term glossary. None of
the open changes `use-case-requirements`, `source-changes`, `generated-views` and
`product-discovery` plans a home for any of these.

## Inconsistencies the subagent found on the way

- The living spec says the model lives in `architecture/model/`, the scaffold still writes
  `model/`; `source-changes` DEC-9 plans the move.
- `T/quality/project_specs.py` exists; the subagent found no reference to it in `scaffold.sh` or
  `Makefile.tmpl` at the commit it read.

## Verified by the shaping session, 2026-12-22, at `7d75a703`

Read in the files, and found as the report says:

- `REC`: `Driver` carries `source` and `shapes` only; `Component` carries `package` and `depends_on`
  only; `Risk` and `CrossCuttingRule` add no slot to the eight common ones; `Contract` adds `file`.
- `IDX`: nine sections (Summary, Scope, Architecture drivers, Context, Containers, Components, Key
  flows, Decisions, References); two includes, `drivers.csv` and `decisions.csv`; no deployment,
  stakeholder or risk section; the context diagram labels its relations "HTTPS", "HTTPS/API", "TCP".
- `SK/architecture/SKILL.md`, step 7: "the deployment view places the containers" is the only
  deployment text; the Records rule names drivers and decisions.
- `SK/architecture/references/diagram-checklists.md`, ArchiMate L1: "No internal structure,
  technology, protocols, data objects".
- `SK/architecture/references/business-requirements-to-architecture.md`: the checklist ends with
  "An owner for each driver (who cares about it)" and "Drivers prioritised"; no column holds either.
- `SK/architecture/references/architecture-index-page.md`: the walkthrough asks "with which access
  check"; the answer has no cell.
- `SK/meaningfy-code-review/SKILL.md`: the `security` lens reviews code (secrets, injection, the
  OWASP top 10, validation at the boundary).
- `T/root/SECURITY.md.tmpl`: a vulnerability reporting policy; it holds no design fact.
- No file under `skills/` matches "threat" or "STRIDE"; none under `skills/`, `docs/` or `quality/`
  matches "technical debt".
- `T/quality/check_records.py`: `TABLES` maps seven files to seven classes; `RELATIONS` gives each
  relation slot one target class. `render_records.py` reads both maps.
- The fixture project `tests/fixtures/sample-project/` holds all seven tables; its `RK-1` row has a
  title and a confirmation, no priority and no measure.

One correction: the report's "`T/quality/project_specs.py` is not referenced" was read before
`use-case-requirements` stage work merged; not re-checked, and not used by the EPIC.

Not verified: every row the EPIC does not rely on (sections 2 to 6, 9, 10, 12 and the section 8
topics outside gap 3).
