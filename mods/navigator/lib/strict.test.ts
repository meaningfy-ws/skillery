import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { EMPTY, reduce, type Change, type NavState, type Signal } from './state.ts'
import { decideArchive, decideCommit, decideSpawn, reminder } from './strict.ts'
import { modeText } from './view.ts'
import { resolveWorkflows } from './workflow.ts'

const REPO = join(import.meta.dirname, '..', '..', '..')
const path = 'skills/epic-delivery/assets/workflows/epic-delivery.workflow.json'
const { workflows } = resolveWorkflows([{ path, text: readFileSync(join(REPO, path), 'utf8') }], [])
let n = 0
const id = () => `s${++n}`
const change: Change = { id: 'x', appetite: 'SMALL', done: 3, total: 9, groups: [], planHash: '', hasDesign: true, hasTasks: true, archived: false }
const started = (): Signal => ({ kind: 'Started', id: id(), sessionId: 's', band: 'folded', statusLine: true, interactive: true })
const read = (mode: 'loose' | 'strict'): Signal[] => [
  { kind: 'WorkflowsRead', id: id(), workflows, errors: [], mode, at: 1 },
  { kind: 'ChangeRead', id: id(), change, openChanges: 1, at: 2 },
  { kind: 'SkillLoaded', id: id(), name: 'epic-delivery', at: 3 },
]
const run = (...signals: Signal[]): NavState => signals.reduce(reduce, EMPTY)
const denied = (d: ReturnType<typeof decideCommit>) => 'deny' in d

// A way out the model must never read (D-6): a verb, an accept, loose, a mode switch or a key to accept.
const WAY_OUT = /navigator:|accept|loose|\/navigator mode|process:missing/i

test('TC-04 (b), D-6 strict: the first commit without test-driven-development is denied; the model gets the rule, what failed and what to run', () => {
  const d = decideCommit(run(started(), ...read('strict')))
  assert.ok('deny' in d)
  assert.equal(d.deny, 'navigator (strict, navigator-strict-commit): commit in apply without test-driven-development. Run /test-driven-development.')
  assert.doesNotMatch(d.deny, WAY_OUT)
})

test('D-6 the message for the person holds the exact accept line per open key and the loose line, and only that', () => {
  const s = run(started(), ...read('strict'))
  const d = decideCommit(s)
  assert.ok('deny' in d)
  const lines = d.person.split('\n')
  const accepts = lines.filter(l => l.startsWith('navigator: accept '))
  assert.ok(accepts.length >= 1)
  assert.ok(accepts.every(l => /^navigator: accept \S+ "<reason>"$/.test(l)))
  assert.ok(accepts.includes('navigator: accept process:missing:apply:test-driven-development "<reason>"'))
  assert.equal(lines.at(-1), 'navigator: loose')
  assert.doesNotMatch(d.person, /\/navigator/)
})

test('DD-18 the in-app module also tells the person the /navigator lines it understands today; the model never sees them', () => {
  const d = decideCommit(run(started(), ...read('strict')), { slash: true })
  assert.ok('deny' in d)
  assert.ok(d.person.includes('/navigator accept process:missing:apply:test-driven-development "<reason>"'))
  assert.ok(d.person.includes('/navigator mode loose'))
  assert.ok(d.person.includes('navigator: loose'))
  assert.doesNotMatch(d.deny, WAY_OUT)
})

test('DD-5 in Orca the model is told to ask the person, who can type /navigator; elsewhere it is not', () => {
  const s = run(started(), ...read('strict'))
  const orca = decideCommit(s, { orca: true })
  assert.ok('deny' in orca)
  assert.ok(orca.deny.endsWith('ask the person; they can type `/navigator`'), orca.deny)
  assert.match(orca.deny, /^navigator \(strict, navigator-strict-commit\): commit in apply without test-driven-development\. /)
  assert.doesNotMatch(orca.deny.replace('`/navigator`', ''), WAY_OUT)
  const plain = decideCommit(s)
  assert.ok('deny' in plain)
  assert.doesNotMatch(plain.deny, /\/navigator|ask the person/)
  // a drift with no command to run: the model is told to ask the person
  const archive = decideArchive(run(started(), ...read('strict'), { kind: 'ToolRan', id: id(), command: 'git commit -m x', ok: true, at: 5 }))
  assert.ok('deny' in archive)
  assert.doesNotMatch(archive.deny, WAY_OUT)
})

test('D-6 the default is strict: EMPTY, and a repository whose files name no mode', () => {
  assert.equal(EMPTY.mode.repo, 'strict')
  const mode = resolveWorkflows([{ path, text: readFileSync(join(REPO, path), 'utf8') }], []).mode
  assert.equal(mode, 'strict')
  const s = run(started(), { kind: 'WorkflowsRead', id: id(), workflows, errors: [], mode, at: 1 },
    { kind: 'ChangeRead', id: id(), change, openChanges: 1, at: 2 }, { kind: 'SkillLoaded', id: id(), name: 'epic-delivery', at: 3 })
  assert.ok(denied(decideCommit(s)))
})

