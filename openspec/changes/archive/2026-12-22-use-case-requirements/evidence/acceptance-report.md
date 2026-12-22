# Acceptance report: use-case-requirements

Words used below. An **EPIC** is one planned piece of work; this one is called `use-case-requirements`. A **use case** describes what someone does with the system and what it guarantees; a **White** one is a user's goal, a **Blue** one says how the system delivers part of it. A **scenario** is one path through a use case. **OpenSpec** is the tool we use to propose changes to behaviour and then **archive** them (fold them into the agreed text). A **scaffolded** project is one created from our project template.

## In short

A scaffolded project had you write the same behaviour by hand in three places: the architecture use cases, OpenSpec's specification files and the requirements page. Now it is written once, as one Markdown file per White use case in `architecture/use-cases/`, and each scenario has an identifier (such as `UC-W1.E2a`) that tests can cite. OpenSpec reads a generated copy in `openspec/specs/`, made by `make specs-project`. After a change is archived, `make specs-absorb CHANGE=<id>` writes it back into the use case file, and `make check-specs` reports a copy that differs. The requirements page now only points to the use cases.

The costs: use cases are Markdown rather than AsciiDoc, an archive takes one more command, and a project with hand-written specifications must move them itself.

## What was done

Each stage was one pull request (PR).

- Stage 1, the form of the use case file and the script that makes and absorbs the copies: [#835](https://github.com/meaningfy-ws/skillery/pull/835).
- Stage 2, proof against the real OpenSpec tool: [#838](https://github.com/meaningfy-ws/skillery/pull/838).
- Stage 3, the project template: Makefile commands, check, shorter requirements page, corrected instructions for agents: [#839](https://github.com/meaningfy-ws/skillery/pull/839).
- Stage 4, the skills (our written working instructions for agents) and the two use case templates: [#840](https://github.com/meaningfy-ws/skillery/pull/840).

## How it was done

A short experiment first showed that a generated copy works with OpenSpec 1.4.1, the version we fix. Each copy carries a fingerprint of the text it came from, so the script can tell an outdated copy from one holding an archived change not yet written back, and refuses rather than overwrite when both sides changed. Tests were written first, on a small sample project.

## Decisions to vet

Taken while planning, by recommendation or assumption:

- A scaffolded project's instruction files for agents now call the use cases, not the copy, the truth. Without this an agent would edit the copy. You were to confirm this. Recommendation: confirm.
- A hand-written specification that no use case table row names is left alone, with a note. Recommendation: accept.
- A documentation-only project also gets the script and the check. Recommendation: accept.
- Scaffolded tests accept a scenario identifier as a tag, and the architecture index page cites `UC-W1` instead of `UC-1`. Recommendation: accept both.
- The other design choices (the compact file layout, the identifier format, no change to the test-tampering guard, proof by ordinary tests with no paid agent run) were recommendations shown to you, not answers from you. Recommendation: accept. The guard sees a use case edit only through the copy until the planned `source-changes` work watches `architecture/`.

Taken during delivery (numbered in `evidence/decisions-log.md`):

- D-10: absorbing a change writes only in that change's folders and merely reports other outdated copies. The design table says otherwise. Recommendation: accept.
- D-11 to D-13: the 500-character limit counts the text before the first scenario; any heading starting `UC-` marks a use case; an empty change name stops the command. Recommendation: accept.
- D-18: the scaffolded test set-up tolerates a missing Gherkin test library, so a misspelt hook name there would go unreported. Recommendation: accept.
- D-14, D-19 and D-21: review findings, none critical, left unfixed and listed in issue [#836](https://github.com/meaningfy-ws/skillery/issues/836). Recommendation: accept, and fix them in a later change.
- D-15 to D-17 and D-20 (one added test, two answers to the independent checker, one review skipped on a small stage) need nothing from you.

## Demo and assessment

Run on 2026-12-22 with OpenSpec 1.4.1: `python -m pytest tests/test_use_case_spec.py -v -rs`. Seen: 7 passed, none skipped. The tests run OpenSpec directly, with no wrapper script around it, and showed: strict validation of the use case file and of the templates; a change's new extension merged into the use case file at archive; a new use case created by an archive; a rename keeping the identifiers; a removed use case leaving the file; and an archive that failed being refused.

| Success criterion | Result |
|---|---|
| **One copy:** behaviour has one hand-written home in the project and architecture templates, down from three, without a second hand-written file or losing the non-functional requirements table | **Pass.** A search of those templates found the use case file as the only home; the requirements page keeps the non-functional table and one pointer. |
| **OpenSpec still works:** strict validation and an archive ending in the use case file pass on the sample project, and every use case has its table row | **Pass.** The 7 tests above, which also check that each use case has its row. |

The supporting tests (form, script, project template, records and assurance tiers) gave 303 passed.

## Measurements

| Target | Before | Measured |
|---|---|---|
| Hand-written homes of behaviour: 1 | 3 | 1 |
| Tests that run OpenSpec on a use case | 0 | 7, all passing |
| The `architecture` skill gets no larger | 35,654 bytes | 31,532 bytes. Its rewritten reference page alone grew by 3 bytes, offset in the main page. |
| `living-specification` main text at most 6,144 bytes | | 4,991 bytes |

## Left open

- Issue [#836](https://github.com/meaningfy-ws/skillery/issues/836). The ones that matter most: some skill pages still teach that the copy is the truth, and two steps in the archiving instructions (`spec-stewardship`) can edit a copy or leave it outdated.
- No script checks a project's scenario identifiers, table rows or a Blue use case filed under the wrong White one.
- Archiving can drop blank lines from your file; no text is lost.
- If two open changes edit the same use case, OpenSpec can drop one's scenario. The absorb command names each removed scenario, but cannot prevent it.
- A later OpenSpec version could reject the files; we stay on 1.4.1.

## Your answer

Reply `accept use-case-requirements` or `reject use-case-requirements: <what is wrong>`.
