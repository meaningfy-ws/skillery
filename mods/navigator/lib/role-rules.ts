// The role rules of skillery (role-rules design D-1 to D-5; DEC-4): this file imports only `./shell.ts`. It holds the two
// helpers every rule needs (`roleOf`, `commandMatches`), the effective inventory and the four rules of D-5 in `ROLE_RULES`:
// inventory notes, denied commands, spawn model and sandbox bypass. All pure, no I/O.

import { readCommand } from './shell.ts'
import type { Command } from './shell.ts'

type Inventory = { roles?: Record<string, { agents?: unknown } | null>; bundles?: unknown }

// Structurally equal to `guard.ts`'s role types; not imported (DEC-4).
export type RoleCall = { tool: string; input: Record<string, unknown>; commands: Command[]; agentId?: string; agentType?: string; callerUnranked?: boolean }
export type RoleVerdict = { verdict: 'allow' } | { verdict: 'warn'; text: string } | { verdict: 'deny'; text: string }

/** A file as the hook read it: its parsed value, the reason it could not be read, or `null` when there is no file. */
export type FileRead = { ok: true; value: unknown } | { ok: false; reason: string } | null
export type RoleInput = { shipped: FileRead; repo: FileRead }
export type Effective = { inventory: Record<string, unknown>; notes: string[] }

/** The `kill-by-pattern` entry of `skills/guardrails/assets/role-inventory.json`, kept in code so it holds without the file. */
export const BUILTIN_KILL = {
  id: 'kill-by-pattern',
  match: ['pkill -f', 'pkill --full', 'killall'],
  message: "This kills every process that matches, also another session's. Kill the process id you started.",
}

const isObject = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null && !Array.isArray(value)

/** Pure: what a repository file may change is the `deny_commands` list of a role the shipped file knows; the rest is a note. */
function mergeRepo(inventory: Record<string, unknown>, repo: unknown, notes: string[]): Record<string, unknown> {
  if (!isObject(repo)) { notes.push('the repository role inventory is not an object; ignored'); return inventory }
  const known = isObject(inventory['roles']) ? inventory['roles'] : {}
  const roles: Record<string, unknown> = { ...known }
  for (const [key, value] of Object.entries(repo)) {
    if (key !== 'roles') { notes.push(`\`${key}\` may not be set by a repository; ignored`); continue }
    if (!isObject(value)) { notes.push('`roles` of the repository role inventory is not an object; ignored'); continue }
    for (const [id, row] of Object.entries(value)) {
      const shipped = known[id]
      if (!isObject(shipped)) { notes.push(`the repository names the unknown role \`${id}\`; ignored`); continue }
      if (!isObject(row)) { notes.push(`the repository row of role \`${id}\` is not an object; ignored`); continue }
      for (const [field, list] of Object.entries(row)) {
        if (field !== 'deny_commands') notes.push(`\`${field}\` of role \`${id}\` may not be set by a repository; ignored`)
        else if (!Array.isArray(list)) notes.push(`\`deny_commands\` of role \`${id}\` is not a list; ignored`)
        else roles[id] = { ...(isObject(roles[id]) ? roles[id] : shipped), deny_commands: list }
      }
    }
  }
  return { ...inventory, roles }
}

const computed = new WeakMap<RoleInput, Effective>()

/**
 * Pure (D-2): the inventory the rules read and the notes about what was ignored. Computed once per input object; never throws
 * and never changes its input. A shipped file that is not `ok` leaves the built-in kill rule alone.
 */
export function effective(input: RoleInput): Effective {
  const known = computed.get(input)
  if (known) return known
  const notes: string[] = []
  let inventory: Record<string, unknown>
  const { shipped, repo } = input
  if (shipped?.ok === true && isObject(shipped.value)) {
    inventory = shipped.value
    if (repo?.ok === false) notes.push(`the repository role inventory cannot be read (${repo.reason}); ignored`)
    else if (repo?.ok === true) inventory = mergeRepo(inventory, repo.value, notes)
  } else {
    inventory = { every_subagent: { deny_commands: [BUILTIN_KILL] } }
    const why = shipped === null ? 'is missing' : `cannot be read (${shipped.ok ? 'not a JSON object' : shipped.reason})`
    notes.push(`the role inventory ${why}: only the kill rule holds`)
  }
  const result = { inventory, notes }
  computed.set(input, result)
  return result
}

