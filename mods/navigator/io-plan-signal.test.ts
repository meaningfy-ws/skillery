// Adversarial tests (stage 2, security lens) for io.ts `readPlanSignal`: the `git diff --numstat` subprocess and its failure paths.
// io.ts imports the engine package `claude-code`, absent under node: a resolve hook stands it in with three inert functions.

import { test, before } from 'node:test'
import assert from 'node:assert/strict'
import { register } from 'node:module'
import { EMPTY, type NavState, type Signal, type Workflow } from './lib/state.ts'

const STUB = 'data:text/javascript,' + encodeURIComponent(
  'export const atom=(k,i)=>({k,i});export const read=async($)=>$.__state;export const update=async()=>{}')
const HOOKS = 'data:text/javascript,' + encodeURIComponent(
  `export async function resolve(s,c,n){return s==='claude-code'?{url:${JSON.stringify(STUB)},shortCircuit:true}:n(s,c)}`)

type Run = { argv: string[]; cwd?: string }
type Reply = { exitCode: number; stdout: string }
let readPlanSignal: (typeof import('./io.ts'))['readPlanSignal']

before(async () => {
  register(HOOKS)
  readPlanSignal = (await import('./io.ts')).readPlanSignal
})

const ROOT = '/repo'
const SHA = 'a'.repeat(40)
const WF: Workflow = { name: 'w', title: 't', owner: 'o', activate: {}, phases: [], reviews: {
  'VERY LARGE': { challenge: 'c', reviewers: 2, ux: null, check: 'c', checker: true, tester: null,
    small_stage: { max_added_lines: 150, reviewers: 0, lenses: [], exclude: ['tests/', '-x/'] } },
  LARGE: { challenge: 'c', reviewers: 2, ux: null, check: 'c', checker: true, tester: null } } } as unknown as Workflow

const nav = (appetite = 'VERY LARGE', over: Partial<NavState> = {}): NavState => ({ ...EMPTY, workflows: [WF],
  root: { path: ROOT, common: `${ROOT}/.git`, branch: 'feature/x' },
  change: { id: 'x', appetite, done: 0, total: 1, groups: [], planHash: '', hasDesign: false, hasTasks: false, archived: false },
  ...over } as NavState)

/** Runs readPlanSignal against a fake engine whose `git` answers by sub-command; returns the signal and every argv run. */
async function run(reply: { mergeBase?: Reply; numstat?: Reply; diff?: Reply }, state: NavState = nav()) {
  const calls: Run[] = []
  const ok = (stdout: string): Reply => ({ exitCode: 0, stdout })
  const $ = { __state: state,
    process: { run: async (argv: string[], o?: { cwd?: string }) => {
      calls.push({ argv, cwd: o?.cwd })
      const sub = argv[1]
      if (sub === 'merge-base') return reply.mergeBase ?? ok(`${SHA}\n`)
      if (sub === 'diff' && argv.includes('--numstat')) return reply.numstat ?? ok('')
      if (sub === 'diff' && argv.includes('-U0')) return reply.diff ?? ok('')
      return ok('')
    } },
    fs: { exists: async () => false, read: async () => '' } }
  const sig = (await readPlanSignal($ as never, 'plan:t')) as Extract<Signal, { kind: 'PlanRead' }>
  return { sig, calls }
}
const numstatCall = (calls: Run[]) => calls.find(c => c.argv.includes('--numstat'))

