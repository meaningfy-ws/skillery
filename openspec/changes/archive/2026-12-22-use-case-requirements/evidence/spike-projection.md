# Spike: `openspec/specs/` generated from the use cases (2026-12-22)

Run by the planner while deriving the PLAN. Scratch code in `/tmp/claude-1000/replan/`, outside the
repository, none kept. The link approach and its nine probes are in `evidence/spike.md`.

## Question (DEC-13)

Can a target generate `openspec/specs/` from the use case files, byte for byte, and can a change
archived there end in the use case file, with no parser of the use case's text?

## Verdict: pass

The projection is built; the link is not. Pass was LS 10's test plus the merge back (DEC-13).

## Set-up

- One use case file, `process-request/spec.md`: `UC-W1` (main success and two extensions) and
  `UC-B1.1`; a second spec, `legacy-billing/spec.md`, written by hand in `openspec/specs/`.
- A prototype that copies each file under one marker line, an HTML comment that names the source and
  holds the SHA-256 digest of the text it was generated from; `--check`; `--absorb`.
- OpenSpec 1.4.1, the pin, through `npx`; 2.4.1 for comparison.

## Results

| # | Probe | 1.4.1 | 2.4.1 |
|---|---|---|---|
| P1 | `validate --specs --strict` on the copies, marker on line 1 | pass | pass |
| P2 | `show --json`: scenarios of `UC-W1` and `UC-B1.1` | 3 and 1 | 3 and 1 |
| P3 | `--check` on fresh copies; after a hand edit of a copy | exit 0; exit 1 | same |
| P4 | `validate` and `archive -y` of a change: MODIFIED `UC-W1` (adds `E1a`), ADDED `UC-B1.2` | valid; merged into the copy; marker line kept | same |
| P5 | `--absorb` after P4 | both in the use case file; no marker leaks; `--check` exit 0 | same |
| P6 | archive ADDING `UC-W2` in a new capability, then `--absorb` | file created in the use case folder, title `# cancel-request Specification`, Purpose "TBD - created by archiving …"; `validate --all --strict` passes | same, but `validate --all --strict` fails until the Purpose is written |
| P7 | the hand-written `legacy-billing/spec.md` | not changed, not absorbed | same |
| P8 | RENAMED `UC-W1`, then `--absorb` | new words, ids kept | same |
| P9 | REMOVED `UC-B1.2`, then `--absorb` | gone from the use case file | same |
| P10 | REMOVED of a capability's only requirement | "Aborted. No files were changed.", **exit 0** | refused, exit 1 |

Notes: 1.4.1 drops the blank line after each `##` heading it rebuilds; no text is lost. P10's exit
code means a test must read the files, not trust the code. A hand edit left in a copy before P4 was
absorbed with the merge: the check must pass before an archive starts.

## Where text could be lost, and the rule that stops it

A projection that rewrites every copy and removes every extra folder loses text in three cases: a
hand-written spec with no use case; an archive's merge not absorbed yet; a use case edited after its
copy was generated and then overwritten by the absorb. The digest tells them apart. With S the use
case text, B the copy without its marker, D the digest in the marker:

| State | Condition | `specs-project` | `specs-absorb` | `check-specs` |
|---|---|---|---|---|
| fresh | B = S, D is S's | nothing | nothing | silent |
| missing | no copy | writes it | writes it | exit 1 |
| stale | B = S with another or no marker; or D is B's | rewrites the copy | rewrites the copy | exit 1 |
| merged | D is S's, B differs | refuses, exit 1 | B becomes the use case | exit 1 |
| new | no use case, no marker, every requirement led by a `UC-` id | refuses, exit 1 | creates the use case | exit 1 |
| orphan | no use case, D is B's | removes the copy | removes the copy | exit 1 |
| conflict | every other case | refuses, exit 1 | refuses, exit 1 | exit 1 |
| foreign | no use case, no marker, a requirement without a `UC-` id | leaves it | leaves it | a note, exit 0 |

A property run over 51 pairs of use case and copy, in the three modes: the use case changed only on
`specs-absorb` in the states merged and new; conflict and foreign changed nothing; `check-specs`
wrote nothing, and passed only on a fresh or a foreign copy.

The table is the first prototype's. The attack changed one rule: a spec with no use case and no marker
is **new** when a `use-cases.csv` row names it and **foreign** otherwise, whatever its headers say; and
an absorb takes one archived change. `design.md` holds the rule in force.

## Attack probes

Run on 2026-12-22 after the plan attack, with a prototype of the rule in force, on OpenSpec 1.4.1.

| # | Probe | Result |
|---|---|---|
| P11 | a change REMOVES the only requirement of a capability and MODIFIES `UC-W1`; the removed capability is first in name order | archive aborts, **exit 0**, nothing written, change still open; `check-specs` exit 0; the absorb says it is not archived, exit 1 |
| P12 | the same, the removed capability last in name order | `process-request`'s copy **is written**, then "Aborted. No files were changed.", exit 0; `check-specs` says merged; the absorb refuses, the use case is unchanged |
| P13 | two changes MODIFY `UC-W1`; the second, written before the first landed, is archived | archive exit 0, the first change's `UC-W1.E1a` is gone; the absorb prints `removed UC-W1.E1a`, exit 0 |
| P14 | a MODIFIED header that no longer exists | "not found", "Aborted. No files were changed.", exit 0; the absorb refuses |
| P15 | an archive ADDS a use case that no row names; then the row is added | the absorb names it, exit 1; then `check-specs` says new and the absorb brings it in, exit 0. A hand-written spec with `UC-` headers and no row stays, exit 0 |
| P16 | the draft White template with the draft Blue block appended | `validate --specs --strict` passes |

The property of INV-3 over 510 runs (use case, copy, row, five modes, two of them the absorb of
another change and of an open change): every assertion held.

## The tag probe

Why a scenario id passes the scaffold's gates today. One bound scenario tagged `@UC-W1.E2a`, the scaffold's `pytest.ini` and `tests/conftest.py`,
pytest-bdd 8.1.0.

| Run | Result |
|---|---|
| pytest 9.0.3 (the scaffold's pin), `pytest.ini` as is | passes with `PytestUnknownMarkWarning` |
| the same with `--strict-markers` on the command line | collection error: `'UC-W1.E2a' not found in markers` |
| pytest 8.4.2, `pytest.ini` as is | the same collection error |
| either version with the hook below, `--strict-markers` on | 1 passed, no warning about the mark |

Cause: pytest 9.0.3 reads `--strict-markers` from `addopts` too late, so the flag in `pytest.ini`
does nothing. The tag therefore works by accident, and a pytest that honours the flag breaks every
tagged feature. pytest 9.2.0 honours it, and pytest-bdd 8.1.0 does not run on 9.2.0 at all.

The hook, in `tests/conftest.py`: `pytest_bdd_apply_tag(tag)` returns `True` for a scenario id, which
tells pytest-bdd that the tag is handled and needs no marker, and `None` for every other tag.
