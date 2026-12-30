# A gold set for a project

A gold set holds a person's own labels for some classes, to measure results against. The skill ships
none: each project makes its own, and its figures hold for that project's labels only.

## Make the set

Take about 30 classes and one framework, the one the project cares about most.

**1. The tool draws the classes**, at random, so that nobody picks the easy ones:

```
uv run <skill folder>/scripts/classify.py worksheet <model file or folder> \
  --framework <id> --out <new file.md> [--size <n>] [--seed <n>]
```

It takes 30 classes if no size is given, at least one from each module while the size allows, and all
of a smaller model. An existing `--out` is refused, so a filled
sheet is safe.

**2. The sheet is blind.** It has each class with its definition, parents and slots, and the
categories or tags of the framework; no answer of the tool.

**3. A person labels**, before looking at any result; never fill the sheet for them. Per class, or
per tag: one category; two when both are defensible, the first choice first; or "none fits". Then
write the labels in `gold.yaml`, in the project:

```yaml
model: Lending library
model_version: "1.0"
labelled_by: A. Reader
labelled_on: 2026-12-29
checked_by: nobody yet
entries:
  - {class: BookLoan, framework: d3, categories: [accomplishment, process]}
  - {class: CopyCondition, framework: d3, none_fits: true}
  - {class: BookCopy, framework: ontoclean, tag: rigidity, categories: [rigid]}
```

All five fields at the top are needed. For `ontoclean`, make one entry for each `tag`; its value
`none` goes in `categories`, while `none_fits` says that no value fits.

**4. A second person checks the disagreements only.** After a run, list the classes where the label
and the tool's best category differ. Show each with its definition and both categories, in mixed
order, without saying whose is whose. The second person picks one, both or neither:

| Pick | In `gold.yaml` |
|---|---|
| one | that category |
| both | both, the preferred one first |
| neither | what the two persons then settle together: another category, or `none_fits: true`. If they cannot, take the entry out and say so beside the scores |

Put the second person in `checked_by`. A mistake that the first person and the tool share stays
unseen.

**5. The file stays in the project**, with who labelled, who checked, the date and the version of the
model.

**Why 30, and what it cannot tell.** In any random sample of 30, a share between a half and four
fifths is known to within about 14 to 18 points either way (95% margin). That tells a method that is
right half the time from one that is right four times in five. It does not tell 70% from 80%: that
needs 100 to 200 classes.

## Label under D3

The D3 sheet has only the names of the categories. Give the person two texts with it:

- the questions on the path to a category, in `assets/frameworks/d3.yaml`. In this tool they decide;
- [WonderWeb Deliverable D18, "Ontology Library"](https://www.loa.istc.cnr.it/old/Papers/D18.pdf), by
  Masolo, Borgo, Gangemi, Guarino and Oltramari, the source of DOLCE. Page numbers as printed; the
  file's are 6 higher.

| In D18 | For |
|---|---|
| Figure 2, page 14 | the tree of all categories |
| Table 1, page 15 | examples of each leaf category |
| 3.2, pages 14 to 19 | things and happenings (endurants and perdurants), qualities and regions, abstract entities |
| 3.4.1 and 3.4.2, pages 22 to 24 | physical and non-physical things, matter and features; agentive, social and mental objects |
| 3.4.3, page 24 | the four kinds of happening: state, process, achievement, accomplishment |

Of the 19 categories of D3, 12 have their row in Table 1. The other seven:

| D3 | Look for |
|---|---|
| Social Object | the rows Non-agentive Social Object, Social Agent and Society, which D3 does not tell apart |
| Spatial Location, Temporal Location | the rows Physical Quality and Temporal Quality, which are wider; "Space and time locations as special qualities", page 18 |
| Space Region, Time Interval | the rows Physical Region and Temporal Region, which are wider |
| Set, Fact | no row; only Figure 2, and 3.2.3 calls them indicative |

So Table 1 has examples that D3's questions lead to a way out: the weight of a pen is a Physical
Quality there, and has no category in D3. Label such a class "none fits".

## Score, compare, set the limits

```
uv run <skill folder>/scripts/classify.py score <run folder> --gold <gold.yaml>
uv run <skill folder>/scripts/classify.py compare <run folder> <run folder>... \
  [--gold <gold.yaml>] --out <new file.md>
```

`score` writes `scores.md` in the run folder; the run must have every class of the gold file.
`compare` writes one column per run, and the settings that differ. A run on another model or other
classes than the first is "not comparable" and not scored. Entries of a framework that the run did
not use are counted as not scored: look there for a misspelt id.

- "Best category right" counts the labels, of tags too, that the run agrees with. "None fits" has its
  own row.
- "Best category or runner-up right" leaves out tags with two values: one of them is always right.
- "Asking failed" counts what no answer came for. It is never right, and not in "No category".
- "Wrong ones marked weak" and "Firm ones right" say whether the bands help.
- The table of questions shows where the answers leave the path to the label: look there first, at
  the definitions and then at the question.
- The figures on bands, the runner-up and the mean share say nothing of a `walk`. The mean share
  counts each tag as one result.
- Quote a share with its count, "4 of 7", and as this project's only.

To set the limits, copy the run folder, so that you can compare. Write new `band_limits` or
`scale_values` in a settings file (`assets/examples/settings.yaml` explains them). Then `rescore` the
copy with it, `score` and `compare`. Only when you keep values that were set from the gold file, name
that file in `calibrated_from` and rescore once more: the reports then drop "not calibrated".
Limits set and measured on the same classes look better than they are. Measure them on classes that
did not serve to set them.

## Upload to Langfuse

```
uv run <skill folder>/scripts/classify.py upload <run folder> --gold <gold.yaml>
```

This sends data off the computer, to the server in `LANGFUSE_BASE_URL` and only there. **Ask first:**
name that host to the person, say that class names may be confidential, and wait for their yes.

- **Sent**, for each gold entry of a framework the run used: the class name, framework, tag, the
  person's label, the tool's best category or value, the band, the second look, whether asking failed,
  and `right` (1 or 0), or for "none fits" `doubt-shown`: whether the tool showed doubt. Also the
  model's name and version from the gold file, the run folder's name, the run's start, and whether
  its bands are calibrated.
- **Not sent:** definitions, slots, parents, reasons, descriptions, paths, or who labelled or checked.
- It needs `LANGFUSE_BASE_URL` (https, or http on this computer only), `LANGFUSE_PUBLIC_KEY` and
  `LANGFUSE_SECRET_KEY` in the environment. Never show a key or write it in a file of the project.
- It makes or updates the dataset `concept-classification: <model>` and one experiment named after
  the run folder. Upload when the labels are settled: the same entries sent again overwrite, but an
  entry taken out, or changed to or from "none fits", leaves its old score there. It writes no file.
- Exit 2: refused, and nothing was sent. Exit 3: the server could not be reached or refused, and part
  may have arrived; give the same command again.
