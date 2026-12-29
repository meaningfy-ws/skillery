# concept-classification Specification

## Purpose

Propose, for every class of a conceptual model, a best category (for OntoClean, a value for each tag) in
each chosen framework, with the doubt shown, so that a modeller can decide what to change. The older
walk, which may end without a category, stays as the baseline. The tool never edits the model.

## Requirements

### Requirement: Every class gets a best category with its doubt shown
For each class and each framework that has categories, the tool SHALL give exactly one best category with a band, a runner-up and the assumption it rests on. It SHALL NOT end a result on "cannot tell".

#### Scenario: A doubtful class
- **WHEN** the answers for a class are doubtful or split between runs and the mode is `tree`
- **THEN** the result still names a best category, a runner-up, a band and an assumption
- **AND** no result reads "cannot tell" or "no category"

#### Scenario: Two leaves with equal scores
- **WHEN** two leaves have the same score
- **THEN** the one that comes first in the framework file is the best category

### Requirement: The model writes no number
The model SHALL answer with one word of a fixed scale and a one-line reason, and code SHALL compute every score. The default scale SHALL be `four` (yes 0.95, probably yes 0.75, probably no 0.25, no 0.05), and the setting `scale: five` SHALL add unclear 0.5.

#### Scenario: A number in a reply
- **WHEN** a reply holds "0.9" where a word is expected, after the call was asked once more
- **THEN** the answer is recorded as missing and the number enters no score

#### Scenario: The five-word scale
- **WHEN** a run is started with `scale: five`
- **THEN** the word "unclear" counts as 0.5 and the run records the scale

#### Scenario: Values in the wrong order
- **WHEN** a settings file gives a surer "no" a higher value than a surer "yes"
- **THEN** the command refuses it with exit code 2 and writes nothing

#### Scenario: A question answered twice
- **WHEN** a reply answers one question twice with the same words
- **THEN** it counts as one answer and the call is not asked again
- **AND** with different words the call is asked once more

### Requirement: One rule scores every shape of question
A question with options `Yes` and `No` SHALL take one word, and any other question and each OntoClean tag SHALL take one word for each option, whose values are divided by their sum. A way out of a framework SHALL be scored like a leaf, and each OntoClean tag SHALL be a separate choice.

#### Scenario: A way out scores higher
- **WHEN** a way out of a framework scores higher than the best category
- **THEN** the result keeps the best category and carries `outside` with the question and the option of the way out

#### Scenario: OntoClean tags
- **WHEN** a class is classified under OntoClean
- **THEN** each of the four tags has a best value and a band

### Requirement: The band comes from the steps and the runs
The band SHALL be one of `firm`, `leaning` and `weak`, from the lead at each step of the best path (the value of the option taken divided by the sum of that value and the next highest) and the share of runs that chose the best category. The limits SHALL be settings, by default 0.6, 0.5, 0.6, 0.9 and 0.8 as in the scenarios. No band SHALL come from a path's product.

#### Scenario: The weak band
- **WHEN** the lead at the deciding step is under 0.6, or the lowest lead on the path is under 0.5, or the share of runs is under 0.6, or a way out scores higher than the best category
- **THEN** the band is `weak`

#### Scenario: The firm band
- **WHEN** the band is not weak, the lowest lead is at least 0.9 and the share of runs at least 0.8
- **THEN** the band is `firm`, and otherwise `leaning`

#### Scenario: A missing answer
- **WHEN** an answer on the best path is missing in any run
- **THEN** the band is `weak`

#### Scenario: All runs agree
- **WHEN** all five runs answer "yes" or "no" alike along the path
- **THEN** the band is `firm`

#### Scenario: All runs say "probably"
- **WHEN** all five runs answer "probably yes" or "probably no" alike along the path, for a question of two options or of eight
- **THEN** the band is `leaning`

#### Scenario: A split at the deciding step
- **WHEN** three runs say "yes" and two say "no" at the deciding step
- **THEN** the band is `weak`

### Requirement: A report shows doubt first
Reports SHALL list weak results first, marked, and SHALL say the bands are not calibrated until a gold file calibrates them.

#### Scenario: A report with one weak result
- **WHEN** a report is written for a run with one weak result and `calibrated_from` is none
- **THEN** the report starts by saying that the bands are not calibrated
- **AND** the weak result is the first row of its table and is marked weak

#### Scenario: The weakest step is not the step of the assumption
- **WHEN** a step on the path to the best category has a lower lead than the step where the best two part
- **THEN** the report names that step, with its question and the option taken

### Requirement: A shipped framework file states where it comes from
Each framework file SHALL state its source, its licence and the day it was checked. The text of a copied question SHALL NOT be changed, and no BFO file SHALL ship.

#### Scenario: The shipped files
- **WHEN** the shipped framework files are read
- **THEN** each states its source, licence and check date, and none is for BFO

#### Scenario: A question off the main path
- **WHEN** an ask needs a premise to be answerable
- **THEN** the premise is a separate field and the question text equals the text in the file

### Requirement: A real run starts only with consent
With the answerer `claude`, the tool SHALL print the calls it will make, the model and the calls at once, and SHALL make no call without the flag `--yes`. Calls SHALL use the Claude subscription of the owner, and the tool SHALL NOT use a paid API.

#### Scenario: No consent flag
- **WHEN** a run with the answerer `claude` is started without `--yes`
- **THEN** the number of calls, the model and the calls at once are printed and no call is made

#### Scenario: The second look is on
- **WHEN** the run is announced with the second look on
- **THEN** the announcement says that the second look may add at most as many calls again

#### Scenario: A paid key in the environment
- **WHEN** `ANTHROPIC_API_KEY` is set where the run starts
- **THEN** the `claude` command is started without it

### Requirement: The tool proposes and never edits the model
The tool SHALL NOT change the model; the modeller decides what to do with a proposed category.

#### Scenario: After a run
- **WHEN** a run ends
- **THEN** the hash of the model's files is the same as before the run

### Requirement: The baseline walk stays available
The tool SHALL keep the imported walk as the mode `walk`, as the baseline to compare against.

#### Scenario: A stopped walk
- **WHEN** a run in the mode `walk` stops before a leaf
- **THEN** the report reads "no category" for that class
