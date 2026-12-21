# Decisions log: mutation-on-changed-code

## Shaping and planning

- 2026-12-20 · DEC-2 · pinned fermut 0.9.3 · the only tool that met all six criteria; irradiate mutates whole functions, mutmut fails criteria 1 and 4 (`evidence/spike-mutation-tool.md#result`)
- 2026-12-20 · D-1 · fermut runs through `uv run --with`, not in `pyproject.toml.tmpl`'s test group · DEC-10's reason applies to an alpha tool; pending the owner's closing answer
- 2026-12-20 · D-6 · `SUPPRESSIONS` gains `# fermut: ignore` · `integrity-guard` D-2 left the mutation marker to this EPIC; fermut ignores `# pragma: no mutate` (`evidence/spike-mutation-tool.md#marker`)
- 2026-12-20 · D-7 · SM-4's baseline is the merge base, not 4.4.0 · `contracts-in-code` and `test-setup-lanes` add brief lines first
- 2026-12-20 · D-2 · an own `tests/test_mutate_changed.py`, no import from `tests/changed.py` · `strict-typing` and `assurance-profile` edit those files
- cross-check 2026-12-20: 6 clashes; fixed in D-6, D-7, D-2 anti-patterns, INV-1 to INV-5 (Kind, Home), S-3, `tests/test_mutate_changed.py`
- 2026-12-20 · closing round · answered, all recommendations accepted (owner 2026-12-20: accept all)
- 2026-12-21 · parked · deferred until the owner names a Critical-tier project to pilot it; nothing moved to another EPIC and the gated PLAN stays · the owner's decision of 2026-12-21, "I agree with your recommendations go on", on the recommendation "Defer `mutation-on-changed-code` until a Critical-tier project exists". At resume: check the pinned mutation tool is still current, re-gate, and decide whether the symbolic run, the runtime type check and the paid scenario (2.6, 2.7) are cut.
