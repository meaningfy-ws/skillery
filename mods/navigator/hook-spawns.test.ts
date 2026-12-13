// DD-42 R3-1, R3-2: a spawn is one spawn by its tool_use id, whether the transcript holds its call, the hook's ledger does, or both.
// Through `main`, in-process, over a real temporary repository with a review set. How it succeeds: the spawn the transcript already
// holds is not counted twice; parallel spawns the transcript does not hold yet see one another through the ledger; a denied spawn
// leaves no entry; the lead's Stop ends the turn's ledger. How it fails: a second allowed reviewer denied, or N parallel spawns
// against an allowance of fewer all passing.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { appendFileSync, mkdirSync, mkdtempSync, readdirSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { main, type Options } from './hook.ts'
import { storeOf } from './hook-io.ts'

const SID = '00000000-0000-4000-8000-0000000000ee'
const T0 = Date.parse('2026-12-13T10:00:00.000Z')
const NOW = T0 + 60_000

const sh = (cwd: string, ...args: string[]) => execFileSync('git', args, { cwd, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_SYSTEM: '/dev/null' } }).trim()
const put = (path: string, text: string) => { mkdirSync(join(path, '..'), { recursive: true }); writeFileSync(path, text) }

const review = (reviewers: number) => ({ challenge: 'c', reviewers, ux: null, check: 'k', checker: false, tester: null })
const workflow = (reviewers: number) => JSON.stringify({ name: 'ops', title: 'Ops', owner: 'x', stage: 'operating', activate: { openChange: true },
  phases: [{ id: 'p', owner: 'x', expect: [], gates: [], enter: {} }], gates: {},
  reviews: { MEDIUM: review(reviewers) }, roles: { reviewer: { agents: ['code-reviewer'] } } })

function repo(reviewers: number) {
  const dir = mkdtempSync(join(tmpdir(), 'nav-spawn-'))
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
