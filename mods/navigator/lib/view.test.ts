import { test } from 'node:test'
import assert from 'node:assert/strict'
import { groupDone } from './change.ts'
import { EMPTY, type NavState } from './state.ts'
import { lineText } from './view.ts'

// These cases are about the line, not the mode: they start from a loose state (loose is the default, D-39), so
// the line carries no mode and the mode cases below say theirs. The line is the progress report's (D-12); the
// status line and the band are gone (D-13).
const LOOSE: NavState = { ...EMPTY, mode: { repo: 'loose', session: null } }

const apply: NavState = {
  ...LOOSE,
  change: { id: 'navigator', appetite: 'VERY LARGE', done: 12, total: 40, groups: [], planHash: '', hasDesign: true, hasTasks: true, archived: false },
  openChanges: 1,
  phase: 'apply',
}

const staged: NavState = { ...apply, change: { ...apply.change!, done: 9, total: 41, groups: [
  { title: '1. Stage 1 — See it', done: 9, total: 12 }, { title: '2. Stage 2 — Follow the workflow', done: 0, total: 12 },
  { title: '3. Stage 3 — Stay on plan and lean', done: 0, total: 13 }, { title: '4. Close', done: 0, total: 4 }] } }

test('TC-01 the line names change, appetite, the stage with its phase and progress, and the whole (DD-35)', () => {
  assert.equal(lineText(staged), 'navigator · VERY LARGE · Stage 1 — See it apply 9/12 · 9/41')
  assert.equal(lineText(apply), 'navigator · VERY LARGE · apply 12/40') // a tasks.md with no ## groups
})

test('the line before the phase and appetite are known: nothing unknown is shown', () => {
  const s = { ...staged, phase: null, openChanges: 4, change: { ...staged.change!, appetite: null } }
  assert.equal(lineText(s), 'navigator · Stage 1 — See it 9/12 · 9/41 · 3 more open')
})

test('strict shows; loose and strict dropped for the session do not (DD-35)', () => {
  assert.match(lineText({ ...apply, mode: { repo: 'strict', session: null } }), /· ● strict$/)
  assert.ok(!lineText({ ...apply, mode: { repo: 'strict', session: 'loose' } }).includes('strict'))
  assert.ok(!lineText(apply).includes('loose'))
})

test('TC-02 (view) no open change: the line says so', () => {
  assert.equal(lineText(LOOSE), 'navigator · no repository')
  assert.equal(lineText(EMPTY), 'navigator · no repository') // loose by default (D-39)
  assert.equal(lineText({ ...EMPTY, mode: { repo: 'strict', session: null } }), 'navigator · no repository · ● strict')
})

test('the line never exceeds 120 characters', () => {
  const long = { ...apply, change: { ...apply.change!, id: 'x'.repeat(200) } }
  assert.equal(lineText(long).length, 120)
})

// ---------------------------------------------------------------- adversarial (stage 1)
const withId = (id: string): NavState => ({ ...apply, change: { ...apply.change!, id } })

test('the line is exactly 120 characters without an ellipsis, 121 is cut with one', () => {
  const base = lineText(withId('a')).length
  const exact = lineText(withId('a'.repeat(1 + 120 - base)))
  assert.equal(exact.length, 120)
  assert.ok(!exact.includes('…'))
  const over = lineText(withId('a'.repeat(2 + 120 - base)))
  assert.equal(over.length, 120)
  assert.ok(over.endsWith('…'))
})

test('a long line is cut on whole characters: no half of a surrogate pair', () => {
  const text = lineText(withId('😀'.repeat(100)))
  assert.ok(text.isWellFormed(), 'lone surrogate in the line')
  assert.ok([...text].length <= 120)
})

test('a multibyte line under the limit is not cut', () => {
  const text = lineText(withId('é'.repeat(30)))
  assert.ok(!text.includes('…'))
  assert.ok(text.includes('é'.repeat(30)))
})

test('zero tasks: the line says 0/0 and never NaN', () => {
  const s = { ...apply, change: { ...apply.change!, done: 0, total: 0, groups: [] } }
  assert.equal(lineText(s), 'navigator · VERY LARGE · apply 0/0')
})

test('the current stage is the first unfinished one; an empty group is never done', () => {
  const groups = [{ title: 'a', done: 2, total: 2 }, { title: 'b', done: 1, total: 2 }, { title: 'c', done: 0, total: 0 }]
  const s = { ...apply, change: { ...apply.change!, groups } }
  assert.equal(lineText({ ...s, phase: null }), 'navigator · VERY LARGE · b 1/2 · 12/40')
})

test('one open change shows no "+N"; a change with openChanges 0 never shows a negative', () => {
  assert.ok(!lineText({ ...apply, openChanges: 1 }).includes('+'))
  assert.ok(!lineText({ ...apply, openChanges: 0 }).includes('+'))
})

test('a phase with no tasks still prints', () => {
  assert.match(lineText({ ...apply, change: { ...apply.change!, done: 0, total: 0 } }), /apply 0\/0/)
})

test('groupDone: a group is done when it has tasks and all are ticked', () => {
  assert.deepEqual([{ done: 2, total: 2 }, { done: 1, total: 2 }, { done: 0, total: 0 }].map(g => groupDone({ title: 't', ...g })),
    [true, false, false])
})

test('control characters in names never reach the line', () => {
  const s: NavState = { ...apply, change: { ...apply.change!, id: 'evil\u001b]0;x\u0007' } }
  assert.equal(lineText(s), 'evil]0;x · VERY LARGE · apply 12/40')
})
