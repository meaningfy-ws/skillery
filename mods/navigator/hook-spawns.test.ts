// DD-42 R3-1, R3-2: a spawn is one spawn by its tool_use id, whether the transcript holds its call, the hook's ledger does, or both.
// Through `main`, in-process, over a real temporary repository with a review set. How it succeeds: the spawn the transcript already
// holds is not counted twice; parallel spawns the transcript does not hold yet see one another through the ledger; a denied spawn
// leaves no entry; the lead's Stop ends the turn's ledger. How it fails: a second allowed reviewer denied, or N parallel spawns
// against an allowance of fewer all passing.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { appendFileSync, copyFileSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const made: string[] = []
after(() => { for (const d of made) rmSync(d, { recursive: true, force: true }) }) // a test run leaves no folder in /tmp
const scratch = (prefix: string) => { const d = mkdtempSync(join(tmpdir(), prefix)); made.push(d); return d }
import { main, type Options } from './hook.ts'
import { storeOf } from './hook-io.ts'

const SID = '00000000-0000-4000-8000-0000000000ee'
const T0 = Date.parse('2026-12-13T10:00:00.000Z')
const NOW = T0 + 60_000

const sh = (cwd: string, ...args: string[]) => execFileSync('git', args, { cwd, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_SYSTEM: '/dev/null' } }).trim()
const put = (path: string, text: string) => { mkdirSync(join(path, '..'), { recursive: true }); writeFileSync(path, text) }

const review = (reviewers: number) => ({ challenge: 'c', reviewers, ux: null, check: 'k', checker: false, tester: null })
const workflow = (reviewers: number) => JSON.stringify({ name: 'ops', title: 'Ops', owner: 'x', stage: 'operating', mode: 'strict', activate: { openChange: true },
  phases: [{ id: 'p', owner: 'x', expect: [], gates: [], enter: {} }], gates: {},
  reviews: { MEDIUM: review(reviewers) }, roles: { reviewer: { agents: ['code-reviewer'] } } })

function repo(reviewers: number) {
  const dir = scratch('nav-spawn-')
  const root = join(dir, 'repo')
  mkdirSync(root)
  sh(root, 'init', '-q', '-b', 'main')
  sh(root, 'config', 'user.email', 't@t')
  sh(root, 'config', 'user.name', 't')
  put(join(root, 'README.md'), 'x')
  put(join(root, 'docs/navigator/ops.workflow.json'), workflow(reviewers))
  put(join(root, 'openspec/changes/c/proposal.md'), '# c\n\n## Appetite\n\nMEDIUM\n')
  sh(root, 'add', '.')
  sh(root, 'commit', '-q', '-m', 'init')
  sh(root, 'checkout', '-q', '-b', 'feature/c')
  const plugin = join(dir, 'plugin')
  mkdirSync(plugin)
  const transcript = join(dir, 'session', `${SID}.jsonl`)
  let n = 0
  const line = (type: string, sec: number, message: unknown) => `${JSON.stringify({ type, uuid: `00000000-0000-4000-8000-${String(++n).padStart(12, '0')}`,
    parentUuid: null, timestamp: new Date(T0 + sec * 1000).toISOString(), sessionId: SID, isSidechain: false, entrypoint: 'cli', message })}\n`
  put(transcript, line('user', 0, { role: 'user', content: 'review' }))
  return { root, plugin, transcript, line, store: storeOf(join(root, '.git')) }
}
type Repo = ReturnType<typeof repo>

const opts = (r: Repo): Options => ({ pluginRoot: r.plugin, env: {}, now: () => NOW })
const use = (id: string) => ({ type: 'tool_use', id, name: 'Agent', input: { subagent_type: 'code-reviewer', description: 'review', prompt: 'p' } })
const spawn = (r: Repo, id: string) => main({ hook_event_name: 'PreToolUse', session_id: SID, transcript_path: r.transcript, cwd: r.root, tool_name: 'Agent',
  tool_input: use(id).input, tool_use_id: id }, opts(r)) as Promise<Record<string, any>>
const stop = (r: Repo) => main({ hook_event_name: 'Stop', stop_hook_active: false, session_id: SID, transcript_path: r.transcript, cwd: r.root }, opts(r))
const decision = (o: Record<string, any>) => o['hookSpecificOutput']?.permissionDecision
const ledger = (r: Repo) => { try { return readdirSync(join(r.store, 'spawns', SID)).sort() } catch { return [] } }

