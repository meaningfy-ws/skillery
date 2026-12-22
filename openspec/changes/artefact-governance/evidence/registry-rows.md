# The registry's first rows

For task 4.1. The phases of components, contracts, risks, rules, readers and the layer contract are the
owner's (OQ-2, `inputs/qa.md#round-2-answered-2026-12-22-brought-by-the-lead`). The lint spike (`evidence/spike.md#lint`) ran on an earlier form: 15 rows, other
`read_back` words, `records-graph` with a typed list of tables, `decision-pages` citing `integrity-guard`.
Once the file ships, it is the truth and this page is history.

## The rows

```csv
id,title,path,owner,phase,read_back,derived_from,command,checks,unchecked
architecture-page,The architecture page with its C4 views,architecture/modules/architecture/pages/index.adoc,architecture,architecting/c4,page,,,records,
drivers,Architecture drivers,architecture/modules/architecture/examples/drivers.csv,architecture,architecting/drivers,row,,,records,
use-cases,Use case catalogue,architecture/modules/architecture/examples/use-cases.csv,architecture,architecting/use-cases,row,,,records,
use-case-files,Use case files,architecture/use-cases/*/spec.md,architecture,architecting/use-cases,line,,,records specs,
decisions,Architecture decisions,architecture/modules/architecture/examples/decisions.csv,architecture,architecting/decide,row,,,records,
decision-pages,Decision pages,architecture/modules/architecture/pages/decisions/*.adoc,architecture,architecting/decide,row,,,records,
components,Components,architecture/modules/architecture/examples/components.csv,architecture,architecting/c4,row,,,records,
contracts,Interface contracts,architecture/modules/architecture/examples/contracts.csv,architecture,architecting/c4,row,,,records,
risks,Standing risks,architecture/modules/architecture/examples/risks.csv,architecture,architecting/decide,row,,,records,
rules,Cross-cutting rules,architecture/modules/architecture/examples/rules.csv,architecture,architecting/decide,row,,,records,
readers,People who may read a record back,architecture/readers.txt,architecture,architecting/drivers,pull-request,,,records,
layer-contract,Layer contract of the code,.importlinter,cosmic-python,architecting/decide,pull-request,,,layers integrity-guard,
model,Conceptual model,model/schema.yaml,conceptual-modelling,modelling/validate,expert,,,model,
model-files,Model files in other formats,model/generated/*,linkml-engineering,,,model,generate-models,model,
specs,Living specs of the use cases,openspec/specs/*/spec.md,spec-stewardship,,,use-case-files,specs-project,specs,
records-graph,Records as Turtle,build/architecture.ttl,architecture,,,tables,records-rdf,,Built on demand and never committed
```
