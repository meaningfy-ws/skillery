# Seed: the owner's request (2026-12-21)

**Secondary input, never groomed.** Condensed from the owner's words by the main session, which
passed it to the planner verbatim as below.

## The request

"Propose a complete SDLC where the business user provides the requirements specification, has a
brainstorming phase and prototypes the UI. After that we have skills and processes that assist the
user or automatically take those requirements through the breakdown into EPICs, the shaping of those
EPICs, the planning of those EPICs (whenever possible; sometimes planning must wait for some
implementations), then implement and integrate. All this must be done in a maximally automated way,
and the architecture must be maintained as documentation and documentation as architecture. I think
the idea of prototyping skills as React live components, the UI/UX components and decisions, and the
LinkML models and mock data as LinkML instance data is quite a good idea."

## The four decisions the owner approved (2026-12-21)

1. One new skill, `product-discovery`, with its EPIC, and no new agent: the main session runs it and
   the existing UX designer role loads it.
2. A rule: a shaped EPIC whose `starts_after` is not archived carries no PLAN. (Written by another
   session; this EPIC obeys it and carries no PLAN now.)
3. The wider RDF query set goes to `generated-views`.
4. Three TypeScript gates for prototype code, inside `product-discovery`: strict type check, lint,
   Playwright. Kept to those three.
