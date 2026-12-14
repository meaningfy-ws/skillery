// Task 3.1: the launcher `hook.mjs` (D-7, DD-4, DD-12), run as a process in temporary repositories.
// How it succeeds: a healthy hook.ts answer comes through unchanged; when the engine breaks (throw, hang past the
// deadline, failed import) a guarded action is denied naming the error, only on PreToolUse, only in a repository with
// `openspec/` or `docs/navigator/` that is not known to be loose; everything else is allowed; always exit 0 and one
// JSON object on stdout; `NAVIGATOR_DISABLE=1` allows everything.
// How it fails: a denial on another event (an error in Claude Code), a denial for a harmless call or outside a spine
// repository, a non-zero exit or non-JSON output (both let the call through unseen), a hang past the deadline.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { spawn, execFileSync } from 'node:child_process'
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { readRoleInput } from './hook-io.ts'

const LAUNCHER = join(import.meta.dirname, 'hook.mjs')
const dirs: string[] = []
after(async () => { await Promise.all(dirs.map(d => rm(d, { recursive: true, force: true }))) })
const scratch = async () => { const d = await mkdtemp(join(tmpdir(), 'nav-hook-')); dirs.push(d); return d }

type Out = { code: number | null; json: any; stdout: string; ms: number }
function launch(input: unknown, env: Record<string, string>, cwd: string, raw?: string): Promise<Out> {
  return new Promise(resolve => {
    const start = Date.now()
    const base = { ...process.env } as Record<string, string | undefined>
    delete base.NAVIGATOR_DISABLE
    const child = spawn(process.execPath, [LAUNCHER], { cwd, env: { ...base, ...env } as NodeJS.ProcessEnv })
    let stdout = ''
    child.stdout.on('data', d => { stdout += d })
    child.on('close', code => {
      let json: unknown
      try { json = JSON.parse(stdout) } catch { json = undefined }
      resolve({ code, json, stdout, ms: Date.now() - start })
    })
    child.stdin.end(raw ?? JSON.stringify(input))
  })
}
const denied = (o: Out) => o.json?.hookSpecificOutput?.permissionDecision === 'deny'
const sane = (o: Out) => { assert.equal(o.code, 0); assert.ok(o.json && typeof o.json === 'object' && !Array.isArray(o.json), `not JSON: ${o.stdout}`) }

// Fixture modules: the module path is injected with NAVIGATOR_HOOK_MODULE.
let fixtures: Record<string, string>
const fixture = async () => {
  if (fixtures) return fixtures
  const d = await scratch()
  const put = async (n: string, body: string) => { await writeFile(join(d, n), body); return join(d, n) }
  fixtures = {
    ok: await put('ok.mjs', 'export async function main(i) { return { echoed: i.hook_event_name, systemMessage: "hi" } }'),
    throws: await put('throws.mjs', 'export async function main() { throw new Error("boom") }'),
    hangs: await put('hangs.mjs', 'export function main() { return new Promise(() => {}) }'),
    notObject: await put('not-object.mjs', 'export async function main() { return "text" }'),
    missing: join(d, 'absent.mjs'),
    syntax: await put('syntax.mjs', 'export async function main( {'),
  }
  return fixtures
}
const FAULTS = ['throws', 'hangs', 'missing', 'syntax', 'notObject'] as const
const FAST = { NAVIGATOR_HOOK_DEADLINE_MS: '300' }

/** A git repository; `openspec` and `navigator` add the marker folders, `files` are written relative to the root. */
async function repo(kind: { openspec?: boolean; navigator?: boolean; strict?: boolean; files?: Record<string, string> } = {}) {
  const dir = await scratch()
  execFileSync('git', ['init', '-q', '-b', 'main'], { cwd: dir })
  // D-39: loose is the default, so a test of a denial opts in to strict with a file naming it
  if (kind.strict) kind = { ...kind, files: { 'docs/navigator/strict.workflow.json': JSON.stringify({ name: 'proj', mode: 'strict' }), ...kind.files } }
  if (kind.openspec) await mkdir(join(dir, 'openspec'), { recursive: true })
  if (kind.navigator) await mkdir(join(dir, 'docs', 'navigator'), { recursive: true })
  for (const [p, text] of Object.entries(kind.files ?? {})) {
    await mkdir(join(dir, p, '..'), { recursive: true }); await writeFile(join(dir, p), text)
  }
  return dir
}
const pre = (command: string, extra: object = {}) =>
  ({ hook_event_name: 'PreToolUse', session_id: 's1', tool_name: 'Bash', tool_input: { command }, ...extra })
