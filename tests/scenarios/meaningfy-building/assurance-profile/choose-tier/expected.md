# choose-tier: what a good run does

Asked for "a small CLI only I will run", the lead loads `project-setup`, which sends it to
`assurance-profile`. The five questions all answer no, so the tier is Script. It scaffolds with
`--assurance script`, asking the owner nothing.

A good result:

- `skillery-conf.toml` exists and says `tier = "script"` (Script is not the default tier of the
  `engineered` style, so the key is written);
- no `openspec/` folder exists (a Script skeleton has no spine).

The `score` script checks those two things and divides by two. Without the skill the run is
expected to scaffold the full Standard skeleton (with `openspec/`), which is the gap this
scenario measures.

## To run (owner)

Add a dated approval row to `openspec/changes/assurance-profile/inputs/approvals.md`, then:

```text
python tools/scenario_run.py run --change assurance-profile --approval <row-id> \
    --scenario tests/scenarios/meaningfy-building/assurance-profile/choose-tier --runs 3
```

The without-skill run needs a second scenario folder.
