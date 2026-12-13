# Docs checks

Three checks for the docs stage. None is a gate: each is a step the writer does and reports.

## Old wording (inventory)

When a change alters a rule, a behaviour or a command, search the docs and the bindings (`AGENTS.md`,
`CLAUDE.md`, hook and config text) for its old wording. Every page that still holds it is owed: list
it in `docs-owed.md`.

- **Pass:** every hit is listed, then fixed or justified.
- **Would have caught:** F-documentation-2 (issue #261, commit `5f7f6d6`), F-documentation-3
  (`362710a`), F-documentation-4 (`0f79a64`), F-documentation-5 (`433afc9`), F-documentation-6
  (issue #383).

## A planted bad page (verify)

Once per project, and again when its docs gate changes, run the gate on a scratch page that holds a
broken relative link (into an archived change) and a stale fact.

- **Pass:** the gate fails the page on the broken link; few gates catch a stale fact, so name it
  in the PR description as one the gate missed. If the gate passes the link, say so there too.
- **Would have caught:** F-documentation-1 (issue #414), F-documentation-5 (`433afc9`).

## The scrub (publish)

Before the PR, read each changed page of a public repository for a client, host, address, person or
secret path. Replace it (a count, a role or a placeholder).

- **Pass:** none remains.
- **Would have caught:** F-documentation-7 (`962e89b`).
