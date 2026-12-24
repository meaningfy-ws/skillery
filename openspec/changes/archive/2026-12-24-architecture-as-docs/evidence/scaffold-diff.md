# Scaffold comparison (task 2.16, D-18, INV-3)

Compared: tag `v5.1.0` with branch `feature/architecture-as-docs` at `a1867ddf`, 2026-12-24.
Result: every differing line is the OpenSpec pin or a command name. 124 files on each side, 6 differ,
none added or removed.

## Commands

`$REPO` is the worktree; `$X`, `$OLD` and `$NEW` are three new `mktemp -d` folders, run from `$X`.
The tag export also takes `skills/assurance-profile`: `scaffold.sh` reads its tier tables and stops
without them.

```bash
git -C "$REPO" archive v5.1.0 skills/project-setup skills/assurance-profile | tar -x -C "$X"
bash "$X/skills/project-setup/scripts/scaffold.sh" -p demo -n "Demo" --no-lock --target "$OLD"
bash "$REPO/skills/project-setup/scripts/scaffold.sh" -p demo -n "Demo" --no-lock --target "$NEW"
diff -r "$OLD" "$NEW"
```

## Differing lines

### Pin

| File | `v5.1.0` | Branch |
|---|---|---|
| `Makefile` line 35 | `OPENSPEC_VERSION = 1.4.1` | `OPENSPEC_VERSION = 2.4.2` |

### Command names

| File and line (`v5.1.0`) | `v5.1.0` | Branch |
|---|---|---|
| `AGENTS.md` 30 | `/opsx:*` | `/openspec-*` |
| `.claude/memory/MEMORY.md` 24 | `/opsx:*` (propose, explore, apply, sync, archive) | `/openspec-*` (propose, explore, apply-change, sync-specs, archive-change) |
| `openspec/changes/README.md` 7 | `/opsx:propose`, `/opsx:explore` | `/openspec-propose`, `/openspec-explore` |
| `openspec/changes/README.md` 8 | `/opsx:propose` | `/openspec-propose` |
| `openspec/changes/README.md` 12 | `/opsx:apply`, `/opsx:sync`, `/opsx:archive` | `/openspec-apply-change`, `/openspec-sync-specs`, `/openspec-archive-change` |
| `openspec/changes/archive/.gitkeep` 1 | `/opsx:archive` | `/openspec-archive-change` |
| `openspec/specs/README.md` 8 | `/opsx:archive` | `/openspec-archive-change` |

Line 12 of `openspec/changes/README.md` is two lines on the branch: the longer names rewrap it, and
its other words are unchanged.

### Removed reference (tasks 6.24 to 6.27)

Added after the comparison above, which was not run again. The philosophy page is deleted (DEC-7).

| File | `v5.1.0` | Branch |
|---|---|---|
| `AGENTS.md`, the `docs/` line | `methodology (ai-coding), standards (engineering-standards), and philosophy.` | `methodology (ai-coding) and standards (engineering-standards).` |
