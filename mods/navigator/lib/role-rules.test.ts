import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { normalise } from './shell.ts'
import { BUILTIN_KILL, commandMatches, effective, inventoryNotes, roleOf } from './role-rules.ts'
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
