// The hook adapter end to end (task 3.2): `main` is called in-process over real temporary git repositories and hand-made
// transcripts, as the launcher calls it. Each test says how it succeeds and how it fails (R-0003). Workflow, change and
// result files are the real shapes; nothing here stubs a lib function.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { appendFileSync, mkdirSync, mkdtempSync, readFileSync, existsSync, statSync, writeFileSync, readdirSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { main, type Options } from './hook.ts'
import { gitIn, storeOf } from './hook-io.ts'
import { resultPath, treeKey } from './lib/gate-check.ts'
import type { RoleRule } from './lib/guard.ts'

const SID = '00000000-0000-4000-8000-0000000000bb'
const T0 = Date.parse('2026-12-13T10:00:00.000Z')

const sh = (cwd: string, ...args: string[]) => execFileSync('git', args, { cwd, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_SYSTEM: '/dev/null' } }).trim()
const put = (path: string, text: string) => { mkdirSync(join(path, '..'), { recursive: true }); writeFileSync(path, text) }

type Gate = Record<string, unknown>
type Wf = { stage?: string; mode?: string; gates?: Record<string, Gate>; phaseGates?: string[] }
const workflow = (o: Wf = {}) => JSON.stringify({
  name: 'ops', title: 'Ops', owner: 'x', stage: o.stage ?? 'operating', ...(o.mode ? { mode: o.mode } : {}),
  activate: { openChange: true },
  phases: [{ id: 'p', owner: 'x', expect: [], gates: o.phaseGates ?? Object.keys(o.gates ?? {}), enter: {} }],
  gates: o.gates ?? {},
})

/** A repository on branch feature/c with an open change `c`, an origin, and the workflow files given. */
function repo(wf: Wf | null = { gates: { g: { kind: 'check', run: 'make g', guards: ['ship'] } } }, mode?: string) {
  const dir = mkdtempSync(join(tmpdir(), 'nav-hook-'))
  const root = join(dir, 'repo')
  const origin = join(dir, 'origin.git')
  mkdirSync(root)
  sh(root, 'init', '-q', '-b', 'main')
  sh(root, 'config', 'user.email', 't@t')
  sh(root, 'config', 'user.name', 't')
  put(join(root, 'README.md'), 'x')
  if (wf) put(join(root, 'docs/navigator/ops.workflow.json'), workflow({ ...wf, mode }))
  put(join(root, 'openspec/changes/c/proposal.md'), '# c\n\nAppetite: SMALL\n')
  sh(root, 'add', '.')
  sh(root, 'commit', '-q', '-m', 'init')
  sh(root, 'checkout', '-q', '-b', 'feature/c')
  execFileSync('git', ['init', '-q', '--bare', origin])
  sh(root, 'remote', 'add', 'origin', origin)
  sh(root, 'push', '-q', 'origin', 'main')
  const plugin = join(dir, 'plugin') // no defaults: only the repository's workflow exists
  mkdirSync(plugin)
  const transcript = join(dir, 'session', `${SID}.jsonl`)
  let n = 0
  const line = (type: string, sec: number, message: unknown, extra: object = {}) => `${JSON.stringify({ type, uuid: `00000000-0000-4000-8000-${String(++n).padStart(12, '0')}`,
    parentUuid: null, timestamp: new Date(T0 + sec * 1000).toISOString(), sessionId: SID, isSidechain: false, entrypoint: 'cli', ...extra, message })}\n`
  put(transcript, line('user', 0, { role: 'user', content: 'ship it' }))
  const store = storeOf(join(root, '.git'))
  return { dir, root, origin, plugin, transcript, store, line, opts: { pluginRoot: plugin, env: {}, now: () => T0 + 60_000 } satisfies Options }
}
type Repo = ReturnType<typeof repo>

const call = (r: Repo, tool: string, toolInput: object, extra: object = {}) => ({ hook_event_name: 'PreToolUse', session_id: SID, transcript_path: r.transcript,
  cwd: r.root, tool_name: tool, tool_input: toolInput, tool_use_id: `toolu_${Math.random().toString(36).slice(2, 10)}`, ...extra })
