#!/bin/sh
# Type-check one mod (navigator DD-34). Usage: tools/mod_types.sh mods/<name>
# register.tsx and io.ts need the engine's `claude-code` declaration, which Claude Code writes on the
# machine and which is git-ignored. Copy the newest local copy beside the mod, then check with both
# files; where none is found (CI), say so and check the rest (tsconfig.no-engine.json).
# CLAUDE_TYPES_SEARCH=off skips the search (to exercise the CI path).
mod=$1
dest=$mod/.claude-plugin/types/claude-code/index.d.ts
found=
if [ "$CLAUDE_TYPES_SEARCH" != off ]; then
  for c in "$dest" \
    "$(ls -d "${TMPDIR:-/tmp}/claude-$(id -u)"/bundled-skills/*/*/plugin-authoring/types/claude-code.d.ts 2>/dev/null | sort -V | tail -n 1)" \
    "$(ls -d "$HOME"/.config/orca/claude-agent-view/*/orca-agent-view/.claude-plugin/types/claude-code/index.d.ts 2>/dev/null | head -n 1)"; do
    if [ -n "$c" ] && [ -f "$c" ]; then found=$c; break; fi
  done
fi
if [ -n "$found" ]; then
  if [ "$found" != "$dest" ]; then mkdir -p "$(dirname "$dest")" && cp "$found" "$dest"; fi
  exec npx tsc -p "$mod/tsconfig.json"
fi
echo "$mod: register.tsx and io.ts skipped, no local copy of the engine's claude-code declaration"
exec npx tsc -p "$mod/tsconfig.no-engine.json"
