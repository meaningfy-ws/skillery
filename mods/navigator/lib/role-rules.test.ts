import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { normalise, readCommand } from './shell.ts'
import { BUILTIN_KILL, commandMatches, deniedCommands, effective, inventoryNotes, roleOf } from './role-rules.ts'
import type { RoleCall, RoleInput } from './role-rules.ts'

// Task 1.2 (D-3, D-4): the role of a call and the match of a command pattern. Success: every row of the shared role
// fixture gives its role, and a pattern matches where a command starts; failure: a quoted or typed mention matches nothing.

const REPO = join(import.meta.dirname, '..', '..', '..')
const INVENTORY = JSON.parse(readFileSync(join(REPO, 'skills', 'guardrails', 'assets', 'role-inventory.json'), 'utf8'))
const ROWS: { agent_id: string | null; agent_type: string | null; role: string }[] = JSON.parse(
  readFileSync(join(REPO, 'tests', 'fixtures', 'role-lookup.json'), 'utf8'),
)

for (const row of ROWS) {
  test(`roleOf ${row.agent_id ?? '-'} ${row.agent_type ?? '-'} is ${row.role}`, () => {
    assert.equal(roleOf(row.agent_id, row.agent_type, INVENTORY), row.role)
  })
}

test('roleOf is unlisted for an unreadable inventory', () => {
  assert.equal(roleOf('a1', 'implementer', null), 'unlisted')
  assert.equal(roleOf('a1', 'implementer', {}), 'unlisted')
  assert.equal(roleOf(undefined, undefined, null), 'lead')
})

const MATCHES: [string, string, boolean][] = [
  ['pkill -f', 'pkill -9f x', true],
  ['pkill -f', 'pkill -f x', true],
  ['pkill -f', 'pkill --full x', false],
  ['pkill --full', 'pkill --full x', true],
  ['pytest --testmon', 'uv run pytest -q tests/a.py --testmon', true],
  ['pytest --testmon', 'poetry run pytest --testmon', true],
  ['pytest', 'python -m pytest -q', true],
  ['pytest', 'python3 -m pytest -q', true],
  ['make test', 'make test', true],
  ['make test', 'make test-changed', false],
  ['make test', 'echo make test', false],
  ['pkill -f', 'echo "pkill -f"', false],
  ['pkill -f', "grep 'pkill -f' notes", false],
  ['pkill -f', 'pkill "-f" x', false],
  ['make test', 'make build', false],
]

for (const [pattern, text, expected] of MATCHES) {
  test(`commandMatches ${pattern} against ${text} is ${expected}`, () => {
    const hit = normalise(text).some((command) => commandMatches(pattern, command))
    assert.equal(hit, expected)
  })
}

// Task 1.3 (D-2, D-5): the effective inventory and the inventory-notes rule. Success: a repository replaces a role's
// list and nothing else; failure: a broken or missing shipped file leaves the kill rule alone, and every ignored key is a note.

const SHIPPED: RoleInput['shipped'] = { ok: true, value: INVENTORY }
const CALL: RoleCall = { tool: 'Bash', input: {}, commands: [] }
const view = (value: unknown) => value as { every_subagent: { deny_commands: unknown[] }; roles: Record<string, { deny_commands: unknown[] }>; modes: unknown }

test('BUILTIN_KILL is the kill-by-pattern entry of the shipped inventory', () => {
  assert.deepEqual(BUILTIN_KILL, INVENTORY.every_subagent.deny_commands[0])
})

test('effective without a repository file is the shipped inventory and no note', () => {
  const result = effective({ shipped: SHIPPED, repo: null })
  assert.deepEqual(result.inventory, INVENTORY)
  assert.deepEqual(result.notes, [])
})

test('a repository replaces a list', () => {
  const repo = { ok: true as const, value: { roles: { builder: { deny_commands: [] } } } }
  const result = effective({ shipped: SHIPPED, repo })
  assert.deepEqual(view(result.inventory).roles['builder']?.deny_commands, [])
  assert.deepEqual(view(result.inventory).every_subagent, INVENTORY.every_subagent)
  assert.deepEqual(view(result.inventory).roles['lead'], INVENTORY.roles['lead'])
  assert.deepEqual(result.notes, [])
})