const push = (r: Repo, extra: object = {}) => call(r, 'Bash', { command: 'git push origin HEAD:main' }, extra)
const pre = (r: Repo, raw: object, o: Options = {}) => main(raw, { ...r.opts, ...o }) as Promise<Record<string, any>>
const decision = (o: Record<string, any>) => o['hookSpecificOutput']?.permissionDecision
const treeOfHead = async (r: Repo) => treeKey(gitIn(r.root), { commit: 'HEAD' })
const record = async (r: Repo, id: string, run: string, exit: number) => {
  const key = await treeOfHead(r)
  put(resultPath(r.store, 'ops', id, key)!, JSON.stringify({ key, run, exit }))
}

// ---------------------------------------------------------------- guarded actions

test('guarded ship: denied with no result at the tree, allowed once the gate passed at it, denied again after the tree changes', async () => {
  const r = repo()
  const first = await pre(r, push(r))
  assert.equal(decision(first), 'deny')
  assert.match(first['hookSpecificOutput'].permissionDecisionReason, /ops\/g has no passing result at this tree/)
  assert.match(first['systemMessage'], /navigator: accept /)
  await record(r, 'g', 'make g', 0)
  assert.deepEqual(await pre(r, push(r)), {})
  put(join(r.root, 'README.md'), 'changed')
  sh(r.root, 'commit', '-q', '-am', 'change')
  assert.equal(decision(await pre(r, push(r))), 'deny') // the result is for the other tree
})

test('the session\'s last denial is kept in the store, with the person text, for /navigator', async () => {
  const r = repo()
  const raw = push(r)
  await pre(r, raw)
  const kept = JSON.parse(readFileSync(join(r.store, 'denials', `${SID}.json`), 'utf8'))
  assert.equal(kept.toolUseId, raw.tool_use_id)
  assert.match(kept.person, /navigator: accept /)
  assert.match(kept.reason, /ops\/g/)
})

test('a failed gate result denies with its exit; an inline gate runs live and a file gate looks at the files', async () => {
  const r = repo({ gates: { g: { kind: 'check', run: 'make g', guards: ['ship'] } } })
  await record(r, 'g', 'make g', 2)
  assert.match((await pre(r, push(r)))['hookSpecificOutput'].permissionDecisionReason, /ops\/g failed at this tree \(exit 2\)/)
  const live = repo({ gates: { ok: { kind: 'check', run: 'true', inline: true, guards: ['ship'] } } })
  assert.deepEqual(await pre(live, push(live)), {})
  const bad = repo({ gates: { no: { kind: 'check', run: 'echo nope; exit 3', inline: true, guards: ['ship'] } } })
  assert.match((await pre(bad, push(bad)))['hookSpecificOutput'].permissionDecisionReason, /ops\/no failed at this tree \(exit 3: nope\)/)
  const file = repo({ gates: { doc: { kind: 'file', glob: 'openspec/changes/{change}/acceptance.md', guards: ['ship'] } } })
  assert.equal(decision(await pre(file, push(file))), 'deny')
  put(join(file.root, 'openspec/changes/c/acceptance.md'), 'accepted')
  assert.deepEqual(await pre(file, push(file)), {})
})

test('a merge of a pull request whose head commit is not here is denied with "run `git fetch`"', async () => {
  const r = repo({ gates: { g: { kind: 'check', run: 'make g', guards: ['merge'] } } })
  const bin = join(r.dir, 'bin')
  put(join(bin, 'gh'), '#!/bin/sh\necho \'{"headRefOid":"0123456789012345678901234567890123456789","number":7}\'\n')
  execFileSync('chmod', ['+x', join(bin, 'gh')])
  const old = process.env['PATH']
  process.env['PATH'] = `${bin}:${old}`
  try {
    const out = await pre(r, call(r, 'Bash', { command: 'gh pr merge 7 --squash' }))
    assert.equal(decision(out), 'deny')
    assert.match(out['hookSpecificOutput'].permissionDecisionReason, /git fetch/)
  } finally { process.env['PATH'] = old }
})

