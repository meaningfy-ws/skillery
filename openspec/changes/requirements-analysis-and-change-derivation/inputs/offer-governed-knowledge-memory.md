# Meaningfy offer: governed knowledge memory

Dec 15, 2026 · @Eugeniu Costetchi

Draft package, internal. Built on the work in progress by Chuma (document memory and indexing) and Thomas (rules register in NocoDB).

## The offer

Meaningfy turns an organisation's shared drive into a governed knowledge memory that people and AI agents can both trust. Documents stay where they are, on Google Drive or SharePoint. Meaningfy adds a schema for what each document is, a deterministic checker that keeps the drive in order, an index that answers questions with sources, and a register of the rules the organisation's AI must follow. Every answer is traceable to a document, and every rule to its owner.

**For whom.** SMEs of 50 to 500 people that hold their knowledge in Drive or SharePoint, are starting to use AI assistants or agents on it, and must show what those assistants rely on: regulated finance and accounting firms (DORA), life-science companies, professional services. **Buyer:** the COO, the head of operations or the data and AI lead. **User:** every team that searches the drive, and the AI agents that work on it.

## The problem

A shared drive grows faster than anyone curates it. Versions multiply, the same document lives in three folders, and nobody knows which policy is current. Search returns files, not answers.

AI makes this worse before it makes it better. An assistant pointed at a messy drive answers confidently from an outdated draft, and nobody can show which document it used. The rules it should follow (what it may share, which source wins, what needs a human) live in people's heads or in prompts nobody owns. Under DORA and the AI Act, "the AI said so" is not an audit trail.

## What the client gets

Five components, each usable on its own, designed to work together.

| Component | What it does | Built from |
| --- | --- | --- |
| Document schema | Defines the kinds of document the organisation holds (policy, contract, procedure, meeting record, report), the properties each must carry (owner, status, validity, confidentiality) and how they relate | A LinkML model; the same model generates the validator, the templates and the ontology |
| Text sidecars | Extracts every Word, PDF and slide file into a searchable Markdown sidecar with the schema's properties, linked to the original | Docling-style extraction, incremental |
| Drive checker | A deterministic report of what is out of order: missing owner or status, duplicates, broken links, outdated versions, documents no one can classify | Meaningfy's linter, run on a schedule or on change |
| Knowledge index | Answers questions with the source documents named; vector search, metadata filters and a knowledge graph of the schema's entities | Cognee, indexed incrementally from the drive's change feed, opt-in per folder |
| Rules register | One place for the rules the organisation's AI must follow: governance rules, source precedence, sharing limits, house preferences; each rule with an id, an owner, a scope and a status | NocoDB, structured as Meaningfy's rule model; rules learnt from use are proposed and approved, never added silently |

The index and the rules register meet at answer time: an assistant recalls from the index, and the register tells it which sources it may use and what it must not do.

## How it works

The drive stays the single source of truth; everything Meaningfy adds is rebuilt from it.

1. **Change feed.** The Google Drive changes feed or a Microsoft Graph delta query lists what changed since the last run; the drive's own version history is the audit trail.
2. **Extract.** Each changed file gets its Markdown sidecar, with properties read from the file or proposed for a person to confirm.
3. **Check.** The drive checker validates the sidecars against the schema and reports what is out of order; nothing is moved or deleted without an owner's approval.
4. **Index.** Only folders the client opts in are indexed, incrementally, with a low-cost model for extraction.
5. **Answer under rules.** An assistant or agent recalls from the index, applies the rules register and names its sources; a rule it cannot satisfy becomes a question to a person.

The same set-up runs on a Git repository of Markdown (Meaningfy's own vault), where the commit diff replaces the change feed and the checker runs before each commit.

## Packages

Sold in Meaningfy's usual sequence: a fixed-price Proof of Value that ends in a decision, then a build, then a run.

| Package | Scope | Client gets | Ends with |
| --- | --- | --- | --- |
| Proof of Value | One department's folder, up to an agreed number of documents; schema for its main document kinds; first checker report; index and 20 test questions; first ten rules in the register | A measured picture of the drive's state and of answer quality with sources | A Decision Package: go, adjust or stop, with the build's scope and price |
| Build | The agreed folders; full schema; sidecars and change feed live; checker on a schedule; index in production; rules register with owners and an approval flow; one assistant connected | A governed knowledge memory in daily use | Acceptance against the test questions and the checker's targets |
| Run | Monthly checker report and grooming plan; schema and rules upkeep; re-indexing; quarterly answer-quality review | A drive that gets tidier over time instead of messier | Renewal or hand-over to the client's team |

**In scope:** the five components, connection of one assistant or agent, training of the owners who approve rules and grooming plans.

**Out of scope:** migrating the drive to another platform, rewriting the client's documents, building the client's own AI applications, records-management certification, and legal advice on what a rule should say.

## Why Meaningfy

Meaningfy's work since 2020 is making data consistent, traceable and explainable: ontologies, knowledge graphs, metadata and governance. This offer applies that to the documents an organisation already has, so its AI rests on a model of its knowledge rather than a pile of files. Meaningfy runs the same set-up on its own vault and rules, so the package is used daily before it is sold.

## Open points before it can be sold

- [ ] **Name.** Working title "governed knowledge memory"; to decide.
- [ ] **Prices** for the Proof of Value, the build and the run; set with `estimation` once Chuma's and Thomas's components are scoped.
- [ ] **Proof of Value limits:** the document count and the number of test questions.
- [ ] **Readiness.** Which components are production-ready today (Chuma: sidecars, index, change feed; Thomas: rules register in NocoDB) and which are still in development.
- [ ] **Hosting.** Client-hosted, Meaningfy-hosted in the EU, or both; Cognee and NocoDB both self-host.
- [ ] **First reference.** Meaningfy's own vault and rulebook as the case study; a first pilot client.
- [ ] **Opponent read.** Before it goes out, attack the offer from Meaningfy's side (margin, delivery risk) and from a buyer's side (value, objections).
