// Task 4.2 (plan-tables T-2): the devops workflow file. Its one guard is a consent card (DD-32: operating stage):
// `terraform apply` is denied with no answered card and after the one answer is used up; one run after the answer, a plan
// and a mention of the words are allowed. dry-run is a trigger and guards nothing.
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { consentAction, decide } from './guard.ts'
import { cmd, denied, factsOf, guards, load, session, skill, id } from './workflow-gates.test-helpers.ts'
import type { NavState } from './state.ts'
import { reduce } from './state.ts'

const resolved = load(['skills/infrastructure-operations/assets/workflows/devops.workflow.json'])
const open = () => session(resolved, skill('infrastructure-operations', 2))
const card = (s: NavState) => reduce(s, { kind: 'AnswerShown', id: id(), text: 'DECIDE: apply the plan?', at: 3 })
const answered = (s: NavState) => reduce(card(s), { kind: 'UserPrompted', id: id(), at: 4 })
const ask = (s: NavState, command: string) => {
  const a = consentAction({ tool: 'Bash', input: { command } })
  return a ? decide(s, a, factsOf(s)) : { allow: true as const }
}

test('devops is an operating workflow; only the consent card guards, and it guards no ship, merge, publish or archive', () => {
  assert.equal(open().workflow, 'devops')
  assert.deepEqual(guards(open()), { ship: [], merge: [], publish: [], archive: [] })
})

test('terraform apply with no answered card is denied', () => {
  assert.ok(denied(ask(open(), 'terraform apply -auto-approve')))
  assert.ok(denied(ask(card(open()), 'terraform apply')), 'a card shown but not answered')
})

test('one run after the answer is allowed; a second run on the same answer is denied', () => {
  const s = answered(open())
  assert.deepEqual(ask(s, 'terraform apply'), { allow: true })
  const after = reduce(s, { kind: 'ToolRan', id: id(), command: 'terraform apply', ok: true, at: 5 })
  assert.ok(denied(ask(after, 'terraform apply')), 'the answer is used up')
})

test('terraform plan, a grep for the words and an echo are allowed with no card', () => {
  for (const c of ['terraform plan', 'grep "terraform apply" notes.md', 'echo terraform apply']) assert.deepEqual(ask(open(), c), { allow: true }, c)
})

test('a typed terraform plan is the dry-run trigger and leaves the consent unanswered', () => {
  const s = reduce(open(), { kind: 'ToolRan', id: id(), command: 'terraform plan', ok: true, at: 3 })
  assert.equal(s.gates['dry-run']?.state, 'ok')
  assert.ok(denied(ask(s, 'terraform apply')))
})
