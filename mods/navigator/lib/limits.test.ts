import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { phaseLimit } from './limits.ts'
import { EMPTY, reduce, type Change, type NavState, type Workflow } from './state.ts'
import { parseWorkflow, workflowError } from './workflow.ts'

// Task 3.5 (D-9). Success: a phase's `deny` rule refuses a named tool on a path of the repository that its globs match and
// its `except` globs do not; the text names the phase, the tool and the path and says to ask the person, never the way out;
// a path outside the repository, a tool the rule does not name, a phase with no rule and no active workflow are not limited;
// the shipped `epic-shaping` file limits all six phases; and loading `clarity-gate` or `openspec-update-change` while the
// change has a ticked task does not activate `epic-shaping`, so a re-gate does not stop a delivery. Failure: any of these
// turns a test red.

const ROOT = '/work/repo'
const HERE = dirname(fileURLToPath(import.meta.url))
const SHAPING = join(HERE, '..', '..', '..', 'skills', 'epic-planning', 'assets', 'workflows', 'epic-shaping.workflow.json')
const DELIVERY = join(HERE, '..', '..', '..', 'skills', 'epic-delivery', 'assets', 'workflows', 'epic-delivery.workflow.json')
const load = (path: string): Workflow => {
  const parsed = parseWorkflow({ path, text: readFileSync(path, 'utf8') }, 'default')
  assert.ok('workflow' in parsed, 'error' in parsed ? parsed.error : '')
  return parsed.workflow
}

const wf = (deny?: unknown): Workflow => ({ name: 'w', title: 'W', owner: 'x', activate: { openChange: true },
  phases: [{ id: 'one', owner: 'x', expect: [], enter: {}, ...(deny ? { deny } : {}) }, { id: 'two', owner: 'x', expect: [], enter: {} }] } as Workflow)
const stateOf = (w: Workflow, phase: string | null = 'one'): NavState => ({ ...EMPTY, workflows: [w], workflow: w.name, phase })
const RULE = { tools: ['Edit', 'Write'], paths: ['**'], except: ['openspec/**', 'docs/**'] }
const limit = (s: NavState, tool: string, ...paths: string[]) => phaseLimit(s, { tool, paths }, ROOT)

test('D-9 a rule denies the named tool on a matching path of the repository, unless an except glob holds', () => {
  const s = stateOf(wf([RULE]))
  assert.match(limit(s, 'Edit', `${ROOT}/src/a.ts`)!, /^navigator \(strict, phase-limit\): .*phase one.*Edit.*src\/a\.ts.*Ask the person\.$/)
  assert.ok(limit(s, 'Write', `${ROOT}/README.md`))
  assert.equal(limit(s, 'Write', `${ROOT}/openspec/changes/c/proposal.md`), null)
  assert.equal(limit(s, 'Edit', `${ROOT}/docs/a/b.md`), null)
  assert.ok(limit(s, 'Edit', `${ROOT}/docs-extra/a.md`), 'docs-extra is not docs/')
})

test('D-9 the text names no way out; a path outside the repository, another tool, another phase and no workflow are not limited', () => {
  const s = stateOf(wf([RULE]))
  assert.doesNotMatch(limit(s, 'Edit', `${ROOT}/src/a.ts`)!, /loose|accept|deviations/)
  assert.equal(limit(s, 'Edit', '/work/other/src/a.ts'), null)
  assert.equal(limit(s, 'Edit', '/work/repository/src/a.ts'), null, 'a sibling that shares the prefix is outside')
  assert.equal(limit(s, 'Read', `${ROOT}/src/a.ts`), null)
  assert.equal(limit(stateOf(wf([RULE]), 'two'), 'Edit', `${ROOT}/src/a.ts`), null)
  assert.equal(limit(stateOf(wf([RULE]), null), 'Edit', `${ROOT}/src/a.ts`), null)
  assert.equal(limit(EMPTY, 'Edit', `${ROOT}/src/a.ts`), null)
  assert.equal(limit(stateOf(wf()), 'Edit', `${ROOT}/src/a.ts`), null)
})

