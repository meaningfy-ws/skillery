---
name: platform-realisation
description: 'Use to set up, build or operate Appsmith, NocoDB or n8n with their state kept in git: "capture my page edits", "load it to live", "recreate the instances", an n8n workflow prototype. Not for the style (development-style), story and screens (product-discovery) or UI tests (ui-testing).'
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: methodology
  stage: shape
  maturity: experimental
---

# Platform realisation

Unguided, an agent changes a platform that git does not hold: the next load erases hand edits,
secrets reach the repository, and nobody can recreate the application. Git holds the latest
captured state, and every change goes through the tool.

## Quick Start

"I fixed the form on screen, now add a field." `drift` exits 1: capture, show the difference,
commit. Then edit `platform/nocodb/schema.json`, commit, load into `test`, commit what the load
captured, let the person look, and load to `main` only on their yes.

## The tool and the platforms

[`cli.py`](scripts/platform_state/cli.py) has `capture`, `drift`, `load` and `demo`. Run it from the
repository's root: `python3 <this skill's folder>/scripts/platform_state/cli.py <command> --target <name>`.
A refusal prints what to do next.

Read [`references/appsmith.md`](references/appsmith.md) when a target has Appsmith: it adds its mechanism, hand steps and proven file changes.

Read [`references/nocodb.md`](references/nocodb.md) when a target has NocoDB: it adds its mechanism, hand steps and proven file changes.

Read [`references/n8n.md`](references/n8n.md) when a target has n8n: it adds its mechanism, hand steps and proven file changes.

Change a file only where a reference's *Changing it* proves that way by a reload; otherwise the
person changes it on screen, then capture.

## Setup

1. Ask for the instances. Copy [`platform.toml`](assets/platform.toml) to `platform/platform.toml`
   and name each target, with `kind` `test` or `live` and only the platforms it has.
2. The person sets the environment variables it names; `gitleaks` is installed. No key goes into a
   file or the chat.
3. A new Appsmith instance holds a sample application, so `load` calls the target not empty: the
   person deletes it first.
4. Run the first `capture` and commit `platform/`, `seen.toml` included.
5. Keep `platform/limits.md`: what git cannot recreate and each hand step, from the references and
   from what this application uses.

## Build

Work in the change cycle below, one small change at a time. Demo rows are
`platform/demo/<table>.json`, `{"key": <column>, "rows": [...]}`, converted from the model's example
instances with `linkml-convert`; `demo` adds the missing ones to a `test` target.

## Workflow prototype

Build each workflow in n8n on a `test` target, let the person run it, then capture and commit.
Invent nothing: the *Rules* of `product-discovery` hold. In
`prototype-first`, discovery step 5 (`discovery/5`) is built this way, on an n8n `test` target.

## The change cycle

Start each session, and each change, with `drift`:

| Exit | Meaning | Do |
|---|---|---|
| 0 | the target equals git | go on |
| 1 | the platform changed | `capture`, show the difference, commit |
| 3 | the target only lags git | `load` |
| 2 | setup or platform error | fix what the message names |

Then change the files, or the platform by hand → commit → `load` → the person checks on the
screen → commit what the load captured. After a hand change: `capture` → commit. Load into a `test`
target first where one exists, and show what its capture changed before loading `live`.

- **A load fails part way:** fix the cause and run the same load again.
- **A load exits 1 after applying:** tell the person what was not kept or left inactive.
- **Both sides changed** (`load` refuses while a committed change waits): list
  `git log <commit in seen.toml>..HEAD -- platform/`, leaving out commits whose `platform/` digest
  equals the seen one; capture, commit, then `git cherry-pick` the listed commits, oldest first. A
  conflict, or a target never seen, goes to the person, who chooses.

## Operation

- **Recreate** on empty instances: the person does the *Hand steps* of each reference and creates
  the connections in `platform/connections.md`; then `load`. Confirm the listed workflows with them.
- **Backups.** Git holds neither records nor secrets. Records are the platform's own backup, the
  person's to run.

## Safety rules

- Pass `--yes-live`, `--destroy`, `--activate` and `--allow-removal` only after the person's yes in
  this session, for exactly what they named.
- Live records are never copied into git, also on request; demo rows come from the model only.
- A secret refusal is fixed on the platform. Only a false positive the person confirms goes to
  `platform/secret-exceptions.toml`, as `[[exception]]` with `file`, `key` and their `reason`. Never
  print the value. A `gitleaks` finding has no exception.
- Data typed into a widget travels in the application file, undetected: read each capture's
  difference before committing.
- Never edit `seen.toml` or load by another route than the tool.

## Boundary & Related Skills

**Owns:** platform setup, build and operation on Appsmith, NocoDB and n8n, the n8n workflow
prototype, `platform/` and its state tool.
**Delegates:** style, phase order, status block and gates → `development-style`; story and screens →
`product-discovery`; end-to-end checks → `ui-testing`; the model and its example instances →
`conceptual-modelling`, `linkml-engineering`.
**Related:** `test-strategy`, `infrastructure-operations` (running the instances).
