// Tasks 2.4 and DD-17: the tree key, the result of a check, placeholders, the GatePassed signal and the places a
// check gate counts as a command gate does. How it succeeds: the key follows the tracked content only, a record
// reads back as ok, fail or open as the design says, and a check passed by its runner moves the phase. How it
// fails: a key that moves with an untracked file or a hand-over note, a record read for another tree or command,
// an unsafe name in a command line, a check that stays silent where a command gate warns.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { execFile } from 'node:child_process'
import { mkdtemp, mkdir, readdir, readFile, rm, stat, utimes, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { validatePlan, validateRuns } from './actions.ts'
import { checkMatches, cleanGitEnv, fillPlaceholders, findCheck, makeRecord, outcomeOf, parseGateArg, readResult, resultPath,
  runnerCommand, type Git } from './gate-check.ts'
import { treeKey } from '../tree-key.ts'
import { EMPTY, reduce, type NavState, type Signal } from './state.ts'
import { resolveWorkflows } from './workflow.ts'

const exec = promisify(execFile)
const dirs: string[] = []
after(async () => { await Promise.all(dirs.map(d => rm(d, { recursive: true, force: true }))) })

/** A git function over one folder, as the runner injects it: no `GIT_*` of the caller reaches it. */
const gitIn = (cwd: string): Git => async (args, env) =>
  (await exec('git', args, { cwd, env: { ...cleanGitEnv(process.env), ...env }, maxBuffer: 1 << 24 })).stdout

async function repo(): Promise<{ dir: string; git: Git; put: (p: string, text: string) => Promise<void> }> {
  const dir = await mkdtemp(join(tmpdir(), 'nav-key-'))
  dirs.push(dir)
  const git = gitIn(dir)
  await git(['init', '-q', '-b', 'main'])
  for (const [k, v] of [['user.email', 'a@b.c'], ['user.name', 'T'], ['commit.gpgsign', 'false']]) await git(['config', k!, v!])
  const put = async (p: string, text: string) => { await mkdir(join(dir, p, '..'), { recursive: true }); await writeFile(join(dir, p), text) }
  return { dir, git, put }
}
const commitAll = (git: Git, msg = 'm') => git(['commit', '-q', '-a', '-m', msg])
const treeOfHead = async (git: Git) => (await git(['rev-parse', 'HEAD^{tree}'])).trim()
const EMPTY_TREE = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'

// ---------------------------------------------------------------- the tree key (D-3)

test('D-3: committing exactly the content checked gives the same key, in the worktree and from the commit', async () => {
  const { git, put } = await repo()
  await put('a.txt', '1\n')
  await git(['add', '.']); await commitAll(git)
  await put('a.txt', '2\n'); await put('b.txt', 'new\n'); await git(['add', 'b.txt'])
  const k = await treeKey(git)
  await commitAll(git)
  assert.equal(await treeOfHead(git), k)
  assert.equal(await treeKey(git, { commit: 'HEAD' }), k)
})

test('D-3: an untracked file is not in the key; a tracked edit is', async () => {
  const { git, put } = await repo()
  await put('a.txt', '1\n'); await git(['add', '.']); await commitAll(git)
  const k = await treeKey(git)
  await put('untracked.txt', 'x\n')
  assert.equal(await treeKey(git), k)
  await put('a.txt', 'edited\n')
  assert.notEqual(await treeKey(git), k)
})

test('D-3, Q-14: a hand-over note one level under changes is not in the key, any other handover.md is', async () => {
  const { git, put } = await repo()
  await put('a.txt', '1\n'); await put('openspec/changes/x/handover.md', 'v1\n')
  await put('openspec/changes/archive/2026-01-01-x/handover.md', 'a1\n'); await put('docs/handover.md', 'd1\n')
  await put('openspec/changes/x/y/handover.md', 'n1\n')
  await git(['add', '.']); await commitAll(git)
  const k = await treeKey(git)
  await put('openspec/changes/x/handover.md', 'v2\n')
  assert.equal(await treeKey(git), k, 'worktree edit')
  await commitAll(git)
  assert.equal(await treeKey(git, { commit: 'HEAD' }), k, 'the commit of only the note')
  await put('openspec/changes/x/handover.md', 'v3\n'); await git(['rm', '-q', '--cached', 'openspec/changes/x/handover.md'])
  assert.equal(await treeKey(git), k, 'a note removed from the index')
  for (const p of ['openspec/changes/archive/2026-01-01-x/handover.md', 'docs/handover.md', 'openspec/changes/x/y/handover.md']) {
    await put(p, 'changed\n')
    assert.notEqual(await treeKey(git), k, p)
    await git(['checkout', '-q', '--', p])
  }
})

test('D-3: the key leaves the index, the files and the git folder as they were', async () => {
  const { dir, git, put } = await repo()
  await put('a.txt', '1\n'); await git(['add', '.']); await commitAll(git)
  await put('a.txt', '2\n'); await put('u.txt', 'u\n')
  const status = await git(['status', '--porcelain=v2']) // it refreshes the index: take the bytes after it
  const before = { index: await readFile(join(dir, '.git', 'index')), status,
    files: (await readdir(join(dir, '.git'))).sort(), text: await readFile(join(dir, 'a.txt'), 'utf8') }
  await treeKey(git); await treeKey(git, { commit: 'HEAD' })
  assert.deepEqual(await readFile(join(dir, '.git', 'index')), before.index)
  assert.equal(await git(['status', '--porcelain=v2']), before.status)
  assert.ok((await readdir(join(dir, '.git'))).every(f => !f.startsWith('navigator-key')))
  assert.deepEqual((await readdir(join(dir, '.git'))).sort(), before.files)
  assert.equal(await readFile(join(dir, 'a.txt'), 'utf8'), before.text)
})

test('D-3: a repository with no commit has the empty tree, or the staged files', async () => {
  const { git, put } = await repo()
  assert.equal(await treeKey(git), EMPTY_TREE)
  await put('a.txt', '1\n'); await git(['add', 'a.txt'])
  assert.equal(await treeKey(git), (await git(['write-tree'])).trim())
})

test('D-3: a path with spaces or non-ASCII letters keys as the commit does', async () => {
  const { git, put } = await repo()
  await put('my dir/é ü.txt', '1\n'); await git(['add', '.']); await commitAll(git)
  await put('my dir/é ü.txt', '2\n')
  const k = await treeKey(git)
  await commitAll(git)
  assert.equal(await treeOfHead(git), k)
})

test('D-3: the key is the same from a subfolder', async () => {
  const { dir, git, put } = await repo()
  await put('sub/a.txt', '1\n'); await put('top.txt', '1\n'); await put('openspec/changes/x/handover.md', 'h\n')
  await git(['add', '.']); await commitAll(git)
  await put('top.txt', '2\n'); await put('openspec/changes/x/handover.md', 'h2\n')
  assert.equal(await treeKey(gitIn(join(dir, 'sub'))), await treeKey(git))
})

test('D-3: a racily clean entry is re-read, as git itself would', async () => {
  // CI on main, 2026-12-20: a same-size edit in the second of the index write kept the old key once
  // the clock passed that second, because the copied index had a new mtime and git no longer saw
  // the entry as racily clean. A fixed past second stands in for "the same second".
  const { dir, git, put } = await repo()
  await git(['config', 'core.trustctime', 'false'])
  const file = join(dir, 'a.txt')
  const then = new Date('2020-01-01T00:00:00Z')
  await put('a.txt', '1\n'); await utimes(file, then, then)
  await git(['add', '.']); await commitAll(git)
  const committed = await treeKey(git)
  const { size, ino } = await stat(file)
  await put('a.txt', '2\n'); await utimes(file, then, then)
  const index = (await git(['rev-parse', '--path-format=absolute', '--git-path', 'index'])).trim()
  await utimes(index, then, then)
  assert.deepEqual(await stat(file).then(s => [s.size, s.ino]), [size, ino]) // the stat git caches is unchanged
  assert.notEqual(await treeKey(git), committed)
})

test('D-3: a linked worktree, whose index is not in .git/, keys on its own files', async () => {
  const { dir, git, put } = await repo()
  await put('a.txt', '1\n'); await git(['add', '.']); await commitAll(git)
  const wt = `${dir}-wt`
  dirs.push(wt)
  await git(['worktree', 'add', '-q', '-b', 'other', wt])
  const inWt = gitIn(wt)
  const k = await treeKey(git)
  assert.equal(await treeKey(inWt), k)
  await writeFile(join(wt, 'a.txt'), 'wt\n')
  assert.notEqual(await treeKey(inWt), k)
  assert.equal(await treeKey(git), k)
})

test('D-3: a ref that starts with a dash is a name, never an option', async () => {
  const { git, put } = await repo()
  await put('a.txt', '1\n'); await git(['add', '.']); await commitAll(git)
  await assert.rejects(treeKey(git, { commit: '--version' }))
  await assert.rejects(treeKey(git, { commit: '--output=/tmp/x' }))
  await assert.rejects(treeKey(git, { commit: 'no-such-ref' }))
  await git(['update-ref', 'refs/heads/-x', 'HEAD'])
  assert.equal(await treeKey(git, { commit: '-x' }), await treeKey(git))
})

test('D-3: the git variables a hook leaves in the environment never reach git', () => {
  const clean = cleanGitEnv({ PATH: '/bin', GIT_DIR: 'a', GIT_INDEX_FILE: 'b', GIT_WORK_TREE: 'c', GIT_PREFIX: 'd', GIT_COMMON_DIR: 'e',
    GIT_OBJECT_DIRECTORY: 'f', GIT_ALTERNATE_OBJECT_DIRECTORIES: 'g', GIT_NAMESPACE: 'h', GIT_AUTHOR_NAME: 'kept', GONE: undefined })
  assert.deepEqual(clean, { PATH: '/bin', GIT_AUTHOR_NAME: 'kept' })
})

// ---------------------------------------------------------------- results (D-3)

const KEY = 'a'.repeat(40)
const record = (over: Record<string, unknown> = {}) => JSON.stringify({ ...makeRecord({ workflow: 'rel', gate: 'validated', key: KEY,
  run: 'make validate', exit: 0, at: '2026-12-13T10:00:00.000Z' }), ...over })

test('D-3: the result path is under the store, the workflow, the gate and the key; an odd name has none', () => {
  assert.equal(resultPath('/s', 'rel', 'validated', KEY), `/s/results/rel/validated/${KEY}.json`)
  for (const [w, g, k] of [['../x', 'g', KEY], ['w', 'a/b', KEY], ['w', '-g', KEY], ['w', 'g', 'a/b'], ['w', 'g', '..'], ['', 'g', KEY]] as const) {
    assert.equal(resultPath('/s', w, g, k), null, `${w} ${g} ${k}`)
  }
})

test('D-3: a record reads ok at exit 0, fail at another exit, a timeout or a changed tree', () => {
  assert.equal(readResult(record(), KEY, 'make validate').state, 'ok')
  const two = readResult(record({ exit: 2 }), KEY, 'make validate')
  assert.equal(two.state, 'fail')
  assert.match(two.detail, /exit 2/)
  const timeout = readResult(record({ exit: null, reason: 'timeout' }), KEY, 'make validate')
  assert.equal(timeout.state, 'fail')
  assert.match(timeout.detail, /timeout/)
  const changed = readResult(record({ exit: 0, reason: 'tree changed' }), KEY, 'make validate')
  assert.equal(changed.state, 'fail')
  assert.match(changed.detail, /tree changed/)
})

test('D-3: no record, a malformed one, or one for another key or another command is open', () => {
  const open = (text: string | null, key = KEY, run = 'make validate') => readResult(text, key, run)
  assert.equal(open(null).state, 'open')
  for (const bad of ['', 'not json', '[]', 'null', '{}', record({ exit: '0' }), record({ exit: null }), record({ exit: 1.5 }),
    record({ reason: 'other' }), record({ key: 7 }), record({ run: undefined })]) {
    assert.equal(open(bad).state, 'open', bad)
  }
  assert.match(open(record(), 'b'.repeat(40)).detail, /another tree/)
  assert.match(open(record(), KEY, 'make check-all').detail, /another command/)
  assert.equal(open(record({ exit: 2 }), 'b'.repeat(40)).state, 'open', 'a failure for another tree is no failure here')
})

test('D-3: a record made by makeRecord reads back', () => {
  const r = makeRecord({ workflow: 'w', gate: 'g', key: KEY, run: 'x', exit: null, reason: 'timeout', at: 't' })
  assert.deepEqual(r, { workflow: 'w', gate: 'g', key: KEY, run: 'x', exit: null, reason: 'timeout', at: 't' })
  assert.equal(readResult(JSON.stringify(r), KEY, 'x').state, 'fail')
})

test('D-3: the outcome of a run: exit passed through, tree changed fails a pass, timeout fails always', () => {
  assert.deepEqual(outcomeOf({ code: 0, timedOut: false }, 'k', 'k'), { exit: 0, status: 0 })
  assert.deepEqual(outcomeOf({ code: 2, timedOut: false }, 'k', 'k'), { exit: 2, status: 2 })
  assert.deepEqual(outcomeOf({ code: 0, timedOut: false }, 'k', 'l'), { exit: 0, reason: 'tree changed', status: 1 })
  assert.deepEqual(outcomeOf({ code: 3, timedOut: false }, 'k', 'l'), { exit: 3, reason: 'tree changed', status: 3 })
  assert.deepEqual(outcomeOf({ code: 0, timedOut: true }, 'k', 'l'), { exit: null, reason: 'timeout', status: 124 })
})

// ---------------------------------------------------------------- placeholders and the runner command (D-3)

test('D-3: {change} and {pr} are filled with a safe name; anything else is left alone', () => {
  assert.deepEqual(fillPlaceholders('openspec validate {change} --strict', { change: 'workflow-engine' }),
    { text: 'openspec validate workflow-engine --strict' })
  assert.deepEqual(fillPlaceholders('gh pr view {pr} {change} {pr}', { pr: 412, change: 'a.b_c' }), { text: 'gh pr view 412 a.b_c 412' })
  assert.deepEqual(fillPlaceholders('echo ${HOME} {a,b} {} {Change}', {}), { text: 'echo ${HOME} {a,b} {} {Change}' })
  assert.deepEqual(fillPlaceholders('make', {}), { text: 'make' })
})

test('D-3: a placeholder with no value or an unsafe one is named, never filled', () => {
  const reason = (text: string, v: Parameters<typeof fillPlaceholders>[1]) => {
    const r = fillPlaceholders(text, v)
    assert.ok('reason' in r, text)
    return r.reason
  }
  assert.match(reason('x {change}', {}), /\{change\}/)
  assert.match(reason('x {pr}', { change: 'c' }), /\{pr\}/)
  assert.match(reason('x {change}', { change: null }), /\{change\}/)
  for (const bad of ['-rf', '', 'a b', 'a;b', '$(x)', '../x', 'a/b', '.hidden', 'a\nb']) {
    assert.match(reason('x {change}', { change: bad }), /\{change\}.*(safe|name)/, JSON.stringify(bad))
  }
  assert.match(reason('x {pr}', { pr: 'one two' }), /\{pr\}/)
})

test('D-3: the runner command line is node, the runner under the plugin root, and <workflow>/<gate>', () => {
  assert.equal(runnerCommand('/p/root', 'rel', 'validated'), 'node /p/root/mods/navigator/gate.mjs rel/validated')
  assert.equal(runnerCommand('/p/my root/', 'rel', 'validated'), `node '/p/my root/mods/navigator/gate.mjs' rel/validated`)
  assert.equal(runnerCommand("/p/it's", 'rel', 'validated'), `node '/p/it'\\''s/mods/navigator/gate.mjs' rel/validated`)
})

test('D-3: the runner takes exactly one argument, <workflow>/<gate>, of safe names', () => {
  assert.deepEqual(parseGateArg(['rel/validated']), { workflow: 'rel', gate: 'validated' })
  assert.deepEqual(parseGateArg(['a.b/c-d_e']), { workflow: 'a.b', gate: 'c-d_e' })
  for (const bad of [[], ['a/b', 'c'], ['rel'], ['rel/a/b'], ['-x/y'], ['x/-y'], ['../x/y'], ['x/..'], [''], ['rel/'], ['/g'], ['rel/ y'], ['a/b;c']]) {
    const r = parseGateArg(bad)
    assert.ok('reason' in r, JSON.stringify(bad))
    assert.ok(r.reason.length > 0)
  }
})

const doc = (gates: Record<string, unknown>, name = 'rel') => ({ name, title: 'T', owner: 'o', activate: { skills: ['o'] },
  phases: [{ id: 'p', owner: 'o', expect: [], gates: Object.keys(gates), enter: {} }], gates })
const resolved = (...docs: object[]) =>
  resolveWorkflows(docs.map((d, i) => ({ path: `w${i}.workflow.json`, text: JSON.stringify(d) })), [])

test('D-3: the runner finds a non-inline check gate of a resolved workflow, with its kill limit', () => {
  const { workflows, errors } = resolved(doc({ validated: { kind: 'check', run: 'make validate' },
    slow: { kind: 'check', run: 'make slow', timeout: 30 }, merged: { kind: 'command', match: 'gh pr merge' },
    approved: { kind: 'check', run: 'true', inline: true }, plain: { kind: 'check', run: 'true', inline: false }, f: { kind: 'file', glob: 'a' } }))
  assert.deepEqual(errors, [])
  assert.deepEqual(findCheck(workflows, 'rel', 'validated'), { run: 'make validate', timeout: 900 })
  assert.deepEqual(findCheck(workflows, 'rel', 'slow'), { run: 'make slow', timeout: 30 })
  assert.deepEqual(findCheck(workflows, 'rel', 'plain'), { run: 'true', timeout: 900 })
  for (const [w, g, re] of [['nope', 'validated', /workflow 'nope'/], ['rel', 'nope', /gate 'nope'/], ['rel', 'merged', /command gate/],
    ['rel', 'f', /file gate/], ['rel', 'approved', /inline/]] as const) {
    const r = findCheck(workflows, w, g)
    assert.ok('reason' in r, `${w}/${g}`)
    assert.match(r.reason, re)
  }
})

// ---------------------------------------------------------------- GatePassed, release moves to the next phase (T-2, T-3)

/** Shaped like T-2's "After" of the release file: `validated` is a check, `approved` an inline check of the merge phase. */
const REL = doc({
  validated: { kind: 'check', run: 'make validate', guards: ['ship', 'merge', 'publish'] },
  approved: { kind: 'check', run: 'test "$(gh pr view {pr} --json reviewDecision -q .reviewDecision)" = APPROVED', inline: true, guards: ['merge'] },
  merged: { kind: 'command', match: 'gh pr merge' },
  published: { kind: 'command', match: 'gh release create' },
  back: { kind: 'command', match: 'gh pr create' },
})
REL.activate = { skills: ['rel-owner', 'rel-validate'] }
REL.phases = [
  { id: 'validate', owner: 'o', expect: [], gates: ['validated'], enter: { skills: ['rel-validate'] } },
  { id: 'merge', owner: 'o', expect: [], gates: ['approved', 'merged'], enter: {} },
  { id: 'publish', owner: 'o', expect: [], gates: ['published'], enter: {} },
  { id: 'back-merge', owner: 'o', expect: [], gates: ['back'], enter: {} },
] as typeof REL.phases

let n = 0
const id = () => `g${++n}`
const passed = (gate: string, workflow = 'rel'): Signal => ({ kind: 'GatePassed', id: id(), workflow, gate, key: KEY, at: 10 })
const start = (...more: Signal[]): NavState => {
  const signals: Signal[] = [
    { kind: 'Started', id: id(), sessionId: 's',interactive: true },
    { kind: 'WorkflowsRead', id: id(), workflows: resolved(REL).workflows, errors: [], mode: 'loose', at: 1 },
    { kind: 'SkillLoaded', id: id(), name: 'rel-validate', at: 2 },
    ...more,
  ]
  return signals.reduce(reduce, EMPTY)
}
const ran = (command: string, extra: Partial<Extract<Signal, { kind: 'ToolRan' }>> = {}): Signal =>
  ({ kind: 'ToolRan', id: id(), command, ok: true, at: 5, ...extra })

test('T-2: the release moves from validate to the next phase when its check passes', () => {
  const s = start()
  assert.equal(s.phase, 'validate')
  const after = reduce(s, passed('validated'))
  assert.equal(after.phase, 'merge')
  assert.equal(after.gates['validated']?.state, 'ok')
  assert.equal(after.gates['validated']?.detail, KEY)
})

test('SC: a typed command passes no check gate, whatever its exit', () => {
  for (const c of ['make validate', 'echo make validate']) {
    const s = reduce(start(), ran(c))
    assert.equal(s.phase, 'validate', c)
    assert.notEqual(s.gates['validated']?.state, 'ok', c)
  }
})

test('T-3: GatePassed clears the warnings of its gate, as other passes do', () => {
  const left = start(ran('gh release create v1.0.0'))
  assert.equal(left.phase, 'back-merge')
  assert.ok(left.warnings.some(w => w.key === 'process:gate:validate:validated'))
  const after = reduce(left, passed('validated'))
  assert.ok(!after.warnings.some(w => w.key === 'process:gate:validate:validated'))
  assert.ok(after.warnings.some(w => w.key === 'process:gate:merge:merged'), 'another gate keeps its warning')
})

test('T-3: GatePassed for another workflow, a gate that is no check or no gate at all changes nothing', () => {
  const s = start()
  for (const sig of [passed('validated', 'other'), passed('merged'), passed('nope')]) {
    const after = reduce(s, sig)
    assert.equal(after.phase, 'validate')
    assert.deepEqual(after.gates, s.gates)
    assert.deepEqual(after.warnings, s.warnings)
  }
  assert.equal(reduce(EMPTY, passed('validated')).phase, null, 'no active workflow')
})

test('T-3: the same GatePassed is applied once', () => {
  const sig = passed('validated')
  const once = reduce(start(), sig)
  assert.equal(reduce(once, sig), once)
})

test('DD-17: leaving a phase without its check passed warns that the check has not passed, with a remedy', () => {
  const left = start(ran('gh release create v1.0.0'))
  const w = left.warnings.find(x => x.key === 'process:gate:validate:validated')
  assert.ok(w)
  assert.match(w.message, /validated/)
  assert.match(w.message, /check has not passed/)
  assert.doesNotMatch(w.message, /consent/)
  assert.equal(w.remedy, 'navigator validate')
  assert.ok(left.warnings.some(x => x.key === 'process:gate:merge:merged'), 'a skipped phase too')
  assert.ok(!left.warnings.some(x => x.key === 'process:gate:merge:approved'), 'an inline check is run live, never stored')
})

test('DD-17: a passed check goes stale after an edit, as a passed command gate does', () => {
  const s = reduce(start(), passed('validated'))
  assert.equal(s.gates['validated']?.state, 'ok')
  const edited = reduce(s, { kind: 'FileTouched', id: id(), path: 'src/a.ts', at: 20 })
  assert.equal(edited.gates['validated']?.state, 'stale')
})

test('#457: a hand-over note keeps a passed check, as the tree key does; tasks.md, evidence and other notes make it stale', () => {
  const after = (path: string) =>
    reduce(reduce(start(), passed('validated')), { kind: 'FileTouched', id: id(), path, at: 20 }).gates['validated']?.state
  assert.equal(after('openspec/changes/x/handover.md'), 'ok')
  for (const p of ['openspec/changes/x/tasks.md', 'openspec/changes/x/evidence/a.md',
    'openspec/changes/archive/2026-01-01-x/handover.md', 'docs/handover.md']) assert.equal(after(p), 'stale', p)
})

// ---------------------------------------------------------------- validate and the fixer bound (DD-17)

const withPhase = (workflowDoc: object, phase: string, root = '/r'): NavState => {
  const { workflows } = resolved(workflowDoc)
  return { ...EMPTY, root: { path: root, common: `${root}/.git`, branch: 'x' }, workflows, workflow: 'rel', phase }
}

test('DD-17: /navigator validate runs a check gate through the runner, never its run directly', () => {
  const s = withPhase(REL, 'validate')
  assert.deepEqual(validatePlan(s, '/plug'), { root: '/r', runs: ['node /plug/mods/navigator/gate.mjs rel/validated'] })
  assert.deepEqual(validateRuns(s, '/plug'), ['node /plug/mods/navigator/gate.mjs rel/validated'])
})

test('DD-17: an inline check is not run by validate; with no plugin root a check gate is named as missing its runner', () => {
  assert.deepEqual(validateRuns(withPhase(REL, 'merge'), '/plug'), [])
  const plan = validatePlan(withPhase(REL, 'validate'))
  assert.ok('reply' in plan)
  assert.match(plan.reply, /runner/)
  assert.match(plan.reply, /plugin root/)
})

const thresholds = JSON.parse(await readFile(join(import.meta.dirname, '..', '..', '..', 'skills/guardrails/assets/session-thresholds.json'), 'utf8'))
const fixerWf = (full: unknown) => ({ ...doc({ 'full-gates': full }), activate: { skills: ['o'] } })
const fixerState = (full: unknown) => [
  { kind: 'Started', id: id(), sessionId: 's',interactive: true },
  { kind: 'ThresholdsRead', id: id(), raw: thresholds },
  { kind: 'WorkflowsRead', id: id(), workflows: resolved(fixerWf(full)).workflows, errors: [], mode: 'loose', at: 1 },
  { kind: 'SkillLoaded', id: id(), name: 'o', at: 2 },
] as Signal[]
const bound = (s: NavState) => s.warnings.filter(w => w.key.startsWith('hygiene:fixer-bound'))
const times = (command: string, count: number) => Array.from({ length: count }, () => ran(command, { agentId: 'f1' }))

test('DD-17: the fixer bound counts a check gate typed as its run and as the runner command', () => {
  const check = { kind: 'check', run: 'make check-all' }
  const run = (...sigs: Signal[]) => [...fixerState(check), ...sigs].reduce(reduce, EMPTY)
  assert.equal(bound(run(...times('make check-all', 3))).length, 0)
  assert.equal(bound(run(...times('make check-all', 4))).length, 1)
  assert.equal(bound(run(...times('node /p/mods/navigator/gate.mjs rel/full-gates', 4))).length, 1)
  assert.equal(bound(run(...times(`node '/p/my root/mods/navigator/gate.mjs' rel/full-gates`, 4))).length, 1)
  assert.equal(bound(run(...times('make check-all', 2), ...times('node /p/mods/navigator/gate.mjs rel/full-gates', 2))).length, 1, 'both count')
  assert.equal(bound(run(...times('node /p/mods/navigator/gate.mjs rel/other', 6))).length, 0)
  assert.equal(bound(run(...times('make check-all-more', 6))).length, 0)
})

test('DD-17: the fixer bound reads a command gate by the command matcher, not the raw regex', () => {
  const command = { kind: 'command', match: '\\bmake check-all\\b' }
  const run = (...sigs: Signal[]) => [...fixerState(command), ...sigs].reduce(reduce, EMPTY)
  assert.equal(bound(run(...times('cd x && make check-all', 4))).length, 1, 'at the start of a segment')
  assert.equal(bound(run(...times('echo make check-all', 4))).length, 0, 'typed text is no run')
})

test('DD-17: a placeholder of the gate\'s run matches a name of the safe kind in the typed command', () => {
  const run = (...sigs: Signal[]) => [...fixerState({ kind: 'check', run: 'openspec validate {change} --strict' }), ...sigs].reduce(reduce, EMPTY)
  assert.equal(bound(run(...times('openspec validate workflow-engine --strict', 4))).length, 1)
})

test('DD-17: checkMatches reads the gate\'s run and the runner command, at the start of a segment', () => {
  const g = { kind: 'check', run: 'make validate' } as const
  assert.ok(checkMatches('rel', 'validated', g, 'make validate'))
  assert.ok(checkMatches('rel', 'validated', g, 'cd x && make validate'))
  assert.ok(checkMatches('rel', 'validated', g, 'node /p/mods/navigator/gate.mjs rel/validated'))
  assert.ok(!checkMatches('rel', 'validated', g, 'echo make validate'))
  assert.ok(!checkMatches('rel', 'validated', g, 'make validated'))
  assert.ok(!checkMatches('rel', 'validated', g, 'node /p/mods/navigator/gate.mjs rel/validated2'))
  assert.ok(!checkMatches('rel', 'validated', g, 'node /p/mods/navigator/gate.mjs other/validated'))
})

test('DD-17: a dry run of a `make` check is no run of it; `-n` of another tool is its own option', () => {
  const make = { kind: 'check', run: 'make validate' } as const
  for (const c of ['make validate -n', 'make validate --dry-run', 'make validate --just-print', 'make -n validate && make validate -n']) {
    assert.ok(!checkMatches('rel', 'validated', make, c), c)
  }
  assert.ok(checkMatches('rel', 'validated', make, 'make validate 2>&1 | tail -5'))
  assert.ok(checkMatches('rel', 'validated', { kind: 'check', run: 'pytest' }, 'pytest -n 4'))
})