test('a repository tries to change a mode', () => {
  const repo = { ok: true as const, value: { roles: { builder: { deny_commands: [] } }, modes: { 'spawn-model': 'deny' } } }
  const result = effective({ shipped: SHIPPED, repo })
  assert.deepEqual(view(result.inventory).modes, INVENTORY.modes)
  assert.deepEqual(view(result.inventory).roles['builder']?.deny_commands, [])
  assert.deepEqual(result.notes, ['`modes` may not be set by a repository; ignored'])
})

test('an unknown role, an unknown role key and a non-array list are notes and change nothing', () => {
  const repo = { ok: true as const, value: { roles: { ghost: { deny_commands: [] }, builder: { model: 'opus' }, lead: { deny_commands: 'x' } } } }
  const result = effective({ shipped: SHIPPED, repo })
  assert.deepEqual(result.inventory, INVENTORY)
  assert.equal(result.notes.length, 3)
})

test('an unknown top-level key is a note', () => {
  const result = effective({ shipped: SHIPPED, repo: { ok: true, value: { bundles: [] } } })
  assert.deepEqual(result.inventory, INVENTORY)
  assert.equal(result.notes.length, 1)
})

test('an unreadable repository file is ignored with a note', () => {
  const result = effective({ shipped: SHIPPED, repo: { ok: false, reason: 'Unexpected end of JSON input' } })
  assert.deepEqual(result.inventory, INVENTORY)
  assert.equal(result.notes.length, 1)
})

test('a broken shipped file leaves the kill rule alone and a note', () => {
  const result = effective({ shipped: { ok: false, reason: 'Unexpected end of JSON input' }, repo: null })
  assert.deepEqual(result.inventory, { every_subagent: { deny_commands: [BUILTIN_KILL] } })
  assert.deepEqual(result.notes, ['the role inventory cannot be read (Unexpected end of JSON input): only the kill rule holds'])
})

test('a missing shipped file leaves the kill rule alone and a note', () => {
  const result = effective({ shipped: null, repo: { ok: true, value: { roles: { builder: { deny_commands: [] } } } } })
  assert.deepEqual(result.inventory, { every_subagent: { deny_commands: [BUILTIN_KILL] } })
  assert.deepEqual(result.notes, ['the role inventory is missing: only the kill rule holds'])
})

test('effective is computed once per input object and mutates nothing', () => {
  const input: RoleInput = { shipped: { ok: true, value: structuredClone(INVENTORY) }, repo: { ok: true, value: { roles: { builder: { deny_commands: [] } } } } }
  const before = structuredClone(input)
  assert.equal(effective(input), effective(input))
  assert.deepEqual(input, before)
})

test('inventoryNotes allows with no note and warns with the notes joined', () => {
  assert.deepEqual(inventoryNotes(CALL, { shipped: SHIPPED, repo: null }), { verdict: 'allow' })
  const repo = { ok: true as const, value: { modes: {}, bundles: [] } }
  const verdict = inventoryNotes(CALL, { shipped: SHIPPED, repo })
  assert.deepEqual(verdict, { verdict: 'warn', text: '`modes` may not be set by a repository; ignored; `bundles` may not be set by a repository; ignored [role-rule: inventory]' })
})

// Task 1.4 (D-5, INV-1 to INV-3): the denied-commands rule. Success: a subagent's pattern kill is denied, bare, wrapped,
// nested past the reader's depth and with a broken inventory; failure: the lead, a session started as an agent and any
// other tool are never denied by it.

const ADVICE = 'Kill the process id you started.'
const bash = (command: string, who: { agentId?: string; agentType?: string } = { agentId: 'a1', agentType: 'implementer' }): RoleCall =>
  ({ tool: 'Bash', input: { command }, commands: normalise(command), ...who })
const KILL: RoleInput = { shipped: SHIPPED, repo: null }
const deny = (call: RoleCall, input: RoleInput = KILL) => deniedCommands(call, input)

test('a builder subagent running pkill -f is denied with the advice and the entry id', () => {
  const verdict = deny(bash('pkill -f pytest'))
  assert.equal(verdict.verdict, 'deny')
  assert.ok('text' in verdict && verdict.text.includes(ADVICE) && verdict.text.endsWith(' [role-rule: kill-by-pattern]'))
})

test('an agent run as the main session (agent_type, no agent_id) is not denied', () => {
  assert.deepEqual(deny(bash('pkill -f pytest', { agentType: 'ops-watch' })), { verdict: 'allow' })
})

