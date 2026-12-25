---
name: meaningfy-git-workflow
description: Meaningfy git and GitHub conventions (Conventional Commits, branch naming, pull-request workflow, dev-environment hygiene). Use when committing, branching, opening or maintaining a PR, or setting up a development environment.
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: git-release
  type: practice
  stage: build
  maturity: stable
---

# Meaningfy Git Workflow

Without a house rule, commits drift into past-tense one-liners, branches carry commit-type prefixes
and PRs assume paid GitHub features. This skill owns the **conventions and policy**; the mechanical
*act* of committing, pushing and opening PRs is the external `commit-commands` skill's. If it is not
installed, offer to install it (`dependencies.yaml`); if the person declines, say that you work
without it and run `git` directly, losing its one-step commit, push and PR.

## Quick Start

Task: add credit-note support, OpenSpec change `add-export`, task 2.3.

- Branch: `feature/credit-notes` off `develop` (not `feat/credit-notes`, not `feature/Credit_Notes`).
- Commit:

  ```text
  feat: add credit-note support

  Clients asked to correct an issued invoice without voiding it.

  - add the CreditNote model and its totals rule
  - expose credit notes in the invoice export

  Refs: add-export 2.3
  ```

- PR: title `feat: add credit-note support`, one reviewer; until it is ready the description opens
  with "Work in progress" (private repo, free tier: no drafts).

## Commits

- Follow **Conventional Commits** as `type: summary`, with **no brackets in the subject**: no scope
  after the type and no bracketed marker. Name the area in the summary when it helps. A breaking
  change is `type!: summary` or a `BREAKING CHANGE:` line in the body.
- **No AI attribution** in a commit or a PR: no `Co-Authored-By` for an agent, no "Generated with"
  line, no session link. This wins over a tool's default: a repository scaffolded by
  `project-setup` switches it off in its settings, and everywhere else you leave it out yourself.
- **Summary line:** imperative mood, at most 72 characters, **no trailing period or punctuation**;
  keep it meaningful (e.g. `feat: add credit-note support`, not `Added credit notes.`).
- **Body:** separated from the summary by one blank line, wrapped at about 72 columns, describing
  the final result and not the process, in three parts:
  - **Why** — the reason for the change, in a sentence or two.
  - **What** — one bullet per concern changed.
  - **Trace** — `Refs: <change-id> <task>` when the commit belongs to an OpenSpec change (for
    example `Refs: add-export 2.3`), and `Closes #<n>` for an issue it finishes. A PR body's Trace names openspec/changes/<id> for each change
    folder the PR adds, edits or archives; the `pr-trace` check fails a PR that does not.

  A trivial change (a typo, a link) takes a one-line body instead.
- Commit often, in **granular, conceptually atomic** chunks so peers can follow the change.
- Avoid successive commits with the same message (`trying to fix X`, `fix X again`). Make them
  locally and **squash** into one before sharing; if already pushed, squash + rebase + force-push
  at the end.
- Use the developer's **company email** for company projects (set globally or per-repo).
- In **infrastructure repos** the summary names the service or VM changed (`fix: <stack> …`), and a
  docs-only commit carries `[skip ci]` in its body so it triggers no deploy.

## Branch naming

**GitFlow** is the standard branching model. Branch names are **lowercase + hyphens only** — no
underscores, no spaces, and **never** a commit-type prefix (`feat/`, `fix/`, `chore/`, `rel/`, …):
those belong to *commit messages*, not branches.

**Permanent branches** (never delete, never commit directly):

- `main` — production history. We use `main`; `master` is an accepted alias. Every merge is tagged
  `vX.Y.Z`.
- `develop` — integration branch for the next release. A repo always has both.

**Temporary branches** (delete after merge; merge with `--no-ff` to preserve grouping):

