// Task 4.2 (plan-tables T-2): the release workflow file, driven as written through the guard's pure core.
// Success: a merge or a publish is denied while `validated` has failed, is stale or has no result, and a merge is denied
// while the PR is not approved; both pass, it goes through; the phase walks branch, bump, validate, merge, publish,
// back-merge. Failure: any of these turns a test red.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { cmd, denied, gatePassed, guards, judge, load, names, session, warned, workflowNamed, write, clean, type Result } from './workflow-gates.test-helpers.ts'

const resolved = load(['skills/meaningfy-release/assets/workflows/release.workflow.json'])
const MERGE = 'gh pr merge 5 --squash'
const PUBLISH = 'gh release create v1.0.0'
const cut = () => session(resolved, cmd('git switch -c release/1.0.0', 2))

test('the release file resolves, and its gates guard what T-2 lists', () => {
  assert.equal(workflowNamed(resolved, 'release').phases.length, 6)
  assert.deepEqual(guards(cut()), { ship: ['validated'], merge: ['approved', 'validated'], publish: ['validated'], archive: [] })
})

test('the triggers cut, bumped, merged, published and back guard nothing', () => {
  const all = Object.values(guards(cut())).flat()
  for (const g of ['cut', 'bumped', 'merged', 'published', 'back']) assert.ok(!all.includes(g), g)
})

for (const validated of ['fail', 'stale', 'missing'] as Result[]) {
  test(`merge and publish are denied when validated is ${validated}; the denial names it`, () => {
    const s = cut()
    const m = judge(s, MERGE, { gates: { validated, approved: 'pass' } })
    assert.ok(denied(m), 'merge')
    assert.match(names(m), /validated/)
    const p = judge(s, PUBLISH, { gates: { validated } })
    assert.ok(denied(p), 'publish')
    assert.match(names(p), /validated/)
  })
}

for (const approved of ['fail', 'missing'] as Result[]) {
  test(`merge is denied when the PR is not approved (${approved}), though validated passed`, () => {
    const m = judge(cut(), MERGE, { gates: { validated: 'pass', approved } })
    assert.ok(denied(m))
    assert.match(names(m), /approved/)
    assert.doesNotMatch(names(m), /validated/)
  })
}

test('merge and publish go through once the gates pass', () => {
  const s = cut()
  assert.ok(clean(judge(s, MERGE, { gates: { validated: 'pass', approved: 'pass' } })))
  assert.ok(clean(judge(s, PUBLISH, { gates: { validated: 'pass' } })))
})

test('ship (gh pr ready) in this building workflow is warned on a failed validate and clean after the pass (DD-32)', () => {
  const s = cut()
  assert.ok(warned(judge(s, 'gh pr ready 5', { gates: { validated: 'fail' } })))
  assert.ok(clean(judge(s, 'gh pr ready 5', { gates: { validated: 'pass' } })))
  assert.ok(clean(judge(s, 'git push origin release/1.0.0', { gates: { validated: 'fail' } })), 'a feature or release branch push is not a ship')
})

test('the phase walks branch, bump, validate, merge, publish, back-merge', () => {
  let s = cut()
  assert.equal(s.phase, 'bump', 'the cut command passes cut and enters bump')
  s = session(resolved, cmd('git switch -c release/1.0.0', 2), write('CHANGELOG.md', 3))
  assert.equal(s.phase, 'validate')
  s = session(resolved, cmd('git switch -c release/1.0.0', 2), write('CHANGELOG.md', 3), gatePassed('release', 'validated', 4))
  assert.equal(s.phase, 'merge')
  s = session(resolved, cmd('git switch -c release/1.0.0', 2), write('CHANGELOG.md', 3), gatePassed('release', 'validated', 4), cmd(MERGE, 5))
  assert.equal(s.phase, 'publish')
  s = session(resolved, cmd('git switch -c release/1.0.0', 2), write('CHANGELOG.md', 3), gatePassed('release', 'validated', 4), cmd(MERGE, 5), cmd(PUBLISH, 6))
  assert.equal(s.phase, 'back-merge')
})

test('a typed make validate passes nothing: validated is a check gate (DEC-7)', () => {
  const s = session(resolved, cmd('git switch -c release/1.0.0', 2), write('CHANGELOG.md', 3), cmd('make validate', 4))
  assert.equal(s.phase, 'validate')
  assert.equal(s.gates.validated, undefined)
})

test('PIN: approved is inline and never stored, so leaving merge warns that it never passed', () => {
  const s = session(resolved, cmd('git switch -c release/1.0.0', 2), write('CHANGELOG.md', 3), gatePassed('release', 'validated', 4), cmd(MERGE, 5))
  assert.ok(s.warnings.some(w => w.key === 'process:gate:merge:approved'))
})