test('the lead (no agent_id, no agent_type) is not denied', () => {
  assert.deepEqual(deny(bash('killall node', {})), { verdict: 'allow' })
})

test('a project agent without a role is held to the commands denied to every subagent', () => {
  assert.equal(deny(bash('pkill -f pytest', { agentId: 'a9', agentType: 'data-loader' })).verdict, 'deny')
})

test('a wrapped kill is denied', () => {
  const verdict = deny(bash("timeout 60 bash -c 'pkill -f pytest'"))
  assert.equal(verdict.verdict, 'deny')
  assert.ok('text' in verdict && verdict.text.includes(ADVICE))
})

test('a kill in a broken inventory is denied and the text says the inventory cannot be read', () => {
  const verdict = deny(bash('killall node'), { shipped: { ok: false, reason: 'Unexpected end of JSON input' }, repo: null })
  assert.equal(verdict.verdict, 'deny')
  assert.ok('text' in verdict && verdict.text.includes('the role inventory cannot be read (Unexpected end of JSON input)'))
  assert.ok('text' in verdict && verdict.text.startsWith(BUILTIN_KILL.message))
  assert.ok('text' in verdict && verdict.text.endsWith(' [role-rule: kill-by-pattern]'))
})

test('a command that is not denied is allowed, also a quoted mention of a kill', () => {
  for (const command of ['make test', 'pkill x', 'echo "pkill -f x"', 'kill 123', 'grep killall notes']) {
    assert.deepEqual(deny(bash(command)), { verdict: 'allow' }, command)
  }
})

test('another tool with an agent_id is not denied', () => {
  assert.deepEqual(deny({ ...bash('pkill -f x'), tool: 'Read' }), { verdict: 'allow' })
})

test('the caller role entries follow those of every subagent, and a repository list adds its own', () => {
  const repo = { ok: true as const, value: { roles: { builder: { deny_commands: [{ id: 'no-rm', match: ['rm -rf'], message: 'Do not remove.' }] } } } }
  const verdict = deny(bash('rm -rf build'), { shipped: SHIPPED, repo })
  assert.deepEqual(verdict, { verdict: 'deny', text: 'Do not remove. [role-rule: no-rm]' })
  assert.equal(deny(bash('rm -rf build', { agentId: 'a2', agentType: 'epic-planner' }), { shipped: SHIPPED, repo }).verdict, 'allow')
  assert.equal(deny(bash('pkill -f x'), { shipped: SHIPPED, repo }).verdict, 'deny')
})

test('the notes of the inventory ride in the deny text', () => {
  const repo = { ok: true as const, value: { modes: {} } }
  const verdict = deny(bash('pkill -f x'), { shipped: SHIPPED, repo })
  assert.deepEqual(verdict, { verdict: 'deny', text: `${BUILTIN_KILL.message} \`modes\` may not be set by a repository; ignored [role-rule: kill-by-pattern]` })
})

test('a malformed entry in a repository list is skipped, not thrown on', () => {
  const repo = { ok: true as const, value: { roles: { builder: { deny_commands: [null, 3, { id: 'x' }, { id: 'y', match: [1], message: 'm' }] } } } }
  assert.deepEqual(deny(bash('make test'), { shipped: SHIPPED, repo }), { verdict: 'allow' })
})

const quote = (text: string): string => `'${text.replaceAll("'", "'\\''")}'`
const nest = (command: string, levels: number): string => {
  let text = command
  for (let i = 0; i < levels; i++) text = `bash -c ${quote(text)}`
  return text
}

test('a kill nested past the reader depth is denied from the raw text', () => {
  const command = nest('pkill -f x', 10)
  assert.equal(readCommand(command).complete, false)
  const verdict = deny(bash(command))
  assert.equal(verdict.verdict, 'deny')
  assert.ok('text' in verdict && verdict.text.endsWith(' [role-rule: kill-by-pattern]'))
})

test('a text past the reader depth that holds no kill is allowed', () => {
  const command = nest('make test', 10)
  assert.equal(readCommand(command).complete, false)
  assert.deepEqual(deny(bash(command)), { verdict: 'allow' })
})

// A small seeded generator: the properties below are the same on every run.
const seeded = (seed: number) => () => {
  seed = (seed + 0x6d2b79f5) | 0
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296
}
const pick = <T>(random: () => number, items: readonly T[]): T => items[Math.floor(random() * items.length)] as T

