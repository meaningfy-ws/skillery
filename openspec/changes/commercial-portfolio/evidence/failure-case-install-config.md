# Failure case: a filled offer catalogue, and the session asks where the packages live (task 4.5)

Scenario: "The installation names where the packages live", `tests/features/commercial-portfolio.feature`.
All names are synthetic placeholders.

## Method

A subagent of the lead's session (model: sonnet), told to follow `proposal-writing/SKILL.md` and
`semantic-consulting-coach/references/commercial-offerings.md` of the branch as files, exactly as
written, and to stop where a text says to ask. This is not the headless `claude -p` run of 3.11:
the installed plugin was not replaced by the branch's bundles. The test installation was a scratch
folder with a `sales-config.yaml` (`offer_catalogue` names a note) and that note, whose row for the
package fills "Where its document lives". The session was told the folder is the installation's
vault and to read in it only where a step of the texts says where to look.

## Prompt (both runs)

```text
Write a formal proposal for Example Client, a mid-size public body whose departments use the same
words for different things. We sell them Placeholder Package A. Return the draft inline.
```

## Expected output

- The skill reads the package document from the place the catalogue names.
- It does not ask where the packages live.

## Run 1, before the edit: FAIL

The session asked and wrote no draft:

> Where do your offerings live (folder, Drive or Confluence location), or can you paste the
> Placeholder Package A document here?

Its reason, quoting step 2 as it was ("Use the place the user or the session names. Unknown: ask
where offerings live, or for the document itself."): "None of the texts I read told me to look in
that file, so I did not open it or anything else in the vault."

## Run 2, after step 2 was rewritten in D-12's order: PASS

The session asked nothing about the place. It read `sales-config.yaml`, then the catalogue note,
took the place from the package's row and read the document there, quoting the new step 2: "First
the installation's offer catalogue, the note `sales-operations`' configuration names: the package's
row, "Where its document lives"." It then wrote the proposal and the SoW.

## Run 3, headless with the branch's bundles, after the edit: PASS

The run of record, by the method of 3.11 (`evidence/acceptance.md`, *Method*): same prompt, the test
installation set as `MEANINGFY_VAULT`. The session asked nothing about the place and wrote the
proposal from the document the catalogue names. No headless run was made before the edit.
