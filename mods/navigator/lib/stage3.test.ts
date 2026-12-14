import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EMPTY, type NavState } from './state.ts'
import { lineText, orderedWarnings, tierOf } from './view.ts'

const w = (key: string, message = key) => ({ key, message, remedy: null, owner: 'x' })
const root = { path: '/home/lps/work/r', common: '/home/lps/work/r/.git', branch: 'feature/c' }

test('TC-13 tierOf ranks the keys in five tiers; an unknown prefix is 3', () => {
  const keys = ['process:gate:x', 'process:external:y', 'plan:outside:z', 'process:overspawn', 'hygiene:context', 'hygiene:unused:main:s', 'foo:bar']
  assert.deepEqual(keys.map(tierOf), [1, 1, 2, 3, 4, 5, 3])
  assert.deepEqual(['workflow:error:a', 'process:missing:a', 'process:elsewhere:a', 'process:inline', 'process:model',
    'process:second-check'].map(tierOf), [1, 1, 1, 3, 3, 3])
})

test('warnings are ordered by tier, newest first within a tier', () => {
  const s: NavState = { ...EMPTY, warnings: [w('hygiene:a'), w('plan:old'), w('process:gate:1'), w('plan:new'), w('process:gate:2')] }
  assert.deepEqual(orderedWarnings(s).map(x => x.key), ['process:gate:2', 'process:gate:1', 'plan:new', 'plan:old', 'hygiene:a'])
})

test('the line: no change for the branch, no repository, strict kept', () => {
  const strict = { ...EMPTY, mode: { repo: 'strict' as const, session: null } } // loose is the default (D-39)
  assert.equal(lineText({ ...EMPTY, root }), 'navigator · no change for branch feature/c')
  assert.equal(lineText(EMPTY), 'navigator · no repository')
  assert.equal(lineText({ ...strict, root }), 'navigator · no change for branch feature/c · ● strict')
  assert.equal(lineText(strict), 'navigator · no repository · ● strict')
})
