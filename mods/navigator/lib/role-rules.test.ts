import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { normalise, readCommand } from './shell.ts'
import { BUILTIN_KILL, commandMatches, deniedCommands, effective, inventoryNotes, roleOf, sandboxBypass, spawnModel } from './role-rules.ts'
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
  ['pkill -f', 'pkill "-f" x', true],
  ['pkill -f', "pkill '-f' x", true],
  ['pkill -f', 'pkill -"f" x', true],
  ['killall', '"killall" node', true],
  ['killall', "'killall' node", true],
  ['pkill -f', 'pkill "-f x"', false],
  ['pkill -f', 'pkill -"9f" x', true],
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

const HEAVY_WRAPPED = [
  'uv run --no-sync make test',
  'uv run -- make test',
  'uv run --frozen pytest --testmon',
  'uv run --with x pytest --testmon',
  'uv run --python 3.12 pytest --testmon',
  'uv run --project=p pytest --testmon',
  'uv run --env-file f make test',
  'uv run python -m pytest --testmon',
  'poetry run -- pytest --testmon',
  'poetry run python3 -m pytest --testmon',
]
for (const text of HEAVY_WRAPPED) {
  test(`C-1: a builder running ${text} is denied, the lead is not`, () => {
    assert.equal(deny(bash(text)).verdict, 'deny')
    assert.notEqual(deny(bash(text, {})).verdict, 'deny')
  })
}

test('C-1: a wrapped task gate stays allowed', () => {
  assert.notEqual(deny(bash('uv run --no-sync make test-changed')).verdict, 'deny')
  assert.notEqual(deny(bash('uv run --with x -- make test-changed')).verdict, 'deny')
})

test('a command that is not denied is allowed, also a quoted mention of a kill', () => {
  for (const command of ['make test-changed', 'pkill x', 'echo "pkill -f x"', 'kill 123', 'grep killall notes']) {
    assert.deepEqual(deny(bash(command)), { verdict: 'allow' }, command)
  }
})

test('F-1: a quoted flag or command word does not hide a kill, since the shell strips the quotes', () => {
  for (const command of ['pkill "-f" x', "pkill '-f' x", 'pkill -"f" x', '"killall" node', "'pkill' -f x", 'pkill "--full" x', 'timeout 5 "pkill" -f x']) {
    assert.equal(deny(bash(command)).verdict, 'deny', command)
  }
})

