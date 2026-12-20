# Spike: do the LinkML generators render class rules and class annotations?

Run 2026-12-19 by the planner, during planning (DEC-1). The spike's code was kept outside the
repository, in a throwaway directory under `/tmp`, and deleted after the run.

## Question

Does LinkML 1.12.1 (the version `project-setup`'s `pyproject.toml.tmpl` pins) carry (a) a
class-level `rules:` block and (b) class annotations (`aggregate_root`, `value_object`, an
invariant) into the Pydantic and the SHACL it generates?

## Verdict

| Target | Class rule | Class annotations |
|---|---|---|
| Pydantic (`gen-pydantic`) | **No.** No validator is generated; an instance that breaks the rule is accepted | Kept only as inert metadata (`linkml_meta`) under the default `--meta`; **dropped** under `--meta None`, the form `generation-and-templates.md` uses. `value_object` does not make the model frozen |
| SHACL (`gen-shacl`) | **Partly.** Two rule patterns become an `sh:sparql` constraint whose message is the rule's `description`; any other rule is left out without a word on the console | Not emitted by default; `--include-annotations` emits them with a string literal in the predicate position |

The two SHACL patterns, read from `linkml/generators/shaclgen.py` (`_rule_to_sparql`) and seen for
the first:

- **Boolean guard:** a precondition with one slot whose `value_presence: PRESENT`, a
  postcondition with one slot whose `equals_string: "true"`.
- **Exclusive value:** a precondition on a slot with `equals_string`, a postcondition on the same
  slot with `maximum_cardinality`. Read in the code only; not run.

## Environment

```
mktemp -d /tmp/mb-spike-XXXX          # /tmp/mb-spike-aijd
uv venv -q .venv                      # uv 0.13.5, Python 3.13
uv pip install -q --python .venv/bin/python "linkml==1.12.1"
# installed: linkml 1.12.1, pydantic 2.14.4; later pyshacl, for the conformance check
```

## Schema

A copy of `tests/fixtures/linkml/synthetic/library.yaml` with these additions:

- `Loan`: `annotations: {aggregate_root: true, invariant_INV-1: "A returned loan has a return
  date."}`; two attributes `returned` (boolean) and `returnedOn` (date); two rules:
  - INV-1: precondition `returned: {equals_string: "true"}`, postcondition `returnedOn:
    {required: true}`;
  - INV-2: precondition `returnedOn: {value_presence: PRESENT}`, postcondition `returned:
    {equals_string: "true"}` (the boolean-guard pattern).
- `Dimensions`: `annotations: {value_object: true}`.

## Commands and observed output

```
.venv/bin/gen-pydantic library.yaml > out.py                     # exit 0
grep -c "validator(" out.py                                       # 0
```

```
# out.py, class Loan: the rules and annotations appear only inside linkml_meta
linkml_meta: ClassVar[LinkMLMeta] = LinkMLMeta({'annotations': {'aggregate_root': {'tag': 'aggregate_root', 'value': True},
                     'invariant_INV-1': {'tag': 'invariant_INV-1', ...
     'rules': [{'description': 'INV-1: a returned loan has a return date.', ...
returnedOn: Optional[date] = Field(default=None, ...
```

```
python -I check.py   →  Loan returned=True returnedOn=None accepted: True None      (breaks INV-1)
                        Dimensions assignment accepted (not frozen)
python -I check2.py  →  Pydantic: Loan returned=False returnedOn=2026-12-01 (breaks INV-2) accepted: False 2026-12-01
```

```
.venv/bin/gen-pydantic --meta None library.yaml > out_nometa.py   # exit 0
grep -c -E "INV-1|aggregate_root|value_object|rules" out_nometa.py   # 0
```

```
.venv/bin/gen-shacl library.yaml > out.shacl.ttl                  # exit 0, nothing on stderr
grep -n -E "sh:sparql|sh:message|sh:select" out.shacl.ttl
35:	sh:sparql _:c14n7 ;
205:	sh:message "INV-2: a loan with a return date is marked returned." ;
206:	sh:select "SELECT $this WHERE { OPTIONAL { $this <...returned> ?flag . } OPTIONAL { $this <...returnedOn> ?value . } FILTER ( ( !BOUND(?flag) || str(?flag) != \"true\" ) && BOUND(?value) ) }" .
# no constraint for INV-1
```

```
.venv/bin/pyshacl -s out.shacl.ttl -df turtle -sf turtle data.ttl     # a Loan with returned false and a returnedOn
Conforms: False
	Message: INV-2: a loan with a return date is marked returned.
```

(The run also reports a violation for `lib:b1` on `borrowedItem`, which concerns the fixture's
`any_of`, not this spike.)

```
.venv/bin/gen-shacl --include-annotations library.yaml > out.ann.ttl    # exit 0
50:    "aggregate_root"^^xsd:string true ;
51:    "invariant_INV-1"^^xsd:string "A returned loan has a return date."^^xsd:string .
167:    "value_object"^^xsd:string true .
```

```
.venv/bin/linkml-lint library.yaml      # default rule set, run during the plan attack
# 9 warnings, all standard_naming on the fixture's camelCase slots; none on the annotations or the rules
```

`gen-shacl --help` documents `--emit-rules` (default on): "recognised rule patterns (e.g.
boolean-guard) are translated into SHACL-SPARQL constraints".

## Not established

- Any version other than 1.12.1; the repository's own venv holds 1.11.1, not tried.
- Whether a strict RDF parser accepts the `--include-annotations` output (rdflib and pyshacl did).
- JSON Schema, OWL and the other generators.
- The exclusive-value pattern was read in the source, not run.

## What this decides (DEC-3, owner's answer to Q-2)

The annotations are adopted anyway. The skill states: on LinkML 1.12.1, a class rule renders into
SHACL only in the two patterns above and into Pydantic not at all; class annotations reach neither
target as a check. No generator template is written.
