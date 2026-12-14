import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { EMPTY, reduce, type Change, type NavState, type Signal, type Workflow } from './state.ts'
import { decideArchive, decideCommit, decideSpawn, isWarned, reminder, WARN_TAIL } from './strict.ts'
import { resolveWorkflows } from './workflow.ts'

const REPO = join(import.meta.dirname, '..', '..', '..')
const path = 'skills/epic-delivery/assets/workflows/epic-delivery.workflow.json'
const { workflows } = resolveWorkflows([{ path, text: readFileSync(join(REPO, path), 'utf8') }], [])
let n = 0
const id = () => `s${++n}`
const change: Change = { id: 'x', appetite: 'SMALL', done: 3, total: 9, groups: [], planHash: '', hasDesign: true, hasTasks: true, archived: false }
const started = (): Signal => ({ kind: 'Started', id: id(), sessionId: 's', interactive: true })
// DD-32: the shipped epic-delivery workflow is a building one, where a commit or an archive warns; the deny texts
// are tested on the same workflow marked shaping, where they still deny.
const held: Workflow[] = workflows.map(w => ({ ...w, stage: 'shaping' }))
const read = (mode: 'loose' | 'strict', wfs = held): Signal[] => [
  { kind: 'WorkflowsRead', id: id(), workflows: wfs, errors: [], mode, at: 1 },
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

test('D-39 the default is loose: EMPTY, and a repository whose files name no mode; a file naming strict opts in', () => {
  assert.equal(EMPTY.mode.repo, 'loose')
  const defaults = [{ path, text: readFileSync(join(REPO, path), 'utf8') }]
  assert.equal(resolveWorkflows(defaults, []).mode, 'loose')
  const optIn = [{ path: 'docs/navigator/x.workflow.json', text: '{"name": "epic-delivery", "extends": "epic-delivery", "mode": "strict"}' }]
  const mode = resolveWorkflows(defaults, optIn).mode
  assert.equal(mode, 'strict')
  const build = (m: 'loose' | 'strict') => run(started(), { kind: 'WorkflowsRead', id: id(), workflows, errors: [], mode: m, at: 1 },
    { kind: 'ChangeRead', id: id(), change, openChanges: 1, at: 2 }, { kind: 'SkillLoaded', id: id(), name: 'epic-delivery', at: 3 })
  // epic-delivery is a building workflow: strict warns there (DD-32); loose says nothing
  assert.ok('warn' in decideCommit(build(mode)))
  assert.deepEqual(decideCommit(build('loose')), { allow: true })
})

test('DD-32 building: a commit or an archive that breaks the workflow is allowed with a warning that names the keys to record', () => {
  const s = run(started(), ...read('strict', workflows))
  const d = decideCommit(s)
  assert.ok('warn' in d && !('deny' in d))
  assert.equal(d.warn, 'navigator (strict, navigator-strict-commit): commit in apply without test-driven-development. ' +
    'Allowed in the building phase with a warning: it is recorded in deviations.md; list it in the PR body and the acceptance demo.')
  assert.deepEqual(d.keys, ['process:missing:apply:test-driven-development'])
  const a = decideArchive(run(started(), ...read('strict', workflows), { kind: 'ToolRan', id: id(), command: 'git commit -m x', ok: true, at: 5 }))
  assert.ok('warn' in a && a.warn.includes('navigator-strict-archive') && a.keys.length > 0 && a.warn.endsWith(WARN_TAIL))
  // accepted, or loose: a plain allow
  assert.deepEqual(decideCommit(reduce(s, { kind: 'Accepted', id: id(), keys: d.keys })), { allow: true })
  assert.deepEqual(decideCommit(run(started(), ...read('loose', workflows))), { allow: true })
})

test('D-39 a malformed repository file keeps the repository strict: its mode text is not read', () => {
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
  assert.deepEqual(loose.mode, { repo: 'strict', session: 'loose' })
  assert.ok(denied(decideCommit(run(started(), ...read('strict'), started(), ...read('strict')))))
})

test('the Mode switch works both ways: a loose repo can try strict for the session (DD-35)', () => {
  const s = reduce(run(started(), ...read('loose')), { kind: 'SetMode', id: id(), mode: 'strict' })
  assert.ok(denied(decideCommit(s)))
  assert.deepEqual(s.mode, { repo: 'loose', session: 'strict' })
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

test('DD-32 spawn: an over-spawn or a model above the caller\'s is denied whatever the mode, with no accept line and no question', () => {
  const over = { key: 'process:overspawn:t1', message: 'over-spawn: 6 reviewers in one turn, SMALL calls for 1', remedy: null, owner: 'epic-delivery' }
  const d = decideSpawn(over, null)
  assert.ok('deny' in d)
  assert.equal(d.deny, 'navigator (navigator-strict-spawn): over-spawn: 6 reviewers in one turn, SMALL calls for 1. Spawn no more than that.')
  assert.equal(d.person, '')
  const m = decideSpawn(null, { asked: 'opus', allowed: 'sonnet' })
  assert.ok('deny' in m)
  assert.equal(m.deny, "navigator (navigator-strict-spawn): the spawn asks for opus, above the caller's model. Use sonnet, or a lower model.")
  assert.equal(m.person, '')
  assert.deepEqual(decideSpawn(null, null), { allow: true })
})

test('isWarned tells a warning from an allow and a denial', () => {
  assert.ok(isWarned({ allow: true, warn: 'w', keys: ['k'] }))
  assert.ok(!isWarned({ allow: true }))
  assert.ok(!isWarned({ deny: 'd', person: 'p' }))
})

test('the reminder is built from file data only', () => {
  assert.equal(reminder(run(started(), ...read('strict'))),
    'Phase apply of EPIC delivery (owner skill: epic-delivery). Expected: test-driven-development, cosmic-python, meaningfy-code-review, verification-before-completion. ' +
    'Gates: full-gates. Workflow file: skills/epic-delivery/assets/workflows/epic-delivery.workflow.json.')
  assert.equal(reminder(run(started(), ...read('loose'))), null)
})

test('D-14 the reminder names the runner command of each stored check gate of the phase, never an inline or a command gate', () => {
  const withChecks: Workflow[] = held.map(w => ({ ...w,
    gates: { ...w.gates, stored: { kind: 'check', run: 'make a' }, live: { kind: 'check', run: 'make b', inline: true },
      typed: { kind: 'command', match: 'make c', run: 'make c' } },
    phases: w.phases.map(p => (p.gates?.includes('full-gates') ? { ...p, gates: [...p.gates, 'stored', 'live', 'typed'] } : p)) }))
  const s = run(started(), ...read('strict', withChecks))
  const text = reminder(s, '/p/root')!
  // full-gates is a stored check itself now, so it comes first, then the added one
  assert.match(text, / Run: node \/p\/root\/mods\/navigator\/gate\.mjs epic-delivery\/full-gates; node \/p\/root\/mods\/navigator\/gate\.mjs epic-delivery\/stored\.$/)
  assert.doesNotMatch(text.split(' Run: ')[1]!, /\/live|typed/)
  assert.doesNotMatch(reminder(s)!, /Run:/, 'no plugin root, no command')
  assert.match(reminder(run(started(), ...read('strict')), '/p/root')!, / Run: node \/p\/root\/mods\/navigator\/gate\.mjs epic-delivery\/full-gates\.$/, 'the real apply phase')
  const none: Workflow[] = held.map(w => ({ ...w, phases: w.phases.map(p => ({ ...p, gates: (p.gates ?? []).filter(g => g !== 'full-gates') })) }))
  assert.doesNotMatch(reminder(run(started(), ...read('strict', none)), '/p/root')!, /Run:/, 'no check gate, no command')
})

test('commands are matched where they start: quotes and greps are not commits; env prefixes are (DD-41)', async () => {
  const { isArchive, isCommit } = await import('./workflow.ts')
  assert.ok(isCommit('git commit -m x') && isCommit('cd a && git -C b commit') && isCommit('FOO=1 git commit -m x'))
  assert.ok(!isCommit('echo "a; git commit -m x"') && !isCommit("grep -rn 'git commit' docs") && !isCommit('echo git commit'))
  assert.ok(isArchive('openspec archive x') && !isArchive('gh pr create --body "then openspec archive"'))
})