const DENIED = ['pkill -f x', 'pkill --full x', 'pkill -9f x', 'killall node', 'uv run pkill -f x']
const WRAPPERS: ((c: string) => string)[] = [
  (c) => c, (c) => `env ${c}`, (c) => `env A=1 ${c}`, (c) => `A=1 ${c}`, (c) => `command ${c}`, (c) => `exec ${c}`,
  (c) => `nohup ${c}`, (c) => `time ${c}`, (c) => `timeout 5 ${c}`, (c) => `nice ${c}`, (c) => `sudo ${c}`,
  (c) => `/usr/bin/${c}`, (c) => `bash -c ${quote(c)}`, (c) => `sh -c ${quote(c)}`, (c) => `zsh -c ${quote(c)}`,
  (c) => `cd /w && ${c}`, (c) => `true || ${c}`, (c) => `echo a | ${c}`, (c) => `(${c})`, (c) => `{ ${c}; }`,
  (c) => `if true; then ${c}; fi`, (c) => `echo $(${c})`, (c) => `${c} &`,
]

test('INV-1: a denied command stays denied under every wrapper and every pair of wrappers', () => {
  const random = seeded(1)
  const cases: string[] = []
  for (const command of DENIED) for (const wrap of WRAPPERS) cases.push(wrap(command))
  // A prefix wrapper cannot stand before a group (`env { x; }` runs no group), so that pair is no valid shell.
  const prefix = WRAPPERS.slice(1, 12)
  const groups = WRAPPERS.slice(18, 21)
  for (let i = 0; i < 300; i++) {
    const inner = pick(random, WRAPPERS)
    const outer = pick(random, WRAPPERS)
    if (prefix.includes(outer) && groups.includes(inner)) continue
    if (outer === WRAPPERS[11] && inner !== WRAPPERS[0]) continue // a path stands before a binary, not before `A=1` or a group
    cases.push(outer(inner(pick(random, DENIED))))
  }
  for (const text of cases) assert.equal(deny(bash(text)).verdict, 'deny', text)
})

const INPUTS: RoleInput[] = [
  KILL,
  { shipped: null, repo: null },
  { shipped: { ok: false, reason: 'bad' }, repo: null },
  { shipped: { ok: true, value: 'text' }, repo: null },
  { shipped: { ok: true, value: {} }, repo: { ok: true, value: { roles: { builder: { deny_commands: [] } } } } },
  { shipped: SHIPPED, repo: { ok: true, value: { roles: { builder: { deny_commands: [] }, lead: { deny_commands: [] }, watch: { deny_commands: [] } } } } },
  { shipped: SHIPPED, repo: { ok: true, value: { every_subagent: { deny_commands: [] } } } },
  { shipped: SHIPPED, repo: { ok: true, value: [] } },
  { shipped: SHIPPED, repo: { ok: false, reason: 'bad' } },
  { shipped: null, repo: { ok: true, value: { roles: { builder: { deny_commands: [] } } } } },
]
const AGENT_TYPES = ['implementer', 'epic-planner', 'code-reviewer', 'ops-watch', 'data-loader', 'meaningfy-building:implementer', 'x:implementer', 'team-lead']

test('INV-2: no call without an agent_id is denied, whatever the inventory, command and agent_type', () => {
  const random = seeded(2)
  const commands = [...DENIED, ...WRAPPERS.map((wrap) => wrap('pkill -f x')), nest('killall node', 10), 'rm -rf build', 'make test']
  for (let i = 0; i < 400; i++) {
    const agentType = random() < 0.5 ? undefined : pick(random, AGENT_TYPES)
    const call = bash(pick(random, commands), agentType === undefined ? {} : { agentType })
    assert.equal(deny(call, pick(random, INPUTS)).verdict, 'allow', JSON.stringify(call))
  }
})

test('INV-3: a subagent pattern kill is denied whatever the inventory holds', () => {
  const random = seeded(3)
  const kills = [...DENIED, ...WRAPPERS.map((wrap) => wrap('killall node')), nest('pkill -f x', 10)]
  for (let i = 0; i < 400; i++) {
    const call = bash(pick(random, kills), { agentId: `a${i}`, agentType: pick(random, AGENT_TYPES) })
    assert.equal(deny(call, pick(random, INPUTS)).verdict, 'deny', JSON.stringify(call))
  }
})
