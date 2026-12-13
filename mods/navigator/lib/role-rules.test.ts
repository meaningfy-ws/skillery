import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { normalise } from './shell.ts'
import { commandMatches, roleOf } from './role-rules.ts'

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
