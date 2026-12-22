# Schema, script and sample text the tasks copy

Run whole on 2026-12-22 with LinkML 1.12.1 in `/tmp/claude-1000/architecture-coverage-spike/`; what it
printed is in `spike.md#several-kinds`. `Y` is `quality/architecture-records/records.yaml`. Each block
goes where its first line says.

## Nodes

Task 1.1. `environment` is free text and never blank, not an enum: environments differ per project.

```yaml
# slots:
  environment:
    description: The environment the node belongs to, such as production.
    pattern: '\S'
  runs_on:
    description: The nodes the component runs on.
    range: Node
    multivalued: true
# classes: Component slots, after depends_on
      - runs_on
# classes:
  Node:
    is_a: Record
    description: A place where components run, in one environment.
    slots:
      - environment
    slot_usage:
      id:
        pattern: '^DN-[0-9]+$'
      environment:
        required: true
# classes: Records attributes
      nodes:
        range: Node
        multivalued: true
        inlined_as_list: true
```

`check_records.py`: `TABLES["nodes.csv"] = "Node"`; `"Component": {"depends_on": "Component", "runs_on": "Node"}`.

## Stakeholders

Task 1.2. `expectation` is optional: an empty cell is a visible gap, not a failure.

```yaml
# slots:
  owned_by:
    description: The stakeholders who care about the driver.
    range: Stakeholder
    multivalued: true
  expectation:
    description: What the stakeholder expects of the architecture.
# classes: Driver slots, after shapes
      - owned_by
# classes:
  Stakeholder:
    is_a: Record
    description: A role with an interest in the architecture; its title is the role.
    slots:
      - expectation
    slot_usage:
      id:
        pattern: '^SH-[0-9]+$'
# classes: Records attributes
      stakeholders:
        range: Stakeholder
        multivalued: true
        inlined_as_list: true
```

`check_records.py`: `TABLES["stakeholders.csv"] = "Stakeholder"`;
`"Driver": {"shapes": "Decision", "owned_by": "Stakeholder"}`.

## Guard

Task 1.3.

```yaml
# slots:
  guarded_by:
    description: The cross-cutting rules that guard access to the contract.
    range: CrossCuttingRule
    multivalued: true
# classes: Contract slots, after file
      - guarded_by
```

`check_records.py`: `"Contract": {"guarded_by": "CrossCuttingRule"}`.

## Risk columns

Task 1.4. In this task `kind` has no `required` line; task 1.8 adds it.

```yaml
# enums:
  RiskKind:
    description: What a row of the risk table is.
    permissible_values:
      risk:
      debt:
      threat:
# slots:
  kind:
    description: Whether the row is a risk, a debt or a threat.
    range: RiskKind
  priority:
    description: A positive integer, 1 the highest.
    pattern: '^[1-9][0-9]*$'
  measure:
    description: What is done about it, or why it is accepted.
    pattern: '\S'
# classes: Risk, its description and slots
    description: A standing risk, debt or threat the design carries.
    slots:
      - kind
      - priority
      - measure
# classes: Driver slots, after owned_by
      - priority
```

## Risk links

Task 1.5.

```yaml
# slots:
  concerns:
    description: The components and decisions the row is about.
    range: Record
    multivalued: true
    pattern: '^(C-[0-9]+|ADR-[0-9]{4})$'
  mitigated_by:
    description: The rules, decisions and contracts that mitigate it.
    range: Record
    multivalued: true
    pattern: '^(XC-[0-9]+|ADR-[0-9]{4}|CT-[0-9]+)$'
# classes: Risk slots, after measure
      - concerns
      - mitigated_by
```

`check_records.py`: `"Risk": {"concerns": "Record", "mitigated_by": "Record"}`, and in
`dangling_references`, after `ids` is built:

```python
    ids["Record"] = set().union(*ids.values())  # a slot of several kinds; the schema's pattern names them
```

## RDF

Task 1.6. The two root attributes are in `Y` since 1.1 and 1.2. `render_records.py`, in `ROOT_SLOTS`:

```python
    "nodes.csv": "nodes",
    "stakeholders.csv": "stakeholders",
```

## Risk rule

Task 1.8. `kind` gains `required: true`; the class `Risk` gains:

```yaml
    rules:
      - description: A planned or present row has a priority and a measure.
        preconditions:
          slot_conditions:
            status:
              equals_string_in: [planned, present]
        postconditions:
          slot_conditions:
            priority:
              required: true
            measure:
              required: true
```

## Sample rows

Tasks 1.7 and 1.9 to 1.11, in `tests/fixtures/sample-project/architecture/modules/architecture/examples/`.
A new column goes after the last one; a row not named here gets an empty cell.

| File | Columns added | Cells |
|---|---|---|
| `risks.csv` | `kind,priority,measure,concerns,mitigated_by` | RK-1: `risk,1,Restore from the daily backup,C-1,XC-1` |
| `components.csv` | `runs_on` | C-1: `DN-1`; C-2 empty |
| `contracts.csv` | `guarded_by` | CT-1: `XC-1` |
| `drivers.csv` | `owned_by,priority` | DR-5: `SH-1,1`; every other driver empty |

`nodes.csv`, new:

```text
id,title,status,realised_by,read_by,read_on,confirmation_strength,confirmation,environment
DN-1,Application server,present,,Maria Ionescu,2026-12-21,reviewed,The deployment view shows the server.,production
```

`stakeholders.csv`, new:

```text
id,title,status,realised_by,read_by,read_on,confirmation_strength,confirmation,expectation
SH-1,Operations,present,,Maria Ionescu,2026-12-21,reviewed,The role is named in the drivers table.,Restarts without data loss
```
