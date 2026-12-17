# Forward engineering: service description

Dec 15, 2026 @Eugeniu Costetchi

## What a forward engineer is

A forward engineer is a software engineer who works inside the client's team, on the client's real data and systems, until a working solution is in production. The industry name is forward deployed engineer (FDE).

The role was created at Palantir in the early 2010s. Its engineers were called "Delta", and until about 2016 Palantir had more of them than product engineers. Palantir summed up the difference as "one customer, many capabilities" for the forward engineer, against "one capability, many customers" for the product engineer ([Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers)).

The role sits between three familiar ones:

|  | Consultant | Solutions architect | Forward engineer |
| --- | --- | --- | --- |
| Main output | Recommendations, a report | A reference design, a demo | Working software in the client's environment |
| Writes code on client systems | Rarely | Rarely | Yes, daily |
| Time with the client | Short engagement | Pre-sales and onboarding | Weeks to months, often on site |
| Measured by | Advice accepted | Deal closed | The workflow running in production |

There are two kinds of forward engineer ([CIO, 7 August 2026](https://www.cio.com/article/4206312/there-are-two-completely-different-roles-called-fde.html)). The **product builder** finds out what to build and builds it, the original Palantir model. The **platform operator** configures and rolls out an existing product. Meaningfy's service is the first kind.

Meaningfy adds a second meaning. In model-driven engineering, *forward engineering* means generating working systems from a model, the opposite of reverse engineering. Meaningfy's forward engineers model the client's domain first, then build the agents, pipelines and checks from that model.

## Why a client wants one

AI pilots are cheap; getting one into a real workflow is not. The gap between AI spending and measurable return keeps growing, and 77% of organisations still lack a company-wide AI strategy ([CIO, 2 July 2026](https://www.cio.com/article/4192504/microsoft-and-amazon-devote-billions-of-dollars-to-thousands-of-fdes.html)). A forward engineer closes that gap from the inside: they learn the workflow, wire the AI to the client's data and systems, and stay until it runs.

The market has moved fast in 2026:

- Companies planning to hire forward engineers rose from 5–10% at the start of 2026 to 70% by the end of the second quarter ([TechCrunch, 30 July 2026](https://techcrunch.com/2026/07/30/forward-deployed-engineers-are-the-ai-industrys-latest-talent-obsession/)).
- Microsoft launched a $2.5 billion venture to place 6,000 experts with customers, and AWS a $1 billion forward engineering platform, in the same week; Anthropic and OpenAI run their own forward engineering teams ([CIO, 2 July 2026](https://www.cio.com/article/4192504/microsoft-and-amazon-devote-billions-of-dollars-to-thousands-of-fdes.html)).
- In Europe, Devoteam plans more than 300 forward engineers in 2026, and Deloitte, IBM and Fujitsu sell forward engineering as a service ([Paperjam](https://en.paperjam.lu/article/building-agents-of-change), [Deloitte](https://www.deloitte.com/us/en/services/consulting/services/forward-deployed-engineering.html)).

The people are scarce: one 2026 study counts about 2,000 engineers in the United States able to deliver real AI return, in total, not available ([TechCrunch](https://techcrunch.com/2026/07/30/forward-deployed-engineers-are-the-ai-industrys-latest-talent-obsession/)).

**Where the big offers leave a gap.** The large programmes are tied to one cloud or one model vendor, and analysts warn of lock-in; they are a poor fit for firms that want to stay cloud-neutral ([CIO](https://www.cio.com/article/4192504/microsoft-and-amazon-devote-billions-of-dollars-to-thousands-of-fdes.html)). They are sized for large enterprises. And when the engineer leaves, the knowledge often leaves too. A mid-sized, regulated organisation in Europe needs the opposite: vendor-neutral, sized to its team, and built so that it can be run and changed after the engineer has gone.

## Meaningfy forward engineering

Meaningfy places a forward engineer in the client's team to take one AI use case from idea to production in weeks, and leaves behind a system the client owns, understands and can change. The difference from other forward engineering offers is the model: Meaningfy models the client's domain and rules first, and builds everything from that model.

**What the client gets:**

- **A working workflow in production.** An agent, a pipeline or a check that runs on the client's own data and systems, not a demo.
- **The model behind it.** The client's vocabulary, rules and data structures as a precise, versioned model on open standards (LinkML, OWL, SHACL), from which schemas, validators and agent context are generated.
- **Traceability.** Every answer and action can be traced to the data and rule it came from, which matters under DORA, the AI Act and data protection law.
- **Vendor neutrality.** Any model provider, any cloud or on-premises; nothing ties the client to Meaningfy or to one AI vendor.
- **A team that can carry on.** The client's people work alongside the forward engineer and take over the system at handover.

**How an engagement runs:**

1. **Scope (week 1).** Pick one workflow with a measurable outcome. Agree the success measure and what is out of scope.
2. **Observe (weeks 1–2).** The AI watches the people who do the work today and learns from them. With their consent, it records how they work: screen and application activity, the documents and systems they touch, the decisions they make and why, plus event logs from the systems involved. It turns these into a draft of the process: steps, decisions, rules of thumb, exceptions and the data each step uses. The people who do the work then correct the draft, so the tacit knowledge they carry ends up written down.
3. **Model (weeks 2–3).** The confirmed process becomes the domain and rules model of that workflow; the questions the system must answer become tests.
4. **Build (weeks 3–8).** Build in the client's environment in short cycles, demonstrating working software every week. Each step is checked against the model and the tests.
5. **Run (from first release).** Put it in front of real users, measure against the success measure, fix what breaks. The AI keeps observing where people override it, and each override becomes a proposed change to the model.
6. **Hand over.** Documentation, runbooks and the model in the client's repository; the client's team runs it, with Meaningfy on call if wanted.

Each engagement is run with Meaningfy's own agent toolkit, so a small team delivers what would otherwise take a larger one, and every decision is recorded.

**Observation is the core of the method.** Most of how work is really done lives in people's heads and habits, not in procedure manuals. Watching the work captures it faster than interviews and more accurately than documents, and it gives the AI the examples it needs to do the same work. Observation runs only with the informed consent of the people observed, on the agreed workflow only, with personal data minimised, and, where required, with the works council or staff delegation involved.

## Packages

Three packages, each a fixed frame with a fixed price, so the client knows the cost before work starts. Prices are set from Meaningfy's rate card and are not shown here.

|  | Forward sprint | Forward build | Forward retainer |
| --- | --- | --- | --- |
| Purpose | Prove one use case on real data | Put one workflow into production | Keep improving and add use cases |
| Duration | 2 weeks | 8 to 12 weeks | Monthly, 3 months minimum |
| Team | 1 forward engineer | 1 forward engineer, plus a modeller part-time | 1 forward engineer, part-time |
| On site | 2 to 3 days | About 1 day a week | As agreed |
| Deliverables | Scoped use case, the observed process, first model, a working prototype on client data, a go or no-go with a build plan | System in production, domain model, tests, runbooks, handover | New use cases, model changes, monitoring, on-call support |
| Success measure | A decision backed by a running prototype | The agreed measure reached in production | Agreed per quarter |

The sprint is the natural entry point and works as Meaningfy's paid proof of value. Its fee can be credited against a build that starts within a set period.

## Who it fits, and its limits

**Good fit:** mid-sized organisations, often regulated (finance, accounting, biotech, public sector), with one workflow that is costly, repetitive and rule-heavy, that are past experimenting with AI and want it running, and that want to stay independent of any one cloud or AI vendor.

**Poor fit:** organisations still forming a basic AI strategy (a decision package comes first); requests for a large rollout across many departments at once (a systems integrator is the better partner, with Meaningfy modelling the domain); and work with no measurable outcome.

**Limits Meaningfy states up front:**

- One workflow per build. A second use case is a second build or part of a retainer.
- The client provides access to systems and data, and the time of the people who do the work, from the first week.
- Observation needs the consent of the people observed; where it cannot be given, the method falls back to interviews and system logs, and the build takes longer.

**Next steps for Meaningfy:**

- Add forward engineering to the offering catalogue in Odoo with the three packages.
- Set the package prices.
- Choose the first reference case: an existing client workflow suitable for a forward sprint.
- Build the observation kit: recording, consent form, process-draft template.
- Publish the service page and a launch campaign through the marketing bundle.

## Sources

- [Forward deployed engineers](https://newsletter.pragmaticengineer.com/p/forward-deployed-engineers), The Pragmatic Engineer
- [Forward deployed engineers are the AI industry's latest talent obsession](https://techcrunch.com/2026/07/30/forward-deployed-engineers-are-the-ai-industrys-latest-talent-obsession/), TechCrunch, 30 July 2026
- [Microsoft and Amazon devote billions of dollars to thousands of FDEs](https://www.cio.com/article/4192504/microsoft-and-amazon-devote-billions-of-dollars-to-thousands-of-fdes.html), CIO, 2 July 2026
- [There are two completely different roles called FDE](https://www.cio.com/article/4206312/there-are-two-completely-different-roles-called-fde.html), CIO, 7 August 2026
- [Building agents of change](https://en.paperjam.lu/article/building-agents-of-change), Paperjam (Devoteam)
- [Forward deployed engineering](https://www.deloitte.com/us/en/services/consulting/services/forward-deployed-engineering.html), Deloitte
