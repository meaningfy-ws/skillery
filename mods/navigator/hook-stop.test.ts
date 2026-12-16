// Task 3.6 (D-10): the `Stop` event through `main`, in-process over a real temporary repository, a hand-made transcript and
// result files of the real shape. How it succeeds: the lead in strict mode, with a check of the current phase whose latest result
// failed after the person's last prompt, is blocked once, with the gate and its exit; the person's last prompt is the one of the
// acts log, so losing the cache changes nothing. How it fails: a block for a subagent, for `stop_hook_active`, in loose mode, with
// no workflow, for a failure older than the prompt, or for a pass; a throw that escapes as a deny.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const made: string[] = []
after(() => { for (const d of made) rmSync(d, { recursive: true, force: true }) }) // a test run leaves no folder in /tmp
const scratch = (prefix: string) => { const d = mkdtempSync(join(tmpdir(), prefix)); made.push(d); return d }
import { main, type Options } from './hook.ts'
import { storeOf } from './hook-io.ts'

const SID = '00000000-0000-4000-8000-0000000000cc'
const T0 = Date.parse('2026-12-13T10:00:00.000Z')
const PROMPT = T0 + 60_000

const sh = (cwd: string, ...args: string[]) => execFileSync('git', args, { cwd, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_SYSTEM: '/dev/null' } }).trim()
const put = (path: string, text: string) => { mkdirSync(join(path, '..'), { recursive: true }); writeFileSync(path, text) }

const workflow = (gates: Record<string, object>) => JSON.stringify({ name: 'ops', title: 'Ops', owner: 'x', stage: 'operating', activate: { openChange: true },
  phases: [{ id: 'p', owner: 'x', expect: [], gates: Object.keys(gates), enter: {} }], gates })

function repo(gates: Record<string, object> | null = { g: { kind: 'check', run: 'make g' } }, mode: string = 'strict') { // D-39: loose is the default, so the fixture says strict
  const dir = scratch('nav-stop-')
  const root = join(dir, 'repo')
  mkdirSync(root)
  sh(root, 'init', '-q', '-b', 'main')
  sh(root, 'config', 'user.email', 't@t')
  sh(root, 'config', 'user.name', 't')
  put(join(root, 'README.md'), 'x')
  if (gates) put(join(root, 'docs/navigator/ops.workflow.json'), mode ? workflow(gates).replace('"stage"', `"mode":"${mode}","stage"`) : workflow(gates))
  put(join(root, 'openspec/changes/c/proposal.md'), '# c\n\nAppetite: SMALL\n')
  sh(root, 'add', '.')
  sh(root, 'commit', '-q', '-m', 'init')
  sh(root, 'checkout', '-q', '-b', 'feature/c')
  const plugin = join(dir, 'plugin')
  mkdirSync(plugin)
  const transcript = join(dir, 'session', `${SID}.jsonl`)
  put(transcript, `${JSON.stringify({ type: 'user', uuid: '00000000-0000-4000-8000-000000000001', parentUuid: null, timestamp: new Date(T0).toISOString(),
    sessionId: SID, isSidechain: false, entrypoint: 'cli', message: { role: 'user', content: 'go' } })}\n`)
  return { dir, root, plugin, transcript, store: storeOf(join(root, '.git')), now: PROMPT }
}
type Repo = ReturnType<typeof repo>

const opts = (r: Repo, now: number): Options => ({ pluginRoot: r.plugin, env: {}, now: () => now })
const run = (r: Repo, raw: object, now = r.now + 120_000) => main({ session_id: SID, transcript_path: r.transcript, cwd: r.root, ...raw }, opts(r, now)) as Promise<Record<string, any>>
const prompt = (r: Repo, now = PROMPT) => run(r, { hook_event_name: 'UserPromptSubmit', prompt: 'fix it' }, now)
const stop = (r: Repo, extra: object = {}) => run(r, { hook_event_name: 'Stop', stop_hook_active: false, ...extra })
/** A stored result of gate `g`; `tree` names the file (a result per tree), `at` is the time the runner wrote it. */
const result = (r: Repo, tree: string, exit: number | null, at: number, more: object = {}, gate = 'g') =>
  put(join(r.store, 'results', 'ops', gate, `${tree}.json`), JSON.stringify({ workflow: 'ops', gate, key: tree, run: 'make g', exit, at: new Date(at).toISOString(), ...more }))
const TREE = 'a'.repeat(40)
const OTHER = 'b'.repeat(40)

