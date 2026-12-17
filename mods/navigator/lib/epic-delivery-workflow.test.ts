// The epic-delivery workflow data after lean-delivery stage 3 (D-9): apply → accept → archive, engine-checked landings.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { progress } from './change.ts'
import { EMPTY, reduce, type Change, type NavState, type Signal } from './state.ts'
import { resolveWorkflows } from './workflow.ts'
import { clean, denied, guards, judge, judgeCall, load, names, readChange, session, warned, workflowNamed } from './workflow-gates.test-helpers.ts'

const REPO = join(import.meta.dirname, '..', '..', '..')
const file = (skill: string, name: string) => {
  const path = `skills/${skill}/assets/workflows/${name}.workflow.json`
  return { path, text: readFileSync(join(REPO, path), 'utf8') }
}
const defaults = resolveWorkflows([file('epic-delivery', 'epic-delivery'), file('technical-writing', 'documentation')], [])

let n = 0
const id = () => `e${++n}`
// An inline tasks.md (the change's own file moves at archive): build tasks ticked, the docs stage and the close plain lines.
const ticked = ['## Stage 1 — Build', '- [x] 1.1 first', '- [x] 1.2 second', '- [x] 1.3 third', '',
  '## Stage 5 — Docs', '- D.1 write the docs', '', '## Close (not counted)', '- C.1 archive', ''].join('\n')
const change = (over: Partial<Change> = {}): Change =>
  ({ id: 'lean-delivery', appetite: 'LARGE', ...progress(ticked), planHash: '', hasDesign: true, hasTasks: true, archived: false, ...over })
function run(...signals: Signal[]): NavState {
  return signals.reduce(reduce, reduce(EMPTY, { kind: 'Started', id: id(), sessionId: 's',interactive: true }))
}
const workflows = (): Signal => ({ kind: 'WorkflowsRead', id: id(), workflows: defaults.workflows, errors: [], mode: 'loose', at: 1 })
const read = (c: Change | null, at = 2): Signal => ({ kind: 'ChangeRead', id: id(), change: c, openChanges: c ? 1 : 0, at })
const skill = (name: string, at: number): Signal => ({ kind: 'SkillLoaded', id: id(), name, at })
const cmd = (command: string, at: number, ok = true): Signal => ({ kind: 'ToolRan', id: id(), command, ok, at })
const write = (path: string, at: number): Signal => ({ kind: 'FileTouched', id: id(), path, at })
const where = (s: NavState) => [s.workflow, s.variant, s.phase]

test('a tasks.md with the build boxes ticked and plain docs and close lines counts the build tasks only and places accept', () => {
  const c = change()
  assert.ok(c.total > 0 && c.done === c.total, `${c.done}/${c.total}`)
  assert.deepEqual(where(run(workflows(), read(c), skill('epic-delivery', 3))), ['epic-delivery', null, 'accept'])
})

test('accept: the acceptance file passes the acceptance gate and the phase stays accept', () => {
  const s = run(workflows(), read(change()), skill('epic-delivery', 3),
    write('openspec/changes/lean-delivery/evidence/acceptance.md', 4))
  assert.equal(s.gates.acceptance?.state, 'ok')
  assert.equal(s.phase, 'accept')
})

test('openspec-archive-change after the documentation workflow lands in archive', () => {
  const s = run(workflows(), read(change()), skill('epic-delivery', 3), skill('technical-writing', 4))
  assert.equal(s.workflow, 'documentation')
  assert.deepEqual(where(reduce(s, skill('openspec-archive-change', 5))), ['epic-delivery', null, 'archive'])
})

test('spec-stewardship alone lands in accept while the tasks are done (archive needs openspec-archive-change)', () => {
  assert.deepEqual(where(run(workflows(), read(change()), skill('spec-stewardship', 3))), ['epic-delivery', null, 'accept'])
})

test('brownfield: done tasks land in accept; the phases are apply, accept, archive', () => {
  const s = run(workflows(), read(change({ hasDesign: false, done: 3, total: 3 })), skill('epic-delivery', 3))
  assert.deepEqual(where(s), ['epic-delivery', 'brownfield', 'accept'])
  const mid = run(workflows(), read(change({ hasDesign: false, done: 1, total: 3 })))
  assert.deepEqual(where(mid), ['epic-delivery', 'brownfield', 'apply'])
})

