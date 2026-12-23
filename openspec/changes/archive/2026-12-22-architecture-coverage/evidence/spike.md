# Spike: two target kinds, and an include with no table

Run 2026-12-22 by the planner in `/tmp/claude-1000/architecture-coverage-spike/`, outside the
repository. Throw-away: nothing of it is kept in the repository.

## Environment

`uv venv ci && uv pip install linkml==1.12.1` (linkml-runtime 1.12.2, the CI pin), and the
repository's `.venv` (1.11.1). Both gave the same lines. Antora 3.1.14, from the scaffold's own
`docs/package.json`.

## Several kinds

Question (a): how does one relation name two or three kinds? The whole text: `schema.md#risk-links`.

**Answer: the slot's range is the abstract class `Record`, a pattern on the slot names the allowed id
forms, and the script resolves `Record` as the union of all ids.** One line of logic changes in
`check_records.py`; `RELATIONS` keeps one target per slot, so `render_records.py` and the string form
other changes write stay valid.

```diff
 RELATIONS = {
-    "Driver": {"shapes": "Decision"},
+    "Driver": {"shapes": "Decision", "owned_by": "Stakeholder"},
     "UseCase": {"refines": "UseCase"},
-    "Component": {"depends_on": "Component"},
+    "Contract": {"guarded_by": "CrossCuttingRule"},
+    "Component": {"depends_on": "Component", "runs_on": "Node"},
     "Decision": {"supersedes": "Decision"},
+    "Risk": {"concerns": "Record", "mitigated_by": "Record"},
 }
...
            for cls, name in table_of.items()}
+    ids["Record"] = set().union(*ids.values())
```

In the schema: `concerns` has the pattern `^(C-[0-9]+|ADR-[0-9]{4})$`, `mitigated_by` has
`^(XC-[0-9]+|ADR-[0-9]{4}|CT-[0-9]+)$`, both `range: Record`, `multivalued: true`. The risk rule is
one class rule with `equals_string_in: [planned, present]` on `status`.

Run: `ci/bin/python states.py new`, each state on a fresh copy of the extended fixture. Every line
printed:

```text
0b the extended valid set: exit 0, nothing
1  components.csv: C-1: runs_on: cites DN-9, which no Node defines
2  risks.csv: RK-1: concerns: cites C-9, which no Record defines
3  risks.csv: RK-1: mitigated_by: cites ADR-0099, which no Record defines
4  contracts.csv: CT-1: guarded_by: cites XC-9, which no CrossCuttingRule defines
5  drivers.csv: DR-5: owned_by: cites SH-9, which no Stakeholder defines
6  risks.csv: RK-1: priority: 'priority' is a required property in /
7  risks.csv: RK-1: measure: 'measure' is a required property in /
8  risks.csv: RK-1: kind: 'issue' is not one of ['risk', 'debt', 'threat'] in /kind
9  concerns names XC-1:      risks.csv: RK-1: concerns: 'XC-1' does not match '^(C-[0-9]+|ADR-[0-9]{4})$' in /concerns/0
10 mitigated_by names C-1:   risks.csv: RK-1: mitigated_by: 'C-1' does not match '^(XC-[0-9]+|ADR-[0-9]{4}|CT-[0-9]+)$' in /mitigated_by/0
11 priority 0:               risks.csv: RK-1: priority: '0' does not match '^[1-9][0-9]*$' in /priority
12 planned, both empty:      two lines, priority and measure
13 draft, both empty:        exit 0, nothing
14 draft, kind empty:        risks.csv: RK-1: kind: 'kind' is a required property in /
15 runs_on names C-2:        components.csv: C-1: runs_on: cites C-2, which no Node defines
16 node, no environment:     nodes.csv: DN-1: environment: 'environment' is a required property in /
17 measure is one space:     risks.csv: RK-1: measure: ' ' does not match '\\S' in /measure
18 environment is one space: nodes.csv: DN-1: environment: ' ' does not match '\\S' in /environment
20 driver priority 0:        drivers.csv: DR-5: priority: '0' does not match '^[1-9][0-9]*$' in /priority
21 no expectation:           exit 0, nothing
22 no runs_on:               exit 0, nothing
23 node id N-1:              nodes.csv: N-1: id: 'N-1' does not match '^DN-[0-9]+$' in /id
24 stakeholder id S-1:       stakeholders.csv: S-1: id: 'S-1' does not match '^SH-[0-9]+$' in /id
25 eight columns, present:   three lines, kind, priority and measure
26 eight columns, draft:     one line, kind
```

States 1 to 8 are the Success measure: 8 of 8, one line each. `render_records.py`, with two lines added to
`ROOT_SLOTS`, wrote every relation as a triple (`runs_on`, `concerns` to `C-1` and `ADR-0001`,
`mitigated_by` to `XC-1`, `ADR-0001` and `CT-1`, `guarded_by`, `owned_by`): 5 of 5.

Two facts for the PLAN: `priority` is a string with a pattern, because every CSV cell reaches LinkML
as a string; and today's fixture fails the new schema (RK-1: `kind`, `priority`, `measure`), so its
row is filled before the rule lands.

### Mixed versions

| Script | Schema | Result |
|---|---|---|
| new | old, a node row present | traceback, `ValueError: No such class: "Node"`, exit 1 |
| new | old, `nodes.csv` and `stakeholders.csv` with a header only | nothing, exit 0 |
| old | new, relations filled | one line per new relation cell, `is not of type 'array', 'null'`, exit 1 |

## Missing include

Question (b): what does an include of a missing table do to the site build?

**Answer: the build passes and publishes a broken section; so the scaffold ships each included table
with its header only.** On a fresh product scaffold (`make install-antora`, `make build-docs`), with
a section including `example$nodes.csv` added to the page:

| `nodes.csv` | `make build-docs` | with `--log-failure-level=warn` | The page |
|---|---|---|---|
| absent | exit 0, one logged error, `target of include not found: example$nodes.csv` | exit 1 | "Unresolved include directive in modules/architecture/pages/index.adoc" |
| header only | not run | exit 0, no message | the column names, no row |
| one row | not run | exit 0, no message | the row (`DN-1`, `Application server`) |

`make build-docs` does not pass that flag today; `generated-views` D-7 adds it.

The page as `texts.md#page-sections` gives it, all eight includes, was then built with the flag: exit 0
and no message with headers only, and again with rows, which the page shows.

## Prose budget

`bytes.py` applied the edits of `texts.md#architecture-skill` to the skill's text in memory: body plus
references go from 24,120 to 24,469 bytes; `make lint` fails above 24,576.
