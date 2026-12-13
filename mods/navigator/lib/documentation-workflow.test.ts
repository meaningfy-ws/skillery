// Adversarial edge cases for the documentation workflow (lean-delivery D-6, D-8, D-19).
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { EMPTY, reduce, type Change, type NavState, type Signal } from './state.ts'
import { resolveWorkflows } from './workflow.ts'
import { clean, guards, judge, load, names, session, warned, workflowNamed } from './workflow-gates.test-helpers.ts'

const REPO = join(import.meta.dirname, '..', '..', '..')
const file = (skill: string, name: string) => {
  const path = `skills/${skill}/assets/workflows/${name}.workflow.json`
  return { path, text: readFileSync(join(REPO, path), 'utf8') }
}
const defaults = resolveWorkflows([file('epic-delivery', 'epic-delivery'), file('technical-writing', 'documentation')], [])

let n = 0
const id = () => `d${++n}`
const change = (done: number, total: number, name = 'lean-delivery'): Change =>
  ({ id: name, appetite: 'LARGE', done, total, groups: [], planHash: '', hasDesign: true, hasTasks: true, archived: false })
function run(...signals: Signal[]): NavState {
  return signals.reduce(reduce, reduce(EMPTY, { kind: 'Started', id: id(), sessionId: 's',interactive: true }))
}
const workflows = (): Signal => ({ kind: 'WorkflowsRead', id: id(), workflows: defaults.workflows, errors: [], mode: 'loose', at: 1 })
const read = (c: Change | null, at = 2, openChanges = c ? 1 : 0): Signal => ({ kind: 'ChangeRead', id: id(), change: c, openChanges, at })
const skill = (name: string, at: number): Signal => ({ kind: 'SkillLoaded', id: id(), name, at })
const cmd = (command: string, at: number, ok = true): Signal => ({ kind: 'ToolRan', id: id(), command, ok, at })
const write = (path: string, at: number): Signal => ({ kind: 'FileTouched', id: id(), path, at })
const where = (s: NavState) => [s.workflow, s.variant, s.phase]
const keys = (s: NavState) => s.warnings.map(w => w.key)
const owed = (c = 'lean-delivery') => `openspec/changes/${c}/evidence/docs-owed.md`
const cold = (c = 'lean-delivery') => `openspec/changes/${c}/evidence/cold-read.md`
const docs = (...more: Signal[]) => run(workflows(), read(null), skill('technical-writing', 3), ...more)
const passed = (at: number): Signal => ({ kind: 'GatePassed', id: id(), workflow: 'documentation', gate: 'docs-gate', key: 'K', at })

test('the documentation workflow resolves with no errors', () => assert.deepEqual(defaults.errors, []))

// ---- out of order
test('cold-read.md written during inventory jumps to publish (accepted engine behaviour, DL-7.2)', () => {
  assert.equal(docs(write(cold(), 4)).phase, 'publish')
})

test('cold-read.md written before docs-owed: docs-owed then moves to publish, not write (accepted engine behaviour, DL-7.2)', () => {
  assert.equal(docs(write(cold(), 4), write(owed(), 5)).phase, 'publish')
})

test('gh pr create during inventory does not jump to publish', () => {
  const s = docs(cmd('gh pr create', 4))
  assert.equal(s.phase, 'inventory')
})

test('a failed make build-docs in verify does not move to cold-read', () => {
  const s = docs(write(owed(), 4), cmd('make build-docs', 5, false))
  assert.equal(s.phase, 'write')
})

// ---- accepted quirks (D-6, DL-7.2)
test('on demand without a change, docs-owed moves inventory to write (accepted engine behaviour, DL-7.2)', () => {
  assert.deepEqual(where(docs(write(owed(), 4))), ['documentation', null, 'write'])
})

test('accepted: on demand without a change, the docs-gate result then gh pr create move the band', () => {
  const s = docs(passed(4))
  assert.equal(s.phase, 'cold-read')
  assert.equal(reduce(s, cmd('gh pr create', 5)).gates.published?.state, 'ok')
})

test('accepted: the docs-gate result during inventory jumps to cold-read past write', () => {
  const s = docs(passed(4))
  assert.equal(s.phase, 'cold-read')
})

test('accepted: a file write after the docs-gate result marks docs-gate stale', () => {
  const s = docs(write(owed(), 4), passed(5), write('docs/x.adoc', 6))
  assert.equal(s.gates['docs-gate']?.state, 'stale')
})

test('docs-gate is a check gate: the typed make build-docs passes nothing and moves nothing, ok or not (D-3, DEC-7)', () => {
  for (const ok of [true, false]) {
    const s = docs(write(owed(), 4), cmd('make build-docs', 5, ok))
    assert.equal(s.phase, 'write', String(ok))
    assert.notEqual(s.gates['docs-gate']?.state, 'ok')
  }
})

// ---- command match
test('make build-docs-old does not pass docs-gate', () => {
  assert.equal(docs(cmd('make build-docs-old', 4)).phase, 'inventory')
})

test('make build-docs inside a quoted string or an echo does not pass docs-gate (D-3, task 2.6; DL-7.2 accepted it before)', () => {
  assert.equal(docs(cmd('echo "make build-docs"', 4)).phase, 'inventory')
  assert.equal(docs(cmd('echo make build-docs', 4)).phase, 'inventory')
})

const published = (command: string) =>
  docs(write(owed(), 4), passed(5), write(cold(), 6), cmd(command, 7)).gates.published?.state
