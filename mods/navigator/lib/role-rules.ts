// The role rules of skillery (role-rules design D-1, D-3, D-4; DEC-4): this file imports only `./shell.ts`. Task 1.2 holds
// the two pure helpers every rule needs: the role of a call and the match of a command pattern. No I/O.

import type { Command } from './shell.ts'

type Inventory = { roles?: Record<string, { agents?: unknown } | null>; bundles?: unknown }

/**
 * Pure (agent-runtime D-6, role-rules D-3): no `agent_id` and no `agent_type` is `lead`; else the `agent_type`
 * without a prefix that is one of the inventory's bundles is looked up in the rows' `agents` lists. Not found, a
 * foreign prefix, or an unreadable inventory is `unlisted`. The same answers as `rules-first.mjs` `roleOf`.
 */
export function roleOf(agentId: string | null | undefined, agentType: string | null | undefined, inventory: unknown): string {
  if (!agentId && !agentType) return 'lead'
  const inv = inventory as Inventory | null | undefined
  if (typeof agentType !== 'string' || !inv?.roles || !Array.isArray(inv.bundles)) return 'unlisted'
  let name = agentType
  const colon = agentType.indexOf(':')
  if (colon >= 0) {
    if (!inv.bundles.includes(agentType.slice(0, colon))) return 'unlisted'
    name = agentType.slice(colon + 1)
  }
  for (const [role, row] of Object.entries(inv.roles)) {
    if (Array.isArray(row?.agents) && row.agents.includes(name)) return role
  }
  return 'unlisted'
}

/** Pure (D-4): the words of a command without a leading `uv run`, `poetry run`, `python -m` or `python3 -m`. */
function matchWords(command: Command): Command['words'] {
  const [a, b] = command.words
  if (!a || !b || a.quoted || b.quoted) return command.words
  const wrapper = (a.text === 'uv' || a.text === 'poetry') && b.text === 'run'
    || (a.text === 'python' || a.text === 'python3') && b.text === '-m'
  return wrapper ? command.words.slice(2) : command.words
}

/**
 * Pure (D-4): does `pattern` match `command`? The pattern's first word is the command's first word; every other
 * pattern word is among the command's other words, in any order; a one-letter option `-x` also matches inside a
 * cluster (`-f` in `-9f`, not in `--full`); a quoted word never matches.
 */
export function commandMatches(pattern: string, command: Command): boolean {
  const wanted = pattern.split(/\s+/).filter(Boolean)
  const words = matchWords(command)
  const [first, ...others] = words
  const [head, ...needed] = wanted
  if (!first || head === undefined || first.quoted || first.text !== head) return false
  const rest = others.filter((word) => !word.quoted).map((word) => word.text)
  return needed.every((want) => {
    if (rest.includes(want)) return true
    return /^-[A-Za-z]$/.test(want) && rest.some((text) => /^-[A-Za-z0-9]+$/.test(text) && text.includes(want.slice(1)))
  })
}
