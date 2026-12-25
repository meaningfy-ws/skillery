# Blind review of the four own-code EPICs

Read on 2026-12-25 from the branch heads: gate `331559c8`, architecture `736710a7`, repository-tools
`076e2187`, shipped-scripts `dcc39568`; the four pull request bodies; `openspec/roadmap.yaml` on each
branch. Nothing in the repository was changed. Short names: gate, architecture, tools, shipped.
Not done: no product code read, no check run, `make validate` not run.

## Verdict

| EPIC | Proper | Elegant | Ready | Top fix |
|---|---|---|---|---|
| gate (PR 1062) | yes | yes, after today's cut | **yes, now** | correct the roadmap row that still says "strict type checks"; merge 1062 |
| architecture (PR 1067) | yes; PR body stale | mostly; three parts can go | nearly: three stale texts | remove the mypy text of D-4, A-1 and task 1.2; say in the PR body that the PLAN exists |
| tools (PR 1066) | proposal yes; PLAN state contradicts itself in three places | no: three outcomes, 56 tasks, called LARGE | **no** | decide who builds the type check, then re-shape and gate again |
| shipped (PR 1065) | yes, and parked consistently | not yet judged as a PLAN; the shape has four known faults | no, by decision | nothing now; re-shape when it resumes |

## 1. own-code-gate

**Proper.** The proposal opens with the problem and its cost, with figures and a source (P-0019 met).
It has no-gos, DEC-1 to DEC-8, a success measure with baselines and forbidden means, and a demo of
three things the owner sees. The PLAN is present: 3 stages, 9 tasks, gated at 9.3 in run 3. The PR
is ready and its body matches the files. Weakness: all three gate runs were scored inline by the
planner who wrote the PLAN.

**Elegant.** Yes. Every check is a shipped command, the list is Ruff's own `per-file-ignores`, and the
only new code is one option of the guard and one test file. MEDIUM is honest for 9 tasks, at the
lower edge. One part could go with no loss to the goal: DEC-8 and task 3.1 (the shipped `make lint`
checks the format), the only breaking, outward change; it could be a direct pull request. The owner
accepted it today, so this is an option.

**Ready.** Yes. What remains is clerical:
- `openspec/roadmap.yaml`: the row of `own-code-gate` still says "Ruff, formatter and strict type
  checks", and the initiative note says "only `own-code-gate` is shaped".
- The proposal says "at most 232" listed files, task 2.2 "at most 229"; the branch is 2 commits
  behind `develop`. DEC-5's condition holds today: no other open pull request changes a Python file.

## 2. own-code-architecture

**Proper.** Problem first, with counts; no-gos; DEC-1 to DEC-5; measure with baseline; demo. The PLAN is
present (2 stages, 9 tasks), gated inline (8.9, then 4 of 4 gaps closed), and the closing round is
answered. **Inconsistent:** the PR body says "No PLAN yet" and the PR is a draft.

**Elegant.** The core is small and right: rows, four nodes, one test. Three parts could go:
- DEC-5 and task 2.2 (the rule rows). The first candidate holds for 13 of 15 checks, the third is
  false; the same rule is already tested in gate (INV-2) and planned again in shipped.
- Faults 7 and 8 with D-4 and INV-2 (the "shipped" check). The proposal's own no-go left it to review;
  it brings `tomllib`, `pyproject.toml` reading and the `importorskip` device.
- The nine `draft` copies of the bundle rows (task 1.5, D-5, the flip at the archive). They exist only
  so that bundle rows name a node; the goal is about code.

SMALL is not honest as written: 9 tasks and 29,888 bytes against 14,336. With the three cuts it is.

A harder point: the "why now" does not hold in the later PLANs. tools defines its five areas in its own
Context table, and shipped's held findings say to take the unattended scripts from the audit, not from
`runs_on`. Neither consumes the records; tools only pays for them (D-10: a draft row and an owner
read-back for one new file). The EPIC is worth doing as documentation, and is not a prerequisite.

**Ready.** Three stale texts, all from gate's re-shape:
- D-4: "The gate checks types at Python 3.10 and lists a file that imports `tomllib`" cites gate D-2.
  Gate has no mypy, and its D-2 is now the list's key rule.
- A-1 ("the gate's delivered Ruff and mypy settings") and task 1.2 ("the gate's Ruff and mypy pass").
- Task 1.1 step 1 requires gate to be archived; see section 5 for why that is stricter than needed.

## 3. own-code-repository-tools

