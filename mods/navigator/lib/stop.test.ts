// Task 3.6, the pure part of D-10: which failed checks of the current phase stop the lead's turn from ending. Success: a check
// whose latest result failed after the person's last prompt is named, with its exit; failure of the rule: a block for a pass, an
// older failure, a gate that is not a check, a loose session, or no workflow. The prompt time is the state's, kept by UserPrompted.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EMPTY, reduce, type NavState } from './state.ts'
import { latestOf, stopReason, type Latest } from './stop.ts'

const wf = (gates: Record<string, unknown>, phaseGates: string[]) => ({ name: 'ops', title: 'Ops', owner: 'x', activate: {},
  phases: [{ id: 'p', owner: 'x', expect: [], gates: phaseGates, enter: {} }], gates })
const at = (workflow: unknown, extra: Partial<NavState> = {}): NavState =>
  ({ ...EMPTY, mode: { repo: 'strict', session: null }, workflows: [workflow], workflow: 'ops', phase: 'p', lastPromptAt: 100, ...extra }) // D-39: strict is stated as unknown as NavState
const CHECK = { kind: 'check', run: 'make g' }
const failed = (when: number, detail = 'exit 2'): Latest => ({ at: when, failed: detail })

test('UserPrompted keeps the time of the last prompt in the state, with or without a workflow', () => {
  const s1 = reduce(EMPTY, { kind: 'UserPrompted', id: 'a', at: 5 })
  assert.equal(s1.lastPromptAt, 5)
  assert.equal(reduce(s1, { kind: 'UserPrompted', id: 'b', at: 9, declined: true }).lastPromptAt, 9)
  assert.equal(EMPTY.lastPromptAt, 0)
})

test('a check of the phase that failed after the last prompt is named with its exit; several are all named', () => {
  const s = at(wf({ g: CHECK, h: CHECK }, ['g', 'h']))
  assert.match(stopReason(s, { g: failed(101) })!, /^navigator \(strict, stop\): ops\/g failed \(exit 2\) after the person's last prompt/)
  const both = stopReason(s, { g: failed(101), h: failed(150, 'timeout') })!
  assert.match(both, /ops\/g failed \(exit 2\)/)
  assert.match(both, /ops\/h failed \(timeout\)/)
})

test('the block text names the gate and its exit and never a way out of strict mode', () => {
  const text = stopReason(at(wf({ g: CHECK }, ['g'])), { g: failed(101) })!
  assert.doesNotMatch(text, /loose|accept|NAVIGATOR_DISABLE/i)
})

test('allowed: a pass, no result, a failure at or before the last prompt, a gate outside the phase, not a check, an inline check', () => {
  const s = at(wf({ g: CHECK, f: { kind: 'file', glob: 'x' }, i: { kind: 'check', run: 'x', inline: true }, o: CHECK }, ['g', 'f', 'i']))
  assert.equal(stopReason(s, { g: { at: 101, failed: null } }), null)
  assert.equal(stopReason(s, { g: null }), null)
  assert.equal(stopReason(s, {}), null)
  assert.equal(stopReason(s, { g: failed(100) }), null)
  assert.equal(stopReason(s, { g: failed(99) }), null)
  assert.equal(stopReason(s, { o: failed(200) }), null)
  assert.equal(stopReason(s, { f: failed(200), i: failed(200) }), null)
})

test('allowed: loose mode, no active workflow, no phase, no known prompt', () => {
  const w = wf({ g: CHECK }, ['g'])
  assert.equal(stopReason(at(w, { lastPromptAt: 0 }), { g: failed(101) }), null)
  assert.equal(stopReason(at(w, { mode: { repo: 'loose', session: null } }), { g: failed(101) }), null)
  assert.equal(stopReason(at(w, { mode: { repo: 'strict', session: 'loose' } }), { g: failed(101) }), null)
  assert.equal(stopReason(at(w, { workflow: null }), { g: failed(101) }), null)
  assert.equal(stopReason(at(w, { phase: null }), { g: failed(101) }), null)
  assert.equal(stopReason(EMPTY, { g: failed(101) }), null)
})

test('latestOf takes the newest record by its time; a pass after a failure is a pass; unusable records are skipped', () => {
  const rec = (exit: number | null, when: string, more: object = {}) => JSON.stringify({ workflow: 'ops', gate: 'g', key: 'k', run: 'make g', exit, at: when, ...more })
  const t = (iso: string) => Date.parse(iso)
  assert.equal(latestOf([]), null)
  assert.equal(latestOf([null, '{not json', '[]', rec(1, 'nonsense'), rec(1, '2026-01-01T00:00:00.000Z', { exit: 'x' })]), null)
  assert.deepEqual(latestOf([rec(2, '2026-01-01T00:00:01.000Z')]), { at: t('2026-01-01T00:00:01.000Z'), failed: 'exit 2' })
  assert.deepEqual(latestOf([rec(2, '2026-01-01T00:00:01.000Z'), rec(0, '2026-01-01T00:00:09.000Z')]), { at: t('2026-01-01T00:00:09.000Z'), failed: null })
  assert.deepEqual(latestOf([rec(0, '2026-01-01T00:00:01.000Z'), rec(3, '2026-01-01T00:00:09.000Z')]), { at: t('2026-01-01T00:00:09.000Z'), failed: 'exit 3' })
  assert.deepEqual(latestOf([rec(null, '2026-01-01T00:00:05.000Z', { reason: 'timeout' })]), { at: t('2026-01-01T00:00:05.000Z'), failed: 'timeout' })
  assert.deepEqual(latestOf([rec(0, '2026-01-01T00:00:05.000Z', { reason: 'tree changed' })]), { at: t('2026-01-01T00:00:05.000Z'), failed: 'tree changed' })
})
