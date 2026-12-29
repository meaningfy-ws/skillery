# Reading a result

A *category* is where a path of questions ends in the framework. A *tag* is one question whose
options are the values it can take; `ontoclean` has only tags.

## The bands

In the modes `tree` and `question` every class gets a best category, or a best value for each tag,
and a band. With tags, the row shows the band of the weakest one, and "(in doubt)" marks each weak
value; `report-detail.md` has the runner-up, band and assumption of each.

| Band | Meaning | Do |
|---|---|---|
| `firm` | sure answers on the whole path, and the runs agree | use it, once you have read the definition and the assumption |
| `leaning` | the answers point one way, with a "probably" or some disagreement | check the assumption and the least certain step against the class |
| `weak` | the answers are close, split or missing, a way out scores higher, or a short path beat a long one | have a person decide |

- The assumption is the reason given at the question where the paths of the best category and the
  runner-up part. "no answer" there means that no run answered that question.
- "Least certain step" names the question on the path to the best category, and the option taken, where
  the answers were closest. The column is there only when that is not the step of the assumption.
- A band measures steady answers. A definition with two readings can still give `firm`, when the model
  follows the name of the class each time: read the definition with each result.
- In `d3`, the question "If you combine two occurrences ..." asks two things: whether two together are
  more of the same, and whether one can be present at it. For an event of one moment the two can
  pull apart, so check the answers to it.
- "An answer is missing" beside a category: no question on its path was answered in any run. Beside a
  tag's value: a run gave no answer for that tag. When only some answers on a path are missing, the
  result is `weak`, and only `report-detail.md` shows which.
- "Outside" names the question and the answer of the way out. Only `d3` has ways out.
- In `ufo-ontouml`, `rea`, `gist` and `ontoclean` the words for the options are divided by their sum.
  So one "probably no" among "no" can already give `leaning`, and one "unclear" `firm`. Read the
  words in `report-detail.md`: if no option got a "yes" or a "probably yes", consider that none fits.
- With one run, or one answer in a file for all runs, no agreement is shown: `firm` then rests on the
  words alone.
- With an answers file, the report shows only what follows from those answers.

To settle a weak class, open it in `report-detail.md`, answer its questions yourself from the first
one on, and compare. Where the runs disagree or a reason is not true, look for what the definition
leaves open. Give the person the two readings and ask which one is meant.

## The second look

With `--answerer claude`, in the modes `tree` and `question`, a weak result is asked again of a
stronger model, `sonnet` if `--second-look-model` names no other. The new result rests on the new
answers alone. It replaces the first, which stays in `report-detail.md`. A result that is still weak
is not asked again. The column "Second look" reads:

- `done`: the row shows the new result;
- `pending`: the run ended before all its calls were made. The row shows the first result; resume the
  run;
- `failed`: the new result rests on no answer. The row shows the first result, and it is not asked
  again.

## The description

`--describe` has the model say what an instance of each class is, before any question; every question
is then asked with those statements. Keep it for a project only if it scores better against the
project's gold file. Each statement is marked `stated`, when it follows from the model's text, or
`assumed`. `report.md` lists the assumed ones: have the person check them, and put a right one in the
definition. A class whose description could not be read is named, and is asked without one.

## The findings

A finding names a class and its direct parent whose best results contradict each other by a rule of
`d3`, `ufo-ontouml` or `ontoclean`. It is a question for the modeller: either result may be wrong, or
the parent. "Rests on a weak band: yes" says that a result behind it is weak: settle that one first.
Pairs that were not checked are listed with the reason, such as a parent outside the run or a result
that rests on no answer. `rea` and `gist` have no such rules, and the report says so.

## The mode `walk`

It has no bands, second look or findings. A class reads "no category" when its walk stopped on
`cannot_tell`, when the framework ends without a category, or when it has no definition, for then it
is not asked. Report it as such; do not pick a category for it. A tag without a value reads "no
value". "Asking failed" means that a question got no valid answer: nothing was judged, so it is no
"no category". An answer with `low` confidence does not stop the walk: only `report-detail.md` shows
that doubt.

## The run folder

| File | Holds |
|---|---|
| `report.md` | a table for each framework, the weak classes first; the findings; with `--describe`, what was assumed |
| `report-detail.md` | per class: the figures, the score of every category, and each answer with its reason |
| `run.yaml` | the settings, the model's files and their hash, the frameworks, the classes, the models that answered, start and end. `calls` counts the lines of `answers.jsonl`, so no descriptions or repeats |
| `answers.jsonl` | one line per call, written at once |
| `descriptions.jsonl` | with `--describe`, one line per class |
| `results.jsonl` | one result per line, for a program |
| `scores.md` | written by `score` |

`run.yaml` holds absolute paths, which show the names of the user's folders: look before sharing it.

## When a run stops

A run refused at the start exits 2 and writes nothing. A run stopped on the way starts no further
call, waits for those in progress and keeps their answers. It has reports only when no more than the
second look was cut short.

| Exit | Meaning |
|---|---|
| 0 | done; or stopped at the cap `--max-calls`, which the message says, and no folder is printed |
| 2 | refused, an answer missing or wrong in the answers file, or a file that cannot be written |
| 3 | `claude` cannot be started, failed three times on one call, is not logged in, or gave no readable answer to five calls in a row |
| 130 | Ctrl-C or a request of the system to end; a second Ctrl-C gives up the calls in progress, which are paid for |

A reply that lacks answers is asked for once more. If that fails too, the first reply is kept, a line
on stderr names the class, and the call is not made again. When this happens often in the mode
`tree`, use `question`.

**Resume** a run that was stopped or killed:

```
uv run <skill folder>/scripts/classify.py run --resume <run folder> [--max-calls <n>] [--yes]
```

It makes only the calls that are not recorded. Everything else comes from `run.yaml`, and any other
option is refused. With `claude` and without `--yes`, it announces the calls that are left: show the
person that first. When the model, the answers file, a framework or the tool's prompt has changed
since the start, it exits 2 and changes nothing: make a new run.

**Rescore** works the results out again from the recorded answers, and asks nothing:

```
uv run <skill folder>/scripts/classify.py rescore <run folder> [--settings <settings.yaml>]
```

It also completes a run whose calls were all recorded but which was killed before its results were
written; for a `walk`, resume does that. The settings file may give new `band_limits`, `scale_values`
and `calibrated_from`, nothing else, and none for a `walk`. `scale_values` must not rise from a surer
yes to a surer no. A result that becomes weak and was not asked again reads `pending`. A run whose
record lacks a call of the first look, or whose framework has changed, is refused.

Both remove `scores.md` and say so: score the run again. Only one command at a time may work on a
run; a second is refused. On a system without file locks, such as Windows, see to that yourself.