test('R3-1: the spawn the transcript already holds is counted once, so the second allowed reviewer is allowed', async () => {
  const r = repo(2)
  appendFileSync(r.transcript, r.line('assistant', 5, { role: 'assistant', model: 'm', content: [use('toolu_1')] }))
  appendFileSync(r.transcript, r.line('assistant', 6, { role: 'assistant', model: 'm', content: [use('toolu_2')] }))
  assert.equal(decision(await spawn(r, 'toolu_2')), undefined)
})

test('R3-2: parallel spawns the transcript does not hold yet see one another; the second against an allowance of 1 is denied', async () => {
  const r = repo(1)
  assert.equal(decision(await spawn(r, 'toolu_1')), undefined)
  assert.equal(decision(await spawn(r, 'toolu_2')), 'deny')
})

test('a denied spawn leaves no ledger entry, so it does not consume the allowance', async () => {
  const r = repo(2)
  assert.equal(decision(await spawn(r, 'toolu_1')), undefined)
  assert.equal(decision(await spawn(r, 'toolu_2')), undefined)
  assert.equal(decision(await spawn(r, 'toolu_3')), 'deny')
  assert.deepEqual(ledger(r), ['toolu_1', 'toolu_2'])
  assert.equal(decision(await spawn(r, 'toolu_4')), 'deny', 'still two allowed, not three')
  assert.deepEqual(ledger(r), ['toolu_1', 'toolu_2'])
})

test('the lead\'s Stop ends the turn: the next turn spawns afresh', async () => {
  const r = repo(1)
  assert.equal(decision(await spawn(r, 'toolu_1')), undefined)
  assert.equal(decision(await spawn(r, 'toolu_2')), 'deny')
  await stop(r)
  assert.deepEqual(ledger(r), [])
  assert.equal(decision(await spawn(r, 'toolu_3')), undefined)
})

// Task 1.10: the role rules through the real hook entry, with no active workflow (D-1, D-2, D-5). How it succeeds: a spawn with no
// model is warned, a builder's kill by pattern is denied, the lead's runs, loose mode warns instead, and the notes of a broken
// inventory reach the model on a deny and on an allow. How it fails: a role text dropped, or a rule that denies the lead.

const INVENTORY = join(import.meta.dirname, '..', '..', 'skills', 'guardrails', 'assets', 'role-inventory.json')

/** A repository with no workflow and a plugin root whose `data/role-inventory.json` is the shipped file, or `broken` text. */
function bare(broken?: string) {
  const dir = scratch('nav-role-')
  const root = join(dir, 'repo')
  mkdirSync(root)
  sh(root, 'init', '-q', '-b', 'main')
  sh(root, 'config', 'user.email', 't@t')
  sh(root, 'config', 'user.name', 't')
  put(join(root, 'README.md'), 'x')
  // D-39: with no file the repository is loose; a file that names strict and never activates keeps "no active workflow" strict
  put(join(root, 'docs/navigator/idle.workflow.json'), JSON.stringify({ name: 'idle', title: 'Idle', owner: 'x', mode: 'strict',
    activate: { skills: ['never-loaded'] }, phases: [{ id: 'p', owner: 'x', expect: [], enter: {} }] }))
  sh(root, 'add', '.')
  sh(root, 'commit', '-q', '-m', 'init')
  const plugin = join(dir, 'plugin')
  mkdirSync(join(plugin, 'data'), { recursive: true })
  if (broken === undefined) copyFileSync(INVENTORY, join(plugin, 'data', 'role-inventory.json'))
  else writeFileSync(join(plugin, 'data', 'role-inventory.json'), broken)
  const transcript = join(dir, 'session', `${SID}.jsonl`)
  put(transcript, `${JSON.stringify({ type: 'user', uuid: '00000000-0000-4000-8000-000000000001', parentUuid: null, timestamp: new Date(T0).toISOString(),
    sessionId: SID, isSidechain: false, entrypoint: 'cli', message: { role: 'user', content: 'go' } })}\n`)
  return { root, plugin, transcript }
}
type Bare = ReturnType<typeof bare>

const call = (r: Bare, tool: string, input: Record<string, unknown>, who: Record<string, string> = {}) => main({ hook_event_name: 'PreToolUse', session_id: SID,
  transcript_path: r.transcript, cwd: r.root, tool_name: tool, tool_input: input, tool_use_id: `toolu_${tool}`, ...who },
  { pluginRoot: r.plugin, env: {}, now: () => NOW }) as Promise<Record<string, any>>
const builder = { agent_id: 'agent-b1', agent_type: 'implementer' }
const context = (o: Record<string, any>): string => o['hookSpecificOutput']?.additionalContext ?? ''
const reason = (o: Record<string, any>): string => o['hookSpecificOutput']?.permissionDecisionReason ?? ''

const THRESHOLDS = join(import.meta.dirname, '..', '..', 'skills', 'guardrails', 'assets', 'session-thresholds.json')

