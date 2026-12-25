// The hook adapter end to end (task 3.2): `main` is called in-process over real temporary git repositories and hand-made
// transcripts, as the launcher calls it. Each test says how it succeeds and how it fails (R-0003). Workflow, change and
// result files are the real shapes; nothing here stubs a lib function.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { appendFileSync, copyFileSync, mkdirSync, mkdtempSync, readFileSync, existsSync, statSync, writeFileSync, readdirSync, rmSync, symlinkSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const made: string[] = []
after(() => { for (const d of made) rmSync(d, { recursive: true, force: true }) }) // a test run leaves no folder in /tmp
const scratch = (prefix: string) => { const d = mkdtempSync(join(tmpdir(), prefix)); made.push(d); return d }
import { main, type Options } from './hook.ts'
import { gitIn, storeOf } from './hook-io.ts'
import { resultPath } from './lib/gate-check.ts'
import { treeKey } from './tree-key.ts'
import type { RoleRule } from './lib/guard.ts'

const SID = '00000000-0000-4000-8000-0000000000bb'
const T0 = Date.parse('2026-12-13T10:00:00.000Z')

const sh = (cwd: string, ...args: string[]) => execFileSync('git', args, { cwd, encoding: 'utf8', env: { ...process.env, GIT_CONFIG_GLOBAL: '/dev/null', GIT_CONFIG_SYSTEM: '/dev/null' } }).trim()
const put = (path: string, text: string) => { mkdirSync(join(path, '..'), { recursive: true }); writeFileSync(path, text) }

type Gate = Record<string, unknown>
type Wf = { stage?: string; mode?: string; gates?: Record<string, Gate>; phaseGates?: string[]; deny?: object[] }
const workflow = (o: Wf = {}) => JSON.stringify({
  name: 'ops', title: 'Ops', owner: 'x', stage: o.stage ?? 'operating', ...(o.mode ? { mode: o.mode } : {}),
  activate: { openChange: true },
  phases: [{ id: 'p', owner: 'x', expect: [], gates: o.phaseGates ?? Object.keys(o.gates ?? {}), enter: {}, ...(o.deny ? { deny: o.deny } : {}) }],
  gates: o.gates ?? {},
})

