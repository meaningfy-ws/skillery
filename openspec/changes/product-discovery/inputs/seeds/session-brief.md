# Seed: the session brief (2026-12-21)

**Secondary input, never groomed.** The main session's brief to the planner, restated. The
technique came from a study of another project's agent setup (owner's, private, 2026-12-21); only
the technique in general terms is kept here.

## The technique, in general terms

A business user and an agent build a user interface together as live components in a browser: the
user says what each screen shows and does, the agent changes the code at once, and the user sees the
result. The data the screens show is mock data. The interface and experience decisions taken along
the way are kept as records, not lost in the chat.

## The lifecycle analysis the owner approved

The lifecycle from story to release is mostly owned already: `living-specification`,
`architecture`, `conceptual-modelling`, `linkml-engineering`, `epic-planning`, `epic-delivery`,
`spec-stewardship`, `meaningfy-release`. Missing is the business user's front end. The new skill
carries:

- **Brainstorm** with a non-technical business user: nothing is written until the user says go; then
  the story goes to a change's `inputs/`. It reuses `live-conversation`'s question rounds and
  read-back, and does not duplicate them.
- **Live UI prototype**, user-directed, the agent invents nothing: one React and TypeScript
  codebase; one interface per domain with two implementations, an in-memory mock adapter and a live
  HTTP adapter; the build picks one, so drift between mock and live fails compilation. The prototype
  is local and is thrown away or promoted. Template files live in the skill's assets.
- **UX decisions and components**: decisions recorded as architecture records, plus one record per
  screen citing use-case ids (suggested prefix `SC-`). Components may come from the shadcn MCP
  server, as an option tied to a stack reference; the stack choice (React, Vite, shadcn) lives in a
  reference file, not the skill body.
- **Mock data is the model's validated example instances**, converted to JSON; TypeScript types come
  from LinkML's `gen-typescript`. Whether that generator carries patterns and value bounds is
  unverified.
- **Exit step**: an approved prototype becomes a seed file in `openspec/changes/<id>/inputs/seeds/`.
- **Three TypeScript gates** for the prototype codebase.
- The source folder is `architecture/` at the repository root (use cases in
  `architecture/use-cases/`, model in `architecture/model/`).

## No-gos named by the brief

No new agent; no backend or full frontend delivery toolkit (the coding handover puts TypeScript out
of scope; this EPIC adds only the three gates for prototype code); no design system content; nothing
project-specific.
