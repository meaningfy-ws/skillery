// Task 3.7 (D-14): the phase reminder comes from `SessionStart` and `UserPromptSubmit`, and the lead's `Stop` raises `TurnEnded`.
// Through `main`, in-process, over a real temporary repository and a hand-made transcript. How it succeeds: a strict session with a
// stored check gate in its phase gets the gate's runner command as additional context, on both events and beside a verb's answer;
// a lead's Stop that is not held logs one TurnEnded, which a lost cache replays. How it fails: a reminder in loose mode, with no
// workflow or outside a repository; a TurnEnded for a subagent's Stop or for a Stop that 3.6 holds.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { appendFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const made: string[] = []
after(() => { for (const d of made) rmSync(d, { recursive: true, force: true }) }) // a test run leaves no folder in /tmp
const scratch = (prefix: string) => { const d = mkdtempSync(join(tmpdir(), prefix)); made.push(d); return d }
import { main, type Options } from './hook.ts'
import { storeOf } from './hook-io.ts'

const SID = '00000000-0000-4000-8000-0000000000dd'
const T0 = Date.parse('2026-12-13T10:00:00.000Z')
const PROMPT = T0 + 60_000

const sh = (cwd: string, ...args: string[]) => execFileSync('git', args, { cwd, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_SYSTEM: '/dev/null' } }).trim()
const put = (path: string, text: string) => { mkdirSync(join(path, '..'), { recursive: true }); writeFileSync(path, text) }

const GATES = { g: { kind: 'check', run: 'make g' }, live: { kind: 'check', run: 'true', inline: true } }
const workflow = (mode?: string) => JSON.stringify({ name: 'ops', title: 'Ops', owner: 'x', stage: 'operating', ...(mode ? { mode } : {}), activate: { openChange: true },
  phases: [{ id: 'p', owner: 'x', expect: [], gates: Object.keys(GATES), enter: {} }], gates: GATES })

function repo(withWorkflow = true, mode: string = 'strict') { // D-39: loose is the default, so the fixture says strict
  const dir = scratch('nav-rem-')
  const root = join(dir, 'repo')
  mkdirSync(root)
  sh(root, 'init', '-q', '-b', 'main')
  sh(root, 'config', 'user.email', 't@t')
  sh(root, 'config', 'user.name', 't')
  put(join(root, 'README.md'), 'x')
  if (withWorkflow) put(join(root, 'docs/navigator/ops.workflow.json'), workflow(mode))
  put(join(root, 'openspec/changes/c/proposal.md'), '# c\n\nAppetite: SMALL\n')
  sh(root, 'add', '.')
  sh(root, 'commit', '-q', '-m', 'init')
  sh(root, 'checkout', '-q', '-b', 'feature/c')
  const plugin = join(dir, 'plugin')
  mkdirSync(plugin)
  const transcript = join(dir, 'session', `${SID}.jsonl`)
  let n = 0
  const line = (type: string, sec: number, message: unknown) => `${JSON.stringify({ type, uuid: `00000000-0000-4000-8000-${String(++n).padStart(12, '0')}`,
    parentUuid: null, timestamp: new Date(T0 + sec * 1000).toISOString(), sessionId: SID, isSidechain: false, entrypoint: 'cli', message })}\n`
  put(transcript, line('user', 0, { role: 'user', content: 'go' }))
  return { dir, root, plugin, transcript, line, store: storeOf(join(root, '.git')) }
}
type Repo = ReturnType<typeof repo>

const opts = (r: Repo, now: number): Options => ({ pluginRoot: r.plugin, env: {}, now: () => now })
const run = (r: Repo, raw: object, now = PROMPT + 120_000) => main({ session_id: SID, transcript_path: r.transcript, cwd: r.root, ...raw }, opts(r, now)) as Promise<Record<string, any>>
const prompt = (r: Repo, text = 'fix it', now = PROMPT) => run(r, { hook_event_name: 'UserPromptSubmit', prompt: text }, now)
const start = (r: Repo, source = 'startup') => run(r, { hook_event_name: 'SessionStart', source })
const stop = (r: Repo, extra: object = {}, now?: number) => run(r, { hook_event_name: 'Stop', stop_hook_active: false, ...extra }, now)
const acts = (r: Repo) => readFileSync(join(r.store, 'acts', `${SID}.jsonl`), 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l))
const turnEnds = (r: Repo) => acts(r).filter(a => a.signal.kind === 'TurnEnded')
const cacheState = (r: Repo) => JSON.parse(readFileSync(join(r.store, 'sessions', `${SID}.json`), 'utf8')).carry.state
const command = (r: Repo) => `node ${r.plugin}/mods/navigator/gate.mjs ops/g`

test('SessionStart, on every source, and UserPromptSubmit give the reminder with the stored gate\'s runner command, as context only', async () => {
  const r = repo()
  for (const source of ['startup', 'resume', 'clear', 'compact']) {
    const out = await start(r, source)
    assert.equal(out['hookSpecificOutput'].hookEventName, 'SessionStart')
    assert.match(out['hookSpecificOutput'].additionalContext, /^Phase p of Ops /)
    assert.ok(out['hookSpecificOutput'].additionalContext.includes(`Run: ${command(r)}`))
    assert.doesNotMatch(out['hookSpecificOutput'].additionalContext, /gate\.mjs ops\/live/, 'an inline gate has no runner')
    assert.equal(out['systemMessage'], undefined)
  }
  const out = await prompt(r)
  assert.equal(out['hookSpecificOutput'].hookEventName, 'UserPromptSubmit')
  assert.ok(out['hookSpecificOutput'].additionalContext.includes(command(r)))
  assert.equal(out['systemMessage'], undefined)
})