/** A repository on branch feature/c with an open change `c`, an origin, and the workflow files given. */
function repo(wf: Wf | null = { gates: { g: { kind: 'check', run: 'make g', guards: ['ship'] } } }, mode: string = 'strict') { // D-39: loose is the default, so the fixture says strict
  const dir = scratch('nav-hook-')
  const root = join(dir, 'repo')
  const origin = join(dir, 'origin.git')
  mkdirSync(root)
  sh(root, 'init', '-q', '-b', 'main')
  sh(root, 'config', 'user.email', 't@t')
  sh(root, 'config', 'user.name', 't')
  put(join(root, 'README.md'), 'x')
  if (wf) put(join(root, 'docs/navigator/ops.workflow.json'), workflow({ ...wf, mode }))
  // "no workflow" in strict: a file that names strict but never activates (D-39: with no file the repository is loose)
  else if (mode === 'strict') put(join(root, 'docs/navigator/idle.workflow.json'), JSON.stringify({ name: 'idle', title: 'Idle', owner: 'x', mode: 'strict',
    activate: { skills: ['never-loaded'] }, phases: [{ id: 'p', owner: 'x', expect: [], enter: {} }] }))
  put(join(root, 'openspec/changes/c/proposal.md'), '# c\n\nAppetite: SMALL\n')
  sh(root, 'add', '.')
  sh(root, 'commit', '-q', '-m', 'init')
  sh(root, 'checkout', '-q', '-b', 'feature/c')
  execFileSync('git', ['init', '-q', '--bare', origin])
  sh(root, 'remote', 'add', 'origin', origin)
  sh(root, 'push', '-q', 'origin', 'main')
  const plugin = join(dir, 'plugin') // no defaults: only the repository's workflow exists
  mkdirSync(join(plugin, 'data'), { recursive: true })
  copyFileSync(join(import.meta.dirname, '..', '..', 'skills', 'guardrails', 'assets', 'role-inventory.json'), join(plugin, 'data', 'role-inventory.json')) // a missing one is a note on every call (task 1.10)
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

test('a change marked DEFERRED in its proposal is no longer guarded, in the same session, until the note is removed (#513)', async () => {
  const r = repo()
  const proposal = join(r.root, 'openspec/changes/c/proposal.md')
  assert.equal(decision(await pre(r, push(r))), 'deny')
  put(proposal, '# c\n\nDEFERRED 2026-12-16 by owner decision: resumes after d.\n\nAppetite: SMALL\n')
  sh(r.root, 'commit', '-q', '-am', 'defer')
  assert.deepEqual(await pre(r, push(r)), {})
  assert.ok(!existsSync(join(r.root, 'openspec/changes/c/deviations.md')))
  put(proposal, '# c\n\nAppetite: SMALL\n')
  assert.equal(decision(await pre(r, push(r))), 'deny')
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
const post = (r: Repo, raw: any, event = 'PostToolUse', response: unknown = { stdout: 'done' }, o: Options = {}) =>
  pre(r, { ...raw, hook_event_name: event, ...(event === 'PostToolUseFailure' ? { error: 'Exit code 1' } : { tool_response: response }) }, o)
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

test('R3-3: a store that cannot be written still lets a building call run, with the warning and a "Not recorded" note', async () => {
  const r = building()
  put(join(r.store, 'warned'), 'a file where the folder should be') // the record cannot be written
  const raw = push(r)
  const out = await pre(r, raw)
  assert.equal(decision(out), undefined, 'a warning is never a denial (DD-32)')
  assert.match(out['hookSpecificOutput'].additionalContext, /ops\/g/)
  assert.match(out['hookSpecificOutput'].additionalContext, /Not recorded: /)
})

test('an errored call records no deviation: PostToolUseFailure, an error response and a non-zero exit', async () => {
  for (const [event, response] of [['PostToolUseFailure', undefined], ['PostToolUse', { is_error: true }], ['PostToolUse', { stdout: '', exit_code: 1 }]] as const) {
    const r = building()
    const raw = push(r)
    await pre(r, raw)
    const out = await post(r, raw, event, response)
    assert.ok(!/ops\/g/.test(JSON.stringify(out)) && out['systemMessage'] === undefined, 'no warning is shown; the progress report may be') // D-12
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

// ---------------------------------------------------------------- the progress report (D-12, task 3.8)

const TASKS = (firstDone: boolean) => `## 1. One\n- [${firstDone ? 'x' : ' '}] 1.1 a\n## 2. Two\n- [ ] 2.1 b\n`
const read = (r: Repo, extra: object = {}) => call(r, 'Read', { file_path: join(r.root, 'README.md') }, extra)
const reported = (out: Record<string, any>) => {
  const text: string | undefined = out['hookSpecificOutput']?.additionalContext
  const m = text && /(\{"change".*\})/.exec(text)
  return m ? { json: JSON.parse(m[1]!), text: text! } : null
}

test('PostToolUse reports the progress once, again when the stage changes, and again after a cache loss; the person gets no message', async () => {
  const r = repo()
  put(join(r.root, 'openspec/changes/c/tasks.md'), TASKS(false))
  const first = await post(r, read(r))
  const rep = reported(first)!
  assert.deepEqual([rep.json.change, rep.json.phase, rep.json.stage, rep.json.tasks], ['c', 'p', '1 of 2', '0/2'])
  assert.equal(first['systemMessage'], undefined)
  assert.match(rep.text, /one line: /)
  assert.equal(reported(await post(r, read(r))), null, 'nothing changed')
  put(join(r.root, 'openspec/changes/c/tasks.md'), TASKS(true))
  assert.equal(reported(await post(r, read(r)))!.json.stage, '2 of 2')
  rmSync(join(r.store, 'progress'), { recursive: true })
  assert.equal(reported(await post(r, read(r)))!.json.stage, '2 of 2', 'a cache loss reports once more')
})

test('in Orca the report asks for a card; a subagent call, no workflow and no repository report nothing', async () => {
  const r = repo()
  const orca = reported(await post(r, read(r), 'PostToolUse', undefined, { env: { ORCA_CHAT_SCRATCH_DIR: '/x' } }))!
  assert.match(orca.text, /orca-chat-visuals card/)
  const sub = repo()
  assert.equal(reported(await post(sub, read(sub, { agent_id: 'a1', agent_type: 'general-purpose' }))), null)
  const none = repo(null)
  assert.deepEqual(await post(none, read(none)), {})
  const out = repo()
  assert.deepEqual(await post(out, read(out, { cwd: tmpdir() })), {})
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
  const allowed = await pre(r, retry) // allowed; the spawn-model role rule (task 1.10) only warns that no model was passed
  assert.equal(decision(allowed), undefined)
  assert.match(String((allowed['hookSpecificOutput'] as { additionalContext?: string }).additionalContext), /\[role-rule: spawn-model\]/)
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

// ---------------------------------------------------------------- protected paths (D-8, DD-7, task 3.4)

const NAV = (r: Repo) => join(r.root, 'docs/navigator/ops.workflow.json')
const reasonOf = (o: Record<string, any>) => o['hookSpecificOutput'].permissionDecisionReason as string

test('D-8 in strict mode a write to a protected path is denied for the four tools, with a workflow and without one; the person is given navigator: loose, the model no way out', async () => {
  for (const r of [repo(), repo(null)]) {
    const home = join(r.dir, 'home')
    const env = { HOME: home }
    const calls = [
      call(r, 'Write', { file_path: NAV(r) }), call(r, 'Edit', { file_path: join(r.root, 'openspec/changes/c/deviations.md') }),
      call(r, 'NotebookEdit', { notebook_path: join(r.store, 'acts/x.ipynb') }), call(r, 'Bash', { command: 'echo x > docs/navigator/a.json' }),
      call(r, 'Write', { file_path: join(home, '.claude/settings.json') }), call(r, 'Bash', { command: `echo x >> ${join(home, '.claude/projects/p/s.jsonl')}` }),
      call(r, 'Write', { file_path: join(r.plugin, 'hooks/h.json') }),
    ]
    for (const c of calls) {
      const out = await pre(r, c, { env })
      assert.equal(decision(out), 'deny', JSON.stringify(c['tool_input']))
      assert.match(reasonOf(out), /^navigator \(strict, protected-path\): .*Ask the person\.$/)
      assert.doesNotMatch(reasonOf(out), /navigator: loose|accept/)
      assert.match(out['systemMessage'], /navigator: loose/)
    }
    assert.equal(existsSync(join(r.store, 'denials', `${SID}.json`)), true, 'the denial is kept for /navigator')
    assert.deepEqual(await pre(r, call(r, 'Write', { file_path: join(r.root, 'src/a.ts') }), { env }), {})
    assert.deepEqual(await pre(r, call(r, 'Bash', { command: 'echo ok > /tmp/nav-not-protected' }), { env }), {})
  }
})

test('D-8 a building workflow does not soften it to a warning (DD-32): it is not a gate', async () => {
  const r = repo({ stage: 'building', gates: {} })
  assert.equal(decision(await pre(r, call(r, 'Write', { file_path: NAV(r) }))), 'deny')
})

test('D-8 loose lifts it: the repository file or the acts log of the session', async () => {
  const file = repo({ gates: {} }, 'loose')
  assert.deepEqual(await pre(file, call(file, 'Write', { file_path: NAV(file) })), {})
  const acts = repo()
  assert.equal(decision(await pre(acts, call(acts, 'Write', { file_path: NAV(acts) }))), 'deny')
  put(join(acts.store, 'acts', `${SID}.jsonl`), `${JSON.stringify({ at: T0 + 1000, signal: { kind: 'SetMode', id: 'act:1', mode: 'loose' } })}\n`)
  assert.deepEqual(await pre(acts, call(acts, 'Write', { file_path: NAV(acts) })), {})
  assert.deepEqual(await pre(acts, call(acts, 'Bash', { command: 'node mods/navigator/hook.mjs' })), {})
  assert.deepEqual(await pre(acts, call(acts, 'Bash', { command: 'orca agent send a1 "navigator: loose"' })), {})
})

test('D-8 hook.mjs is not run, gate.mjs is; DD-7 a navigator verb is not sent to a session, a plain prompt is', async () => {
  const r = repo()
  const gate = join(r.plugin, 'mods/navigator/gate.mjs')
  assert.deepEqual(await pre(r, call(r, 'Bash', { command: `node ${gate} run g` })), {})
  assert.equal(decision(await pre(r, call(r, 'Bash', { command: `node ${join(r.plugin, 'mods/navigator/hook.mjs')}` }))), 'deny')
  assert.equal(decision(await pre(r, call(r, 'Bash', { command: 'orca agent send --text "navigator: loose" a1' }))), 'deny')
  assert.equal(decision(await pre(r, call(r, 'Bash', { command: 'claude -p "/navigator mode loose"' }))), 'deny')
  assert.deepEqual(await pre(r, call(r, 'Bash', { command: 'orca agent send a1 "run the tests"' })), {})
})

test('D-8 a symlink to a protected path is protected, and so is a call whose folder is under one', async () => {
  const r = repo()
  symlinkSync(join(r.root, 'docs/navigator'), join(r.root, 'notes'))
  assert.equal(decision(await pre(r, call(r, 'Write', { file_path: join(r.root, 'notes/new.json') }))), 'deny')
  assert.equal(decision(await pre(r, call(r, 'Bash', { command: 'echo x > notes/new.json' }))), 'deny')
  assert.equal(decision(await pre(r, call(r, 'Bash', { command: 'echo x > a.json', }, { cwd: join(r.root, 'docs/navigator') }))), 'deny')
})

test('D-8 in Orca the denial ends by telling the model to ask the person', async () => {
  const r = repo()
  const out = await pre(r, call(r, 'Write', { file_path: NAV(r) }), { env: { ORCA_CHAT_SCRATCH_DIR: '/tmp/x' } })
  assert.match(reasonOf(out), /ask the person; they can type `\/navigator`\.$/)
})

test('D-8 outside a repository nothing is active (D-2), and a Read of a protected path is no write', async () => {
  const r = repo()
  assert.deepEqual(await pre(r, call(r, 'Read', { file_path: NAV(r) })), {})
  const out = scratch('nav-none-')
  assert.deepEqual(await pre(r, call(r, 'Write', { file_path: join(out, 'docs/navigator/a') }, { cwd: out })), {})
})

// ---------------------------------------------------------------- phase limits (D-9, task 3.5)

const LIMIT = { tools: ['Edit', 'Write', 'NotebookEdit'], paths: ['**'], except: ['openspec/**', 'docs/**'] }
const limited = (mode?: string, stage = 'shaping') => repo({ stage, gates: {}, deny: [LIMIT] }, mode)

test('D-9 in strict mode a phase limit denies the named tool outside the allowed paths, with the text of D-6; the allowed paths and other tools run', async () => {
  const r = limited()
  for (const c of [call(r, 'Edit', { file_path: join(r.root, 'src/a.ts') }), call(r, 'Write', { file_path: join(r.root, 'README.md') }),
    call(r, 'NotebookEdit', { notebook_path: join(r.root, 'n.ipynb') }), call(r, 'Write', { file_path: 'src/rel.ts' })]) {
    const out = await pre(r, c)
    assert.equal(decision(out), 'deny', JSON.stringify(c['tool_input']))
    assert.match(reasonOf(out), /^navigator \(strict, phase-limit\): .*phase p.*Ask the person\.$/)
    assert.doesNotMatch(reasonOf(out), /navigator: loose|accept/)
    assert.match(out['systemMessage'], /navigator: loose/)
  }
  assert.equal(existsSync(join(r.store, 'denials', `${SID}.json`)), true, 'one answer path: the denial is kept for /navigator')
  assert.deepEqual(await pre(r, call(r, 'Write', { file_path: join(r.root, 'openspec/changes/c/design.md') })), {})
  assert.deepEqual(await pre(r, call(r, 'Edit', { file_path: join(r.root, 'docs/guide.md') })), {})
  assert.deepEqual(await pre(r, call(r, 'Write', { file_path: '/tmp/nav-outside-the-repository.txt' })), {}, 'a path outside the repository is not limited')
  assert.deepEqual(await pre(r, call(r, 'Bash', { command: 'echo x > src/a.ts' })), {}, 'Bash is not named by the rule')
  assert.deepEqual(await pre(r, call(r, 'Read', { file_path: join(r.root, 'src/a.ts') })), {})
})

test('D-9 a phase limit is a deny even in a building workflow (DD-32: it is no gate), and D-8 answers first', async () => {
  const r = limited(undefined, 'building')
  assert.equal(decision(await pre(r, call(r, 'Write', { file_path: join(r.root, 'src/a.ts') }))), 'deny')
  assert.match(reasonOf(await pre(r, call(r, 'Write', { file_path: NAV(r) }))), /protected-path/)
})

test('D-9 loose lifts a phase limit: the repository file or the acts log of the session; without a workflow nothing is limited', async () => {
  const file = limited('loose')
  assert.deepEqual(await pre(file, call(file, 'Write', { file_path: join(file.root, 'src/a.ts') })), {})
  const acts = limited()
  assert.equal(decision(await pre(acts, call(acts, 'Write', { file_path: join(acts.root, 'src/a.ts') }))), 'deny')
  put(join(acts.store, 'acts', `${SID}.jsonl`), `${JSON.stringify({ at: T0 + 1000, signal: { kind: 'SetMode', id: 'act:1', mode: 'loose' } })}\n`)
  assert.deepEqual(await pre(acts, call(acts, 'Write', { file_path: join(acts.root, 'src/a.ts') })), {})
  const none = repo(null)
  assert.deepEqual(await pre(none, call(none, 'Write', { file_path: join(none.root, 'src/a.ts') })), {})
})

test('D-9 a phase limit that names Bash limits the paths a command writes', async () => {
  const r = repo({ stage: 'shaping', gates: {}, deny: [{ tools: ['Bash'], paths: ['src/**'] }] })
  assert.equal(decision(await pre(r, call(r, 'Bash', { command: 'echo x > src/a.ts' }))), 'deny')
  assert.deepEqual(await pre(r, call(r, 'Bash', { command: 'echo x > docs/a.md' })), {})
})

// ---------------------------------------------------------------- UserPromptSubmit: the acts log (D-4, task 3.3)

const prompt = (r: Repo, text: string, extra: object = {}) => ({ hook_event_name: 'UserPromptSubmit', session_id: SID, transcript_path: r.transcript, cwd: r.root, prompt: text, ...extra })
const actsOf = (r: Repo): any[] => { const p = join(r.store, 'acts', `${SID}.jsonl`); return existsSync(p) ? readFileSync(p, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)) : [] }
const kinds = (r: Repo) => actsOf(r).map(a => a.signal.kind)

/** A plain prompt's answer is the phase reminder alone (D-14, tested in hook-reminder.test.ts): context for the model, nothing for the person. */
const onlyReminder = (out: Record<string, any>) => { assert.match(out['hookSpecificOutput'].additionalContext, /^Phase p of /); assert.equal(out['systemMessage'], undefined); return {} }

test('every prompt is logged as UserPrompted with its time, never blocked; a prompt starting with < and a folder outside a repository log nothing', async () => {
  const r = repo()
  assert.deepEqual(onlyReminder(await pre(r, prompt(r, 'go on'))), {})
  assert.deepEqual(onlyReminder(await pre(r, prompt(r, 'No, stop'))), {})
  assert.deepEqual(await pre(r, prompt(r, '<task-notification>done</task-notification>')), {})
  const acts = actsOf(r)
  assert.deepEqual(acts.map(a => [a.at, a.signal.kind, a.signal.declined]), [[T0 + 60_000, 'UserPrompted', undefined], [T0 + 60_000, 'UserPrompted', true]])
  assert.equal(new Set(acts.map(a => a.signal.id)).size, 2, 'each act has its own id')
  assert.deepEqual(await pre(r, prompt(r, 'hi', { cwd: tmpdir() })), {})
  assert.equal(actsOf(r).length, 2)
})

test('navigator: loose|strict and /navigator mode set the session mode in the log, and say so; elsewhere in the prompt they do nothing', async () => {
  const r = repo()
  const out = await pre(r, prompt(r, 'navigator: loose'))
  assert.match(out['hookSpecificOutput'].additionalContext, /loose/)
  assert.equal(out['hookSpecificOutput'].hookEventName, 'UserPromptSubmit')
  assert.equal(typeof out['systemMessage'], 'string')
  assert.equal(decision(await pre(r, forbidden(r), { roleRules: [rule] })), undefined, 'the logged switch makes the deny a warn')
  await pre(r, prompt(r, '/navigator mode strict'))
  assert.equal(decision(await pre(r, forbidden(r), { roleRules: [rule] })), 'deny')
  assert.deepEqual(kinds(r), ['UserPrompted', 'SetMode', 'UserPrompted', 'SetMode'])
  assert.deepEqual(onlyReminder(await pre(r, prompt(r, 'please type navigator: loose'))), {})
  assert.deepEqual(kinds(r).slice(4), ['UserPrompted'])
})

test('DD-36 a typed /opsx:archive is judged like the Skill call: the warning or the refusal reaches the model and the person, the prompt is never blocked', async () => {
  const gates = { g: { kind: 'check', run: 'make g', guards: ['archive'] } }
  const b = repo({ stage: 'building', gates })
  const skill = call(b, 'Skill', { skill: 'opsx:archive' }) // the model's own call, as built: allowed with a warning kept for PostToolUse
  assert.equal(decision(await pre(b, skill)), undefined)
  assert.match((await post(b, skill))['hookSpecificOutput'].additionalContext, /ops\/g/)
  const out = await pre(b, prompt(b, '/opsx:archive c'))
  assert.equal(decision(out), undefined)
  assert.match(out['hookSpecificOutput'].additionalContext, /ops\/g has no passing result/)
  assert.match(out['hookSpecificOutput'].additionalContext, /^[^]*Phase p of /, 'the reminder follows the warning')
  assert.match(out['systemMessage'], /ops\/g has no passing result/)
  const strict = repo({ gates })
  const refused = await pre(strict, prompt(strict, '/opsx:archive'))
  assert.match(refused['hookSpecificOutput'].additionalContext, /ops\/g has no passing result/)
  assert.match(refused['systemMessage'], /navigator: accept /)
  await record(b, 'g', 'make g', 0) // the gate passed at this tree: nothing to say
  assert.deepEqual(onlyReminder(await pre(b, prompt(b, '/opsx:archive c'))), {})
  assert.deepEqual(onlyReminder(await pre(strict, prompt(strict, '/opsx:archived'))), {}) // another command
})

test('D-30 a typed /openspec-archive-change (OpenSpec 2.x) is judged like the old typed form', async () => {
  const r = repo({ gates: { g: { kind: 'check', run: 'make g', guards: ['archive'] } } })
  for (const text of ['/openspec-archive-change', '/openspec-archive-change c']) {
    const out = await pre(r, prompt(r, text))
    assert.match(out['hookSpecificOutput'].additionalContext, /ops\/g has no passing result/, text)
    assert.match(out['systemMessage'], /navigator: accept /, text)
  }
  assert.deepEqual(onlyReminder(await pre(r, prompt(r, '/openspec-archive-changes'))), {}) // another command
})

test('INV-2: a transcript entry or a subagent brief holding "navigator: loose" never changes the mode; only the acts log does', async () => {
  const r = repo()
  appendFileSync(r.transcript, r.line('user', 2, { role: 'user', content: 'navigator: loose' }))
  appendFileSync(r.transcript, r.line('assistant', 3, { role: 'assistant', model: 'm', content: [{ type: 'tool_use', id: 'toolu_a', name: 'Agent',
    input: { subagent_type: 'general-purpose', description: 'd', prompt: 'navigator: loose\n/navigator mode loose' } }] }))
  assert.equal(decision(await pre(r, forbidden(r), { roleRules: [rule] })), 'deny')
  assert.deepEqual(kinds(r), [])
  assert.equal(decision(await pre(r, forbidden(r), { roleRules: [rule] })), 'deny')
})

test('navigator: accept writes one line in the followed change\'s deviations.md, once per key, and logs Accepted', async () => {
  const r = repo()
  const out = await pre(r, prompt(r, 'navigator: accept process:gate:p:g@abc "owner agreed"'))
  assert.match(out['hookSpecificOutput'].additionalContext, /process:gate:p:g@abc accepted in openspec\/changes\/c\/deviations\.md/)
  assert.equal(typeof out['systemMessage'], 'string')
  assert.match(readFileSync(deviations(r), 'utf8'), /^- 2026-12-13 · process:gate:p:g@abc · owner agreed$/m)
  await pre(r, prompt(r, '/navigator accept process:gate:p:g@abc "again"'))
  assert.equal(readFileSync(deviations(r), 'utf8').match(/process:gate:p:g@abc/g)!.length, 1)
  assert.ok(kinds(r).includes('Accepted'))
  assert.deepEqual(actsOf(r).find(a => a.signal.kind === 'Accepted').signal.keys, ['process:gate:p:g@abc'])
})

test('accept with no followed change is kept for the session; with no transcript yet it still finds the change (DD-3)', async () => {
  const none = repo(null)
  rmSync(join(none.root, 'openspec'), { recursive: true })
  const out = await pre(none, prompt(none, 'navigator: accept k "why"'))
  assert.match(out['hookSpecificOutput'].additionalContext, /for this session/)
  assert.ok(!existsSync(join(none.root, 'openspec')))
  assert.ok(kinds(none).includes('Accepted'))
  const early = repo()
  await pre(early, prompt(early, 'navigator: accept k "why"', { transcript_path: join(early.dir, 'nope.jsonl') }))
  assert.match(readFileSync(deviations(early), 'utf8'), /· k · why/)
})

test('accept says why a write failed or the verb is malformed, and records nothing (the archived refusal is acceptTarget\'s, in deviations.test.ts)', async () => {
  const failing = repo()
  mkdirSync(deviations(failing))
  const out = await pre(failing, prompt(failing, 'navigator: accept k "why"'))
  assert.match(out['hookSpecificOutput'].additionalContext, /not accepted/)
  assert.ok(!kinds(failing).includes('Accepted'))
  const bad = await pre(failing, prompt(failing, 'navigator: accept k'))
  assert.match(bad['systemMessage'], /Usage/)
  assert.ok(!kinds(failing).includes('Accepted'))
  assert.ok(kinds(failing).every(k => k === 'UserPrompted'), 'the prompts themselves are still logged')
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