**Proper.** The proposal is proper: problem with figures, no-gos, DEC-1 to DEC-7, measure, demo.
The state of the PLAN is said three ways:
- the branch holds `design.md` and `tasks.md` (9 stages, 56 tasks, 58,484 bytes);
- the PR body says "No PLAN is derived";
- gate's decisions log (last line) says this PLAN "is held and derived again at its turn".

The gate record is weak for LARGE: run 1 by the independent reader failed at 7.8 with ten gaps; every
later pass was an inline check by the planner, through two revisions and one re-shape.

**Elegant.** No. It holds three outcomes that share no file: `tools/` cleaned (stages 1 to 6, 38
tasks), 135 test files cleaned (stages 7 and 8, 12 tasks), and the scenario count (stage 9). 56 tasks
is not one LARGE. The owner kept all three in scope today (Q9, option B), so the lighter path is to
keep the outcomes and split the delivery:
- Stage 9 can be a change of its own. It edits evidence only and can run today.
- Stages 7 and 8 can be their own EPIC, delivered in a second worktree.
- Task 1.2 (a test of the import set) is a new check, which the EPIC's own no-go forbids.

**Missing, without which the goal fails:**
- The type check. The measure "files of `tools/` on the type list: 0" needs a list. Gate no longer
  makes one, and no task here creates `mypy.ini`, pins mypy, or adds it to `make check-own-code`. The
  no-gos forbid it ("No change to the gate, its settings", "No new tool, script or check").
- A spec delta. Gate's delta of `quality-checks` now says "Skillery SHALL NOT run mypy ... on its own
  code". This EPIC carries only a `lint-contract` delta.
- A decision line for removals. A-2 assumes "removing an entry needs no decision line" and stops
  delivery if the guard refuses one. Gate DEC-4 now says a removal needs such a line. No file of this
  change holds a decision id beside `ruff.toml`.

**Ready.** Not ready. In order: the owner's decision on the type check (section 4, row 1); a re-shape
of DEC-1, the no-gos, A-2 and A-4; a fresh gate run by the independent reader; the PR body; then
task 1.1's baselines, which need gate's stage 2 merged.

## 4. own-code-shipped-scripts

**Proper.** Yes. The `Parked` line, `skip_specs: true`, the PR body and the decisions log all say the
PLAN is held, and where the held PLAN is kept (commit `3155e8be`). This is the cleanest state of the four.

**Elegant.** Four faults are recorded in `inputs/held-plan-findings.md`, and the proposal was not
re-shaped for them: DEC-3's assumption is false (`mutate_changed.py` does not run on this layout);
DEC-4 says "about 20" pull requests and the held PLAN needed up to 46; the measure asks 0 listed
files while four rule families have no fix that keeps behaviour; `check_port_contracts.py` does not
find the seven ports. LARGE is not honest for 25 stages. The contract suites (DEC-2) are a second
outcome and can be an EPIC of their own. "Both lists of the gate" now depends on tools' type decision.

**Ready.** No, by the owner's decision. It needs a re-shape, a new PLAN, a gate run and its closing
round (eleven questions, never answered).

## 5. Contradictions now

| # | Assumed | By | No longer delivered by | Effect |
|---|---|---|---|---|
| 1 | The gate makes the mypy settings and the type list | tools A-2, A-4, `LISTS`, `QA`, the demo; shipped DEC-1 and its measure; architecture D-4 | gate DEC-2: mypy "starts in `own-code-repository-tools`" | nobody builds the type check; tools stops at task 1.1 |
| 2 | Own code may be type-checked | tools, shipped | gate's `quality-checks` delta forbids mypy on own code | the EPIC that adds types must also change that requirement |
| 3 | A removed list entry needs no decision line | tools A-2 | gate DEC-4 and D-3: removal needs a line naming the settings file | every cleaning pull request fails the guard, or A-2 stops delivery |
| 4 | Gate decision ids | tools A-4 ("gate D-6 runs mypy on `tests`"); architecture D-4 ("gate D-2") | gate's D-ids were renumbered: D-6 is now the shipped `make lint` | citations point at the wrong decision |
| 5 | The PLAN of tools is held | gate's decisions log | tools' branch holds a full PLAN; its PR body says none | three statements, one fact |
| 6 | The roadmap block of the initiative | four branches, four versions | gate and tools both edit the tools row | `git merge-tree` gate with tools: conflict in `openspec/roadmap.yaml`; the other two pairs merge clean |
| 7 | `tests/test_config_resolver.py` is new | tools 1.3 and the held PLAN of shipped | recorded in shipped's held findings | open until shipped is derived again |
| 8 | Who is "unattended" | architecture D-2 gives DN-4 to three whole skill folders | shipped names five scripts from the audit | recorded; open until shipped is derived again |

