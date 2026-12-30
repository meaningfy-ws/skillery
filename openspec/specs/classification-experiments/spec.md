# classification-experiments Specification

## Purpose

Keep each classification run as a record that can be scored again without a new call, and let a project
measure and compare its runs against a gold set that people made.

## Requirements

### Requirement: Every run leaves a record in the project folder
Each run SHALL write `run.yaml`, `answers.jsonl`, `results.jsonl`, `report.md` and `report-detail.md` in its run folder, by default `classification/runs/<date>-<name>/` beside the model. `answers.jsonl` SHALL hold each answer in clear with its class, framework and run. A command SHALL NOT write outside its output folder, and a new run SHALL NOT write into an existing run folder.

#### Scenario: A finished run
- **WHEN** a run ends
- **THEN** its folder holds the five files and `run.yaml` records the settings, the hash of the model's files, the framework versions and the calls made

#### Scenario: An existing run folder
- **WHEN** a new run names an output folder that exists
- **THEN** the command exits with code 2 and the folder is unchanged

### Requirement: Results follow from the recorded answers and settings
The results SHALL be a function of `answers.jsonl`, `run.yaml` and the framework files alone. A rescore SHALL make no call and SHALL NOT read the model, and `run --resume <run folder>` SHALL continue a run from its record without repeating a recorded call. `results.jsonl` SHALL hold one line for each class and framework.

#### Scenario: A rescore
- **WHEN** a finished run is scored again with `rescore` and the model's files are gone
- **THEN** no call is made and every result line is the same

#### Scenario: An interrupted run
- **WHEN** a run stopped by its call cap is continued with `run --resume <run folder>`
- **THEN** only the calls not yet recorded are made and each class has one result line

#### Scenario: A changed model
- **WHEN** a run is resumed after a file of the model changed
- **THEN** the command exits with code 2 and asks for a new run

#### Scenario: A rescore with new limits
- **WHEN** a rescore with other band limits makes a result weak that had no second look
- **THEN** the result is marked `pending` for the second look and no call is made

### Requirement: The gold set belongs to the project
The gold set SHALL be a file `gold.yaml` of the project that names the model, its version, who labelled and checked it, and the entries, each with a class, a framework and either one or two categories or `none_fits: true`. The skillery repository SHALL NOT hold a gold set or an accuracy figure.

#### Scenario: An unknown entry
- **WHEN** a gold entry names an unknown class or category
- **THEN** `score` exits with code 2 and shows the entry

#### Scenario: The shipped repository
- **WHEN** the skillery repository is reviewed
- **THEN** it holds the format of the gold set and no project's gold set or accuracy figure

### Requirement: The worksheet is random and blind to the tool
The command `worksheet` SHALL draw classes at random: one from each module while the size allows, the rest from all classes left. The sheet SHALL NOT hold any answer of the tool.

#### Scenario: A worksheet beside a run
- **WHEN** a worksheet of 4 classes is drawn for a model that has a run folder
- **THEN** it holds 4 classes and the categories of the framework, and no answer of the tool

#### Scenario: A small model
- **WHEN** the model has fewer classes than the size asked
- **THEN** the sheet holds all of them

### Requirement: Runs are scored against gold and compared
The command `score` SHALL report the share with no category, the share weak, the share of gold entries whose best is right and whose best or runner-up is right, the share per question, the share of wrong ones marked weak, the share of firm ones right, the mean share of runs and the calls, with `none_fits` entries on a line of their own. The command `compare` SHALL put the runs in one table with the settings that differ.

#### Scenario: A scored run
- **WHEN** a run is scored with a gold file
- **THEN** `scores.md` holds these measures and counts the `none_fits` entries on a separate line

#### Scenario: Runs that are not comparable
- **WHEN** two compared runs differ in model hash or class set
- **THEN** the run that differs is marked "not comparable"

### Requirement: The upload to Langfuse is optional
The command `upload` MAY send the gold entries and a run to Langfuse, and the files SHALL stay the record. No other command SHALL depend on Langfuse.

#### Scenario: Langfuse not set up
- **WHEN** `upload` is run without the connection variables
- **THEN** it names the missing variables and exits with code 2, and the run files are unchanged
