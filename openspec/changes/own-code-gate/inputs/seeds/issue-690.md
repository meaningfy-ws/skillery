# Issue 690: [request] A callable skill lint for a repo that is not Skillery

https://github.com/meaningfy-ws/skillery/issues/690

**Kind:** change to the development method (a callable skill lint)

**The job, in one sentence:** a plugin repository outside Skillery runs Skillery's skill checks (frontmatter, description caps, prose budget, pointers, Boundary, CLI-agnostic body, facets, links, probe coverage) on its own `skills/` folder.

**The failure case:** `python -m tools.repo_lint <root>` runs the whole contract registry (catalogue, bundles, use cases) and fails on a repository that has none. The per-check functions work, but they come in two shapes (`list[str]` in `lint.py`, `CheckResult` in `checks/listing.py` and `checks/probe_coverage.py`) and need a Skillery-shaped root, so the caller copies its skills into a temporary root.

**What exists today:** the caller fetches the tarball at a pinned commit and calls 13 functions by name (12 skill checks and `probe_coverage`), at Skillery `develop` commit bb782f79b16f12943a661887912c70fa3122dfd3 (2026-12-16).

**Who is the second user?** Any plugin repository that ships skills under the Meaningfy method (for example the `vaultsmith` plugin, which is the first).

**Which hat (bundle) would install it?** None: it is a tool in `tools/`.

**Ask:** a documented `lint_skills(skills_dir, facets=None, probes=None) -> CheckResult` (or `--skills-dir` on the CLI) that runs only the skill checks, with one result shape and no catalogue checks. Optionally, near-miss pair coverage in `probe_coverage`: a listed skill has a probe whose `near_miss_of` names another listed skill.

