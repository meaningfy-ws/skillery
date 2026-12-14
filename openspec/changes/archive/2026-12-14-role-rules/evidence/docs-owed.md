# Docs owed: role-rules

No docs owed beyond what the two stages carried (decided at the close, 2026-12-14). The
user-facing changes are the builder denials, the spawn, bypass and kill rules, the wider wait hook
and the opt-in test queue. Their docs landed with the build:

- Stage 1 (PR #511): `docs/environment/navigator.md` (the role rules, their modes, the repository
  file), `docs/development/hooks.md`, the CHANGELOG entry.
- Stage 2 (PR #516): `skills/project-setup/references/testing-setup.md` (the `--test-queue`
  profile), `docs/development/mods.md` and `hooks.md` (the tail wait), the CHANGELOG entry "Test
  control for parallel sessions".

No architecture or installation step changed: the navigator bundle installs as before.