test('full-gates is a check gate: a typed command passes nothing, whatever it is; only the runner result passes it (D-3, DEC-7)', () => {
  const at = (...more: Signal[]) => run(workflows(), read(change({ done: 3, total: 9 })), ...more).gates['full-gates']?.state ?? 'none'
  for (const c of ['make check-all', 'make validate', 'make check-architecture', 'make check-all -n']) assert.equal(at(cmd(c, 5)), 'none', c)
  assert.equal(at({ kind: 'GatePassed', id: id(), workflow: 'epic-delivery', gate: 'full-gates', key: 'K', at: 5 }), 'ok')
  assert.equal(at({ kind: 'GatePassed', id: id(), workflow: 'epic-delivery', gate: 'openspec', key: 'K', at: 5 }), 'none', 'another gate of the file')
})

// ---- the `{change}` of a file gate (4.2): the acceptance of the followed change only

test('{change} in a file gate: acceptance.md of the followed change passes it, one of another change does not', () => {
  const own = run(workflows(), read(change()), skill('epic-delivery', 3), write('openspec/changes/lean-delivery/evidence/acceptance.md', 4))
  assert.equal(own.gates.acceptance?.state, 'ok')
  const other = run(workflows(), read(change()), skill('epic-delivery', 3), write('openspec/changes/other-change/evidence/acceptance.md', 4))
  assert.notEqual(other.gates.acceptance?.state, 'ok')
})

test('{change} in a file gate: with no change followed, no acceptance.md passes it', () => {
  const s = run(workflows(), read(null), skill('epic-delivery', 3), write('openspec/changes/lean-delivery/evidence/acceptance.md', 4))
  assert.notEqual(s.gates.acceptance?.state, 'ok')
})

test('{change} in a file gate: an acceptance.md written before the tasks are done passes the gate and the phase stays apply', () => {
  const s = run(workflows(), read(change({ done: 1, total: 3 })), skill('epic-delivery', 3), write('openspec/changes/lean-delivery/evidence/acceptance.md', 4))
  assert.equal(s.phase, 'apply')
  assert.equal(s.gates.acceptance?.state, 'ok')
})

// ---- T-2 through the guard, for the default file and for skillery's override (task 4.2; D-3, D-5, DD-32)

const EPIC = 'skills/epic-delivery/assets/workflows/epic-delivery.workflow.json'
const DOCS = 'skills/technical-writing/assets/workflows/documentation.workflow.json'
const OVERRIDE = 'docs/navigator/epic-delivery.workflow.json'
const ACCEPTANCE = 'openspec/changes/lean-delivery/evidence/acceptance.md'
const ARCHIVE = { tool: 'Skill', input: { skill: 'openspec-archive-change' } }