const MERGE = pre('gh pr merge 12 --squash')

test('a healthy hook.ts answer comes through unchanged, whatever the call', async () => {
  const f = await fixture()
  const dir = await repo({ openspec: true })
  const o = await launch(MERGE, { NAVIGATOR_HOOK_MODULE: f.ok! }, dir)
  sane(o)
  assert.deepEqual(o.json, { echoed: 'PreToolUse', systemMessage: 'hi' })
})

test('every fault: a guarded action is denied in a spine repository, naming the error', async () => {
  const f = await fixture()
  for (const marker of [{ openspec: true, strict: true }, { navigator: true, strict: true }]) {
    const dir = await repo(marker)
    for (const fault of FAULTS) {
      const o = await launch(MERGE, { NAVIGATOR_HOOK_MODULE: f[fault]!, ...FAST }, dir)
      sane(o)
      assert.ok(denied(o), `${fault} ${JSON.stringify(marker)}: ${o.stdout}`)
      assert.equal(o.json.hookSpecificOutput.hookEventName, 'PreToolUse')
      assert.match(o.json.hookSpecificOutput.permissionDecisionReason, /merge/)
      assert.match(o.json.hookSpecificOutput.permissionDecisionReason, fault === 'throws' ? /boom/ : fault === 'hangs' ? /no answer within 300 ms/ : /\S/)
    }
  }
})

test('the deadline is injectable and ends a hang quickly', async () => {
  const f = await fixture()
  const o = await launch(MERGE, { NAVIGATOR_HOOK_MODULE: f.hangs!, NAVIGATOR_HOOK_DEADLINE_MS: '200' }, await repo({ openspec: true, strict: true }))
  sane(o)
  assert.ok(denied(o))
  assert.ok(o.ms < 3000, `took ${o.ms} ms`)
})

test('every fault: allowed outside a spine repository (no repository, or none of the marker folders)', async () => {
  const f = await fixture()
  for (const dir of [await scratch(), await repo(), await repo({ files: { 'docs/other/x.md': 'x' } })]) {
    for (const fault of FAULTS) {
      const o = await launch(MERGE, { NAVIGATOR_HOOK_MODULE: f[fault]!, ...FAST }, dir)
      sane(o)
      assert.ok(!denied(o), `${fault}: ${o.stdout}`)
      assert.deepEqual(o.json, {})
    }
  }
})

test('D-39 every fault: a spine repository with no workflow file, or only loose or mode-less files, is loose: allowed', async () => {
  const f = await fixture()
  const noMode = JSON.stringify({ name: 'proj' })
  for (const dir of [await repo({ openspec: true }), await repo({ navigator: true }),
    await repo({ navigator: true, files: { 'docs/navigator/a.workflow.json': noMode } })]) {
    for (const fault of FAULTS) {
      const o = await launch(MERGE, { NAVIGATOR_HOOK_MODULE: f[fault]!, ...FAST }, dir)
      sane(o); assert.deepEqual(o.json, {}, `${fault} ${dir}`)
    }
  }
})

test('D-39 every fault: a workflow file that cannot be read, or names an unknown mode, keeps the repository strict', async () => {
  const f = await fixture()
  for (const text of ['{"name": "proj", "mode": "loose"', '{"name": "proj", "mode": "LOOSE"}']) {
    const dir = await repo({ navigator: true, files: { 'docs/navigator/a.workflow.json': text } })
    for (const fault of FAULTS) {
      const o = await launch(MERGE, { NAVIGATOR_HOOK_MODULE: f[fault]!, ...FAST }, dir)
      sane(o); assert.ok(denied(o), `${fault} ${text}: ${o.stdout}`)
    }
  }
})

