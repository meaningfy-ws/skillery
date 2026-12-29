# Owner seed, 2026-12-29

Secondary input, kept verbatim and never groomed. The EPIC (`proposal.md`) is the primary truth.

The owner's request, relayed by the coordinator of the session, verbatim:

> start a new epic to plan importing this result, and have a robust and reliable classification method and script, and way of colelctign data about past and future experiement per project (the data stay with the project and maybe langsmith experiemnts (setup per project) ). start a new epic shaping and brainstorming about implementing this in skilelry (perhaps we shall separate the architecture skills on hwo to write and organise the arhcitecture specs in a repo from modelling and ontology enginerring, and linkml skills (which is only a part of that archietcture but could be separate), or not, your call). I will rpovide you witha dditional ideas on classification algoithm

## What "this result" is (the coordinator's note, not the owner's words)

The classifier of the private repository `meaningfy-ws/vaultsmith-meaningfy-tenant`: the command
`classify`. It reads a LinkML model and asks a small model (Haiku) the questions of six foundational
frameworks about each class. The open change `t6-meaningfy-concepts` of that repository uses it today.

The counts the coordinator allowed in this public repository: on the Meaningfy model (70 classes) the
uncertain results per framework were gist 18, REA 42, DOLCE/D3 48, BFO 60 and UFO/OntoUML 62.

## Still to come

The owner announced more ideas on the classification algorithm. A first one arrived on 2026-12-29:
`algorithm-handout.md`, a proposal written in another session and passed on by the owner, copied
verbatim. It says of itself that it is untested and that the owner has not explicitly approved it.
The shape stays open: the answers to round 1 (`../qa.md`) are awaited.
