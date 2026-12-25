# Business requirements to architectural drivers

A driver is a requirement that shapes the structure of the system. The drivers go to the index page's drivers table
(`architecture-index-page.md`), each with its source and the ADRs it shapes.

## Questions to ask

Ask only what no story file, planned or present record row, or message answers. What the person put
out of scope holds as they said it: never add a limit they did not state ("for the trial"), ask it
again or offer it as an option; what they postponed stays closed until then. Where it leaves a gap,
state the gap and ask how to fill it within the scope.

| Area | Ask | Driver it yields |
|---|---|---|
| Purpose and scope | What problem, for whom, which business goal? What is out of scope? | the L1 boundary |
| Users and scale | How many users, how much data, what throughput? | scalability, data volume |
| Performance | Latency SLA? How stale may data be? | latency, consistency model |
| Availability | Uptime SLA, acceptable downtime? | redundancy, deployment |
| Integration | Which external systems, in which direction? | communication patterns, contracts |
| Security and compliance | Data sensitivity, regulation, retention? | access boundaries, audit |
| Domain complexity | Key entities and relationships, master data? | abstraction levels, canonical ownership |
| Constraints | Existing systems, standards, skills, budget, organisation? | limits on the options |

## What is not a driver

- A technology choice ("use Spring Boot", "RESTful API").
- Infrastructure ("database in the cloud").
- A vague quality ("fast", "reliable", "secure"): state the SLA or the rule.
- A UI concern ("user-friendly").
- But "API used by 100K clients" is a scalability driver.

## Traceability

```
Business requirement → Driver → ADR → Specification
"Handle 10K concurrent users" → Scalability → async message queue → AsyncAPI: order-events
```

Record explicit non-drivers (choices left for later).

## Checklist before you design

- [ ] Business problem and goals documented
- [ ] Primary users and actors identified
- [ ] Core business functions listed
- [ ] Scalability drivers
- [ ] Performance drivers
- [ ] Reliability drivers
- [ ] Integration needs (protocols)
- [ ] Security and compliance requirements
- [ ] Domain complexity
- [ ] Drivers separated from implementation details
- [ ] An owner for each driver (`owned_by`, a `stakeholders.csv` row)
- [ ] Drivers prioritised (`priority`)
