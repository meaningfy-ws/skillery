# Quality checks

The shared, executable checks that a scaffolded project fetches at the release pin and runs
through `make check-quality`. This is the only prose file in `quality/`. It lists each check, the
tool that runs it, its file and the skill that owns the rule it checks. The rule text lives in
that skill; each check's message cites it.

To add a check, a source or a tool, see [`docs/development/quality.md`](../docs/development/quality.md).

| Check | Tool | File | Owner |
|---|---|---|---|
| SPARQL is not built from strings | Semgrep, gating | `semgrep/rules/mfy-sparql-built-from-strings.yaml` | `cosmic-python` (catalogue `AP-SPARQL-FROM-STRINGS`) |
| Exceptions live in `exceptions.py` | Semgrep, gating | `semgrep/rules/mfy-exception-outside-exceptions-module.yaml` | `cosmic-python` (catalogue `BP-EXCEPTIONS-MODULE`, `AP-EXCEPTIONS-EMBEDDED`) |
| No network call in unit or feature tests | Semgrep, gating | `semgrep/rules/mfy-test-network-call.yaml` | `cosmic-python` (testing checklist item 3) |
| RDF is compared as graphs, not strings | Semgrep, gating | `semgrep/rules/mfy-test-rdf-string-compare.yaml` | `cosmic-python` (testing checklist item 7) |
| No real sleep in tests | Semgrep, gating | `semgrep/rules/mfy-test-real-sleep.yaml` | `cosmic-python` (testing checklist item 12) |
| A dict is not a model | Semgrep, report-only | `semgrep/report-only/mfy-dict-as-model.yaml` | `cosmic-python` (catalogue `AP-DICT-AS-MODEL`) |
| No free string as a key or attribute name | Semgrep, report-only | `semgrep/report-only/mfy-free-string-key.yaml` | `cosmic-python` (catalogue `AP-FREESTR-ANYLAYER`) |
| A test asserts something | Semgrep, report-only | `semgrep/report-only/mfy-test-without-assert.yaml` | `cosmic-python` (testing checklist item 17) |
| A model is built through its factory, not `model_copy(update=)` | Semgrep, report-only | `semgrep/report-only/mfy-model-copy-update.yaml` | `cosmic-python` (testing checklist item 6) |
| A skip or xfail names its issue | Semgrep, report-only | `semgrep/report-only/mfy-skip-without-issue.yaml` | `cosmic-python` (testing checklist item 14) |
| A contract violation is never caught | Semgrep, report-only | `semgrep/report-only/mfy-contract-violation-caught.yaml` | `design-by-contract` (catalogue `AP-CONTRACT-WEAKENED`) |
| A domain model sits on the strict base | Semgrep, report-only | `semgrep/report-only/mfy-model-not-on-strict-base.yaml` | `cosmic-python` (catalogue `BP-STRICT-BASE-MODEL`) |
| A service takes its adapters, never builds them | Semgrep, report-only | `semgrep/report-only/mfy-adapter-built-in-service.yaml` | `cosmic-python` (catalogue `BP-INJECT-ADAPTERS`, `CC-DIP`) |
| The domain does no file I/O | Semgrep, report-only | `semgrep/report-only/mfy-io-in-domain.yaml` | `cosmic-python` (catalogue `AP-IO-IN-MODELS`) |
| A suppression carries a reason | Semgrep, own pass | `semgrep/suppressions/mfy-suppression-without-reason.yaml` | `project-setup` (`config-files.md`, *Suppressions*) |
| External rule sources, pinned by commit | Semgrep | `semgrep/external.json` | `project-setup` |
| No spaced em or en dash, undefined acronym or passive sentence in documentation | Vale, report-only | `vale/vale.ini` | `technical-writing` |
| Vale's external styles, pinned by release tag | Vale | `vale/external.json` | `technical-writing` |
| No `utils`, `helpers`, `port`, `factory`, `manager` or `errors` file names | ls-lint | `ls-lint/python-project.yml` | `project-setup` (checks `cosmic-python` names) |
| Makefile hygiene and required targets | checkmake | `checkmake/python-project.ini` | `project-setup` |
| Architecture records: the schema every record row is validated against | LinkML | `architecture-records/records.yaml` | `architecture` |

Report-only rules print their findings and never fail the build. A gating rule fails it.

Vale's styles are fetched, never committed. First sync them:
`vale --config .quality/vale/vale.ini sync` writes them to `.quality/vale/styles/`. Repeat it after
each `make quality-fetch`, which replaces `.quality/`.

Then run `vale --config .quality/vale/vale.ini --glob='*.md' --no-exit docs` in the `verify` phase
of the documentation workflow. It never blocks, and it costs about 2 s on 90 pages. Without
`.quality/` or without Vale, skip the run with a one-line note in the PR.

The suppression rule runs in its own pass with `--disable-nosem`, because a bare `# nosemgrep`
would otherwise hide the rule that looks for it. For the same reason its fixture cannot test a
bare `# nosemgrep`; the scaffold run of each release shows that case red.

The test rules need the project's own `.semgrepignore`, which `project-setup` renders: Semgrep's
built-in ignore list skips `tests/`.

The checkmake file sets `maxbodylength` to 15 lines. That is the longest recipe the project
`Makefile` template needs; raise it only with a reason written here.
