// Task 2.5: the runner `gate.mjs <workflow>/<gate>`, run for real in temporary git repositories (D-3, error matrix).
// How it succeeds: the command runs once at the repository root, its output and exit come through, and one record
// lands in the shared store under the tree key; a timeout, an interrupt or a bad argument leaves no child and no pass.
// How it fails: a record for the wrong tree, a pass recorded when the tree changed, a command run for a name the
// workflows do not declare, a child left running, a half-written record.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { execFile, spawn } from 'node:child_process'
import { cp, mkdir, mkdtemp, readdir, readFile, realpath, rm, stat, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { cleanGitEnv, readResult, type Git } from './lib/gate-check.ts'
import { treeKey } from './tree-key.ts'

const exec = promisify(execFile)
const GATE = join(import.meta.dirname, 'gate.mjs')
const dirs: string[] = []
after(async () => { await Promise.all(dirs.map(d => rm(d, { recursive: true, force: true }))) })

const gitIn = (cwd: string): Git => async (args, env) =>
  (await exec('git', args, { cwd, env: { ...cleanGitEnv(process.env), ...env } })).stdout
const scratch = async () => { const d = await mkdtemp(join(tmpdir(), 'nav-gate-')); dirs.push(d); return d }

type Result = { code: number | null; stdout: string; stderr: string }
/** Runs the runner as a process; `script` is the plugin copy's runner when a test uses an installed layout. */
function runner(args: string[], cwd: string, env: Record<string, string | undefined> = {}, script = GATE): Promise<Result> {
  return new Promise(resolve => {
    const child = spawn(process.execPath, [script, ...args], { cwd, env: { ...process.env, ...env } as NodeJS.ProcessEnv })
    let stdout = '', stderr = ''
    child.stdout.on('data', d => { stdout += d })
    child.stderr.on('data', d => { stderr += d })
    child.on('close', code => resolve({ code, stdout, stderr }))
  })
}

const workflow = (gates: Record<string, unknown>) => ({ name: 'proj', title: 'P', owner: 'o', activate: { skills: ['o'] },
  phases: [{ id: 'p', owner: 'o', expect: [], gates: Object.keys(gates), enter: {} }], gates })

/** A repository with `a.txt`, a hand-over note and the workflow file `docs/navigator/proj.workflow.json`, all committed. */
async function repo(gates: Record<string, unknown>) {
  const dir = await scratch()
  const git = gitIn(dir)
  await git(['init', '-q', '-b', 'main'])
  for (const [k, v] of [['user.email', 'a@b.c'], ['user.name', 'T'], ['commit.gpgsign', 'false']]) await git(['config', k!, v!])
  const put = async (p: string, text: string) => { await mkdir(join(dir, p, '..'), { recursive: true }); await writeFile(join(dir, p), text) }
  await put('a.txt', '1\n'); await put('openspec/changes/x/handover.md', 'h1\n')
  await put('docs/navigator/proj.workflow.json', JSON.stringify(workflow(gates)))
  await git(['add', '.']); await git(['commit', '-q', '-m', 'init'])
  return { dir: await realpath(dir), git, put, store: join(await realpath(dir), '.git', 'meaningfy-navigator') }
}
const recordsOf = async (store: string, gate: string) => {
  const d = join(store, 'results', 'proj', gate)
  return await readdir(d).catch(() => [] as string[])
}
const gone = async (pid: number) => {
  for (let i = 0; i < 40; i++) {
    try { process.kill(pid, 0) } catch { return true }
    await new Promise(r => setTimeout(r, 50))
  }
  return false
}
const waitFor = async (file: string) => {
  for (let i = 0; i < 600; i++) { // 30 s: a cold CI runner starts node, imports lib/ and reads git first
    const t = await readFile(file, 'utf8').catch(() => '')
    if (t.trim()) return t.trim()
    await new Promise(r => setTimeout(r, 50))
  }
  throw new Error(`${file} never written`)
}

test('D-3: a passing check runs at the root, passes output through and records exit 0 under the tree key', async () => {
  const { dir, git, store } = await repo({ ok: { kind: 'check', run: 'echo hello; echo warned >&2; pwd' } })
  const key = await treeKey(git)
  const r = await runner(['proj/ok'], join(dir, 'docs'))
  assert.equal(r.code, 0)
  assert.match(r.stdout, /hello/)
  assert.ok(r.stdout.includes(dir), 'ran at the repository root, not the folder it was called from')
  assert.match(r.stderr, /warned/)
  assert.deepEqual(await recordsOf(store, 'ok'), [`${key}.json`], 'one record, no temporary file left')
  const text = await readFile(join(store, 'results', 'proj', 'ok', `${key}.json`), 'utf8')
  assert.equal(readResult(text, key, 'echo hello; echo warned >&2; pwd').state, 'ok')
})

test('D-3: a failing check passes its exit through and is recorded as fail', async () => {
  const { dir, git, store } = await repo({ bad: { kind: 'check', run: 'echo oops >&2; exit 7' } })
  const key = await treeKey(git)
  const r = await runner(['proj/bad'], dir)
  assert.equal(r.code, 7)
  assert.match(r.stderr, /oops/)
  const text = await readFile(join(store, 'results', 'proj', 'bad', `${key}.json`), 'utf8')
  const read = readResult(text, key, 'echo oops >&2; exit 7')
  assert.equal(read.state, 'fail')
  assert.match(read.detail, /exit 7/)
})

test('D-3: a check over its kill limit is recorded as a timeout, exits non-zero and leaves no child', async () => {
  const pids = await scratch()
  const pidFile = join(pids, 'pid')
  const run = `sleep 60 & echo $! > ${pidFile}; wait`
  const { dir, git, store } = await repo({ slow: { kind: 'check', run, timeout: 0.5 } })
  const key = await treeKey(git)
  const started = Date.now()
  const r = await runner(['proj/slow'], dir)
  assert.notEqual(r.code, 0)
  assert.ok(Date.now() - started < 10_000)
  assert.ok(await gone(Number(await waitFor(pidFile))), 'the sleep the command started is gone')
  const read = readResult(await readFile(join(store, 'results', 'proj', 'slow', `${key}.json`), 'utf8'), key, run)
  assert.equal(read.state, 'fail')
  assert.match(read.detail, /timeout/)
})

test('D-3: a check that changes tracked files exits non-zero and is recorded as tree changed, under the key before', async () => {
  const { dir, git, store } = await repo({ gen: { kind: 'check', run: 'echo more >> a.txt' } })
  const before = await treeKey(git)
  const r = await runner(['proj/gen'], dir)
  assert.notEqual(r.code, 0, 'a pass of the command is not a pass of the gate')
  assert.notEqual(await treeKey(git), before)
  const read = readResult(await readFile(join(store, 'results', 'proj', 'gen', `${before}.json`), 'utf8'), before, 'echo more >> a.txt')
  assert.equal(read.state, 'fail')
  assert.match(read.detail, /tree changed/)
  assert.deepEqual(await recordsOf(store, 'gen'), [`${before}.json`])
})

test('D-3: a commit of exactly the content checked keeps the key; a commit of only handover.md keeps it too', async () => {
  const { dir, git, put, store } = await repo({ ok: { kind: 'check', run: 'true' } })
  await put('a.txt', 'edited, not committed\n')
  assert.equal((await runner(['proj/ok'], dir)).code, 0)
  const [file] = await recordsOf(store, 'ok')
  assert.ok(file)
  await git(['commit', '-q', '-a', '-m', 'the checked content'])
  assert.equal(`${await treeKey(git, { commit: 'HEAD' })}.json`, file)
  await put('openspec/changes/x/handover.md', 'h2\n')
  await git(['commit', '-q', '-a', '-m', 'only the note'])
  assert.equal(`${await treeKey(git, { commit: 'HEAD' })}.json`, file)
})

test('D-2: a second worktree writes to the same store as the main checkout', async () => {
  const { dir, git, store } = await repo({ ok: { kind: 'check', run: 'true' } })
  const wt = `${dir}-wt`
  dirs.push(wt)
  await git(['worktree', 'add', '-q', '-b', 'other', wt])
  const r = await runner(['proj/ok'], wt)
  assert.equal(r.code, 0, r.stderr)
  assert.deepEqual(await recordsOf(store, 'ok'), [`${await treeKey(git)}.json`])
})

test('D-3: untracked files are listed as a note, not in the key', async () => {
  const { dir, git, put, store } = await repo({ ok: { kind: 'check', run: 'true' } })
  const key = await treeKey(git)
  await put('new file é.txt', 'u\n')
  const r = await runner(['proj/ok'], dir)
  assert.equal(r.code, 0)
  assert.match(r.stderr, /untracked/)
  assert.match(r.stderr, /new file é\.txt/)
  assert.deepEqual(await recordsOf(store, 'ok'), [`${key}.json`])
})

test('error matrix: a bad argument, an unknown or unfit gate runs nothing and exits 2', async () => {
  const marks = await scratch()
  const sentinel = join(marks, 'ran')
  const { dir, store } = await repo({
    ok: { kind: 'check', run: `touch ${sentinel}` },
    inline: { kind: 'check', run: `touch ${sentinel}`, inline: true },
    cmd: { kind: 'command', match: 'x', run: `touch ${sentinel}` },
    placed: { kind: 'check', run: `touch ${sentinel}-{change}` },
    prd: { kind: 'check', run: `touch ${sentinel}-{pr}` },
  })
  const cases: [string[], RegExp][] = [
    [[], /one argument/], [['proj/ok', 'proj/ok'], /one argument/], [['proj'], /<workflow>\/<gate>/], [['../proj/ok'], /<workflow>\/<gate>/],
    [['proj/ok/x'], /<workflow>\/<gate>/], [['proj/--help'], /<workflow>\/<gate>/], [['nope/ok'], /no workflow 'nope'/],
    [['proj/nope'], /no gate 'nope'/], [['proj/inline'], /inline/], [['proj/cmd'], /command gate/],
    [['proj/placed'], /\{change\}/], [['proj/prd'], /\{pr\}/],
  ]
  for (const [args, re] of cases) {
    const r = await runner(args, dir)
    assert.equal(r.code, 2, `${args.join(' ')}: ${r.stderr}`)
    assert.match(r.stderr, re, args.join(' '))
  }
  assert.deepEqual((await readdir(marks)), [], 'no command ran')
  assert.deepEqual(await readdir(store).catch(() => []), [], 'no store written')
})

test('error matrix: outside a git repository it runs nothing and exits 2', async () => {
  const r = await runner(['proj/ok'], await scratch())
  assert.equal(r.code, 2)
  assert.match(r.stderr, /repository/)
})

test('error matrix: a store that cannot be written exits 3 with the path, the command still ran', async () => {
  const { dir, store } = await repo({ ok: { kind: 'check', run: 'echo ran' } })
  await writeFile(store, 'a file where the folder should be')
  const r = await runner(['proj/ok'], dir)
  assert.equal(r.code, 3)
  assert.match(r.stdout, /ran/)
  assert.ok(r.stderr.includes(store), r.stderr)
})

test('D-3: the git variables a hook leaves in the environment do not move the key or the store', async () => {
  const { dir, git, store } = await repo({ ok: { kind: 'check', run: 'true' } })
  const r = await runner(['proj/ok'], dir, { GIT_INDEX_FILE: '/nonexistent/index', GIT_DIR: '/nonexistent/.git', GIT_WORK_TREE: '/nonexistent' })
  assert.equal(r.code, 0, r.stderr)
  assert.deepEqual(await recordsOf(store, 'ok'), [`${await treeKey(git)}.json`])
})

test('D-3: an interrupt ends the command, leaves no child and writes no pass', async () => {
  const pids = await scratch()
  const pidFile = join(pids, 'pid')
  const { dir, store } = await repo({ slow: { kind: 'check', run: `sleep 60 & echo $! > ${pidFile}; wait`, timeout: 60 } })
  const child = spawn(process.execPath, [GATE, 'proj/slow'], { cwd: dir })
  const closed = new Promise<number | null>(resolve => child.on('close', code => resolve(code)))
  const pid = Number(await waitFor(pidFile))
  child.kill('SIGTERM')
  const code = await closed
  assert.notEqual(code, 0)
  assert.ok(await gone(pid), 'the command is gone')
  assert.deepEqual(await recordsOf(store, 'slow'), [])
})

test('error matrix: a malformed repository file is reported and the default is used (installed layout)', async () => {
  const plugin = await scratch()
  await mkdir(join(plugin, 'mods', 'navigator'), { recursive: true })
  await cp(GATE, join(plugin, 'mods', 'navigator', 'gate.mjs'))
  await cp(join(import.meta.dirname, 'hook-io.ts'), join(plugin, 'mods', 'navigator', 'hook-io.ts')) // the runner reads files through it
  await cp(join(import.meta.dirname, 'tree-key.ts'), join(plugin, 'mods', 'navigator', 'tree-key.ts'))
  await cp(join(import.meta.dirname, 'lib'), join(plugin, 'mods', 'navigator', 'lib'), { recursive: true,
    filter: src => !src.endsWith('.test.ts') && !src.includes('fixtures') })
  await mkdir(join(plugin, 'data', 'workflows'), { recursive: true })
  await writeFile(join(plugin, 'data', 'workflows', 'inst.workflow.json'),
    JSON.stringify({ ...workflow({ chk: { kind: 'check', run: 'echo from-default' } }), name: 'inst' }))
  const { dir, put } = await repo({ ok: { kind: 'check', run: 'true' } })
  await put('docs/navigator/inst.workflow.json', '{ not json')
  const r = await runner(['inst/chk'], dir, {}, join(plugin, 'mods', 'navigator', 'gate.mjs'))
  assert.equal(r.code, 0, r.stderr)
  assert.match(r.stdout, /from-default/)
  assert.match(r.stderr, /inst\.workflow\.json/)
  assert.ok((await stat(join(dir, '.git', 'meaningfy-navigator', 'results', 'inst', 'chk'))).isDirectory())
})