| Prefix | Branch off | Merge back into | Name |
|--------|-----------|-----------------|------|
| `feature/` | `develop` | `develop` | `feature/<descriptor>` (e.g. `feature/login-ui`); docs, fix and chore work go here too, never under `docs/`, `fix/` or `chore/`; no author or tool prefix |
| `release/` | `develop` | `main` **and** `develop` | `release/<version>` (e.g. `release/1.2.0`) |
| `hotfix/`  | `main`    | `main` **and** `develop` | `hotfix/<version>` or `hotfix/<issue>` (e.g. `hotfix/1.2.1`) |

*Spine work.* `feature/<initiative>` holds the shaping and planning of several EPICs, spine files
only (`openspec/` and the roadmap), in one PR. `feature/<epic-id>` holds one EPIC from its first
stage to its archive (a lone EPIC's shaping too), deleted once the EPIC is archived. `<initiative>`
is a short descriptor (`token-economy-roadmap`), `<epic-id>` the change id.

Prefer the ticketing system's branch-name feature (e.g. Jira) to generate a `feature/` name. The
`release/` + `hotfix/` *lifecycle* (cut-from, back-merge, tagging) is owned by
`meaningfy-release` — this skill owns only the branch *shape*.

Read `references/branch-lifecycle.md` when you place a worktree, keep an EPIC branch, close out
an EPIC or take a worktree claim: it adds the location, the task branches, the close-out, the
one-writer rule and the census findings.

## Workflow

- **GitFlow is the model for every project** — always a `develop` and a `main`/`master`, with
  `feature/` / `release/` / `hotfix/` supporting branches (above). A client may dictate extra
  process, but the branch model and names are the Meaningfy default.
- On a shared feature branch, use `git pull --rebase` (not plain `pull`).
- Use **rebase** to incorporate base-branch changes and keep history clean — **unless** the
  changes are numerous, in which case **merge**. Once you merge into a branch, do not rebase it
  again for its lifetime (unless redoing the whole history before final merge).
- After a **force-push** of a rebased branch, notify other developers to `reset --hard` (or
  delete + refetch); they must stash/save work first — it is destructive.
- A **conflict in a generated file** is never hand-merged: read the diff on both sides, find the
  source change (schema, generator, template) each side made, carry every one into the sources,
  then take the base branch's version of the generated file and regenerate.
- A **binary file** (an EA `.qea` model, a `.docx`) cannot be merged: start from its latest version
  on any open branch, and let only one branch change it at a time.

## Pull Requests

- The feature's **main developer** opens the PR (another dev may open it in their stead).
- Give the PR a **short, meaningful title** in the commit form (`type: summary`, no brackets) — not
  the verbatim branch name.
- Assign **at least one reviewer** (four-eyes), except for small/non-critical/non-functional
  changes or when sole-developer; assign at least one assignee (may be yourself) as the merger.
- Mark work in progress with the draft feature, or where drafts are not available as below; remove
  the mark and notify reviewers when ready.
- Keep the PR branch up to date against its base (rebase for small changes; merge for large).
  When other sessions merge into the base in parallel, rebase just before opening each PR.

## Free-tier GitHub constraints

We do not use paid GitHub plans, so on private repos: **reviewers are limited to 1**, and
**draft PRs are not available** — mark unfinished work in the **description or a label**, never in
the title. Any PR automation must assume this, not the paid-tier feature set.

## Dev-environment hygiene

Read `references/dev-environment.md` when setting up or debugging a development machine: it adds
the WSL filesystem trap, the RDF auto-format warning, editor plugins and notification routing.

## Boundary & Related Skills

**Owns:** VCS/PR conventions + dev-environment hygiene. **Does NOT own:** code structure
(`cosmic-python`), the mechanical commit/push/PR *commands* (external `commit-commands`), or the
**release/hotfix branch lifecycle + versioning** (`meaningfy-release` — this skill owns only the
branch *mechanics* it builds on). It owns the branch and worktree lifecycle.
**Related:** `cosmic-python`, `meaningfy-release`, `commit-commands` (external), `code-review`
(external) + `meaningfy-code-review` (the checklist).