/** `bare`, with the shipped model ranking unless `ranking` is false, and a last assistant entry of `caller` unless it is null. */
function called(caller: string | null, ranking = true) {
  const r = bare()
  if (ranking) copyFileSync(THRESHOLDS, join(r.plugin, 'data', 'session-thresholds.json'))
  if (caller) appendFileSync(r.transcript, `${JSON.stringify({ type: 'assistant', uuid: '00000000-0000-4000-8000-000000000002', parentUuid: null,
    timestamp: new Date(T0 + 1000).toISOString(), sessionId: SID, isSidechain: false, entrypoint: 'cli', message: { role: 'assistant', model: caller, content: [] } })}\n`)
  return r
}
const GENERAL = { subagent_type: 'general-purpose', description: 'd', prompt: 'p' }

test('a spawn of general-purpose with no model is refused, and so is a fork without a reason', async () => {
  for (const type of ['general-purpose', 'fork']) {
    const out = await call(called('claude-sonnet-5-6'), 'Agent', { subagent_type: type, description: 'd', prompt: 'p' })
    assert.equal(decision(out), 'deny', type)
    assert.match(reason(out), /\[role-rule: spawn-model\]/)
  }
  assert.equal(decision(await call(called('claude-sonnet-5-6'), 'Agent', { ...GENERAL, model: 'sonnet' })), undefined)
})

// A caller always has one way that is accepted: an explicit model is refused when the caller's cannot be ranked (DD-32), so none must run.
for (const [name, r] of [['the thresholds file is missing', () => called('claude-sonnet-5-6', false)], ['no assistant entry is written yet', () => called(null)],
  ['the last assistant entry is synthetic', () => called('<synthetic>')]] as const) {
  test(`${name}: general-purpose is refused with a model, told to pass none, and runs without one`, async () => {
    for (const model of ['sonnet', 'inherit']) {
      const refused = await call(r(), 'Agent', { ...GENERAL, model })
      assert.equal(decision(refused), 'deny', model)
      assert.match(reason(refused), /Spawn it without a model/)
      assert.doesNotMatch(reason(refused), /Pass a model/)
    }
    const out = await call(r(), 'Agent', GENERAL)
    assert.equal(decision(out), undefined)
    assert.match(context(out), /runs on the caller's model.*\[role-rule: spawn-model\]/)
    assert.equal(decision(await call(r(), 'Agent', { ...GENERAL, subagent_type: 'fork' })), 'deny', 'a fork still needs its reason')
  })
}

test('a catalogue agent with no model, and a fork with a reason, run', async () => {
  for (const input of [{ subagent_type: 'meaningfy-building:implementer', prompt: 'p' }, { subagent_type: 'fork', prompt: 'p\nfork-reason: the plan' }]) {
    const out = await call(bare(), 'Agent', { description: 'd', ...input })
    assert.equal(decision(out), undefined, input.subagent_type)
    assert.doesNotMatch(context(out), /spawn-model/)
  }
})

test('a builder\'s pkill -f is denied', async () => {
  const out = await call(bare(), 'Bash', { command: 'pkill -f vite' }, builder)
  assert.equal(decision(out), 'deny')
  assert.match(reason(out), /\[role-rule: kill-by-pattern\]/)
})

test('the lead\'s pkill -f runs', async () => {
  const out = await call(bare(), 'Bash', { command: 'pkill -f vite' })
  assert.equal(decision(out), undefined)
  assert.doesNotMatch(context(out), /kill-by-pattern/)
})

test('in loose mode the builder\'s pkill -f is a warning', async () => {
  const r = bare()
  await main({ hook_event_name: 'UserPromptSubmit', session_id: SID, transcript_path: r.transcript, cwd: r.root, prompt: 'navigator: loose' },
    { pluginRoot: r.plugin, env: {}, now: () => NOW })
  const out = await call(r, 'Bash', { command: 'pkill -f vite' }, builder)
  assert.equal(decision(out), undefined)
  assert.match(context(out), /\[role-rule: kill-by-pattern\]/)
})

test('a broken inventory\'s note reaches the model on a deny', async () => {
  const out = await call(bare('{not json'), 'Bash', { command: 'pkill -f vite' }, builder)
  assert.equal(decision(out), 'deny')
  assert.match(reason(out), /\[role-rule: kill-by-pattern\]/)
  assert.match(reason(out), /\[role-rule: inventory\]/)
})

test('a broken inventory\'s note reaches the model on an allow', async () => {
  const out = await call(bare('{not json'), 'Bash', { command: 'ls' })
  assert.equal(decision(out), undefined)
  assert.match(context(out), /\[role-rule: inventory\]/)
})
