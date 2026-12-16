// The pin of navigator's validator to the workflow schema (design D-4; INV-1, INV-5). Reads only the
// two JSON fixtures under tests/fixtures/, never the YAML schema: the bundled copy carries no tests.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { MODELS, PHASE_KEYS, TOP_KEYS, TRIGGERS, parseWorkflow, resolveWorkflows } from './workflow.ts'

const FIXTURES = join(import.meta.dirname, '..', '..', '..', 'tests', 'fixtures')
const read = (f: string) => JSON.parse(readFileSync(join(FIXTURES, f), 'utf8'))

type Case = { name: string; origin: 'default' | 'repo'; workflow: unknown; why?: string }
const cases: { valid: Case[]; invalid: Case[] } = read('workflow-schema-cases.json')
const keys: { top: string[]; phase: string[]; triggers: string[]; models: string[] } = read('workflow-schema-keys.json')

// The verdict is parseWorkflow's, the one door a file passes (it decides which files are partial).
const verdict = (c: Case) => {
  const r = parseWorkflow({ path: `${c.name}.workflow.json`, text: JSON.stringify(c.workflow) }, c.origin)
  return 'error' in r ? r.error : null
}

for (const c of cases.valid) {
  test(`schema case valid: ${c.name} (${c.origin})`, () => {
    assert.equal(verdict(c), null)
  })
}

for (const c of cases.invalid) {
  test(`schema case invalid: ${c.name} (${c.origin})`, () => {
    assert.notEqual(verdict(c), null, c.why)
  })
}

test('a name-only repository file loads as an override of the default of that name', () => {
  const def = { name: 'documentation', title: 'T', owner: 'x', activate: {}, phases: [{ id: 'a', owner: 'x', expect: [], enter: {} }] }
  const r = resolveWorkflows([{ path: 'd.workflow.json', text: JSON.stringify(def) }],
    [{ path: 'docs/navigator/o.workflow.json', text: JSON.stringify({ name: 'documentation' }) }])
  assert.deepEqual(r.errors, [])
  assert.equal(r.workflows.length, 1)
  assert.equal(r.workflows[0]!.phases[0]!.id, 'a')
  assert.equal(r.workflows[0]!.source, 'docs/navigator/o.workflow.json')
})

test('the key constants equal workflow-schema-keys.json', () => {
  const sorted = (a: readonly string[]) => [...a].sort()
  assert.deepEqual(sorted(TOP_KEYS), sorted(keys.top))
  assert.deepEqual(sorted(PHASE_KEYS), sorted(keys.phase))
  assert.deepEqual(sorted(TRIGGERS), sorted(keys.triggers))
  assert.deepEqual(sorted(MODELS), sorted(keys.models))
})
