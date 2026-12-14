# Architecture: the matrix

Checks on C4 views, ADRs, diagrams and their traceability to requirements, with the V-model row for architecture.

| Question | Check | Technique owner | Tool | Moment | Decided by | Status |
|---|---|---|---|---|---|---|
| VAL | CHK-78 Architecture walkthrough and spike | `architecture` | walkthrough against use cases and drivers; `evidence/walkthrough.md` | shaping; before an ADR is accepted | the developer | exists |
| VAL | CHK-81 Requirements-to-architecture traceability | `architecture` | the traceability chain | architecture design | the developer | exists |
| VER | CHK-79 ADR Confirmation | `architecture` | the ADR's stated check, a tool or a reading | ADR accepted; every stage (`design` lens) | the verifier | exists |
| VER | CHK-80 Diagram checklists and diagram review | `architecture` | per-notation checklists, the diagram review order | diagram authoring and review | the verifier | exists |
| VER | CHK-81 Requirements-to-architecture traceability | `architecture` | the verify-and-trace step | architecture design | the verifier | exists |
| VER | CHK-82 Architecture conformance review (`design`) | `meaningfy-code-review` | `design` reviewer subagent | per stage, on the PR | the verifier | exists |
| VER | CHK-84 ADR best-practice review | `architecture` | the ADR rules | ADR authoring | the verifier | exists |
| VER | CHK-85 Diagram anti-pattern review | `architecture` | the seven smells | diagram review | the verifier | exists |
| ADQ | CHK-11 Gherkin quality checks and use-case traceability | `bdd-gherkin` | UC id on each scenario | design | the checker | exists |
| ADQ | CHK-83 Requirements-extraction checklist | `architecture` | the twelve-box checklist | architecture design, drivers phase | the checker | exists |
| ROB | Not surveyed: left the EPIC activity-test-profiles on 2026-12-03 with no recorded failure; reopen with an issue that records one | none yet | none yet | none yet | the developer | accepted |
| CLR | CHK-80 Diagram checklists and diagram review | `architecture` | per-notation checklists | diagram authoring and review | the cold reader | exists |
| CLR | CHK-83 Requirements-extraction checklist | `architecture` | the twelve-box checklist | architecture design, drivers phase | the cold reader | exists |
| CLR | CHK-84 ADR best-practice review | `architecture` | the ADR rules | ADR authoring | the cold reader | exists |
| RSK | CHK-78 Architecture walkthrough and spike | `architecture` | spikes for risky ADR assumptions | before an ADR is accepted | the adversary | exists |
