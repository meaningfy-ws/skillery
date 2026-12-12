# Engine comparison: workflow engines for agent sessions

**Secondary input, never groomed.** Seed of the stage 1 comparison, written 2026-12-11 by the
shaper from light reads (README or architecture pages, search summaries). It is NOT the stage's
deliverable: the stage's first task completes it (read the code and specs, not only the pages) and
ends in a DEC: harden ours, or replace it with a named engine. Confidence is marked per row.

## What ours is (read from `docs/environment/navigator.md`, `docs/development/mods.md`, `mods/navigator`)

- An "engine modules" mod (`hooks.json` names `modules`, `register.tsx`), about 7,800 lines of
  TypeScript with tests in `mods/navigator/lib`. Events become signals; a reducer (`lib/state.ts`)
  derives state; gates are file globs or skills run; 11 workflow files describe phases; strict mode
  has four checks (commit, archive, spawn, reminder). Plan and process drift, plan hash, hygiene and
  attribution live in `lib/`.
- State is derived from events, git, files and the transcript, not written by the model.
- **Loose is the default; strict is opt-in** by a repository's own workflow file (`"mode": "strict"`)
  or a per-session command. The refusal text names every way out, including `/navigator mode loose`.
- **A broken strict rule fails open** (mods.md, "Adding a strict rule", step 3: a throw falls through
  to `next(e)`, "a broken rule allows", DD-11).
- Where it runs: Claude Code with the engine modules feature (CLI and desktop). That it runs inside
  the owner's Orca client is **not verified** (the owner "senses" it follows the workflow; the
  likelier carrier today is the skill text). The first stage task is a check, see Hardening 0.

## The engines read

| Engine | State and transitions | Enforcement | Anti-bypass | Per-phase tool limits | Reuse / maturity |
|---|---|---|---|---|---|
| **bergant-workflow** ([repo](https://github.com/UnBergant/bergant-workflow)) | `.lifecycle-state.json` at the project root, model-written; ten ordered steps | `Stop` hook walks the steps and blocks if a later step started before an earlier one finished; `SessionStart(compact)` re-injects state | Hook fixes which steps are gates (a run cannot demote its own); a missing step counts as unfinished; a user gate clears only by the user's `complete <step>` command; the page admits the model-written state can be falsified and deleting it ends enforcement, and says CI and review are the real boundary | None, except an opt-in compact gate blocking Agent, Task, Edit, Write | Plugin; "nothing framework-specific" claimed; needs `bash` and `jq`. 5 stars, 46 commits, no releases, MIT, CI on three OS. Early. (High confidence) |
| **Correctless** ([site](https://joshft.github.io/correctless)) | Linear pipeline `/cspec` to `/creview` to `/ctdd` (RED, GREEN, QA) to `/cverify` to `/cdocs` | 8 hooks "gate every file operation" | Not described on the page; a different agent per phase (test writer is not the implementer) | Yes: only tests may be written in RED, no writes in QA | 29 skills, 8 hooks, 3 intensity levels. State location, going back and fail-closed not described. (Low confidence: marketing page only) |
| **Exarchos** (`lvlup-sw.github.io/exarchos`) | Hierarchical state machine, guards and a pure transition function (per the lead's description) | Not verified | Not verified | Not verified | The architecture page returned 404 and the site root 404; **unread**. Needs another route (repository) in the stage task |
| **Contentful skill-kit** ([repo](https://github.com/contentful/skill-kit)) | Typed steps: prompt, schema, explicit `next` (fixed, `when` branches or a function); state rebuilt from history on each call | The CLI picks the next step; the response is validated against a schema before `action`, `save` or `next` run | Not a hook engine; the agent sees one step at a time | Not a feature (the step shows the agent only its step) | `maxVisits` bounds loops; compile-time checks of reachable steps; 71 stars, 626 commits, no releases, MIT, TypeScript. SPEC.md unread. (Medium) |
| **forge-editor workflow-state patterns** (chkim-su, via a mirror) | State files created per phase | PreToolUse checks the files; PostToolUse writes them | Secondhand only; a sibling, inertia-forge (separate project), blocks escape commands and direct writes to its state folder from PreToolUse(Bash) and refuses `Stop` while gates stay open | Secondhand | No primary repository found (search only). A name collision: `caseyrtalbot/forge` is a different plugin (state in `.forge/forge-state.json`, edits blocked in discovery, design and planning). (Low confidence) |
| **pi-workflows** ([harms-haus](https://github.com/harms-haus/pi-workflows)) | Named multi-phase workflows, deterministic phases | A phase's `tools.whitelist` or `tools.blacklist` (never both, validated) | A blocked call returns a reason to the agent; no tools field means all allowed | **Yes, per phase, whitelist or blacklist** | Status unverified (README and config reference only). Other pi packages gate writes in a design phase |

## Headline findings

1. **No engine read is clearly more mature than ours.** The closest in design, bergant-workflow, is
   a state file plus three shell hooks with no releases; Contentful's is a different kind (a runner,
   not a guard). Ours has the largest test base and more kinds of gate (files, skills run, plan hash,
   drift). So the prior stands: harden ours. (Medium confidence: Exarchos and Correctless unread.)
2. **We lack what several others have**, each a hardening candidate:
   - **Per-phase tool limits** (pi-workflows, Correctless): a phase says which tools or writes are
     denied, with a reason returned to the agent.
   - **A guard on the way out**: a `Stop` hook that refuses to stop while a gate is open
     (bergant-workflow, inertia-forge).
   - **User-only gate clearing**: a gate clears by the person's command, never by the model
     (bergant-workflow). Ours lets the model be told `/navigator mode loose` in the refusal text.
   - **Anti-bypass of the state itself**: a PreToolUse(Bash and Edit) check that refuses writes to
     the engine's own state and workflow files (inertia-forge pattern); today the workflow file that
     sets strict mode is an ordinary repository file the model may edit.
   - **Fail closed**: a broken rule denies (ours allows, DD-11), with an explicit, logged escape for
     a broken engine.
   - **Bounded loops and validated transitions** (Contentful `maxVisits`, schema-checked step
     output): ours has no cap on a phase revisited.
   - **Re-inject state after compaction** (bergant-workflow `SessionStart(compact)`): to check
     against ours.
3. **State outside the model**: ours already derives state from events and files, a point in its
   favour; bergant-workflow concedes its model-written state can be falsified. Keep it so.
4. **Honest limit** shared by all: a hook engine is a guard rail, not a boundary; CI and review stay
   the boundary (bergant-workflow says so too).

## Hardening list (candidate, to confirm by the stage's first task)

0. Prove the engine's state and strict checks run in an Orca session (not only Claude Code desktop
   or CLI); if not, say what carries them there.
1. Strict is the default; opt-out as a logged, user-only act.
2. Fail closed on a broken strict rule, with a named escape.
3. Anti-bypass: refuse model writes to the workflow files and engine state; strip the opt-out
   command from the refusal text shown to the model (the person has it from the docs).
4. Per-phase tool limits in the workflow file (the inventory of stage 3 supplies the tool names).
5. A `Stop`-time check that a gate is not left open at a stage end.
6. A loop bound per phase.
7. Engine core free of skillery names (DEC-24), for later extraction.

## Open reads for the stage's first task

Exarchos (find the repository), Contentful SPEC.md, Correctless (repository, not the page),
forge-editor (the actual repository), and our own `lib/state.ts` and `register.tsx` to confirm each
"we lack" row above before it becomes a task. The DEC at the end of the stage records the result.
