// Task 4.2 (plan-tables T-2): the modelling workflow file. It is a shaping workflow, so a ship is denied, not warned
// (DD-32), while `generate` has no pass for the tree; the pass lets it through. schema, examples and review guard nothing.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { clean, denied, gatePassed, guards, judge, load, names, session, skill, write, type Result } from './workflow-gates.test-helpers.ts'

const resolved = load(['skills/conceptual-modelling/assets/workflows/modelling.workflow.json'])
const open = () => session(resolved, skill('conceptual-modelling', 2))

test('only generate guards, and only a ship; schema, examples and review are triggers', () => {
  assert.equal(open().workflow, 'modelling')
  assert.deepEqual(guards(open()), { ship: ['generate'], merge: [], publish: [], archive: [] })
})

for (const generate of ['fail', 'stale', 'missing'] as Result[]) {
  test(`gh pr create is denied while generate is ${generate}, and the denial names it`, () => {
    const d = judge(open(), 'gh pr create --title t --body b', { gates: { generate } })
    assert.ok(denied(d))
    assert.match(names(d), /generate/)
  })
}

test('gh pr create goes through after the pass; a draft PR and a branch push never needed it', () => {
  assert.ok(clean(judge(open(), 'gh pr create --title t --body b', { gates: { generate: 'pass' } })))
  assert.ok(clean(judge(open(), 'gh pr create --draft --title t --body b', { gates: { generate: 'fail' } })))
  assert.ok(clean(judge(open(), 'git push origin feature/x', { gates: { generate: 'fail' } })))
})

test('the phase walks elicit, model, generate, validate: a file under architecture/model/, the pass, examples, then evidence', () => {
  let s = open()
  assert.equal(s.phase, 'elicit')
  s = session(resolved, skill('conceptual-modelling', 2), write('architecture/model/a.yaml', 3))
  assert.equal(s.phase, 'model')
  s = session(resolved, skill('conceptual-modelling', 2), write('architecture/model/a.yaml', 3), gatePassed('modelling', 'generate', 4))
  assert.equal(s.phase, 'generate')
  s = session(resolved, skill('conceptual-modelling', 2), write('architecture/model/a.yaml', 3), gatePassed('modelling', 'generate', 4), write('architecture/model/instances/a.yaml', 5))
  assert.equal(s.phase, 'validate')
})

test('a record table is no model example: a write of drivers.csv leaves generate', () => {
  const s = session(resolved, skill('conceptual-modelling', 2), write('architecture/model/a.yaml', 3), gatePassed('modelling', 'generate', 4),
    write('architecture/modules/architecture/examples/drivers.csv', 5))
  assert.equal(s.phase, 'generate')
})
