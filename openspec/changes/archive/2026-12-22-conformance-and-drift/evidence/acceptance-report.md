# Acceptance report: `conformance-and-drift`

For the owner. `conformance-and-drift` is the change in `openspec/changes/conformance-and-drift` of the skillery repository. "Gate" means the repository's full check, `make validate`. "Profile" is a project's chosen set of quality checks, by assurance tier (Script, Standard, Critical).

## 1. In short

Before this change, a project could quietly stop running a check it had chosen: removing a target from the list of gate checks (`CHECKS`), or loosening a setting such as `fail_under` (the minimum test coverage), still passed `make check-all`. Nothing compared a project's setup with the current toolkit either, and the rubric for rating an existing repository sat in `project-setup` prose, read every time. Now two small scripts report both problems. `make check-profile` fails when an enforced check is missing or a listed setting is looser than its floor. `make check-setup` lists how far a project has fallen behind the newest release. It reports only, and gates nothing. The rubric is now a data file.

## 2. What was done

- **Stage 1, the profile check**: [PR 810](https://github.com/meaningfy-ws/skillery/pull/810). The script `check_profile.py`, the data file `limits.tsv` (the floor for each setting) and the `check-profile` target in every scaffolded project.
- **Stage 2, the setup check**: [PR 812](https://github.com/meaningfy-ws/skillery/pull/812). The script `check_setup.py`, the generated file `quality/setup-manifest.json` (what a fresh scaffold of the newest release contains), the `check-setup` target, fan-in and fan-out figures (`FAN=1`) and the OpenSpec pin comparison.
- **Stage 3, prose and proof**: [PR 816](https://github.com/meaningfy-ws/skillery/pull/816). The rubric moved out of `project-setup` into `setup-rubric.tsv`, a section in `assurance-profile`, the checker and the lead's Prepare step now read the new checks, a feature file and a CHANGELOG line.

## 3. How it was done

Both scripts use only the standard library and follow the exit codes of `check_contracts.py`: 0 clean, 1 a finding, 2 cannot read. Each stage was built test-first by one builder, reviewed, and checked by a fresh checker against its briefs. Stage 2's review found four Critical problems (path escapes, a malformed manifest); one fix pass closed them (D-4).

## 4. Decisions to vet

Each is in `evidence/decisions-log.md`; none was put to you during building.

- **D-2 and this close**: the strict OpenSpec validation of the spec deltas failed on length warnings. I shortened three requirement texts, with no change of meaning; their scenarios are untouched. Recommendation: accept.
- **D-3**: `check-setup` is in no gate list, and prints `<name> missing` or `is not a version` for bad pins. Recommendation: accept.
- **D-5**: task 2.2 was written before its tests; 22 red-first tests were added over it afterwards. Recommendation: accept, noted as a process lapse.
- **D-6**: five review findings (two should-fix, three nits) were left unfixed, with issue 814 holding the stage 2 ones. Consequence: two scenario proofs are weaker than their wording. Recommendation: accept; fix in issue 814.

## 5. Demo and assessment

The change is MEDIUM, so the demo is offered. I ran it on a project scaffolded with `scaffold.sh` in a scratch folder, plus the 271 tests of the four relevant test files (all passed, 189 s). The success measure is that a removed or loosened check now fails and drift is reported. Every criterion of `proposal.md`:

| Criterion | Observed | Result |
|---|---|---|
| `check_profile.py` fails when an enforced target leaves `CHECKS` | Removing `check-architecture`: `layers: check-architecture is enforced (standard) but not in CHECKS` | pass |
| It fails on a loosened key, passes a tightened one | `fail_under` 70 gave "the floor is 80"; a clean scaffold printed "The profile is honoured". Tightening is covered by `test_tightened_key_passes` only | pass (loosened shown live, tightened by test) |
| Never fails a `tester` row or a raised level | `test_advisory_and_tester_rows_never_fail`, `test_raised_override_passes`; not run live | pass (by test) |
| `check-setup` reports drift against the release manifest, one line each | Against the repository's manifest it printed the profile line above and exited non-zero | pass |
| Silent on a current repository | `test_current_repo_is_silent` passed; a live clean run was not made | pass (by test) |
| Offline gives exit 2 and one line | `SETUP_MANIFEST_URL=file:///absent` printed `cannot download` and make reported error 2 | pass |
| `FAN=1` adds fan figures and never changes the exit | `test_fan_never_changes_exit`; not run live | pass (by test) |
| `RUBRIC=1` prints sixteen dimensions | 16 matching lines printed | pass |
| Rubric leaves `project-setup` prose, at least 300 bytes shorter | The two `project-setup` files shrank by 406 bytes in total (raw bytes, not the lint measure); `make validate` runs the lint measure | pass, subject to the gate below |
| The checker and the lead read the new checks | `test_checker_reads_profile_lines` and `test_prepare_names_setup_check` passed. Review D-6 notes the first is weak | pass, weakly proved |
| OpenSpec pin has one value | `test_openspec_pin_has_one_value` passed | pass |
| Spec deltas validate with `openspec validate --strict` | Failed on arrival (three length warnings); fixed above; now "is valid" | pass |

## 6. Measurements

The PLAN defines three: 16 rubric rows (observed 16), at least 300 bytes off `project-setup` prose (406 raw bytes), and a silent clean run (by test). No other target defined.

## 7. Left open

- Issue 814 and the D-6 should-fix items (two weak proofs, three nits).
- Drift lines for the install docs and upgrade notes stay in issue 686.
- The offline run exits 2 through `make`, which wraps the script's own code; harmless, unchanged.

## 8. Your answer

Reply `accept conformance-and-drift` or `reject conformance-and-drift: <what is wrong>`.
