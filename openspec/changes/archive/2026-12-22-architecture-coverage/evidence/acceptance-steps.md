# Steps of the acceptance run

Task 2.11, from the repository root. The scripts run directly against the repository's schema, because
`make check-records` in a scaffold fetches a released one. Results go to `evidence/acceptance.md`.

## Set up

```bash
R=$(pwd); P=$(mktemp -d)
Q=$R/skills/project-setup/assets/templates/quality
Y=$R/quality/architecture-records/records.yaml
S=$R/tests/fixtures/sample-project/architecture
bash skills/project-setup/scripts/scaffold.sh -p orders -n Orders -a product --no-lock --no-infra \
  --target "$P" --skip-existing
```

## Site with headers only, then with rows

```bash
(cd "$P" && make install-antora)
(cd "$P/docs" && npx antora --fetch --log-failure-level=warn antora-playbook.local.yml)   # exit 0, no message
cp "$S"/modules/architecture/examples/*.csv "$P/architecture/modules/architecture/examples/"
cp "$S/readers.txt" "$P/architecture/"
(cd "$P/docs" && npx antora --fetch --log-failure-level=warn antora-playbook.local.yml)   # exit 0, no message
grep -c "Unresolved" "$P/docs/build/site/orders/~/architecture/index.html"                # 0
```

The page shows `DN-1`, `SH-1`, RK-1's measure, "Restore from the daily backup", and the row of `XC-1`
under "Cross-cutting rules".

## The valid set and the eight states

```bash
.venv/bin/python "$Q/check_records.py" "$P/architecture" "$Y"; echo "exit $?"             # nothing, exit 0
```

For each state, copy `$P/architecture` to a new folder, edit the one cell there and run the same
command on the copy. Each prints exactly the line given, exit 1:

| State | Table, row | Cell set to | Line printed |
|---|---|---|---|
| 1 | `components.csv`, C-1 | `runs_on` = `DN-9` | `components.csv: C-1: runs_on: cites DN-9, which no Node defines` |
| 2 | `risks.csv`, RK-1 | `concerns` = `C-9` | `risks.csv: RK-1: concerns: cites C-9, which no Record defines` |
| 3 | `risks.csv`, RK-1 | `mitigated_by` = `ADR-0099` | `risks.csv: RK-1: mitigated_by: cites ADR-0099, which no Record defines` |
| 4 | `contracts.csv`, CT-1 | `guarded_by` = `XC-9` | `contracts.csv: CT-1: guarded_by: cites XC-9, which no CrossCuttingRule defines` |
| 5 | `drivers.csv`, DR-5 | `owned_by` = `SH-9` | `drivers.csv: DR-5: owned_by: cites SH-9, which no Stakeholder defines` |
| 6 | `risks.csv`, RK-1 | `priority` empty | `risks.csv: RK-1: priority: 'priority' is a required property in /` |
| 7 | `risks.csv`, RK-1 | `measure` empty | `risks.csv: RK-1: measure: 'measure' is a required property in /` |
| 8 | `risks.csv`, RK-1 | `kind` = `issue` | `risks.csv: RK-1: kind: 'issue' is not one of ['risk', 'debt', 'threat'] in /kind` |

## The five relations as triples

```bash
.venv/bin/python "$Q/render_records.py" "$P/architecture" "$Y" https://example.org/orders/ "$P/records.ttl"
grep -E "arch:(runs_on|guarded_by|owned_by|concerns|mitigated_by) " "$P/records.ttl"      # five lines
```

`runs_on` names `DN-1`, `guarded_by` `XC-1`, `owned_by` `SH-1`, `concerns` `C-1`, `mitigated_by` `XC-1`.