test('ATTACK argv: the numstat subprocess is a fixed git argv list, run in the repo root, with no shell and no exclude entry in it', async () => {
  const { calls } = await run({ numstat: { exitCode: 0, stdout: '5\t0\tsrc/a.py\n' } })
  const c = numstatCall(calls)!
  assert.deepEqual(c.argv, ['git', 'diff', '--numstat', `${SHA}...HEAD`])
  assert.equal(c.cwd, ROOT)
  for (const call of calls) {
    assert.equal(call.argv[0], 'git')
    assert.ok(!call.argv.some(a => a.includes('tests/') || a.includes('-x/')), `exclude leaked into argv: ${call.argv}`)
    assert.ok(!call.argv.some(a => /[;&|`$<>\n]/.test(a)), `shell metacharacter in argv: ${call.argv}`)
  }
})

test('ATTACK argv: a hostile exclude entry (shell text, option lookalike) never reaches any subprocess', async () => {
  const bad = ['$(touch /tmp/pwn)/', '--output=/tmp/x/', '`id`/', 'a b;c/']
  const wf = { ...WF, reviews: { 'VERY LARGE': { ...WF.reviews!['VERY LARGE']!, small_stage: { max_added_lines: 150, reviewers: 0, lenses: [], exclude: bad } } } } as Workflow
  const { calls } = await run({}, nav('VERY LARGE', { workflows: [wf] }))
  for (const call of calls) for (const b of bad) assert.ok(!call.argv.some(a => a.includes(b)), `${b} in ${call.argv}`)
})

test('ATTACK argv: a merge-base answer that looks like an option cannot become an argv element starting with a dash', { todo: 'F1 under the floor, review-restructure DD-12' }, async () => {
  const { calls } = await run({ mergeBase: { exitCode: 0, stdout: '--output=/tmp/pwn\n' } })
  for (const c of calls) for (const a of c.argv.slice(2)) {
    if (a.startsWith('-')) assert.ok(['--numstat', '--name-only', '-U0', '--porcelain'].includes(a), `option injected through the base: ${a}`)
  }
})

test('ATTACK argv: a multi-line merge-base answer is not spliced into one revision argument', { todo: 'F1 under the floor, review-restructure DD-12' }, async () => {
  const { calls } = await run({ mergeBase: { exitCode: 0, stdout: `${SHA}\nrm -rf x\n` } })
  for (const c of calls) assert.ok(!c.argv.some(a => a.includes('\n')), `newline in argv: ${JSON.stringify(c.argv)}`)
})

test('the plan signal counts with the exclude of the active review set, on the merge base of the plan drift reads', async () => {
  const stat = '10\t0\ttests/a.py\n7\t0\tskills/x/SKILL.md\n3\t0\t-x/y.py\n'
  const { sig, calls } = await run({ numstat: { exitCode: 0, stdout: stat } })
  assert.equal(sig.smallAdded, 7)
  const ranges = calls.filter(c => c.argv[1] === 'diff').map(c => c.argv.at(-1))
  assert.deepEqual([...new Set(ranges)], [`${SHA}...HEAD`])
  assert.equal(calls.filter(c => c.argv[1] === 'diff' && c.argv.includes('-U0')).length, 1)
})

test('an appetite without a small_stage excludes nothing: every numstat line counts', async () => {
  const { sig } = await run({ numstat: { exitCode: 0, stdout: '10\t0\ttests/a.py\n7\t0\tdocs/b.md\n' } }, nav('LARGE'))
  assert.equal(sig.smallAdded, 17)
})

test('plan drift still reads the capped -U0 diff: added lines come from it, not from numstat', async () => {
  const diff = '+++ b/src/a.py\n@@ -0,0 +1,2 @@\n+one\n+two\n'
  const { sig } = await run({ diff: { exitCode: 0, stdout: diff }, numstat: { exitCode: 0, stdout: '900\t0\tsrc/a.py\n' } })
  assert.equal(sig.added, 2)
  assert.equal(sig.smallAdded, 900)
})

test('FAIL-SAFE numstat exits non-zero: the stage is not shown as small (smallAdded null, not 0)', async () => {
  const { sig } = await run({ numstat: { exitCode: 128, stdout: '' } })
  assert.equal(sig.smallAdded, null)
})

test('FAIL-SAFE numstat prints garbage: the stage is not shown as small', async () => {
  const { sig } = await run({ numstat: { exitCode: 0, stdout: 'fatal: bad revision\nusage: git diff\n' } })
  assert.equal(sig.smallAdded, null)
})

test('FAIL-SAFE no base ref found (every merge-base fails, range HEAD...HEAD): the stage is not shown as small', async () => {
  const { sig, calls } = await run({ mergeBase: { exitCode: 1, stdout: '' } })
  assert.equal(numstatCall(calls)!.argv.at(-1), 'HEAD...HEAD')
  assert.equal(sig.smallAdded, null)
})

test('FAIL-SAFE a merge-base that exits 0 with empty output is not taken as a base', async () => {
  const { calls } = await run({ mergeBase: { exitCode: 0, stdout: '\n' } })
  assert.notEqual(numstatCall(calls)!.argv.at(-1), '...HEAD')
})
