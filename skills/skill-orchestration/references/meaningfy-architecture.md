# Rows for meaningfy-architecture

| Goal | Meaningfy skill | External help: when and how | Preference that wins |
|---|---|---|---|
| Design a system or a solution: C4, notations, ADRs, contracts | `architecture`, `system-architect` | `designing-data-intensive-applications`: when data is replicated, cached, streamed or evolving, to name the source of truth, what a write guarantees and how retries stay safe; `release-it`: when the design must survive production, for time limits, isolation, bounded queues and honest health checks. Not for cutting a release | `cosmic-python` wins on structure inside a service |
| Model a complex business domain: contexts, entities, aggregates, invariants | `conceptual-modelling`, `conceptual-modeller` | `domain-driven-design`: to settle the vocabulary, draw context boundaries and keep invariants in the model. Not for simple CRUD | `cosmic-python` wins on folder names and layers; a generic repository base is allowed |
| Choose a persistence, transaction or remoting pattern | `architecture` | `patterns-of-enterprise-application-architecture`: on demand only, for one concrete decision. Never beside domain-driven-design as equal guidance | `cosmic-python` fixes the structure; domain-driven-design is the primary of the two |
| Author, generate and check a LinkML schema | `linkml-engineering`, `modelling-conventions` | | |
| Answer an exact question with an engine: conflicts, dead rules, a minimal fix | `formal-reasoning` | | |
| Place the classes of a model under the categories of an ontological framework | `concept-classification` | | |
| Decide where a fact lives, read back what an agent derived, test a new requirement for fit | `living-specification` | | |
