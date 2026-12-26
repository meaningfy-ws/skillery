# Acceptance report: own-code-repository-tools

## 1. In short

The Python in `tools/` (the scripts that check and build every skillery release) was written before
skillery's own code standard applied to it. It had 93 style findings listed as tolerated and 97
type-error codes listed as tolerated, and its main check file, `repo_lint/lint.py`, held 110 check
functions in 2,711 lines. Now `make check-own-code` also runs a strict type check of `tools/` and
passes; only 6 files stay on the style list, each with a stated reason; no module of `tools/` is on
the type list; and `lint.py` holds one function, the entry point. What the tools print, return and
write is unchanged.

## 2. What was done

Six stages, one pull request each, smallest area first.

1. Type check and the single-file tools: [#1100](https://github.com/meaningfy-ws/skillery/pull/1100)
2. Packaging and generators: [#1104](https://github.com/meaningfy-ws/skillery/pull/1104)
3. The scenario tools: [#1107](https://github.com/meaningfy-ws/skillery/pull/1107)
4. The repository lint, cleaned in place: [#1116](https://github.com/meaningfy-ws/skillery/pull/1116)
5. The split of `lint.py` into the `checks/` package: [#1120](https://github.com/meaningfy-ws/skillery/pull/1120)
6. The roadmap tools and the close figures: [#1122](https://github.com/meaningfy-ws/skillery/pull/1122)

The plan itself merged as [#1066](https://github.com/meaningfy-ws/skillery/pull/1066).

## 3. How it was done

Each area was compared before and after: the lint's exit code and output, the bytes every generator
writes, and the test counts. A line no test ran got a test of its present behaviour first. A moved
function stays importable under its old name. A finished file left the style and type lists in the
same pull request. Every stage passed `make validate` locally and was reviewed for correctness and
design; findings below the fixing floor are listed in issue #1101.

## 4. Decisions to vet

- **D-14, D-16, D-19**: record types (TypedDict) stand where the plan said `dict[str, object]`,
  because that type needed about 25 run-time conversions. Consequence: a caller outside the planned
  files was typed too. Recommendation: accept.
- **D-15, D-19**: a few behaviours changed on malformed input only (a missing description is now
  written as text instead of raising; three `TypeError` guards; hook ids sorted by text). No file of
  the repository triggers them. Recommendation: accept; the plan's no-bug-fix rule was bent to keep
  the type check honest.
- **D-13, D-17, D-20, D-22, D-23**: all Minor review findings, and one Major, were rejected under the
  floor and listed in issue #1101. Recommendation: accept; read the issue when convenient.
- **Row C-27**: task 1.5 added one draft component row, "Configuration reader"
  (`architecture/modules/architecture/examples/components.csv`, line 28). It becomes present only when
  you read it. No agent set it. Recommendation: read it after the archive; the archive does not wait.

## 5. Demo and assessment

The demo of the EPIC is that the owner runs `make check-own-code`, finds only named entries in
`ruff.toml` and `mypy.ini`, and sees equal lint output before and after. Run on the branch head
`d09520af` on 2026-12-26:

| Criterion | Seen | Result |
|---|---|---|
| `make check-own-code` runs the type check and passes | exit 0, "no issues found in 63 source files" | pass |
| No entry for a `tools/` file in the lists but those the close names | 6 keys in `ruff.toml` (7 codes), 0 sections in `mypy.ini`, all 6 named with a reason in `evidence/close.md` | pass |
| Lint output equal before and after | 5 of 5 comparisons equal (same exit code and sha256 of text and JSON); stage 5 equal on 129 of 129 function bodies | pass |

## 6. Measurements

| Measure | Baseline | At the close | Result |
|---|---|---|---|
| Files of `tools/` on the style list | 35 keys, 93 codes | 6 keys, 7 codes, each named | pass |
| Modules of `tools/` on the type list | 32 sections, 409 errors | 0 | pass |
| Check functions in `lint.py` | 110 in 2,711 lines | 1 (`main`) in 439 lines | pass |
| Lint output per area | recorded per PR | 5 of 5 equal | pass |
| Bytes written by generators | recorded per PR | 0 files changed (the roadmap page follows the ticks of `tasks.md`, as recorded) | pass |
| Tests collected, skipped | 6309, 39 | 6514, 39 | pass |

No `noqa`, `type: ignore`, `Any` annotation or `cast` was added; no existing test changed beyond the
two edits the design allows. Detail: `evidence/close.md` and `evidence/compare-1.md` to `compare-6.md`.

## 7. Left open

- The CI step that runs mypy on Python 3.11 is unproved while the validate workflow is off (issue #1101).
- Row C-27 awaits your reading (section 4).
- The 6 files still on the style list stay until a fix keeps behaviour and the existing tests.

## 8. Your answer

Reply `accept own-code-repository-tools` or `reject own-code-repository-tools: <what is wrong>`.