test('a check that failed after the last prompt blocks the lead once, with the gate and its exit; stop_hook_active lets it end', async () => {
  const r = repo()
  await prompt(r)
  result(r, TREE, 2, PROMPT + 30_000)
  const out = await stop(r)
  assert.equal(out['decision'], 'block')
  assert.match(out['reason'], /ops\/g failed \(exit 2\)/)
  assert.deepEqual(await stop(r, { stop_hook_active: true }), {})
})

test('a timeout is named; a pass after the failure, a failure before the prompt and no result allow the stop', async () => {
  const r = repo()
  await prompt(r)
  assert.deepEqual(await stop(r), {}) // no result
  result(r, TREE, null, PROMPT + 10_000, { reason: 'timeout' })
  assert.match((await stop(r))['reason'], /ops\/g failed \(timeout\)/)
  result(r, OTHER, 0, PROMPT + 20_000) // the latest result passed, at another tree
  assert.deepEqual(await stop(r), {})
  const old = repo()
  result(old, TREE, 2, PROMPT - 10_000)
  await prompt(old)
  assert.deepEqual(await stop(old), {}) // the failure is older than the person's last prompt
})

test('a new prompt lifts the block; a later failure blocks again', async () => {
  const r = repo()
  await prompt(r)
  result(r, TREE, 2, PROMPT + 30_000)
  assert.equal((await stop(r))['decision'], 'block')
  await prompt(r, PROMPT + 60_000)
  assert.deepEqual(await stop(r), {})
  result(r, OTHER, 1, PROMPT + 90_000)
  assert.match((await stop(r))['reason'], /exit 1/)
})

test('the boundary is the last prompt of the acts log: with the cache gone the answer is the same, before and after a new prompt', async () => {
  const r = repo()
  await prompt(r)
  result(r, TREE, 2, PROMPT + 30_000)
  const cached = await stop(r)
  assert.equal(cached['decision'], 'block')
  rmSync(join(r.store, 'sessions'), { recursive: true, force: true })
  assert.deepEqual(await stop(r), cached)
  await prompt(r, PROMPT + 60_000)
  rmSync(join(r.store, 'sessions'), { recursive: true, force: true })
  assert.deepEqual(await stop(r), {})
})

test('a subagent is never blocked: an agent_id, and the SubagentStop event', async () => {
  const r = repo()
  await prompt(r)
  result(r, TREE, 2, PROMPT + 30_000)
  assert.deepEqual(await stop(r, { agent_id: 'a1', agent_type: 'reviewer' }), {})
  assert.deepEqual(await run(r, { hook_event_name: 'SubagentStop', stop_hook_active: false, agent_id: 'a1' }), {})
})

test('loose (the repository file or the session) and no workflow allow the stop', async () => {
  const loose = repo({ g: { kind: 'check', run: 'make g' } }, 'loose')
  await prompt(loose)
  result(loose, TREE, 2, PROMPT + 30_000)
  assert.deepEqual(await stop(loose), {})
  const session = repo()
  await prompt(session)
  await run(session, { hook_event_name: 'UserPromptSubmit', prompt: 'navigator: loose' }, PROMPT + 1_000)
  result(session, TREE, 2, PROMPT + 30_000)
  assert.deepEqual(await stop(session), {})
  const none = repo(null)
  await prompt(none)
  result(none, TREE, 2, PROMPT + 30_000)
  assert.deepEqual(await stop(none), {})
})

test('only the check gates of the current phase count: a file gate and a check of no phase never block', async () => {
  const r = repo({ f: { kind: 'file', glob: 'nothing/**' }, g: { kind: 'check', run: 'make g' } })
  await prompt(r)
  result(r, TREE, 2, PROMPT + 30_000, {}, 'f')
  assert.deepEqual(await stop(r), {}) // a file gate has no stored result; the stray one is ignored
  result(r, TREE, 2, PROMPT + 30_000, {}, 'x') // a gate the phase does not list
  assert.deepEqual(await stop(r), {})
})

test('a missing transcript or a folder outside a repository ends as allow, and Stop writes no denial', async () => {
  const r = repo()
  await prompt(r)
  result(r, TREE, 2, PROMPT + 30_000)
  assert.deepEqual(await stop(r, { transcript_path: join(r.dir, 'nope.jsonl') }), {})
  assert.deepEqual(await stop(r, { cwd: tmpdir() }), {})
})