test('a verb prompt keeps its answer and gains the reminder; a notice prompt logs nothing and gets none', async () => {
  const r = repo()
  const out = await prompt(r, 'navigator: strict')
  assert.match(out['hookSpecificOutput'].additionalContext, /^Navigator: this session is now strict\.\nPhase p of Ops /)
  assert.match(out['systemMessage'], /^Navigator: this session is now strict\.$/)
  assert.deepEqual(await prompt(r, '<task-notification>x</task-notification>'), {})
})

test('no reminder in loose mode, with no workflow, or outside a repository', async () => {
  const loose = repo(true, 'loose')
  assert.deepEqual(await start(loose), {})
  assert.deepEqual(await prompt(loose), {})
  const none = repo(false)
  assert.deepEqual(await start(none), {})
  assert.deepEqual(await prompt(none), {})
  assert.deepEqual(await run(none, { hook_event_name: 'SessionStart', source: 'startup', cwd: tmpdir() }), {})
  assert.deepEqual(await run(none, { hook_event_name: 'UserPromptSubmit', prompt: 'hi', cwd: tmpdir() }), {})
})

test('a SessionStart before the transcript exists still gives the reminder (DD-3)', async () => {
  const r = repo()
  rmSync(r.transcript)
  assert.match((await start(r))['hookSpecificOutput'].additionalContext, /^Phase p of Ops /)
})

test('the lead\'s Stop logs one TurnEnded with the transcript\'s usage and the tree\'s state; a subagent\'s, or a held one, logs none', async () => {
  const r = repo()
  appendFileSync(r.transcript, r.line('assistant', 5, { role: 'assistant', model: 'm', content: [{ type: 'text', text: 'hi' }],
    usage: { input_tokens: 10, output_tokens: 5, cache_read_input_tokens: 100, cache_creation_input_tokens: 20 } }))
  await prompt(r)
  assert.deepEqual(await stop(r, { agent_id: 'a1' }), {})
  assert.equal(turnEnds(r).length, 0)
  put(join(r.root, 'dirty.txt'), 'x')
  assert.deepEqual(await stop(r, {}, PROMPT + 5000), {})
  const [t] = turnEnds(r)
  assert.equal(turnEnds(r).length, 1)
  assert.equal(t.at, PROMPT + 5000)
  assert.equal(t.signal.cleanTree, false)
  assert.equal(t.signal.contextTokens, 135)
  assert.equal(t.signal.contextPercent, 0)
  assert.match(t.signal.turnId, /^stop:/)
  // the retry after a hold is a turn end too
  await stop(r, { stop_hook_active: true }, PROMPT + 6000)
  assert.equal(turnEnds(r).length, 2)
  assert.equal(new Set(turnEnds(r).map(a => a.signal.id)).size, 2, 'each turn end has its own id')

  const held = repo()
  await prompt(held)
  put(join(held.store, 'results', 'ops', 'g', `${'a'.repeat(40)}.json`), JSON.stringify({ workflow: 'ops', gate: 'g', key: 'a'.repeat(40), run: 'make g', exit: 2,
    at: new Date(PROMPT + 1000).toISOString() }))
  assert.equal((await stop(held))['decision'], 'block')
  assert.equal(turnEnds(held).length, 0, 'a held stop is not a turn end')
})

test('a TurnEnded with no usage and a clean tree says so; the reminders it raises come at the next prompt, not in the Stop output', async () => {
  const r = repo()
  await prompt(r)
  assert.deepEqual(await stop(r), {})
  const [t] = turnEnds(r)
  assert.equal(t.signal.cleanTree, true)
  assert.equal(t.signal.contextTokens, undefined)
  assert.equal(t.signal.contextPercent, 0)
})

test('the over-spawn count resets at the lead\'s Stop, and a lost cache replays it', async () => {
  const r = repo()
  appendFileSync(r.transcript, r.line('assistant', 5, { role: 'assistant', model: 'm', content: [{ type: 'tool_use', id: 'toolu_a', name: 'Agent',
    input: { subagent_type: 'general-purpose', description: 'review it', prompt: 'p' } }] }))
  await prompt(r)
  await start(r)
  assert.equal(cacheState(r).turnRoles.length, 1, 'the spawn is counted for this turn')
  await stop(r, {}, PROMPT + 5000)
  await start(r)
  assert.deepEqual(cacheState(r).turnRoles, [])
  assert.match(cacheState(r).turnId, /^stop:/)
  rmSync(join(r.store, 'sessions', `${SID}.json`))
  await start(r)
  assert.deepEqual(cacheState(r).turnRoles, [], 'a replay from the transcript and the acts log reaches the same state')
  assert.match(cacheState(r).turnId, /^stop:/)
})