test('D-9 the first of several paths a call writes that a rule matches decides; a rule with no except limits every path', () => {
  const s = stateOf(wf([{ tools: ['Bash'], paths: ['src/**'] }]))
  assert.equal(limit(s, 'Bash', `${ROOT}/docs/a.md`, `${ROOT}/x.md`), null)
  assert.match(limit(s, 'Bash', `${ROOT}/docs/a.md`, `${ROOT}/src/x.ts`)!, /Bash.*src\/x\.ts/)
  assert.equal(limit(s, 'Bash'), null)
})

test('D-9 the shipped epic-shaping file denies Edit, Write and NotebookEdit outside openspec/ and docs/ in all six phases', () => {
  const w = load(SHAPING)
  assert.equal(workflowError(JSON.parse(readFileSync(SHAPING, 'utf8')), 'default'), null)
  assert.deepEqual(w.phases.map(p => p.id), ['explore', 'variants', 'decide', 'propose', 'design', 'revise'])
  for (const p of w.phases) {
    const s = stateOf(w, p.id)
    for (const tool of ['Edit', 'Write', 'NotebookEdit']) {
      assert.ok(limit(s, tool, `${ROOT}/skills/x/SKILL.md`), `${p.id} ${tool}`)
      assert.ok(limit(s, tool, `${ROOT}/mods/navigator/hook.ts`), `${p.id} ${tool}`)
      assert.equal(limit(s, tool, `${ROOT}/openspec/changes/c/design.md`), null, `${p.id} ${tool}`)
      assert.equal(limit(s, tool, `${ROOT}/docs/guide.md`), null, `${p.id} ${tool}`)
    }
    assert.equal(limit(s, 'Bash', `${ROOT}/skills/x/SKILL.md`), null, `${p.id}: Bash is not named`)
  }
})

// ---------------------------------------------------------------- the re-gate (D-9)

const change = (done: number, total = 3): Change => ({ id: 'c', appetite: null, done, total, groups: [], planHash: 'h', hasDesign: true, hasTasks: true, archived: false })
function session(done: number, workflows: Workflow[]): NavState {
  let s = reduce(EMPTY, { kind: 'WorkflowsRead', id: 'w', workflows, errors: [], mode: 'strict', at: 1 })
  s = reduce(s, { kind: 'ChangeRead', id: 'c', change: change(done), openChanges: 1, at: 2 })
  return s
}

test('D-9 loading clarity-gate or openspec-update-change activates epic-shaping with no ticked task, and does not with one', () => {
  const both = [load(SHAPING), load(DELIVERY)]
  for (const skill of ['clarity-gate', 'openspec-update-change', 'meaningfy-planning:clarity-gate']) {
    const none = reduce(session(0, both), { kind: 'SkillLoaded', id: `s0${skill}`, name: skill, at: 3 })
    assert.equal(none.workflow, 'epic-shaping', `${skill}: no tick`)
    const ticked = reduce(session(1, both), { kind: 'SkillLoaded', id: `s1${skill}`, name: skill, at: 3 })
    assert.notEqual(ticked.workflow, 'epic-shaping', `${skill}: a tick`)
    assert.equal(ticked.workflow, 'epic-delivery', `${skill}: the delivery goes on`)
  }
})

test('D-9 a ticked task still lets the other skills of epic-shaping activate it, and a delivery re-gate does not leave the delivery phase', () => {
  const both = [load(SHAPING), load(DELIVERY)]
  assert.equal(reduce(session(1, both), { kind: 'SkillLoaded', id: 'p', name: 'epic-planning', at: 3 }).workflow, 'epic-shaping')
  const delivering = session(1, both)
  assert.equal(delivering.workflow, 'epic-delivery')
  const phase = delivering.phase
  assert.equal(reduce(delivering, { kind: 'SkillLoaded', id: 'g', name: 'clarity-gate', at: 3 }).phase, phase)
})
