# The draft from the narrative

From the user's story, draft in one pass the use cases, architecture drivers, model and example
instances. Never ask the user to define terms one by one. They see no LinkML. The draft is
unreviewed: never call the model validated.

## The step

1. Draft in a scratch folder outside the repository. Every class, attribute, slot, enumeration,
   value and `slots` entry you add, an `id` identifier aside, carries `annotations.source`: a quote
   of at least two words the user typed (`slot_usage` for a use of an existing slot). The quote asks
   for the element; a detail of one example does not. Add nothing "every system has", and no
   `required` or other constraint their words do not ask for. An existing model of this repository is
   drafted onto: keep it whole, comments included, and leave its elements as they are. An imported
   one stays unchanged; what it lacks goes to the seed. A scaffold's placeholder class (`Thing`,
   "Replace with the first real domain entity") is not part of the model: remove it and draft the
   real classes under their own names.
2. Keep the words file, `words.md`, beside it: only what the user typed, verbatim (story, answers,
   corrections), each reply appended before you act on it, the go too. Never your read-back.
3. Check (below). What has no quote is removed, or goes into the session's one question round. A
   bare yes to something you proposed is no quote: ask them to say it in a sentence, or leave it out.
4. After the round, update and check again. Then put into the read-back: the terms in plain words,
   permissible values among them; two or three example records; the needs heard, as a list of its
   own under that name, apart from the story claims (none: say so); the diagram. Ask
   "what is wrong or missing?" and say it is a draft nobody has reviewed, what comes next and the
   options.

Instance values come from the user's own examples; with none, the round asks for two real cases.
Never write a real person's data or a credential into an instance: ask for a changed value.
A driver is written only for a need the story states. Ask what it leaves open with the questions for
users and scale, integration and security in `architecture`'s
`references/business-requirements-to-architecture.md`: who may see the data, for one. A story too
thin for one quoted class: ask in the round; draft nothing made up and show no diagram.

## The check

```bash
uv run <skill>/scripts/check_draft_trace.py [--base <schema>] <schema> <words file>...
```

Run it after every draft or model edit, before showing anything. `--base` is the model as it was
before the draft: the untouched files before the go; after it, a copy of the model folder at the
branch's start. Exit 1: each line names an element to remove or ask about; never add a sentence to
the words file for the user. Exit 2, or no `uv` or LinkML: say the draft cannot be checked or drawn
and why, show none as checked, and let the user go on with terms and records, or stop.

## The diagram

`uv run gen-erdiagram <model>` prints a fenced `mermaid` block. Generate it at every showing, put it
in the reply as printed, overwrite `diagram.md` beside `words.md` in the scratch folder with the
same block, and give that file's full path in the reply. Never draw or edit it by hand and never
commit it. If it does not render for them, give the file's path; terms
and records stand beside it.

The user corrects in their own words. Append the words, change the model (never the diagram), check,
and show the new diagram, with what comes next and the options. Permissible values are not in it:
say so when only a value changed.

- At the read-back a correction confirms only the corrected claim.
- After the go, a screen correction that changes the model shows the new diagram in that turn, with
  no new question round.

## On the go

Move the draft to its homes, then run the record and model checks.

| Repository | Use cases and drivers | Model and instances |
|---|---|---|
| has `architecture/` | rows of `use-cases.csv` and `drivers.csv`, status `draft`, strength `generated` | the model's home, as `conceptual-modelling` names it |
| has none | no row; the needs stay in the story file, and the seed says them in words | `prototype/model/`, always kept at a promotion or a change of medium |

A driver row: `source` is who said it and the date, `confirmation` the quote; `shapes`, `owned_by`
and `priority` stay empty. A project whose scaffold has no drivers table: the record check fails on
the schema; say the rows are unchecked and the scaffold needs updating.

`words.md` moves to `openspec/changes/<id>/inputs/seeds/words.md`. On a resume, read the files on
the branch, run the check, say the status and show the diagram again. Before the go nothing was
recorded: a lost scratch folder means the round again.

## At a promotion

The read-back and the diagram corrections do not validate the model. The technical owner reviews its
definitions before approving, and the seed names the reviewer and the date; without that review
nothing is promoted.