test('D-6 a malformed repository file keeps the repository strict: its mode text is not read', () => {
  const bad = resolveWorkflows([{ path, text: readFileSync(join(REPO, path), 'utf8') }],
    [{ path: 'docs/navigator/x.workflow.json', text: '{"name": "epic-delivery", "extends": "epic-delivery", "mode": "loose", "title": 3}' }])
  assert.equal(bad.mode, 'strict')
  assert.equal(bad.errors.length, 1)
})

test('TC-04 (c) strict after test-driven-development loads: allowed', () => {
  assert.deepEqual(decideCommit(run(started(), ...read('strict'), { kind: 'SkillLoaded', id: id(), name: 'test-driven-development', at: 4 })), { allow: true })
})

test('TC-04 (a) loose never decides against a commit', () => {
  assert.deepEqual(decideCommit(run(started(), ...read('loose'))), { allow: true })
})

test('TC-14 strict: deny; drop to loose: allow; a new session is strict again', () => {
  const s = run(started(), ...read('strict'))
  assert.ok(denied(decideCommit(s)))
  const loose = reduce(s, { kind: 'SetMode', id: id(), mode: 'loose' })
  assert.deepEqual(decideCommit(loose), { allow: true })
  assert.equal(modeText(loose), '○ loose (strict dropped)')
  assert.ok(denied(decideCommit(run(started(), ...read('strict'), started(), ...read('strict')))))
})

test('the Mode switch works both ways: a loose repo can try strict for the session (DD-35)', () => {
  const s = reduce(run(started(), ...read('loose')), { kind: 'SetMode', id: id(), mode: 'strict' })
  assert.ok(denied(decideCommit(s)))
  assert.equal(modeText(s), '● strict (this session)')
  assert.equal(reduce(s, { kind: 'SetMode', id: id(), mode: 'loose' }).mode.session, null)
})

test('an accepted key is not denied again', () => {
  const s = reduce(run(started(), ...read('strict')),
    { kind: 'Accepted', id: id(), keys: ['process:missing:apply:test-driven-development'] })
  assert.deepEqual(decideCommit(s), { allow: true })
})

test('archive is denied while plan or process drift is open, allowed once accepted', () => {
  const s = run(started(), ...read('strict'), { kind: 'ToolRan', id: id(), command: 'git commit -m x', ok: true, at: 5 })
  const d = decideArchive(s)
  assert.ok('deny' in d && d.deny.includes('navigator-strict-archive'))
  const ok = reduce(s, { kind: 'Accepted', id: id(), keys: s.warnings.map(w => w.key) })
  assert.deepEqual(decideArchive(ok), { allow: true })
})

test('spawn: an over-spawn is denied, a model above the parent is denied (never rewritten), loose does neither', () => {
  const s = run(started(), ...read('strict'))
  const over = { key: 'process:overspawn:t1', message: '6 reviewers, SMALL allows 1', remedy: null, owner: 'epic-delivery' }
  const d = decideSpawn(s, over, null)
  assert.ok('deny' in d)
  assert.equal(d.deny, 'navigator (strict, navigator-strict-spawn): 6 reviewers, SMALL allows 1. Ask the person.')
  assert.equal(d.person, 'navigator (strict): to go on anyway, the person types one of these lines:\nnavigator: accept process:overspawn:t1 "<reason>"\nnavigator: loose')
  const above = { asked: 'opus', allowed: 'sonnet' }
  const m = decideSpawn(s, null, above)
  assert.ok('deny' in m)
  assert.equal(m.deny, "navigator (strict, navigator-strict-spawn): the spawn asks for opus, above the caller's model. Use sonnet, or a lower model.")
  assert.equal(m.person, 'navigator (strict): to go on anyway, the person types one of these lines:\nnavigator: loose')
  assert.deepEqual(decideSpawn(run(started(), ...read('loose')), over, above), { allow: true })
})

test('the reminder is built from file data only', () => {
  assert.equal(reminder(run(started(), ...read('strict'))),
    'Phase apply of EPIC delivery (owner skill: epic-delivery). Expected: test-driven-development, cosmic-python, meaningfy-code-review, verification-before-completion. ' +
    'Gates: full-gates. Workflow file: skills/epic-delivery/assets/workflows/epic-delivery.workflow.json.')
  assert.equal(reminder(run(started(), ...read('loose'))), null)
})

test('commands are matched where they start: quotes and greps are not commits; env prefixes are (DD-41)', async () => {
  const { isArchive, isCommit } = await import('./workflow.ts')
  assert.ok(isCommit('git commit -m x') && isCommit('cd a && git -C b commit') && isCommit('FOO=1 git commit -m x'))
  assert.ok(!isCommit('echo "a; git commit -m x"') && !isCommit("grep -rn 'git commit' docs") && !isCommit('echo git commit'))
  assert.ok(isArchive('openspec archive x') && !isArchive('gh pr create --body "then openspec archive"'))
})
