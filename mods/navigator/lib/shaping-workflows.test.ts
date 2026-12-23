// Task 4.2 (plan-tables T-2): epic-shaping, architecting, contract and sales. None of them guards a result, so a commit and a
// ship go through (shaping stage included: no gate guards, nothing to deny), a write to a protected path is still denied,
// and every phase is reached as before. epic-shaping also refuses a source write in each of its six phases.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { phaseLimit } from './limits.ts'
import { protect, reach, type Facts } from './protect.ts'
import { clean, guards, judge, load, session, skill, workflowNamed, write } from './workflow-gates.test-helpers.ts'
import type { NavState } from './state.ts'

const ROOT = '/r'
const F: Facts = { cwd: ROOT, home: '/h', store: '/r/.git/meaningfy-navigator', pluginRoot: '/p', repoRoot: ROOT }
const denies = (command: string) => protect(reach({ tool: 'Bash', input: { command } }, F), F, new Map()) !== null

const shaping = load(['skills/epic-planning/assets/workflows/epic-shaping.workflow.json'])
const inPhase = (s: NavState, phase: string): NavState => ({ ...s, phase })

test('epic-shaping denies Write on a source file in each of its six phases, and allows openspec/ and docs/', () => {
  const s = session(shaping, skill('epic-planning', 2))
  assert.equal(s.workflow, 'epic-shaping')
  const phases = workflowNamed(shaping, 'epic-shaping').phases.map(p => p.id)
  assert.equal(phases.length, 6)
  assert.deepEqual(phases, ['explore', 'variants', 'decide', 'propose', 'design', 'revise'])
  for (const p of phases) {
    const at = inPhase(s, p)
    assert.ok(phaseLimit(at, { tool: 'Write', paths: [`${ROOT}/src/a.ts`] }, ROOT), `${p}: source write`)
    assert.equal(phaseLimit(at, { tool: 'Write', paths: [`${ROOT}/openspec/changes/c/proposal.md`] }, ROOT), null, `${p}: openspec`)
    assert.equal(phaseLimit(at, { tool: 'Write', paths: [`${ROOT}/docs/a.md`] }, ROOT), null, `${p}: docs`)
  }
})

for (const [file, skillName, last] of [
  ['skills/epic-planning/assets/workflows/epic-shaping.workflow.json', 'epic-planning', 'revise'],
  ['skills/architecture/assets/workflows/architecting.workflow.json', 'architecture', 'domain'],
  ['skills/contract-practice/assets/workflows/contract.workflow.json', 'contract-practice', null],
  ['skills/sales-operations/assets/workflows/sales.workflow.json', 'sales-qualification', 'pipeline'],
] as const) {
  const r = load([file])
  const first = r.workflows[0]!
  const name = first.name
  test(`${name}: guards no result, so a commit and a ship go through`, () => {
    const s = session(r, skill(skillName, 2))
    assert.equal(s.workflow, name)
    assert.deepEqual(guards(s), { ship: [], merge: [], publish: [], archive: [] })
    for (const c of ['git commit -m x', 'git push origin feature/x', 'gh pr create --title t --body b', 'gh pr ready 5']) assert.ok(clean(judge(s, c)), c)
  })
  test(`${name}: a write to a protected path is still denied; an ordinary one is not`, () => {
    assert.ok(denies('echo x >> openspec/changes/c/deviations.md'))
    assert.ok(denies('echo x > docs/navigator/a.workflow.json'))
    assert.ok(!denies('echo x > notes.md'))
  })
  test(`${name}: every phase is declared and has an owner`, () => {
    const w = first
    assert.ok(w.phases.length > 0)
    if (last) assert.equal(w.phases.at(-1)!.id, last)
    for (const p of w.phases) assert.ok(p.owner, p.id)
  })
}

test('architecting: its file gates still advance the phase as before', () => {
  const r = load(['skills/architecture/assets/workflows/architecting.workflow.json'])
  const s = session(r, skill('architecture', 2), write('architecture/modules/architecture/examples/drivers.csv', 3))
  assert.equal(s.phase, 'use-cases')
})
