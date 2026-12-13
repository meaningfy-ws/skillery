// Task 3.8, the pure part of D-12: the progress report. Success: the phase, the stage (the first numbered `##` group with an open
// task, n of m), the tasks, the phase's gates, the most severe open warning and the next step come out as one JSON line, and the key
// changes when the phase, a gate outcome or the stage does. Failure of the rule: a report with no workflow, a stage from an
// unnumbered or finished group, a key that moves with the task count, an accepted or hygiene-only warning shown, an instruction that
// names the card with no Orca.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EMPTY, type NavState } from './state.ts'
import { progressKey, progressReport as reportOf, progressText } from './progress.ts'
import { progressFacts } from './view.ts'

const progressReport = (s: NavState) => reportOf(s, progressFacts(s))

const wf = { name: 'ops', title: 'Ops', owner: 'x', activate: {},
  phases: [{ id: 'p', owner: 'x', expect: [], gates: ['a', 'b', 'c'], enter: {} }, { id: 'q', owner: 'next-owner', expect: [], enter: {} }],
  gates: { a: { kind: 'check', run: 'x' }, b: { kind: 'check', run: 'y' }, c: { kind: 'check', run: 'z' } } }
const groups = [{ title: '1. Proof', done: 4, total: 4 }, { title: '2. Core', done: 1, total: 3 }, { title: '3. Hook', done: 0, total: 5 },
  { title: 'Verification', done: 0, total: 2 }]
const change = (g = groups) => ({ id: 'c1', appetite: null, done: g.reduce((n, x) => n + x.done, 0), total: g.reduce((n, x) => n + x.total, 0),
  groups: g, planHash: '', hasDesign: true, hasTasks: true, archived: false })
const at = (extra: Partial<NavState> = {}): NavState =>
  ({ ...EMPTY, workflows: [wf], workflow: 'ops', phase: 'p', change: change(), ...extra }) as unknown as NavState
const gate = (state: string) => ({ state, at: 1, detail: '' })
const warn = (key: string, message: string) => ({ key, message, remedy: null, owner: 'x' })

test('the report names the change, phase, stage n of m, tasks, gates, warning, the rest and the next step', () => {
  const s = at({ gates: { a: gate('ok'), b: gate('fail') } as never,
    warnings: [warn('hygiene:x', 'tidy'), warn('process:gate:p:b', 'b failed'), warn('plan:drift', 'plan moved'), warn('process:gate:p:c', 'c open')] })
  assert.deepEqual(progressReport(s), { change: 'c1', phase: 'p', stage: '2 of 3', tasks: '5/14', gates: { passed: 1, failed: 1, open: 1 },
    warning: 'c open', more: 3, next: 'next-owner' })
})

test('no workflow: no report; a workflow with no change reports null change, stage and tasks', () => {
  assert.equal(progressReport({ ...EMPTY } as NavState), null)
  const r = progressReport(at({ change: null }))!
  assert.deepEqual([r.change, r.stage, r.tasks, r.warning, r.more], [null, null, null, null, 0])
})

test('the stage is the first numbered group with an open task; none when every numbered one is done', () => {
  assert.equal(progressReport(at({ change: change([{ title: '1. A', done: 1, total: 1 }, { title: 'Roll-out', done: 0, total: 1 }, { title: '2. B', done: 0, total: 1 }]) as never }))!.stage, '2 of 2')
  assert.equal(progressReport(at({ change: change([{ title: '1. A', done: 1, total: 1 }, { title: 'Verification', done: 0, total: 1 }]) as never }))!.stage, null)
})

test('an accepted warning and a hygiene-unused one are not shown', () => {
  const s = at({ warnings: [warn('hygiene:unused:x', 'unused'), warn('plan:drift', 'plan moved')], accepted: ['plan:drift'] })
  const r = progressReport(s)!
  assert.deepEqual([r.warning, r.more], [null, 0])
})

test('the key moves with the phase, a gate outcome and the stage, and not with the task count or a warning', () => {
  const base = at({ gates: { a: gate('ok') } as never })
  const key = progressKey(progressReport(base)!)
  assert.notEqual(progressKey(progressReport({ ...base, phase: 'q' })!), key)
  assert.notEqual(progressKey(progressReport({ ...base, gates: { a: gate('fail') } as never })!), key)
  assert.notEqual(progressKey(progressReport({ ...base, change: change([groups[0]!, { title: '2. Core', done: 3, total: 3 }, groups[2]!, groups[3]!]) as never })!), key)
  assert.equal(progressKey(progressReport({ ...base, change: change([groups[0]!, { title: '2. Core', done: 2, total: 3 }, groups[2]!, groups[3]!]) as never })!), key)
  assert.equal(progressKey(progressReport({ ...base, warnings: [warn('plan:drift', 'm')] })!), key)
})

test('the text holds the JSON line and asks for a card in Orca, else for one line', () => {
  const s = at()
  const r = progressReport(s)!
  const orca = progressText(r, progressFacts(s).line, true)
  assert.ok(orca.includes(JSON.stringify(r)))
  assert.match(orca, /orca-chat-visuals card/)
  const plain = progressText(r, progressFacts(s).line, false)
  assert.doesNotMatch(plain, /orca-chat-visuals/)
  assert.match(plain, /one line: ops · p/)
})
