// skillery's own workflow overrides in docs/navigator/ (lean-delivery 3.2): `extends` replaces `gates` whole,
// so an override restates the gates it keeps.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { EMPTY, reduce, type Change, type NavState, type Signal } from './state.ts'
import { resolveWorkflows } from './workflow.ts'

const REPO = join(import.meta.dirname, '..', '..', '..')
const src = (path: string) => ({ path, text: readFileSync(join(REPO, path), 'utf8') })
const defaults = [src('skills/epic-delivery/assets/workflows/epic-delivery.workflow.json'),
  src('skills/technical-writing/assets/workflows/documentation.workflow.json')]
const resolved = resolveWorkflows(defaults, [src('docs/navigator/epic-delivery.workflow.json'), src('docs/navigator/documentation.workflow.json')])

let n = 0
const id = () => `o${++n}`
const change: Change = { id: 'x', appetite: 'LARGE', done: 3, total: 9, groups: [], planHash: '', hasDesign: true, hasTasks: true, archived: false }
const run = (...signals: Signal[]): NavState =>
  signals.reduce(reduce, reduce(EMPTY, { kind: 'Started', id: id(), sessionId: 's',interactive: true }))
const base = (c: Change | null): Signal[] => [
  { kind: 'WorkflowsRead', id: id(), workflows: resolved.workflows, errors: resolved.errors, mode: 'loose', at: 1 },
  { kind: 'ChangeRead', id: id(), change: c, openChanges: c ? 1 : 0, at: 2 }]
const cmd = (command: string, at: number): Signal => ({ kind: 'ToolRan', id: id(), command, ok: true, at })
const skill = (name: string, at: number): Signal => ({ kind: 'SkillLoaded', id: id(), name, at })

test('skillery overrides resolve with no errors', () => assert.deepEqual(resolved.errors, []))

const gate = (name: string, id: string) => resolved.workflows.find(w => w.name === name)!.gates?.[id]
const passed = (workflow: string, gate: string): Signal => ({ kind: 'GatePassed', id: id(), workflow, gate, key: 'K', at: 5 })

// Both gates are check gates now: the override changes the `run`, and a typed command records nothing, lookalike or not (D-3, DEC-7).
const TYPED = ['make validate', 'make check-all', 'make build-docs', 'make validate-spine', 'make validate-x', 'make validate -n', 'make validate --dry-run']

test('full-gates in skillery: a check of `make validate` that guards the ship and the merge', () =>
  assert.deepEqual(gate('epic-delivery', 'full-gates'), { kind: 'check', run: 'make validate', guards: ['ship', 'merge'] }))
for (const command of TYPED) {
  test(`full-gates in skillery: the typed \`${command}\` records nothing`, () => {
    assert.equal(run(...base(change), cmd(command, 5)).gates['full-gates']?.state ?? 'none', 'none')
  })
}
test('full-gates in skillery: the runner result passes it', () =>
  assert.equal(run(...base(change), passed('epic-delivery', 'full-gates')).gates['full-gates']?.state, 'ok'))

test('docs-gate in skillery: a check of `make validate` that guards the ship', () =>
  assert.deepEqual(gate('documentation', 'docs-gate'), { kind: 'check', run: 'make validate', guards: ['ship'] }))
for (const command of TYPED) {
  test(`docs-gate in skillery: the typed \`${command}\` leaves the phase at inventory`, () => {
    assert.equal(run(...base(null), skill('technical-writing', 3), cmd(command, 5)).phase, 'inventory')
  })
}
test('docs-gate in skillery: the runner result moves inventory to cold-read', () =>
  assert.equal(run(...base(null), skill('technical-writing', 3), passed('documentation', 'docs-gate')).phase, 'cold-read'))

const defaultWorkflows = resolveWorkflows(defaults, []).workflows
const restated = (name: string, changed: string[]) => {
  const merged = resolved.workflows.find(w => w.name === name)!
  const def = defaultWorkflows.find(w => w.name === name)!
  const kept = Object.keys(def.gates ?? {}).filter(g => !changed.includes(g))
  assert.ok(kept.length > 0)
  for (const g of kept) assert.deepEqual(merged.gates?.[g], def.gates?.[g], g)
}
test('the epic-delivery override restates the default gates it keeps (drift check)', () =>
  restated('epic-delivery', ['full-gates']))
test('the documentation override restates the default gates it keeps (drift check)', () =>
  restated('documentation', ['docs-gate']))
