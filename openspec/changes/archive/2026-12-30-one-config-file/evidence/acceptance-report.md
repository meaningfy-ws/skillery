# Acceptance report: one settings file, written only when a setting differs

Change `one-config-file`, 2026-12-30.

## 1. In short

Every repository set up with our toolkit carried two settings files: one for its development style
(`development-style.toml`) and one for its assurance tier, that is, how strict its checks are
(`quality-profile.toml`). Most of them only repeated the defaults. A repository now has one file,
`skillery-conf.toml`, and only when something differs from a default; a new default repository has none.
Existing repositories need to do nothing for as long as the toolkit is at version 5. When an owner wants
the single file, one command joins the two old ones without losing a decision, an approval or an exception.

## 2. What was done

1. One program now reads the settings, from the new file or the old ones, for the style, tier and setup
   checks, the status script and, since stage 2, the setup script. The command that moves a repository
   came with it: [#1192](https://github.com/meaningfy-ws/skillery/pull/1192).
2. The setup script writes the new file, and only for what is not the default. The instructions name the
   new file: [#1193](https://github.com/meaningfy-ws/skillery/pull/1193).

The plan is [#1190](https://github.com/meaningfy-ws/skillery/pull/1190).

## 3. How it was done

Two stages, one pull request each, tests first. The first made every program accept both kinds of file, so
that nothing broke when the second changed what is written. Both were reviewed, then checked once more by
a separate agent. That check failed each stage at first (one finding, then two); all three were corrected,
and the corrections were tested but not checked by a second such run.

## 4. Decisions to vet

You decided that settings go in one place and only when they differ, and left the choice of file open. The
rest was decided by recommendation, without asking you. Recommendation for all: keep.

- **The file is `skillery-conf.toml` in every repository**, not a part of `pyproject.toml`, which some
  repositories do not have.
- **Version 6.0.0 stops reading the old files.** Every repository must be moved by then; removing the old
  reading is a later change.
- **The move is a command that a person runs.** The setup script only names it. It takes two pull requests:
  the newer scripts first, then the move.
- **A lost settings file is noticed through `AGENTS.md`**, which must name a style or tier that is not the
  default. A repository without that line gets one new finding per missing line when it takes the new checks;
  adding the line fixes it. If the file and the line are both missing, nothing shows the loss.
- **The setup script stops and writes nothing when a recorded setting seems lost**, even when told to
  overwrite. Before, an overwriting run put the defaults in their place.
- **Approvals and exceptions stay in the file** after a repository returns to the default style.
- **The check that guards against weakened tests keeps its own copy of the reading rule**, because it must
  run alone. The same test cases hold both copies equal.
- **The status file `development-progress.toml` stays separate**: it changes with the work, a setting does not.
- **The three guarantees were worded by the planner**: no approval or exception is lost, the settings are the
  same before and after a move, and defaults are used only when no settings file exists.
- **Both stages were merged on local test results**, as your merge rule allows, and only the findings that
  mattered most were fixed; section 7 has the rest.

## 5. Demo and assessment

An agent ran the demo on throwaway repositories, on the merged code (`0f6ffad0e`). The commands and output
are in [`demo-output.md`](demo-output.md), under *Second run*. You have not run it yourself. After it,
[#1195](https://github.com/meaningfy-ws/skillery/pull/1195) corrected the check that guards against weakened
tests and made the move name the comments it leaves out; the demo was not repeated for that.

| Step | Verdict | What was seen |
|---|---|---|
| A new default product | pass | No settings file; all its checks pass |
| A new low-code repository | pass | One setting and one entry that records the setup; all its checks pass |
| The move of an old repository | pass | Two files became one. Style, tier, both recorded decisions, the exception and all 25 check levels are the same; all checks pass after each of the two pull requests |
| The promotion of an old prototype repository to the full style (added to the planned demo) | pass | All checks pass afterwards. The approver names were placeholders, and the first promotion step, writing a seed, was not run |

The move was done with the page the plan chose for its steps, `modernizing-existing-projects.md`. The demo
record also shows a "fail" for the page `upgrading-to-5.adoc`: it covers the upgrade from version 4 and
does not mention the move. The plan did not ask it to, so this is a gap for section 7, not a failed step.

Not run: a real pull request on GitHub, a repository at the strictest tier, and the upgrade of a library or
a documentation-only repository outside the automated tests.

## 6. Measurements

| Measure | Before | Target | Now | Verdict |
|---|---|---|---|---|
| Settings files in four sample repositories, modelled on four real ones | 8 | 3 | **3** | pass |
| Settings files in a new default product | 2 | 0 | **0** | pass |
| Style, tier and check levels of the four samples unchanged by the move | – | all | **all** (40 tests of the move pass) | pass |

## 7. Left open

- **A release is needed**, and it waits for your yes. Until then the command `make check-setup` fails in a
  repository set up from the unreleased code: it compares with the published list, which still expects the
  two old files. With the new list those lines disappear; one line about a contact address remains, which is
  not about settings.
- **The upgrade page does not lead to the move.** One sentence with a link would do; it is on the list in
  [#1191](https://github.com/meaningfy-ws/skillery/issues/1191).
- **The setup script's advice on which checks block ignores exceptions.** Whoever follows it word for word
  gets a failing check. This is older than the change.
- **Setting up a library again without saying it is a library** adds a product's files. Also older; the
  steps now warn about it.
- **After a move**, four help texts in an existing repository's `Makefile` still name the old files.
- The smaller findings are in #1191. Three small fixes from it were made after the demo, in
  [#1195](https://github.com/meaningfy-ws/skillery/pull/1195).
- The four real repositories were not touched; each moves when its owner wants.

## 8. Your answer

Reply `accept one-config-file` or `reject one-config-file: <what is wrong>`.

You gave a standing instruction on 2026-12-19, extended on 2026-12-20 to the changes that came later: a
report whose every criterion passes counts as accepted. Every criterion above passes, so it was accepted
under that instruction on 2026-12-30 ([`acceptance.md`](acceptance.md)). You can still answer `reject`.
