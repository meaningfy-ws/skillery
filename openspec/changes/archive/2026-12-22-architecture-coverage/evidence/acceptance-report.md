# Acceptance report: architecture-coverage

2026-12-22. An "EPIC" below is one planned piece of work, here `architecture-coverage`.

## 1. In short

A project that uses the toolkit could not record four things about its architecture: where a part of
the system runs; which risks, technical debts and security threats stand and what is done about them;
which rule guards access to an interface; and who the stakeholders are and which goals come first.
Each is now a row or a column in a table kept in the project, checked by one command and shown on the
architecture page by inclusion, so nothing is typed twice. Users get this with the next release
(after 4.6.0), not before.

## 2. What was done

- **Stage 1, the records** ([PR #868](https://github.com/meaningfy-ws/skillery/pull/868), merged):
  two new tables (machines or environments, "nodes"; stakeholders), the new columns and links, and
  the check that rejects a link to a missing row or a standing risk with no priority or measure.
- **Stage 2, the page and the text**
  ([PR #869](https://github.com/meaningfy-ws/skillery/pull/869), merged): a new project gets the empty
  tables, the architecture page shows them in four new sections, and the architecture guidance, the
  how-to page and the change log describe them.

## 3. How it was done

The field rules live in one schema, the file that defines what each row may hold; the check script
only follows links between rows. Each task was written test first, and each stage was reviewed and
checked before its merge, with no critical finding.

## 4. Decisions to vet

Taken in planning by assumption, not confirmed by you. I recommend keeping all of them.

- A priority is a whole number, 1 highest, and every risk row, even a draft, says whether it is a
  risk, a debt or a threat: rows are listed in the order typed, and nothing checks that order.
- An interface contract names the rule that guards it, and an empty cell is allowed: a gap is
  visible but never fails the check.
- A stakeholder has a role and an optional expectation, no contact: no personal data is kept.
- A design goal names its owners and has a priority.
- The guidance names no method for finding threats, and the security review is unchanged.

Taken during delivery:

- Stage 1: its three minor review findings were rejected (D-8): one was fixed by stage 2, two remain
  as they are (a test that labels a threat as a risk; `kind` required wherever that column appears).
  Recommend keeping.
- Two tests needed new test data, and one extra commit regenerated the roadmap pages (D-9): no effect
  for users. Recommend keeping.
- Stage 2: the review findings were not fixed but listed in issue #870 (D-10): see section 7.
  Recommend fixing the first one in a small follow-up.
- Your scenarios file was added by copying the draft (D-11): its header still calls it a draft.
  Recommend the one-line fix with the follow-up.

## 5. Demo and assessment

This EPIC is large, so the demo is required. I ran it on 2026-12-22 at commit `3d104b5c`, on a new
project generated in a temporary folder. The rows came from the repository's sample project (the risk
row relabelled a threat), not typed by you. The check script ran against this repository's schema.

| Criterion | What was seen | Verdict |
|---|---|---|
| Eight faulty states each give one line naming table, row and field; the valid set passes | 8 of 8, exit code 1 each; valid set exit code 0, no output | **Pass**, by the script |
| The five new links appear in the machine-readable export | 5 of 5 | **Pass** |
| The new site builds with the four new sections and shows the sample rows | both builds (empty tables, then rows) exit 0 with no message; 0 "Unresolved"; all four sections show their rows | **Pass** |
| Scenario: a node and a threat pass the check | no finding | **Pass** |
| Scenario: an unknown node is rejected in one line | `components.csv: C-1: runs_on: cites DN-9, which no Node defines` | **Pass** |
| Scenario: a standing risk with no measure is rejected in one line | `risks.csv: RK-1: measure: 'measure' is a required property in /` | **Pass** |
| Scenario: the page shows the rows, none typed into its source | rows DN-1, C-1, RK-1 and XC-1 shown in their sections; no typed row | **Pass** |
| The planned demo's own command, `make check-records`, in the new project | exit code 2: `no schema at .quality/architecture-records/records.yaml; raise QUALITY_VERSION` | **Fail today** |

The failure has a known cause: a new project fetches the schema of release 4.6.0, which predates this
work. The how-to page says so, and the release process moves that version number with each release.
I have not run `make check-records` against a release that holds this work, since none exists.
Accepting means accepting the first criterion as measured by the script.

## 6. Measurements

| Measure | Before | Target | Now |
|---|---|---|---|
| Faulty states rejected | 0 of 8 | 8 of 8 | 8 of 8 (by the script) |
| New links exported | 0 of 5 | 5 of 5 | 5 of 5 |
| Page builds and shows the four sections | no such sections | yes | yes |

## 7. Left open

- **Issue [#870](https://github.com/meaningfy-ws/skillery/issues/870).** The one finding rated
  important: after a change is archived, a re-ranked risk is written back at its old position, so
  "priority 1 first" on the page can be wrong until someone moves the row. The rest are minor wording,
  test and consistency points.
- **Release.** Do not cut 4.7.0 before this EPIC is merged, which it now is. Until that release,
  `make check-records` cannot check the new tables.
- **Shared specification text (task 2.12).** Checked again on 2026-12-22: the current specification on
  `develop` does not yet name the screens table of the `product-discovery` EPIC, so nothing to merge
  now. It is due again just before this EPIC is archived; if that table is there by then, both shared
  requirements must be combined first.
- **Strict specification check.** `openspec validate architecture-coverage --strict` fails on two
  warnings, both "requirement text is very long". The repository's own specification check passes
  (81 of 81).
- **A risk from a plan** that outlives its EPIC must be copied into the risk table by a later change.
  Nothing checks this; you accepted that.

## 8. Your answer

Reply `accept architecture-coverage` or `reject architecture-coverage: <what is wrong>`.