test('F-1: a quoted mention that holds a blank stays allowed', () => {
  for (const command of ['echo "pkill -f"', "grep 'pkill -f' notes", 'echo "killall node"', 'pkill "x -f"']) {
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
  const command = nest('make test-changed', 10)
  assert.equal(readCommand(command).complete, false)
  assert.deepEqual(deny(bash(command)), { verdict: 'allow' })
})

// F-2 (RISK-7): the raw-text fallback of an incomplete reading is linear, and capped, so the hook deadline holds.
const deep = (levels: number, words: number): string => `${'$('.repeat(levels)}echo ${'w '.repeat(words)}${')'.repeat(levels)}`
const timed = <T>(run: () => T): { value: T; ms: number } => {
  const start = performance.now()
  const value = run()
  return { value, ms: performance.now() - start }
}

test('F-2: 300 nested substitutions around 20,000 words give a verdict well under a second', () => {
  const command = deep(300, 20_000)
  assert.equal(readCommand(command).complete, false)
  const { value, ms } = timed(() => deny(bash(command)))
  assert.ok(ms < 500, `took ${ms} ms`)
  assert.deepEqual(value, { verdict: 'allow' }) // under the cap, no kill in it
})

test('F-2: an incomplete reading past the cap is denied with the kill entry text, without reading the raw text', () => {
  const command = deep(300, 110_000)
  assert.ok(command.length > 200_000 && readCommand(command).complete === false)
  const { value, ms } = timed(() => deny(bash(command)))
  assert.ok(ms < 500, `took ${ms} ms`)
  assert.equal(value.verdict, 'deny')
  assert.ok('text' in value && value.text.includes(ADVICE) && value.text.endsWith(' [role-rule: kill-by-pattern]'))
  assert.deepEqual(deny(bash(command, {})), { verdict: 'allow' }) // INV-2: no agent_id, no deny
})

test('F-2: an incomplete reading under the cap is matched in linear time, and a kill in it is found', () => {
  const words = 'w '.repeat(5_000)
  const clean = `${'$('.repeat(300)}echo ${words}${')'.repeat(300)}`
  assert.equal(readCommand(clean).complete, false)
  const miss = timed(() => deny(bash(clean)))
  assert.ok(miss.ms < 500, `took ${miss.ms} ms`)
  assert.deepEqual(miss.value, { verdict: 'allow' })
  const hit = `${'$('.repeat(300)}echo ${words}; pkill -f x ${')'.repeat(300)}`
  const found = timed(() => deny(bash(hit)))
  assert.ok(found.ms < 500, `took ${found.ms} ms`)
  assert.equal(found.value.verdict, 'deny')
})

test('F-2: many repeated heads under the cap stay fast', () => {
  const command = `${'$('.repeat(300)}${'pkill '.repeat(30_000)}${')'.repeat(300)}`
  assert.equal(readCommand(command).complete, false)
  const { value, ms } = timed(() => deny(bash(command)))
  assert.ok(ms < 500, `took ${ms} ms`)
  assert.deepEqual(value, { verdict: 'allow' })
})

test('F-2: the sandbox-bypass warn on an incomplete reading is fast too', () => {
  const call = bypass(deep(300, 20_000))
  const { value, ms } = timed(() => sandbox(call))
  assert.ok(ms < 500, `took ${ms} ms`)
  assert.equal(value.verdict, 'warn')
})

// A small seeded generator: the properties below are the same on every run.
const seeded = (seed: number) => () => {
  seed = (seed + 0x6d2b79f5) | 0
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296
}
const pick = <T>(random: () => number, items: readonly T[]): T => items[Math.floor(random() * items.length)] as T

const DENIED = ['pkill -f x', 'pkill --full x', 'pkill -9f x', 'killall node', 'uv run pkill -f x', '"killall" node', "pkill '-f' x"]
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

// Task 1.5 (D-5, agent-runtime D-10 and T-6): the spawn-model rule. Success: a spawn that passes no model where the
// agent's row asks for one, or a fork without a reason, is warned (denied in the mode deny), and a named agent passes;
// failure: a tool other than Agent and Task never gets a verdict.

const spawn = (input: Record<string, unknown>, tool = 'Agent', who: { agentId?: string; agentType?: string } = {}): RoleCall =>
  ({ tool, input, commands: [], ...who })
const MODEL: RoleInput = { shipped: { ok: true, value: { ...INVENTORY, modes: { ...INVENTORY.modes, 'spawn-model': 'warn' } } }, repo: null }
const DENY_MODE: RoleInput = { shipped: { ok: true, value: { ...INVENTORY, modes: { ...INVENTORY.modes, 'spawn-model': 'deny' } } }, repo: null }
const MARK = ' [role-rule: spawn-model]'

test('spawn-model warns for a general agent without a model and says what to do', () => {
  const result = spawnModel(spawn({ subagent_type: 'general-purpose', prompt: 'x' }), MODEL)
  assert.equal(result.verdict, 'warn')
  assert.ok('text' in result && result.text.endsWith(MARK) && /model/.test(result.text) && /named|catalogue/.test(result.text))
})

test('spawn-model lets a catalogue agent by name pass without a model', () => {
  for (const type of ['meaningfy-building:implementer', 'implementer', 'meaningfy-building:code-reviewer']) {
    assert.deepEqual(spawnModel(spawn({ subagent_type: type, prompt: 'x' }), MODEL), { verdict: 'allow' }, type)
  }
})

test('spawn-model warns for a fork without a fork-reason line and passes with one', () => {
  const bare = spawnModel(spawn({ subagent_type: 'fork', prompt: 'do it' }), MODEL)
  assert.equal(bare.verdict, 'warn')
  assert.ok('text' in bare && bare.text.endsWith(MARK) && /fork-reason/.test(bare.text))
  assert.equal(spawnModel(spawn({ subagent_type: 'fork', prompt: 'do it\nfork-reason: needs the nuance of the plan' }), MODEL).verdict, 'allow')
  assert.equal(spawnModel(spawn({ subagent_type: 'fork', prompt: 'fork-reason:' }), MODEL).verdict, 'warn')
  assert.equal(spawnModel(spawn({ subagent_type: 'fork', prompt: 'say fork-reason: here' }), MODEL).verdict, 'warn')
})

test('T-6: no subagent_type is general-purpose; model inherit is no model; a real model passes', () => {
  assert.equal(spawnModel(spawn({ prompt: 'x' }), MODEL).verdict, 'warn')
  assert.equal(spawnModel(spawn({ subagent_type: 'general-purpose', model: 'inherit' }), MODEL).verdict, 'warn')
  assert.equal(spawnModel(spawn({ subagent_type: 'general-purpose', model: 'sonnet' }), MODEL).verdict, 'allow')
  assert.equal(spawnModel(spawn({ model: 'opus' }), MODEL).verdict, 'allow')
  assert.equal(spawnModel(spawn({ subagent_type: 'implementer', model: 'inherit' }), MODEL).verdict, 'allow')
})

test('spawn-model warns for an unlisted or foreign-prefixed agent without a model, and for Explore', () => {
  for (const type of ['data-loader', 'x:implementer', 'Explore']) assert.equal(spawnModel(spawn({ subagent_type: type }), MODEL).verdict, 'warn', type)
  assert.equal(spawnModel(spawn({ subagent_type: 'data-loader', model: 'haiku' }), MODEL).verdict, 'allow')
})

test('spawn-model applies to Task too and to any caller, the lead included', () => {
  assert.equal(spawnModel(spawn({}, 'Task'), MODEL).verdict, 'warn')
  assert.equal(spawnModel(spawn({}, 'Agent', { agentId: 'a1', agentType: 'proposal-writer' }), MODEL).verdict, 'warn')
})

test('with modes["spawn-model"] = "deny" the same spawns are denied and the named agent still passes', () => {
  const calls = [spawn({ subagent_type: 'general-purpose' }), spawn({}), spawn({ model: 'inherit' }), spawn({ subagent_type: 'fork', prompt: 'x' }, 'Task')]
  for (const call of calls) {
    const result = spawnModel(call, DENY_MODE)
    assert.equal(result.verdict, 'deny', JSON.stringify(call))
    assert.ok('text' in result && result.text.endsWith(MARK))
  }
  assert.equal(spawnModel(spawn({ subagent_type: 'implementer' }), DENY_MODE).verdict, 'allow')
})

test('an unknown mode, or an unreadable inventory, is a warn', () => {
  const odd: RoleInput = { shipped: { ok: true, value: { ...INVENTORY, modes: { 'spawn-model': 'loud' } } }, repo: null }
  assert.equal(spawnModel(spawn({}), odd).verdict, 'warn')
  assert.equal(spawnModel(spawn({}), { shipped: null, repo: null }).verdict, 'warn')
})

test('a tool other than Agent and Task gets no verdict', () => {
  for (const tool of ['Bash', 'Read', 'Edit', 'SendMessage']) assert.deepEqual(spawnModel(spawn({}, tool), DENY_MODE), { verdict: 'allow' }, tool)
})

test('spawn-model never throws on odd input', () => {
  for (const input of [{ subagent_type: 5 }, { subagent_type: null, model: 7, prompt: {} }, { subagent_type: 'fork', prompt: 3 }, {}]) {
    assert.doesNotThrow(() => spawnModel(spawn(input), MODEL))
  }
})

// Task 1.6 (D-5, T-1): the sandbox-bypass rule. Success: a bypass that stays inside the harmless commands and the role's
// families passes, and the first command outside them is named in a warn; failure: no bypass flag and a tool other than
// Bash never get a verdict.

const BYPASS = ' [role-rule: sandbox-bypass]'
const bypass = (command: string, who: { agentId?: string; agentType?: string } = { agentId: 'a1', agentType: 'implementer' }, flag: unknown = true): RoleCall =>
  ({ tool: 'Bash', input: { command, dangerouslyDisableSandbox: flag }, commands: normalise(command), ...who })
const sandbox = (call: RoleCall, input: RoleInput = MODEL) => sandboxBypass(call, input)

test('a builder bypassing the sandbox for a test run is not warned', () => {
  assert.deepEqual(sandbox(bypass('cd /w && uv run pytest tests/a.py')), { verdict: 'allow' })
})

test('a builder bypassing for a command outside its families is warned, naming that command', () => {
  const result = sandbox(bypass('uv run pytest tests/a.py && rm -rf build'))
  assert.equal(result.verdict, 'warn')
  assert.ok('text' in result && result.text.includes('rm -rf build') && !result.text.includes('pytest') && result.text.endsWith(BYPASS))
  assert.ok('text' in result && /bypass/.test(result.text))
})

test('the command is named by its first words only', () => {
  const result = sandbox(bypass('rm -rf a b c d e f g h'))
  assert.ok('text' in result && result.text.includes('rm -rf a') && !result.text.includes('rm -rf a b'))
})

test('a harmless command passes, but not when it writes a file; /dev/null is no file', () => {
  assert.deepEqual(sandbox(bypass('ls -la | wc -l', { agentId: 'a1', agentType: 'cold-reader' })), { verdict: 'allow' })
  assert.deepEqual(sandbox(bypass('grep x notes 2>/dev/null; echo hi > /dev/null', { agentId: 'a1', agentType: 'cold-reader' })), { verdict: 'allow' })
  const result = sandbox(bypass('echo hi > out.txt', { agentId: 'a1', agentType: 'cold-reader' }))
  assert.equal(result.verdict, 'warn')
  assert.ok('text' in result && result.text.includes('echo hi') && result.text.endsWith(BYPASS))
})

test('a command of a family the role has passes; of a family it lacks warns', () => {
  assert.deepEqual(sandbox(bypass('git push origin x')), { verdict: 'allow' })
  assert.equal(sandbox(bypass('git push origin x', { agentId: 'a1', agentType: 'code-reviewer' })).verdict, 'warn')
  assert.equal(sandbox(bypass('docker ps', { agentId: 'a1', agentType: 'epic-planner' })).verdict, 'warn')
})

test('the lead has its families too, and is held to them', () => {
  assert.deepEqual(sandbox(bypass('docker ps', {})), { verdict: 'allow' })
  assert.equal(sandbox(bypass('rm -rf build', {})).verdict, 'warn')
})

test('an unlisted caller has no family: only a harmless command passes', () => {
  const who = { agentId: 'a9', agentType: 'data-loader' }
  assert.equal(sandbox(bypass('uv run pytest tests/a.py', who)).verdict, 'warn')
  assert.deepEqual(sandbox(bypass('cd /w && ls', who)), { verdict: 'allow' })
})

test('no bypass flag, or a flag that is not true, gives no verdict', () => {
  assert.deepEqual(sandbox(bypass('rm -rf build', undefined, false)), { verdict: 'allow' })
  assert.deepEqual(sandbox(bypass('rm -rf build', undefined, 'true')), { verdict: 'allow' })
  assert.deepEqual(sandbox({ tool: 'Bash', input: { command: 'rm -rf build' }, commands: [], agentId: 'a1', agentType: 'implementer' }), { verdict: 'allow' })
})

test('a tool other than Bash gets no verdict', () => {
  assert.deepEqual(sandbox({ ...bypass('rm -rf build'), tool: 'Read' }), { verdict: 'allow' })
})

const DENY_BYPASS: RoleInput = { shipped: { ok: true, value: { ...INVENTORY, modes: { ...INVENTORY.modes, 'sandbox-bypass': 'deny' } } }, repo: null }

test('with modes["sandbox-bypass"] = "deny" the same text is a deny; an unknown mode or a broken inventory is a warn', () => {
  const call = bypass('uv run pytest tests/a.py && rm -rf build')
  const warned = sandbox(call)
  const denied = sandbox(call, DENY_BYPASS)
  assert.equal(denied.verdict, 'deny')
  assert.ok('text' in warned && 'text' in denied && denied.text === warned.text && denied.text.endsWith(BYPASS))
  assert.deepEqual(sandbox(bypass('cd /w && uv run pytest tests/a.py'), DENY_BYPASS), { verdict: 'allow' })
  const odd: RoleInput = { shipped: { ok: true, value: { ...INVENTORY, modes: { 'sandbox-bypass': 'loud' } } }, repo: null }
  assert.equal(sandbox(call, odd).verdict, 'warn')
  assert.equal(sandbox(call, { shipped: null, repo: null }).verdict, 'warn')
})

test('D-22: a command nested past the reader depth cannot be checked, so it warns, or is denied in deny mode', () => {
  const command = nest('uv run pytest tests/a.py', 10)
  assert.equal(readCommand(command).complete, false)
  const warned = sandbox(bypass(command))
  assert.equal(warned.verdict, 'warn')
  assert.ok('text' in warned && /could not be read/.test(warned.text) && /cannot be checked/.test(warned.text) && warned.text.endsWith(BYPASS))
  assert.equal(sandbox(bypass(command), DENY_BYPASS).verdict, 'deny')
  const named = sandbox(bypass(`rm -rf build && ${command}`))
  assert.ok('text' in named && named.text.includes('rm -rf build') && !/could not be read/.test(named.text))
})

// Task 2.3 (D-8): the builder denials. Success: each heavy-lane command and `uv sync` is denied for a builder with the entry
// message and id, bare and wrapped, and runs for the lead; failure: `make test-changed` is never denied, and a repository
// list `[]` lifts the two entries while the kill rule holds.

const HEAVY = ['make test', 'make test-fast', 'make test-seed', 'make check-all', 'make validate', 'make generate', 'pytest --testmon']
const HEAVY_TEXT = 'This lane belongs to the lead. Run your task gate, `make test-changed`, and report.'
const SYNC_TEXT = 'This changes the shared environment. Report the missing dependency to the lead.'
const BUILDER_DENIED: [string, string, string][] = [
  ...HEAVY.map((command): [string, string, string] => [command, HEAVY_TEXT, 'heavy-lane']),
  ['uv sync', SYNC_TEXT, 'env-sync'],
]

test('each builder denial is denied for an implementer with its message and entry id', () => {
  for (const [command, text, id] of BUILDER_DENIED) {
    assert.deepEqual(deny(bash(command)), { verdict: 'deny', text: `${text} [role-rule: ${id}]` }, command)
  }
})

test('each builder denial stays denied when wrapped', () => {
  for (const [command, , id] of BUILDER_DENIED) {
    for (const text of [`uv run ${command}`, `timeout 600 ${command}`, `cd /w && ${command}`, `bash -c ${quote(command)}`]) {
      const verdict = deny(bash(text))
      assert.equal(verdict.verdict, 'deny', text)
      assert.ok('text' in verdict && verdict.text.endsWith(` [role-rule: ${id}]`), text)
    }
  }
  assert.equal(deny(bash('uv run make check-all')).verdict, 'deny')
})

test('the lead is not denied any of them', () => {
  for (const [command] of BUILDER_DENIED) assert.deepEqual(deny(bash(command, {})), { verdict: 'allow' }, command)
  assert.deepEqual(deny(bash('uv run make check-all', {})), { verdict: 'allow' })
})

test('make test-changed runs for the builder and for the lead', () => {
  for (const who of [undefined, {}]) {
    for (const command of ['make test-changed', 'uv run make test-changed', 'timeout 600 make test-changed']) {
      assert.deepEqual(deny(who === undefined ? bash(command) : bash(command, who)), { verdict: 'allow' }, command)
    }
  }
})

test('a repository list [] lifts the builder denials and the kill rule still holds', () => {
  const lifted: RoleInput = { shipped: SHIPPED, repo: { ok: true, value: { roles: { builder: { deny_commands: [] } } } } }
  for (const [command] of BUILDER_DENIED) assert.deepEqual(deny(bash(command), lifted), { verdict: 'allow' }, command)
  assert.equal(deny(bash('pkill -f pytest'), lifted).verdict, 'deny')
})

test('sandbox-bypass never throws on odd input, nor with a broken inventory', () => {
  const odd = { tool: 'Bash', input: { command: 5, dangerouslyDisableSandbox: true }, commands: [] }
  assert.doesNotThrow(() => sandbox(odd))
  assert.doesNotThrow(() => sandbox(bypass('rm x'), { shipped: null, repo: null }))
  assert.equal(sandbox(bypass('rm x'), { shipped: null, repo: null }).verdict, 'warn')
})
