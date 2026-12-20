# Acceptance report: shape-kinds

## 1. In short

Every piece of planned work in this repository (an "EPIC", with its "PLAN") is now written from one
template, and that template had no place to say what kind of work it was or how success would be
seen. Planners worked around it with ad hoc sections. The template now asks for a kind
(architecture, modelling, development or general), a success measure and a demo. A table says, for
each kind, what the plan must state, when the work is done and which agent runs it. The repository's
checks (`make lint`) now refuse an active change that names no known kind.

## 2. What was done

- **Stage 1, the method and the templates** (PR [#712](https://github.com/meaningfy-ws/agent-skills/pull/712)): the kinds table and the readiness rule in `epic-planning`; the new proposal sections (Kind, Success measure, Demo) and the design section "Records touched" in the template; one paragraph each in `architecture` and `conceptual-modelling` for their kind.
- **Stage 2, the kind check** (PR [#713](https://github.com/meaningfy-ws/agent-skills/pull/713)): a new lint check, `shape_kind`, with tests; every active change given its kind; one changelog line.

## 3. How it was done

Test first for the check, which runs on a temporary repository. The template's source copy was
edited and the repository copy regenerated, never hand-edited. Each skill touched was cut by as
much as it grew, so none passes its size budget. Each kind's content lives in one skill; the table
only points to it.

## 4. Decisions to vet

- **D-1:** the rule that a skill may not grow was kept, at the price of extra cuts to prose in `epic-planning`, `architecture` and `conceptual-modelling`. Recommend: accept; the cuts are restorable from the parent commits.
- **D-2:** nine changes of the coding initiative that landed without a kind were given one (six `general`, three `development`, no exemption list), and two small clauses were cut to fit their size budget. Recommend: accept; check the kind choices.
- **D-3:** four low-severity review notes (a capital letter in `roadmap-dates`, an empty-word message, a trailing-space test, kind names not lowercased in the table) were left as follow-ups. Recommend: accept.

## 5. Demo and assessment

Appetite is MEDIUM, so the demo is offered, and I ran it in this worktree on head `480fbfee`.

| Criterion | What I ran and saw | Result |
|---|---|---|
| A proposal with no `## Kind` fails `make lint` | A sample change with no Kind section: `make lint` exited 2 with `shape_kind [C4] ... no ## Kind section`, naming the table to read | pass |
| The same proposal with `modelling` passes | Adding `## Kind` then `modelling`: `make lint` exited 0 | pass |
| The table gives, for that kind, the proof and the agent | `plan-shapes.md` line 30: `modelling` points to `conceptual-modelling`, *The modelling shape*, for both, and names `conceptual-modeller` | pass |

The sample change was removed afterwards; the tree is clean.

## 6. Measurements

Success measure: share of active changes whose proposal names a known kind. Target: all; no
exemption list or default. Measured by script over `openspec/changes/` (excluding the archive): 14
of 14 name a known kind (baseline 3 of 5): **pass**. An unknown or missing kind fails the lint (shown above).

Full gate, `make validate` on `480fbfee`: exit 0, no failures. CI is advisory and was not waited for.

## 7. Left open

- The four low-severity follow-ups in D-3.
- The Success measure and Demo sections are judged by the readiness check (a reader), not by a script; a poor measure still passes the lint.
- Open changes on `feature/coding-contracts` need a kind at their rebase.
- The `impact` run for task 2.3 was recorded as unknown (stale index); the change added new symbols only.

## 8. Your answer

Reply `accept shape-kinds` or `reject shape-kinds: <what is wrong>`.