Rows 1 to 5 are new today; 7 and 8 come from the earlier cross-check and are parked with shipped. Two
fixes made after that cross-check (architecture's `tomllib`, tools' A-4) are stale: gate changed after.

## 6. Order and parallelism

**What each EPIC edits.**

| EPIC | Files |
|---|---|
| gate S1 | about 272 `.py` under `tools/`, `skills/`, `tests/` (layout), 2 Markdown references, `.git-blame-ignore-revs`, `CHANGELOG.md` |
| gate S2 | the guard `check_test_integrity.py` and its test, new `ruff.toml`, new `tests/test_own_code_gate.py`, `Makefile`, `.github/workflows/validate.yml` |
| gate S3 | `Makefile.tmpl`, `tests/test_project_setup_templates.py`, `quality.adoc`, `CONTRIBUTING.md` |
| architecture | `components.csv`, `nodes.csv`, `rules.csv`, `index.adoc`, new `tests/test_code_records.py`, the read-back file, `CHANGELOG.md` |
| tools S1 to S6 | every file of `tools/`, new `tools/config_resolver.py`, new `tests/test_*_present.py`, `ruff.toml` (its own entries), one row of `components.csv` |
| tools S7, S8 | 135 existing test files, `ruff.toml` (its own entries) |
| tools S9 | its own `evidence/` only |
| shipped | Python under `skills/`, new test files, existing tests of two packages, `ruff.toml` (its own entries) |

`CHANGELOG.md` is shared by all and conflicts trivially.

**Pairs.**

| Pair | Same time? | Shared files, and why |
|---|---|---|
| gate and architecture | **yes** | `CHANGELOG.md` only. Architecture adds one new test file and edits no existing Python, so it does not block gate S1 (DEC-5). Its file set (A-1) is fixed by gate's proposal, not by gate's delivery |
| gate S1, S2 and tools or shipped | **no** | gate S1 rewrites every Python file; S2 creates the `ruff.toml` the others delete from; S2 also edits the guard, a shipped script |
| gate S3 and tools S1 to S6 | yes | none; S3 touches one test file that only tools S8 cleans |
| architecture and tools | **yes** | `components.csv`, one row (tools 1.3). If architecture is not merged yet, tools adds no row and architecture's own rows take the new file |
| tools S1 to S6 and tools S7, S8 | yes, by its own rule D-3 | `ruff.toml`, different lines |
| tools S5 (the split of `lint.py`) and anything in `tools/repo_lint` or its tests | **no** | `tools/repo_lint/lint.py`; DEC-5 wants it alone |
| tools S9 and anything | yes | none |
| tools S1 to S7 and shipped | yes by files | `ruff.toml`, different lines. tools S6 (`tools/roadmap`) should merge before shipped's lead scripts, which import it |
| tools S8 and shipped | **per skill only** | S8 cleans the existing tests of the shipped scripts, which shipped refactors against and extends |

**Declared against required.** The declared chain (each EPIC after the one above is archived) is
stricter than the files require in two places: architecture needs nothing gate delivers, and tools
needs gate's S2 and only one row of architecture. It is right that nothing cleans a file before gate
S2. Shipped after tools is a risk reason (the method is proven where a fault stays here), not a file
reason. **Earliest safe start of a second EPIC:** architecture, today, beside gate S1. The first
refactoring work: the day gate S2 merges.

## 7. Recommended schedule

1. **Now:** merge PR 1062 after the roadmap row is corrected. Deliver gate S1, then S2, then S3.
2. **Now, second worktree:** architecture, after its three stale texts are corrected and the owner
   allows the start beside gate (a change to `Starts after:` is the owner's). Take the cuts or not;
   they do not affect the order.
3. **Now, on paper only:** the owner decides the type check (recommended: tools builds it for
   `tools/` only, with its own settings and a `quality-checks` delta; tests and `skills/` are not
   type-checked by it). Then tools is re-shaped, split as in section 3, and gated by the independent
   reader.
4. **After gate S2 merges:** tools S1 to S4 and S6 in one worktree, stage after stage; tools S7 and S8
   in a second worktree; S9 at any time. Gate S3 can still be open.
5. **When no pull request touches `tools/repo_lint`:** tools S5, alone.
6. **After tools S1 and S2 have merged (method proven) and S8 has merged:** derive shipped again, with
   its re-shape, on measured lists. Its first group (the helpers) can then run beside tools S5 and S6.