for (const command of ['gh pr create-x', 'gh pr create --help', 'gh pr create -h', 'gh pr create --dry-run']) {
  test(`published does not pass \`${command}\``, () => assert.notEqual(published(command), 'ok'))
}
test('published passes `gh pr create --base develop`', () => assert.equal(published('gh pr create --base develop'), 'ok'))

// ---- multiple changes
test('docs-owed in a different change folder still counts (glob is change-agnostic); pinned', () => {
  const s = run(workflows(), read(change(9, 9), 2), skill('technical-writing', 3), write(owed('other-change'), 4))
  assert.equal(s.phase, 'write')
})

test('two open changes: docs-owed of the open change moves inventory to write', () => {
  const s = run(workflows(), read(change(9, 9), 2, 2), skill('technical-writing', 3), write(owed(), 4))
  assert.equal(s.phase, 'write')
})

// ---- reload, allow, D-19
test('re-loading technical-writing mid-workflow does not restart the phase', () => {
  const s = docs(write(owed(), 4), skill('technical-writing', 5))
  assert.equal(s.phase, 'write')
})

test('architecture loaded during write raises no warning', () => {
  const s = docs(write(owed(), 4), skill('architecture', 5))
  assert.deepEqual(keys(s), [])
})

test('architecture loaded during inventory warns (allow is only for write); pinned, not in D-6', () => {
  const s = docs(skill('architecture', 4))
  assert.deepEqual(keys(s), ['process:elsewhere:inventory:architecture'])
})

test('D-19 both directions repeated: docs, delivery, docs, delivery', () => {
  let s = run(workflows(), read(change(3, 9)), skill('epic-delivery', 3))
  for (let i = 0; i < 3; i++) {
    s = reduce(s, skill('technical-writing', 10 + i * 2))
    assert.equal(s.workflow, 'documentation', `round ${i} to docs`)
    s = reduce(s, skill(i % 2 ? 'openspec-apply-change' : 'epic-delivery', 11 + i * 2))
    assert.equal(s.workflow, 'epic-delivery', `round ${i} back`)
  }
})

test('returning to documentation after epic-delivery selects documentation again', () => {
  let s = run(workflows(), read(change(9, 9)), skill('technical-writing', 3), write(owed(), 4))
  assert.equal(s.phase, 'write')
  s = reduce(reduce(s, skill('epic-delivery', 5)), skill('technical-writing', 6))
  assert.equal(s.workflow, 'documentation')
})

test('openspec-archive-change while documentation is active does not raise a process warning in documentation', () => {
  const s = docs(write(owed(), 4), skill('openspec-archive-change', 5))
  assert.ok(!keys(s).some(k => k.startsWith('process:') && k.includes('documentation')), keys(s).join())
})

// ---- T-2 through the guard, for the default file and for skillery's override (task 4.2; D-3, D-5, DD-32)

const DOC = 'skills/technical-writing/assets/workflows/documentation.workflow.json'
const EPIC = 'skills/epic-delivery/assets/workflows/epic-delivery.workflow.json'
for (const [name, resolved, check] of [['the default file', load([DOC, EPIC]), 'make build-docs'],
  ['the skillery override', load([DOC, EPIC], ['docs/navigator/documentation.workflow.json']), 'make validate']] as const) {
  const verify = () => session(resolved, skill('technical-writing', 3), write(owed(), 4))
  const gate = workflowNamed(resolved, 'documentation').gates

  test(`T-2 ${name}: docs-gate is the check \`${check}\`, guarding the ship alone; owed, cold-read and published are triggers`, () => {
    assert.deepEqual([gate?.['docs-gate']?.kind, (gate?.['docs-gate'] as { run: string }).run], ['check', check])
    assert.deepEqual(guards(verify()), { ship: ['docs-gate'], merge: [], publish: [], archive: [] })
    for (const id of ['owed', 'cold-read']) assert.equal((gate?.[id] as { guards?: string[] }).guards, undefined, id)
    assert.equal((gate?.published as { guards?: string[] }).guards, undefined)
  })

  test(`T-2 ${name}: gh pr create on a failed, stale or missing docs-gate is not allowed clean (a building workflow warns, DD-32); after the pass it is`, () => {
    for (const result of ['fail', 'stale', 'missing'] as const) {
      const d = judge(verify(), 'gh pr create --title x --body y', { gates: { 'docs-gate': result } })
      assert.ok(warned(d), result)
      assert.match(names(d), /documentation\/docs-gate (failed|has no passing result)/, result)
    }
    assert.ok(clean(judge(verify(), 'gh pr create --title x --body y', { gates: { 'docs-gate': 'pass' } })))
  })

  test(`T-2 ${name}: a draft PR and a feature-branch push are allowed with the docs-gate failed`, () => {
    for (const c of ['gh pr create --draft', 'git push -u origin feature/x']) assert.ok(clean(judge(verify(), c, { gates: { 'docs-gate': 'fail' } })), c)
  })

  test(`T-2 ${name}: the pass moves verify to cold-read, the cold-read file to publish, and the PR create passes published`, () => {
    let s = verify()
    assert.equal(s.phase, 'write')
    s = reduce(s, passed(5))
    assert.deepEqual([s.phase, s.gates['docs-gate']?.state], ['cold-read', 'ok'])
    s = reduce(s, write(cold(), 6))
    assert.equal(s.phase, 'publish')
    assert.equal(reduce(s, cmd('gh pr create', 7)).gates.published?.state, 'ok')
  })
}