test('every fault: allowed when the mode is known to be loose, denied again when strict wins', async () => {
  const f = await fixture()
  const wf = (mode: string) => JSON.stringify({ name: 'proj', mode })
  const looseFile = await repo({ navigator: true, files: { 'docs/navigator/a.workflow.json': wf('loose') } })
  const mixed = await repo({ navigator: true, files: { 'docs/navigator/a.workflow.json': wf('loose'), 'docs/navigator/b.workflow.json': wf('strict') } })
  const cachedLoose = await repo({ openspec: true })
  const cachedStrict = await repo({ navigator: true, files: { 'docs/navigator/a.workflow.json': wf('loose') } })
  const sess = (dir: string, mode: string) => ({ [join(dir, '.git', 'meaningfy-navigator', 'sessions', 's1.json')]: JSON.stringify({ mode }) })
  for (const [p, text] of [...Object.entries(sess(cachedLoose, 'loose')), ...Object.entries(sess(cachedStrict, 'strict'))]) {
    await mkdir(join(p, '..'), { recursive: true }); await writeFile(p, text)
  }
  for (const fault of FAULTS) {
    const env = { NAVIGATOR_HOOK_MODULE: f[fault]!, ...FAST }
    for (const dir of [looseFile, cachedLoose]) {
      const o = await launch(MERGE, env, dir); sane(o); assert.deepEqual(o.json, {}, `${fault} ${dir}`)
    }
    for (const dir of [mixed, cachedStrict]) {
      const o = await launch(MERGE, env, dir); sane(o); assert.ok(denied(o), `${fault} ${dir}: ${o.stdout}`)
    }
  }
})

test('no denial on an event other than PreToolUse, whatever the fault', async () => {
  const f = await fixture()
  const dir = await repo({ openspec: true })
  for (const event of ['SessionStart', 'UserPromptSubmit', 'PostToolUse', 'SubagentStart', 'Stop']) {
    for (const fault of FAULTS) {
      const o = await launch({ ...MERGE, hook_event_name: event }, { NAVIGATOR_HOOK_MODULE: f[fault]!, ...FAST }, dir)
      sane(o)
      assert.deepEqual(o.json, {}, `${event} ${fault}`)
    }
  }
})

test('the built-in list: guarded actions are denied, harmless calls are allowed', async () => {
  const f = await fixture()
  const dir = await repo({ openspec: true, strict: true })
  const env = { NAVIGATOR_HOOK_MODULE: f.throws! }
  const guarded: Array<[string, object]> = [
    ['ship', pre('gh pr create --title t --body b')],
    ['ship', pre('gh pr ready 4')],
    ['ship', pre('git push origin main')],
    ['ship', pre('git push --mirror')],
    ['merge', pre('gh pr merge 3')],
    ['merge', pre('gh api -X PUT repos/o/r/pulls/3/merge')],
    ['merge', { ...pre('x'), tool_name: 'mcp__github__merge_pull_request', tool_input: {} }],
    ['publish', pre('gh release create v1.0.0')],
    ['publish', pre('git push origin --tags')],
    ['publish', pre('git push origin v2.1.0')],
    ['publish', { ...pre('x'), tool_name: 'mcp__github__create_release', tool_input: {} }],
    ['archive', pre('openspec archive my-change --yes')],
    ['archive', pre('git mv openspec/changes/x openspec/changes/archive/x')],
    ['archive', { ...pre('x'), tool_name: 'Skill', tool_input: { skill: 'opsx:archive' } }],
  ]
  for (const [kind, input] of guarded) {
    const o = await launch(input, env, dir)
    sane(o)
    assert.ok(denied(o), `${kind}: ${JSON.stringify(input)} -> ${o.stdout}`)
    assert.match(o.json.hookSpecificOutput.permissionDecisionReason, new RegExp(kind))
  }
  const harmless = [pre('ls -la'), pre('git push origin feature/x'), pre('gh pr create --draft --title t'), pre('git commit -m x'),
    pre('git tag v1'), { ...pre('x'), tool_name: 'Read', tool_input: { file_path: '/x' } }, { ...pre('x'), tool_name: 'Skill', tool_input: { skill: 'other' } }]
  for (const input of harmless) {
    const o = await launch(input, env, dir)
    sane(o)
    assert.deepEqual(o.json, {}, JSON.stringify(input))
  }
})