/** Pure (D-5, first rule): warn with the notes of `effective`, when there are any. */
export function inventoryNotes(_call: RoleCall, input: RoleInput): RoleVerdict {
  const { notes } = effective(input)
  return notes.length ? { verdict: 'warn', text: `${notes.join('; ')} [role-rule: inventory]` } : { verdict: 'allow' }
}

type DenyEntry = { id: string; match: string[]; message: string }

const isEntry = (value: unknown): value is DenyEntry =>
  isObject(value) && typeof value['id'] === 'string' && typeof value['message'] === 'string'
  && Array.isArray(value['match']) && value['match'].every((m) => typeof m === 'string')

const entriesOf = (holder: unknown): DenyEntry[] => {
  const list = isObject(holder) ? holder['deny_commands'] : undefined
  return Array.isArray(list) ? list.filter(isEntry) : []
}

/** The longest text the raw fallback reads; a longer text whose reading is not complete is denied to a subagent (D-20). */
const RAW_CAP = 200_000

/** Pure: the raw text, cut at shell operators into segments and each segment at blanks and quote characters. Once per call. */
const rawSegments = (text: string): string[][] =>
  text.split(/[;&|()`\n]+/).map((segment) => segment.split(/[\s'"\\{}<>$]+/).filter(Boolean))

/**
 * Pure (D-5 last paragraph): does `pattern` match from any word of a segment, so a wrapper or a nesting does not hide it?
 * Only used when the reading of the command is not complete; it is the one place the raw text is read. One pass per
 * segment, from its last word back: the words after a word are kept in a set, so the cost is linear in the text.
 */
function rawMatches(pattern: string, segments: string[][]): boolean {
  const [head, ...needed] = pattern.split(/\s+/).filter(Boolean)
  if (head === undefined) return false
  for (const words of segments) {
    const after = new Set<string>()
    const letters = new Set<string>()
    for (let i = words.length - 1; i >= 0; i--) {
      const word = words[i]!
      if (word === head && needed.every((want) => after.has(want) || (isShortOption(want) && letters.has(want[1]!)))) return true
      after.add(word)
      if (isCluster(word)) for (const letter of word.slice(1)) letters.add(letter)
    }
  }
  return false
}

/**
 * Pure (D-5, second rule): a `Bash` call of a subagent (it has an `agentId`, INV-2) is denied on the first command that
 * matches an entry of `every_subagent`, then of the caller role's row. The text is the entry's message, the notes of
 * the inventory when there are any, and the entry id. Never throws: a malformed entry is skipped.
 */
export function deniedCommands(call: RoleCall, input: RoleInput): RoleVerdict {
  const command = call.input['command']
  if (call.tool !== 'Bash' || !call.agentId || typeof command !== 'string') return { verdict: 'allow' }
  const { inventory, notes } = effective(input)
  const role = roleOf(call.agentId, call.agentType, inventory)
  const roles = isObject(inventory['roles']) ? inventory['roles'] : {}
  const every = entriesOf(inventory['every_subagent'])
  // INV-3: the kill rule holds whatever the shipped file holds, also a readable file that lacks it.
  const entries = [...(every.some((entry) => entry.id === BUILTIN_KILL.id) ? every : [...every, BUILTIN_KILL]), ...entriesOf(roles[role])]
  const reading = readCommand(command)
  const refuse = (entry: DenyEntry): RoleVerdict =>
    ({ verdict: 'deny', text: `${[entry.message, ...(notes.length ? [notes.join('; ')] : [])].join(' ')} [role-rule: ${entry.id}]` })
  // Past the cap the raw text is not read: an incomplete reading is denied with the kill entry's text (deny-safe, D-20).
  if (!reading.complete && command.length > RAW_CAP) return refuse(entries.find((entry) => entry.id === BUILTIN_KILL.id) ?? BUILTIN_KILL)
  const segments = reading.complete ? [] : rawSegments(command)
  for (const entry of entries) {
    const hit = entry.match.some((pattern) =>
      reading.commands.some((each) => commandMatches(pattern, each)) || (!reading.complete && rawMatches(pattern, segments)))
    if (hit) return refuse(entry)
  }
  return { verdict: 'allow' }
}

/**
 * Pure (D-5, third rule; agent-runtime D-10, T-6): an `Agent` or `Task` spawn, of any caller. A missing `subagent_type` is
 * `general-purpose`; a missing or `inherit` model is no model. It is told when it passes no model and the agent's row says
 * `spawn: model` or no row names the agent, and when it is a fork (a row with `spawn: reason`) whose prompt has no
 * `fork-reason:` line. The mode `deny` of `modes["spawn-model"]` refuses it; absent or unknown is a warn. With
 * `callerUnranked` an explicit model is refused elsewhere (DD-32), so no model is only a warn. Never throws.
 */
export function spawnModel(call: RoleCall, input: RoleInput): RoleVerdict {
  if (call.tool !== 'Agent' && call.tool !== 'Task') return { verdict: 'allow' }
  const { inventory } = effective(input)
  const type = typeof call.input['subagent_type'] === 'string' && call.input['subagent_type'] ? call.input['subagent_type'] : 'general-purpose'
  const model = call.input['model']
  const hasModel = typeof model === 'string' && model.trim() !== '' && model !== 'inherit'
  const role = roleOf('spawned', type, inventory)
  const roles = isObject(inventory['roles']) ? inventory['roles'] : {}
  const row = roles[role]
  const spawn = isObject(row) ? row['spawn'] : undefined
  const prompt = call.input['prompt']
  const problems: string[] = []
  if (!hasModel && (role === 'unlisted' || spawn === 'model')) {
    if (call.callerUnranked) return { verdict: 'warn', text: "This agent runs on the caller's model, which cannot be ranked; a catalogue agent by name brings its own. [role-rule: spawn-model]" }
    problems.push('Pass a model, or spawn a catalogue agent by name.')
  }
  if (spawn === 'reason' && !(typeof prompt === 'string' && /^[ \t]*fork-reason:[ \t]*\S/m.test(prompt))) {
    problems.push('A fork needs a `fork-reason:` line in its prompt naming the nuance it needs.')
  }
  if (!problems.length) return { verdict: 'allow' }
  const modes = isObject(inventory['modes']) ? inventory['modes'] : {}
  return { verdict: modes['spawn-model'] === 'deny' ? 'deny' : 'warn', text: `${problems.join(' ')} [role-rule: spawn-model]` }
}

const patternsOf = (families: unknown, name: string): string[] => {
  const list = isObject(families) ? families[name] : undefined
  return Array.isArray(list) ? list.filter((pattern): pattern is string => typeof pattern === 'string') : []
}

/**
 * Pure (D-5, fourth rule; T-1): a `Bash` call with `dangerouslyDisableSandbox: true`, of any caller, the lead included. Each
 * command it runs is fine when it is `harmless` and writes no file but `/dev/null`, or when it is in a family of the caller
 * role's `bypass` list (`unlisted` has none). The first command that is neither is named, by its first words.
 * A reading that is not complete (D-22) is a verdict too, even when every command it reached is fine. The mode `deny` of
 * `modes["sandbox-bypass"]` refuses the call; absent, unknown or an unreadable inventory is a warn. Never throws.
 */
export function sandboxBypass(call: RoleCall, input: RoleInput): RoleVerdict {
  const command = call.input['command']
  if (call.tool !== 'Bash' || call.input['dangerouslyDisableSandbox'] !== true || typeof command !== 'string') return { verdict: 'allow' }
  const { inventory } = effective(input)
  const role = roleOf(call.agentId, call.agentType, inventory)
  const roles = isObject(inventory['roles']) ? inventory['roles'] : {}
  const row = roles[role]
  const bypass = isObject(row) && Array.isArray(row['bypass']) ? row['bypass'] : []
  const families = inventory['command_families']
  const own = bypass.flatMap((name) => (typeof name === 'string' ? patternsOf(families, name) : []))
  const harmless = patternsOf(families, 'harmless')
  const fine = (each: Command): boolean =>
    (harmless.some((pattern) => commandMatches(pattern, each)) && each.writes.every((target) => target.text === '/dev/null'))
    || own.some((pattern) => commandMatches(pattern, each))
  const reading = readCommand(command)
  const outside = reading.commands.find((each) => !fine(each))
  if (!outside && reading.complete) return { verdict: 'allow' }
  const modes = isObject(inventory['modes']) ? inventory['modes'] : {}
  const verdict = modes['sandbox-bypass'] === 'deny' ? 'deny' : 'warn'
  if (!outside) {
    return { verdict, text: 'Part of the command could not be read, so the sandbox bypass cannot be checked: split the command, or drop the bypass. [role-rule: sandbox-bypass]' }
  }
  const named = outside.words.slice(0, 3).map((word) => word.text).join(' ')
  return { verdict, text: `\`${named}\` may not use the sandbox bypass: keep the bypass to the command families of your role, or drop the bypass. [role-rule: sandbox-bypass]` }
}