test('no workflow, nothing guarded, and a folder that is no repository: the call is untouched', async () => {
  const none = repo(null)
  assert.deepEqual(await pre(none, push(none)), {})
  assert.deepEqual(await pre(none, call(none, 'Read', { file_path: '/x' })), {})
  const out = repo()
  assert.deepEqual(await pre(out, push(out, { cwd: tmpdir() })), {})
})

test('in Orca the denial ends by telling the model to ask the person, who can type /navigator; a subagent call gets the same shape', async () => {
  const r = repo()
  const out = await pre(r, push(r, { agent_id: 'agent-1', agent_type: 'general-purpose' }), { env: { ORCA_CHAT_SCRATCH_DIR: '/x' } })
  assert.equal(decision(out), 'deny')
  assert.ok(out['hookSpecificOutput'].permissionDecisionReason.endsWith('they can type `/navigator`.'))
  assert.equal(typeof out['systemMessage'], 'string')
  assert.equal(JSON.parse(readFileSync(join(r.store, 'denials', `${SID}.json`), 'utf8')).agentId, 'agent-1')
})

// ---------------------------------------------------------------- warn and deviations (DD-35)

const building = () => repo({ stage: 'building', gates: { g: { kind: 'check', run: 'make g', guards: ['ship'] } } })
const post = (r: Repo, raw: any, event = 'PostToolUse', response: unknown = { stdout: 'done' }) =>
  pre(r, { ...raw, hook_event_name: event, ...(event === 'PostToolUseFailure' ? { error: 'Exit code 1' } : { tool_response: response }) })
const deviations = (r: Repo) => join(r.root, 'openspec/changes/c/deviations.md')

test('a building workflow warns instead of denying; PostToolUse records each key once, only when the call ran', async () => {
  const r = building()
  const raw = push(r)
  assert.equal(decision(await pre(r, raw)), undefined) // allowed
  assert.ok(existsSync(join(r.store, 'warned', `${raw.tool_use_id}.json`)))
  assert.ok(!existsSync(deviations(r)), 'nothing is recorded before the call ran')
  const out = await post(r, raw)
  assert.match(out['hookSpecificOutput'].additionalContext, /ops\/g/)
  assert.equal(typeof out['systemMessage'], 'string')
  const text = readFileSync(deviations(r), 'utf8')
  assert.match(text, /warned:process:gate:p:g@/)
  assert.ok(!existsSync(join(r.store, 'warned', `${raw.tool_use_id}.json`)), 'the record is used once')
  // the same warning again, on the same tree: the key is in the file once
  const again = push(r)
  await pre(r, again)
  await post(r, again)
  assert.equal(readFileSync(deviations(r), 'utf8').match(/warned:process:gate:p:g@/g)!.length, 1)
})

test('an errored call records no deviation: PostToolUseFailure, an error response and a non-zero exit', async () => {
  for (const [event, response] of [['PostToolUseFailure', undefined], ['PostToolUse', { is_error: true }], ['PostToolUse', { stdout: '', exit_code: 1 }]] as const) {
    const r = building()
    const raw = push(r)
    await pre(r, raw)
    assert.deepEqual(await post(r, raw, event, response), {})
    assert.ok(!existsSync(deviations(r)), `${event} ${JSON.stringify(response)}`)
    assert.ok(!existsSync(join(r.store, 'warned', `${raw.tool_use_id}.json`)))
  }
})

test('a key that could not be written says "Not recorded"', async () => {
  const r = building()
  const raw = push(r)
  await pre(r, raw)
  mkdirSync(deviations(r)) // a folder where the file should be
  const out = await post(r, raw)
  assert.match(out['hookSpecificOutput'].additionalContext, /Not recorded/)
})

// ---------------------------------------------------------------- spawn