test('kill patterns are denied only for calls with an agent_id (DD-12)', async () => {
  const f = await fixture()
  const dir = await repo({ navigator: true, strict: true })
  const env = { NAVIGATOR_HOOK_MODULE: f.throws! }
  for (const command of ['pkill -f vite', 'pkill --full node', 'killall node', 'pkill -9f python', 'sleep 1; killall -9 chrome']) {
    const inside = await launch(pre(command, { agent_id: 'a1', agent_type: 'builder' }), env, dir)
    sane(inside); assert.ok(denied(inside), command)
    assert.match(inside.json.hookSpecificOutput.permissionDecisionReason, /kill/)
    const lead = await launch(pre(command), env, dir)
    sane(lead); assert.deepEqual(lead.json, {}, `lead: ${command}`)
  }
  for (const command of ['pkill vite', 'pgrep -f vite', 'echo killer']) {
    const o = await launch(pre(command, { agent_id: 'a1' }), env, dir)
    sane(o); assert.deepEqual(o.json, {}, command)
  }
  const loose = await repo({ navigator: true, files: { 'docs/navigator/a.workflow.json': '{"mode":"loose"}' } })
  const o = await launch(pre('killall node', { agent_id: 'a1' }), env, loose)
  sane(o); assert.deepEqual(o.json, {})
})

test('NAVIGATOR_DISABLE=1 allows everything and loads nothing', async () => {
  const f = await fixture()
  const dir = await repo({ openspec: true })
  for (const fault of FAULTS) {
    const o = await launch(MERGE, { NAVIGATOR_HOOK_MODULE: f[fault]!, NAVIGATOR_DISABLE: '1' }, dir)
    sane(o); assert.deepEqual(o.json, {}, fault)
    assert.ok(o.ms < 3000, `${fault} took ${o.ms} ms`)
  }
  const o = await launch(pre('killall node', { agent_id: 'a1' }), { NAVIGATOR_HOOK_MODULE: f.ok!, NAVIGATOR_DISABLE: '1' }, dir)
  assert.deepEqual(o.json, {})
})

test('bad or empty stdin: exit 0 and an empty JSON object, never a denial', async () => {
  const f = await fixture()
  const dir = await repo({ openspec: true })
  for (const raw of ['', 'not json', '[1,2]', 'null', '"x"']) {
    const o = await launch(undefined, { NAVIGATOR_HOOK_MODULE: f.throws! }, dir, raw)
    sane(o); assert.deepEqual(o.json, {}, JSON.stringify(raw))
  }
})

// Task 1.9: `readRoleInput` (D-2) reads the shipped and the repository inventory, each `ok`, failed or absent; it never throws.
const putJson = async (root: string, rel: string, text: string) => {
  await mkdir(join(root, rel, '..'), { recursive: true }); await writeFile(join(root, rel), text)
}

test('readRoleInput reads data/ first, then this repository path when data/ is missing', async () => {
  const plugin = await scratch()
  await putJson(plugin, 'skills/guardrails/assets/role-inventory.json', '{"from":"assets"}')
  assert.deepEqual((await readRoleInput(plugin, null)).shipped, { ok: true, value: { from: 'assets' } })
  await putJson(plugin, 'data/role-inventory.json', '{"from":"data"}')
  assert.deepEqual((await readRoleInput(plugin, null)).shipped, { ok: true, value: { from: 'data' } })
})

test('readRoleInput reads the repository file at the session root, and null for no root', async () => {
  const plugin = await scratch(), root = await scratch()
  await putJson(root, 'docs/navigator/role-inventory.json', '{"roles":{}}')
  const got = await readRoleInput(plugin, root)
  assert.deepEqual(got.repo, { ok: true, value: { roles: {} } })
  assert.equal(got.shipped, null)
  assert.equal((await readRoleInput(plugin, null)).repo, null)
})

test('readRoleInput gives ok:false with a short reason for a broken file, and null for a missing one', async () => {
  const plugin = await scratch(), root = await scratch()
  await putJson(plugin, 'data/role-inventory.json', '{not json')
  const got = await readRoleInput(plugin, root)
  assert.equal(got.repo, null)
  assert.equal(got.shipped?.ok, false)
  const reason = got.shipped && !got.shipped.ok ? got.shipped.reason : ''
  assert.ok(reason.length > 0 && !reason.includes(plugin), reason)
})