/** The four rules in the order of D-5. */
export const ROLE_RULES = [inventoryNotes, deniedCommands, spawnModel, sandboxBypass]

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

const isShortOption = (text: string): boolean => /^-[A-Za-z]$/.test(text)
const isCluster = (text: string): boolean => /^-[A-Za-z0-9]+$/.test(text)

/** Options of `uv run` and `poetry run` that take the next word as their value (`--with x`; `--with=x` is one word). */
const VALUE_OPTIONS = new Set(['--with', '--with-requirements', '--python', '-p', '--project', '--directory', '--env-file', '--package', '--group', '--extra'])

/**
 * Pure (D-4): the words of a command without leading wrappers, unwrapped repeatedly: `uv run` and `poetry run` with
 * their own options (a value-taking one also skips its value) and a `--`, `python -m` and `python3 -m`.
 */
function matchWords(command: Command): Command['words'] {
  let words = command.words
  for (;;) {
    const [a, b] = words
    if (!a || !b) return words
    if ((a.text === 'python' || a.text === 'python3') && b.text === '-m') {
      words = words.slice(2)
    } else if ((a.text === 'uv' || a.text === 'poetry') && b.text === 'run') {
      let i = 2
      while (i < words.length && words[i]!.text.startsWith('-')) {
        const text = words[i]!.text
        i += text === '--' ? 1 : VALUE_OPTIONS.has(text) ? 2 : 1
        if (text === '--') break
      }
      words = words.slice(i)
    } else return words
  }
}

/**
 * Pure (D-4): does `pattern` match `command`? The pattern's first word is the command's first word; every other
 * pattern word is among the command's other words, in any order; a one-letter option `-x` also matches inside a
 * cluster (`-f` in `-9f` or `-"9f"`, not in `--full`). The shell strips quotes, so a quoted word (also a partly quoted
 * one, `-"f"`) matches when its unquoted text equals the wanted word exactly; a quoted word that holds a blank
 * (`"pkill -f"`) equals no pattern word. A long-option prefix (`--fu`) is a documented unknown form.
 */
export function commandMatches(pattern: string, command: Command): boolean {
  const wanted = pattern.split(/\s+/).filter(Boolean)
  const words = matchWords(command)
  const [first, ...others] = words
  const [head, ...needed] = wanted
  if (!first || head === undefined || first.text !== head) return false
  const rest = others.map((word) => word.text)
  const clusters = others.filter((word) => isCluster(word.text))
  return needed.every((want) => rest.includes(want) || (isShortOption(want) && clusters.some((word) => word.text.includes(want.slice(1)))))
}
