# Generation, custom templates and automation

The LLM authors the YAML; a fixed `make` toolchain renders the targets, outside the LLM path. Never
hand-edit a generated file: change the schema or the template. `make check-models` fails on drift (`quality-gates.md`).

## The `make generate-models` bridge

The targets `generate-models` and `check-models` are in the Makefile that `project-setup`
scaffolds; do not write them again. One run writes Pydantic, JSON Schema, OWL and SHACL from
`$(MODEL_SCHEMA)` into `$(MODEL_DIR)/generated/`, and a failed run leaves the old files. A project
changes two things in its own Makefile:

- `PYDANTIC_FLAGS`, the flags of `gen-pydantic`, for custom templates:
  `PYDANTIC_FLAGS ?= --meta None --template-dir templates/`.
- `model-extra`, its own generators and its `ruff` pass. It is one shell command that writes into
  the folder `$(1)`, so both targets cover it:

```makefile
define model-extra
mkdir -p "$(1)/neo4j" && \
uv run python scripts/gen_neo4j_constraints.py $(MODEL_SCHEMA) --profile community > "$(1)/neo4j/constraints.cypher" && \
uv run ruff check --select F401 --select I --fix "$(1)/model.py" && uv run ruff format "$(1)/model.py"
endef
```

Pin the LinkML version (a codegen dependency, not a runtime one): generators change output between
minor versions, so an unrelated bump must not silently regenerate different code. Bump, regenerate,
diff, then accept.

## Custom generator templates

`gen-pydantic --template-dir` with a Jinja override makes every generated model inherit the
project's strict base instead of LinkML's `ConfiguredBaseModel`, so house conventions are defined
once in hand-written code (from `mapping-suite-sdk`):

```jinja
{# templates/class.py.jinja #}
{% if bases == "ConfiguredBaseModel" %}
class {{ name }}(PydanticModel):        {# the project's strict base #}
{% else %}
class {{ name }}({{ bases }}):
{% endif %}
```

```python
class PydanticModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        validate_assignment=True,
        validate_default=True,
        use_enum_values=True,
        populate_by_name=True,
    )
```

Keep override templates minimal: swap the base, strip LinkML meta noise. A custom generator for any
language subclasses LinkML's `Generator` (or walks the schema with `SchemaView`), a pure function of
the schema, and joins `make generate-models` and the freshness check.

## Automation, diagrams included

Every transformation is a `make` target, never an ad hoc command, diagrams included
(`generate-model-view`: `gen-plantuml` to `diagrams/`, `gen-json-schema` to `schemas/`). Generate
only what something consumes.

## Per-module artefacts, not one merged output

A multi-module project generates one artefact per schema, mirroring its path: walk the schema tree,
same temp-file-then-`mv` rule.

```makefile
generate-models-recursive:
	find $(SCHEMA_PATH) -name '*.yaml' | while read -r f; do \
	  rel=$${f#$(SCHEMA_PATH)/}; out=$(PKG)/$${rel%.yaml}.py; \
	  mkdir -p "$$(dirname "$$out")"; \
	  gen-pydantic --meta None --template-dir $(TEMPLATES)/ "$$f" > "$$out.tmp" && mv "$$out.tmp" "$$out"; \
	done
```

`schema/<domain>/<name>.yaml` → `<pkg>/<domain>/<name>.py`. One schema file per aggregate, split by
bounded concept. Scaffolding this layout is `project-setup`'s.

## Enable-on-demand targets

First-class: Pydantic, JSON Schema, OWL, SHACL. The rest only when a project consumes them: TypeScript (`gen-typescript`), SQL DDL or SQLAlchemy (`gen-sqlddl`/`gen-sqla`; the
repository around the ORM stays hand-written in `adapters/`), docs (`gen-doc`), JSON-LD context
(`gen-jsonld-context`), Neo4j (below), and further custom generators.

### Neo4j constraints and neomodel OGM

Two custom generators ship in `scripts/linkml_neo4j/`, tested by
`tests/test_linkml_neo4j_generators.py`; enable them for a Neo4j target.

- `gen_neo4j_constraints.py` emits Cypher DDL: uniqueness, existence and type constraints, and
  `CREATE INDEX` for a slot annotated `neo4j_index: true`. On Neo4j Community use
  `--profile community` (uniqueness and indexes, the proven subset; the default `full` adds the
  rest; state in the module docstring). No relationship constraints, no validation (`gen-neomodel`'s).
- `gen_neomodel.py` emits neomodel `StructuredNode` classes mirroring `is_a` (abstract classes become
  `__abstract_node__ = True` bases, so an abstract range resolves). An `any_of` range is a
  comment, not enforced. neomodel reserves `id`, `deleted` and `element_id`: an `id` slot becomes
  `id_`, `db_property` keeping the Neo4j key.

```bash
python scripts/gen_neo4j_constraints.py <schema> --profile community > <folder>/neo4j/constraints.cypher
python scripts/gen_neomodel.py <schema> > <folder>/neomodel/ogm.py
```

Needs `linkml click jinja2 neomodel`; wire both into `model-extra` (above). A consuming repo gets a
snapshot from `project-setup` (`--neo4j`), refreshed with `--force` and a reviewed diff; inside
skillery, run them from `scripts/linkml_neo4j/`.

## Generated modules stay in the architecture

Generated `models` must not import `services`, `adapters` or `entrypoints` (`cosmic-python`).
Parallel versioned or variant model packages (v1/v2, per tenant) stay independent under
`import-linter`: codegen is no exemption.