test('a spawn asking a model above the caller\'s is denied; the retry without a model is allowed', async () => {
  const r = repo({ gates: {} })
  r.opts.now = () => T0 + 60_000
  appendFileSync(r.transcript, r.line('assistant', 5, { role: 'assistant', model: 'claude-sonnet-5', content: [{ type: 'text', text: 'ok' }],
    usage: { input_tokens: 1, output_tokens: 1 } }))
  const asked = call(r, 'Agent', { subagent_type: 'general-purpose', description: 'd', prompt: 'p', model: 'opus' })
  const denied = await pre(r, asked)
  assert.equal(decision(denied), 'deny')
  const retry = call(r, 'Agent', { subagent_type: 'general-purpose', description: 'd', prompt: 'p' })
  assert.deepEqual(await pre(r, retry), {})
})

// ---------------------------------------------------------------- role rules (DD-11, closes F-3)

const rule: RoleRule<unknown> = call => call.tool === 'Bash' && call.commands.some(c => c.text.includes('forbidden'))
  ? { verdict: 'deny', text: 'role rule: forbidden' } : { verdict: 'allow' }
const forbidden = (r: Repo) => call(r, 'Bash', { command: 'echo forbidden' })

test('a role rule denies with a workflow and without one; loose turns the deny into a warn', async () => {
  const strict = repo()
  const withWf = await pre(strict, forbidden(strict), { roleRules: [rule] })
  assert.equal(decision(withWf), 'deny')
  assert.match(withWf['hookSpecificOutput'].permissionDecisionReason, /role rule: forbidden/)
  const none = repo(null)
  assert.equal(decision(await pre(none, forbidden(none), { roleRules: [rule] })), 'deny') // the default is strict (D-6)
  const loose = repo({ gates: {} }, 'loose')
  const warned = await pre(loose, forbidden(loose), { roleRules: [rule] })
  assert.equal(decision(warned), undefined)
  assert.match(warned['hookSpecificOutput'].additionalContext, /role rule: forbidden/)
  const calm = await pre(strict, call(strict, 'Bash', { command: 'echo fine' }), { roleRules: [rule] })
  assert.deepEqual(calm, {})
})

test('the act log of the session switches the mode: a loose switch makes the deny a warn', async () => {
  const r = repo()
  put(join(r.store, 'acts', `${SID}.jsonl`), `${JSON.stringify({ at: T0 + 1000, signal: { kind: 'SetMode', id: 'act:1', mode: 'loose' } })}\n`)
  assert.equal(decision(await pre(r, forbidden(r), { roleRules: [rule] })), undefined)
})

// ---------------------------------------------------------------- the cache (D-2)

test('the cache is written, grows with the transcript, and a corrupt one, another inode or a larger offset give the same answer by full replay', async () => {
  const r = repo()
  const cache = join(r.store, 'sessions', `${SID}.json`)
  const base = await pre(r, push(r))
  assert.ok(existsSync(cache))
  const saved = JSON.parse(readFileSync(cache, 'utf8'))
  assert.equal(saved.offset, statSync(r.transcript).size)
  assert.ok(['loose', 'strict'].includes(saved.mode))
  for (const broken of ['{not json', JSON.stringify({ ...saved, inode: saved.inode + 1 }), JSON.stringify({ ...saved, offset: saved.offset + 99 })]) {
    writeFileSync(cache, broken)
    const out = await pre(r, push(r))
    assert.equal(decision(out), 'deny')
    assert.equal(out['hookSpecificOutput'].permissionDecisionReason, base['hookSpecificOutput'].permissionDecisionReason)
    assert.equal(JSON.parse(readFileSync(cache, 'utf8')).offset, statSync(r.transcript).size)
  }
})

test('a missing transcript at PreToolUse throws, so the launcher\'s fallback decides (D-7); other events are ignored', async () => {
  const r = repo()
  await assert.rejects(pre(r, push(r, { transcript_path: join(r.dir, 'nope.jsonl') })))
  assert.deepEqual(await pre(r, { hook_event_name: 'Stop', session_id: SID }), {})
  assert.deepEqual(readdirSync(r.dir).includes('repo'), true)
})
