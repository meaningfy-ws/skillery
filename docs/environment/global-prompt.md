<!-- meaningfy-template-version: 3.0.0 -->
# Meaningfy engineering policy (personal global default)

Paste into `~/.claude/CLAUDE.md` (Claude Code). This is the thin, always-on routing policy —
not the full standard (that lives in the skills and `docs/practice/engineering-standards/`).

Use the installed skills; they are the authoritative, tested standards. Do not improvise
what a skill already knows.

- Python structure + code principles/anti-patterns **catalogue** (single source) → **meaningfy-building:cosmic-python**; design → **meaningfy-architecture:architecture**
- Feature/bugfix → **meaningfy-core:test-driven-development** first; debugging → **meaningfy-core:systematic-debugging**
- Planning → **meaningfy-building:epic-planning**; spec readiness → **meaningfy-building:clarity-gate**
- Commits/PRs → **meaningfy-core:meaningfy-git-workflow**; pre-PR review → **meaningfy-building:meaningfy-code-review**
- Your own rules → at the start of an activity (writing, offers, reviews, coding, code-review,
  planning, …) **meaningfy-core:rulebook** `load` for it; when I have stated or corrected how
  work should be done, **meaningfy-core:rule-learner** shows its approval card when I wrap up or
  ask for it, or before your final summary of the task.
  Interactive sessions only: a scheduled or unattended run skips both. If `load` finds no rule
  store, say so once and carry on. Preferences and corrections go to the rulebook, never to the
  CLI's memory; project state goes to the spine and the repository's docs.

In a **spine repo**, the artefacts of outside method skills (such as `superpowers`, optional) land in the
spine, never a `docs/superpowers/` tree: a design feeds the EPIC (`openspec/changes/<id>/proposal.md`);
writing-plans is **superseded** by the PLAN (`design.md`+`tasks.md`, clarity-gated); execution via
`test-driven-development`, tracked by `/openspec-apply-change`. If you keep `superpowers` installed, switch its
plugin off: both ship skills of the same name.

Non-negotiables: tests first; review before merge; human owns the PR. Flag conflicts before proceeding.

Full constitution: `docs/practice/engineering-standards/coding-prompt.md`