for (const [name, resolved, check] of [['the default file', load([EPIC, DOCS]), 'make check-all'],
  ['the skillery override', load([EPIC, DOCS], [OVERRIDE]), 'make validate']] as const) {
  const apply = () => session(resolved, readChange(change({ done: 1, total: 3 })), skill('epic-delivery', 3))
  const accept = () => session(resolved, readChange(change()), skill('epic-delivery', 3))
  const gate = workflowNamed(resolved, 'epic-delivery').gates?.['full-gates'] as { kind: string; run: string }

  test(`T-2 ${name}: full-gates is the check \`${check}\`; it guards the ship and the merge, acceptance and openspec the archive`, () => {
    assert.deepEqual([gate.kind, gate.run], ['check', check])
    assert.deepEqual(guards(apply()), { ship: ['full-gates'], merge: ['full-gates'], publish: [], archive: ['acceptance', 'openspec'] })
  })

  test(`T-2 ${name}: gh pr ready on a failed, stale or missing check is not allowed clean (a building workflow warns, DD-32); after the pass it is`, () => {
    for (const result of ['fail', 'stale', 'missing'] as const) {
      const d = judge(apply(), 'gh pr ready 5', { gates: { 'full-gates': result } })
      assert.ok(warned(d), result)
      assert.match(names(d), /epic-delivery\/full-gates (failed|has no passing result)/, result)
    }
    assert.ok(clean(judge(apply(), 'gh pr ready 5', { gates: { 'full-gates': 'pass' } })))
  })

  test(`T-2 ${name}: gh pr merge on a failed, stale or missing check is denied; after the pass it is allowed`, () => {
    for (const result of ['fail', 'stale', 'missing'] as const) {
      const d = judge(apply(), 'gh pr merge 5 --squash', { gates: { 'full-gates': result } })
      assert.ok(denied(d), result)
      assert.match(d.deny, /epic-delivery\/full-gates/)
    }
    assert.ok(clean(judge(apply(), 'gh pr merge 5 --squash', { gates: { 'full-gates': 'pass' } })))
  })

  test(`T-2 ${name}: a feature-branch push and a draft PR are allowed at any time, whatever the check says`, () => {
    for (const result of ['fail', 'stale', 'missing'] as const) {
      for (const c of ['git push origin feature/x', 'git push -u origin HEAD', 'gh pr create --draft --title x --body y']) {
        assert.ok(clean(judge(apply(), c, { gates: { 'full-gates': result } })), `${c} ${result}`)
      }
    }
  })

  test(`T-2 ${name}: a push to the integration branch waits for the check as the ship does`, () => {
    assert.ok(warned(judge(apply(), 'git push origin develop', { gates: { 'full-gates': 'fail' } })))
    assert.ok(clean(judge(apply(), 'git push origin develop', { gates: { 'full-gates': 'pass' } })))
  })

  test(`T-2 ${name}: the archive without acceptance.md is not allowed clean, and names acceptance`, () => {
    const d = judgeCall(accept(), ARCHIVE, { gates: { openspec: 'pass' }, files: [] })
    assert.ok(warned(d))
    assert.match(names(d), /epic-delivery\/acceptance: no non-empty file matches openspec\/changes\/\{change\}\/evidence\/acceptance\.md/)
    assert.doesNotMatch(names(d), /epic-delivery\/openspec/)
    assert.ok(warned(judge(accept(), 'openspec archive lean-delivery', { gates: { openspec: 'pass' }, files: [] })))
  })

  test(`T-2 ${name}: the archive with the acceptance.md of another change is not allowed clean; with the followed change's it is`, () => {
    const other = 'openspec/changes/other-change/evidence/acceptance.md'
    assert.ok(warned(judgeCall(accept(), ARCHIVE, { gates: { openspec: 'pass' }, files: [other] })))
    assert.ok(clean(judgeCall(accept(), ARCHIVE, { gates: { openspec: 'pass' }, files: [other, ACCEPTANCE] })))
  })

  test(`T-2 ${name}: the archive names a failed strict validation (an inline check, run live and never stored)`, () => {
    for (const result of ['fail', 'missing'] as const) {
      const d = judgeCall(accept(), ARCHIVE, { gates: { openspec: result }, files: [ACCEPTANCE] })
      assert.ok(warned(d), result)
      assert.match(names(d), /epic-delivery\/openspec (failed|has no passing result)/)
    }
  })

  test(`T-2 ${name}: a result of an earlier tree is no pass; the text names the runner to run`, () => {
    const d = judge(apply(), 'gh pr ready 5', { gates: { 'full-gates': 'stale' } })
    assert.ok(warned(d))
    assert.match(names(d), /result is for another tree/)
    assert.match(names(d), /Run `node \/p\/mods\/navigator\/gate\.mjs epic-delivery\/full-gates`/)
  })
}

test('D-7: the matrix names the verifier for the checker key, and the checker role describes both names', () => {
  const roles = JSON.parse(file('epic-delivery', 'epic-delivery').text).roles
  assert.equal(roles.matrix.checker, 'verifier')
  for (const name of ['checker', 'verifier', 'meaningfy-building:verifier']) assert.match(name, new RegExp(roles.checker.describe), name)
})

// stage-sessions D-7: the review set names the verifier from MEDIUM up; the checker role and flag stay (stage 3 moves the data).
test('D-7: the reviews check entry names the Verifier from MEDIUM up, and the checker flag stays', () => {
  // VERY LARGE and HUGE are `same_as` LARGE in the file (workflow-contract 3.2): read the expanded set.
  type Entry = { check: string; checker: boolean }
  const expanded = defaults.workflows.find(w => w.name === 'epic-delivery') as unknown as { reviews: Record<string, Entry> }
  const entry = (size: string): Entry => expanded.reviews[size] ?? assert.fail(`no review set for ${size}`)
  for (const size of ['MEDIUM', 'LARGE', 'VERY LARGE', 'HUGE']) {
    assert.match(entry(size).check, /^Verifier \(narrow read of the fix diff, accepted findings and brief items\)/, size)
    assert.equal(entry(size).checker, true, size)
  }
  for (const size of ['TINY', 'SMALL']) {
    assert.match(entry(size).check, /^The stage's full gates and CI/, size)
    assert.equal(entry(size).checker, false, size)
  }
})
