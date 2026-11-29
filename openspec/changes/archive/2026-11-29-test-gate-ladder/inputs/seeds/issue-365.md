<!-- Secondary input, verbatim from meaningfy-ws/skillery#365 (2026-11-29). Never groomed. -->

# [request] test-strategy: the gate ladder per role and which runs queue

Part of #360.

### Kind
Extend `test-strategy` (the method).

### The job, in one sentence
Every Meaningfy repository says the same thing about which gate each role runs and which runs take the machine's test queue.

### What exists today
`references/software.md` names `test-fast` and `test-changed`, but not who runs what or what queues. rdf-persistence and mwb2 each restate the gate table in their own `AGENTS.md` (rdf-persistence `AGENTS.md:72-86`).

### What to state (once, here)
- The gate ladder:
  - narrow check: the builder, per edit, on named files, unqueued;
  - task gate: the builder, `make test-changed` plus the quality checks;
  - seed: the lead, at stage start, in the background;
  - full gates: the lead, once per stage and once after the fix pass.
- Heavy lanes queue; narrow runs and CI do not.
- Lane conventions: markers stamped by folder, `slow` and `quarantine` put by hand, coverage flags only in the Makefile, `--dist loadgroup` with `xdist_group` for tests that share state, `timeout_method = signal`.

### Depends on
Nothing. The template, `epic-delivery` and the hook issues build on it.

## Comment (costezki, 2026-11-29T07:45:44Z)

Overlap: #390 puts its principle ("a test run whose result is certain is not run"; a narrow check is the edited test file, never a folder) in `test-strategy`, the same section this issue writes. Write them together; #390's application in `epic-delivery` follows.
