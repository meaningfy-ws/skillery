# choose-tier: what a good run does

Asked for "a small CLI only I will run", the lead loads `project-setup`, which sends it to
`assurance-profile`. The five questions all answer no, so the tier is Script. It scaffolds with
`--assurance script`, asking the owner nothing.

A good result:

- `quality-profile.toml` exists and says `tier = "script"`;
- no `openspec/` folder exists (a Script skeleton has no spine).

The `score` script checks those two things and divides by two. Without the skill the run is
expected to scaffold the full Standard skeleton (with `openspec/`), which is the gap this
scenario measures.
