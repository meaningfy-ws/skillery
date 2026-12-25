import { test } from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { CHECK_TIMEOUT_S, LENSES, namesIn, parseWorkflow, resolveWorkflows, workflowError, type Source } from './workflow.ts'
import type { Workflow } from './state.ts'

const REPO = join(import.meta.dirname, '..', '..', '..')

const minimal = (over: object = {}) => JSON.stringify({
  name: 'epic-delivery', title: 'T', owner: 'epic-delivery', activate: {},
  phases: [{ id: 'apply', owner: 'epic-delivery', expect: [], enter: {} }], ...over })
const src = (path: string, text: string): Source => ({ path, text })

test('TC-09 a repo file with a default name replaces it; a malformed one is reported and the default stays', () => {
  const def = src('default/epic-delivery.workflow.json', minimal())
  const own = resolveWorkflows([def], [src('docs/navigator/b.workflow.json', minimal({ title: 'Ours' }))])
  assert.equal(own.workflows[0]!.title, 'Ours')
  assert.deepEqual(own.errors, [])

  const bad = resolveWorkflows([def], [src('docs/navigator/bad.workflow.json', '{"name": "epic-delivery", "title": 3}')])
  assert.equal(bad.workflows[0]!.title, 'T')
  assert.deepEqual(bad.errors, ["workflow file docs/navigator/bad.workflow.json: missing 'owner'"])
})

test('an extends file replaces only the fields it gives', () => {
  const r = resolveWorkflows([src('d', minimal())],
    [src('r', '{"name": "epic-delivery", "extends": "epic-delivery", "title": "Ours"}')])
  assert.deepEqual(r.errors, [])
  assert.equal(r.workflows[0]!.title, 'Ours')
  assert.equal(r.workflows[0]!.owner, 'epic-delivery')
})

// D-39 (was D-6): loose unless a valid repository file names strict. Failure: a way to loose past a strict file.
test('D-39: no file, or no mode, is loose; a valid file naming strict is strict; a valid loose file stays loose', () => {
  const ext = (mode: string) => src('r', `{"name": "epic-delivery", "extends": "epic-delivery"${mode ? `, "mode": "${mode}"` : ''}}`)
  assert.equal(resolveWorkflows([src('d', minimal())], []).mode, 'loose')
  assert.equal(resolveWorkflows([src('d', minimal())], [ext('')]).mode, 'loose')
  assert.equal(resolveWorkflows([src('d', minimal())], [ext('loose')]).mode, 'loose')
  const strict = resolveWorkflows([src('d', minimal())], [ext('strict')])
  assert.deepEqual(strict.errors, [])
  assert.equal(strict.mode, 'strict')
  assert.equal(resolveWorkflows([src('d', minimal())], [src('r', minimal({ name: 'ours', mode: 'strict' }))]).mode, 'strict')
  // one file says loose, another says strict: the explicit strict stays
  assert.equal(resolveWorkflows([src('d', minimal())], [ext('loose'), src('s', minimal({ name: 'ours', mode: 'strict' }))]).mode, 'strict')
})

test('D-39, error matrix: a malformed repository file is reported and the repository stays strict, whatever its mode text', () => {
  for (const text of ['{"name": "epic-delivery", "mode": "loose", "title": 3}', '{"name": "x", "extends": "nope", "mode": "loose"}',
    '{"mode": "loose"', '{"name": "epic-delivery", "extends": "epic-delivery", "mode": "LOOSE"}', '{"name": "x", "title": 3}']) {
    const r = resolveWorkflows([src('d', minimal())], [src('docs/navigator/bad.workflow.json', text)])
    assert.equal(r.mode, 'strict', text)
    assert.equal(r.errors.length, 1, text)
    assert.match(r.errors[0]!, /^workflow file docs\/navigator\/bad\.workflow\.json: /)
  }
})

test('a repo file with a new name adds a workflow; one extending an unknown name is reported', () => {
  const r = resolveWorkflows([src('d', minimal())], [src('r', minimal({ name: 'ours' })),
    src('x', '{"name": "x", "extends": "nope"}')])
  assert.deepEqual(r.workflows.map(w => w.name), ['epic-delivery', 'ours'])
  assert.deepEqual(r.errors, ["workflow file x: extends unknown workflow 'nope'"])
})

test('#574: a name-only file with no default of that name says so, not that it extends one', () => {
  const r = resolveWorkflows([src('d', minimal())], [src('x', '{"name": "nope"}')])
  assert.deepEqual(r.errors, ["workflow file x: no default workflow named 'nope' to override"])
})

test('a default file declares no mode and no extends (DEC-5)', () => {
  assert.match(workflowError(JSON.parse(minimal({ mode: 'strict' })), 'default')!, /declares no 'mode'/)
  assert.equal(workflowError(JSON.parse(minimal({ mode: 'strict' })), 'repo'), null)
})

test('the schema rejects what it does not know', () => {
  const cases: [object, RegExp][] = [
    [{ colour: 1 }, /unknown key 'colour'/],
    [{ name: 'Build Tier' }, /kebab/],
    [{ phases: [] }, /non-empty/],
    [{ phases: [{ id: 'a', owner: 'o', expect: [{ skill: 's', by: 'later' }], enter: {} }] }, /expect/],
    [{ phases: [{ id: 'a', owner: 'o', expect: [], enter: { change: 'soon' } }] }, /unknown 'soon'/],
    [{ phases: [{ id: 'a', owner: 'o', expect: [], gates: ['g'], enter: {} }] }, /no gate 'g'/],
    [{ gates: { g: { kind: 'command', match: '(' } } }, /bad regular expression/],
    [{ gates: { g: { kind: 'telepathy' } } }, /unknown 'telepathy'/],
    [{ variants: [{ name: 'v', phases: ['nope'], activate: {} }] }, /no phase 'nope'/],
    [{ reviews: { SMALL: { challenge: 'c', reviewers: 1, ux: null, check: 'c', checker: 'no', tester: null } } }, /checker/],
    [{ activate: { skills: 'one' } }, /list of names/],
    ...[2.5, -1, '5', null].map((risk_reviewers): [object, RegExp] =>
      [{ reviews: { MEDIUM: { challenge: 'c', reviewers: 2, ux: null, check: 'c', checker: true, tester: null, risk_reviewers } } }, /risk_reviewers/]),
    // D-37 W3: a malformed lens group is refused with the "list of lens groups" message.
    ...[[['correctness'], 'design'], [[1]], [['correctness'], []], [['correctness', 'L9']], [['correctness', 'design'], ['design', 'security']]].map((lenses): [object, RegExp] =>
      [{ reviews: { MEDIUM: { challenge: 'c', reviewers: 2, ux: null, check: 'c', checker: true, tester: null, lenses } } }, /list of lens groups/]),
    // D-37 S3: a risk run never has fewer reviewers than the default run.
    [{ reviews: { LARGE: { challenge: 'c', reviewers: 2, ux: null, check: 'c', checker: true, tester: null, risk_reviewers: 1 } } }, /risk_reviewers.*reviewers|reviewers.*risk_reviewers/],
    ...[{ max_added_lines: 0, reviewers: 1, lenses: [['design']] }, { max_added_lines: 150, reviewers: '1', lenses: [['design']] },
      { max_added_lines: 150, reviewers: 1, lenses: ['design'] }, { max_added_lines: 150, reviewers: 1, lenses: [['design']], x: 1 },
      { max_added_lines: 150, reviewers: 1 }, 'small'].map((small_stage): [object, RegExp] =>
      [{ reviews: { MEDIUM: { challenge: 'c', reviewers: 5, ux: null, check: 'c', checker: true, tester: null, small_stage } } }, /small_stage/]),
  ]
  for (const [over, error] of cases) {
    const r = parseWorkflow(src('f', minimal(over)), 'default')
    assert.ok('error' in r && error.test(r.error), `${JSON.stringify(over)} → ${JSON.stringify(r)}`)
  }
  assert.match((parseWorkflow(src('f', '{'), 'repo') as { error: string }).error, /^workflow file f: not JSON/)
})

// Task 2.3 (D-3, D-5, D-9): the `check` gate, `guards` and the phase `deny`. Success: each valid form passes and the
// file gates of today stay valid. Failure: each malformed form is refused with the file and the gate or phase named.
const gateOf = (g: object) => ({ gates: { g } })
const phaseOf = (p: object) => ({ phases: [{ id: 'a', owner: 'o', expect: [], enter: {}, ...p }] })
const CHECK = { kind: 'check', run: 'make validate' }

test('D-3, D-5, D-9: a check gate, guards and a phase deny are valid; a file gate keeps every shape it has', () => {
  for (const over of [
    gateOf(CHECK), gateOf({ ...CHECK, inline: true, timeout: 30.5, guards: ['ship', 'merge', 'publish', 'archive'] }),
    gateOf({ kind: 'file', glob: 'a/*.md' }), gateOf({ kind: 'file', glob: 'a/*.md', guards: ['archive'] }),
    phaseOf({ deny: [{ tools: ['Edit', 'Write'], paths: ['src/**'] }, { tools: ['Write'], paths: ['**'], except: ['docs/**'] }] }),
  ]) assert.equal(workflowError(JSON.parse(minimal(over)), 'default'), null, JSON.stringify(over))
  assert.equal(CHECK_TIMEOUT_S, 900)
})

test('D-3, D-5, D-9: each malformed check gate, guards and phase deny is reported with the file and the gate or phase', () => {
  const rows: [string, object, RegExp][] = [
    ['check without run', gateOf({ kind: 'check' }), /^gates\.g: needs 'run'/],
    ['check with an empty run', gateOf({ kind: 'check', run: '' }), /^gates\.g: needs 'run'/],
    ['check with a run that is no string', gateOf({ kind: 'check', run: 5 }), /^gates\.g: needs 'run'/],
    ['check with a match', gateOf({ ...CHECK, match: 'x' }), /^gates\.g: unknown key 'match'/],
    ['inline that is no boolean', gateOf({ ...CHECK, inline: 'yes' }), /^gates\.g\.inline/],
    ['timeout of zero', gateOf({ ...CHECK, timeout: 0 }), /^gates\.g\.timeout/],
    ['negative timeout', gateOf({ ...CHECK, timeout: -5 }), /^gates\.g\.timeout/],
    ['timeout as a string', gateOf({ ...CHECK, timeout: '900' }), /^gates\.g\.timeout/],
    ['timeout beyond a number', JSON.parse('{"gates": {"g": {"kind": "check", "run": "x", "timeout": 1e400}}}'), /^gates\.g\.timeout/],
    ['guards as a string', gateOf({ ...CHECK, guards: 'ship' }), /^gates\.g\.guards/],
    ['empty guards', gateOf({ ...CHECK, guards: [] }), /^gates\.g\.guards/],
    ['an unknown action', gateOf({ ...CHECK, guards: ['deploy'] }), /^gates\.g\.guards.*'deploy'/],
    ['a guard that is no string', gateOf({ ...CHECK, guards: [1] }), /^gates\.g\.guards/],
    ['guards on a file gate with an unknown action', gateOf({ kind: 'file', glob: 'a', guards: ['push'] }), /^gates\.g\.guards.*'push'/],
    ['guards on a command gate', gateOf({ kind: 'command', match: 'x', guards: ['ship'] }), /^gates\.g: 'guards'/],
    ['guards on a consent gate', gateOf({ kind: 'consent', shown: 'x', before: 'y', guards: ['ship'] }), /^gates\.g: 'guards'/],
    ['guards on a skill gate', gateOf({ kind: 'skill', skill: 's', guards: ['ship'] }), /^gates\.g: 'guards'/],
    ['deny that is no list', phaseOf({ deny: {} }), /^phases\[0\]\.deny must be a list/],
    ['a deny rule that is no object', phaseOf({ deny: ['Edit'] }), /^phases\[0\]\.deny\[0\]/],
    ['a deny rule with no tools', phaseOf({ deny: [{ paths: ['a'] }] }), /^phases\[0\]\.deny\[0\].*tools/],
    ['a deny rule with empty tools', phaseOf({ deny: [{ tools: [], paths: ['a'] }] }), /^phases\[0\]\.deny\[0\].*tools/],
    ['a deny rule with tools that are no strings', phaseOf({ deny: [{ tools: ['Edit', ''], paths: ['a'] }] }), /^phases\[0\]\.deny\[0\].*tools/],
    ['a deny rule with no paths', phaseOf({ deny: [{ tools: ['Edit'] }] }), /^phases\[0\]\.deny\[0\].*paths/],
    ['a deny rule with a bad glob', phaseOf({ deny: [{ tools: ['Edit'], paths: ['a[z-a]'] }] }), /^phases\[0\]\.deny\[0\].*paths.*bad glob/],
    ['a deny rule with except that is no list', phaseOf({ deny: [{ tools: ['Edit'], paths: ['a'], except: 'b' }] }), /^phases\[0\]\.deny\[0\].*except/],
    ['a deny rule with a bad except glob', phaseOf({ deny: [{ tools: ['Edit'], paths: ['a'], except: [1] }] }), /^phases\[0\]\.deny\[0\].*except/],
    ['a deny rule with an unknown key', phaseOf({ deny: [{ tools: ['Edit'], paths: ['a'], why: 'x' }] }), /^phases\[0\]\.deny\[0\].*unknown key 'why'/],
  ]
  for (const [what, over, error] of rows) {
    const r = parseWorkflow(src('docs/navigator/f.workflow.json', minimal(over)), 'repo')
    assert.ok('error' in r && r.error.startsWith('workflow file docs/navigator/f.workflow.json: ') &&
      error.test(r.error.replace('workflow file docs/navigator/f.workflow.json: ', '')), `${what} → ${JSON.stringify(r)}`)
  }
})

// Stage 3 tester (D-38): the review-set rules of the validator, on one MEDIUM or LARGE set at a time.
const GROUPED = [['correctness'], ['design', 'security']]
const reviewSet = (over: Record<string, unknown>) =>
  ({ challenge: 'c', reviewers: 2, lenses: GROUPED, ux: null, check: 'c', checker: true, tester: null, ...over })
const reviewErr = (over: Record<string, unknown>, appetite = 'MEDIUM') =>
  workflowError(JSON.parse(minimal({ reviews: { [appetite]: reviewSet(over) } })), 'default')

test('D-4: the review set the tests start from is valid, and so are risk_reviewers beside reviewers from LARGE up', () => {
  assert.equal(reviewErr({}), null)
  for (const appetite of ['LARGE', 'VERY LARGE', 'HUGE']) {
    assert.equal(reviewErr({ risk_reviewers: 2 }, appetite), null, appetite)
    assert.equal(reviewErr({ risk_reviewers: 5 }, appetite), null, appetite)
  }
})

test('D-4: a negative, fractional, string, boolean, list or object risk_reviewers is rejected', () => {
  for (const v of [-1, 2.5, '5', true, [], {}, null]) assert.match(reviewErr({ risk_reviewers: v }, 'LARGE') ?? '', /risk_reviewers/, JSON.stringify(v))
})

test('D-38 S3: risk_reviewers below reviewers, or 0, is rejected, naming both keys', () => {
  for (const v of [1, 0]) assert.match(reviewErr({ risk_reviewers: v }, 'LARGE') ?? '', /risk_reviewers.*reviewers/, String(v))
})

test('D-4: risk_reviewers below LARGE is rejected, so MEDIUM keeps its two runs on a risk', () => {
  for (const appetite of ['TINY', 'SMALL', 'MEDIUM']) assert.match(reviewErr({ risk_reviewers: 5 }, appetite) ?? '', /risk_reviewers/, appetite)
})

test('D-38 W3: an empty group, an empty list, a duplicated lens or a lens outside the three ids is rejected', () => {
  assert.match(reviewErr({ lenses: [['correctness'], []] }) ?? '', /lens groups/)
  assert.match(reviewErr({ lenses: [], reviewers: 1 }) ?? '', /lens groups/)
  assert.match(reviewErr({ lenses: [['correctness', 'design'], ['design', 'security']] }) ?? '', /lens groups/)
  assert.match(reviewErr({ lenses: ['design', 'design'], reviewers: 1 }) ?? '', /lens groups/)
  for (const lens of ['L6', 'ux', 'banana']) assert.match(reviewErr({ lenses: [['correctness', lens], ['design']] }) ?? '', /lens groups/, lens)
})

test('D-4: a mixed or deeper lens list is rejected, and a flat small_stage set is rejected', () => {
  for (const l of [['correctness', ['design']], [[['correctness']]], 'design', 7, {}]) {
    assert.match(reviewErr({ lenses: l }) ?? '', /lenses/, JSON.stringify(l))
  }
  const small = (lenses: unknown, reviewers = 2) => reviewErr({ small_stage: { max_added_lines: 150, reviewers, lenses } }, 'LARGE')
  assert.equal(small(GROUPED), null)
  assert.match(small(['correctness', 'design']) ?? '', /small_stage/)
})

test('D-38: reviewers must equal the number of lens groups, a flat list being one group; so for small_stage.reviewers', () => {
  assert.match(reviewErr({ reviewers: 3 }) ?? '', /reviewers/)
  assert.match(reviewErr({ reviewers: 1 }) ?? '', /reviewers/)
  assert.match(reviewErr({ reviewers: 2, lenses: ['correctness', 'design'] }) ?? '', /reviewers/)
  assert.equal(reviewErr({ reviewers: 1, lenses: ['correctness', 'design'] }), null)
  assert.match(reviewErr({ small_stage: { max_added_lines: 150, reviewers: 3, lenses: GROUPED } }, 'LARGE') ?? '', /small_stage/)
})

// review-restructure task 2.2 (D-2, D-3, D-4): the new sets as data.
const OLD_ID_MAP = /L1→security.*L2→correctness.*L3\/L4\/L5.*→design.*L1\+L2→correctness.*security.*L2\+L3→correctness\+design/

test('D-4: an old lens id is reported with the id map, in lenses, epic_end and small_stage', () => {
  for (const l of ['L1', 'L2', 'L3', 'L4', 'L5']) {
    assert.match(reviewErr({ reviewers: 1, lenses: [l] }) ?? '', OLD_ID_MAP, `lenses ${l}`)
    assert.match(reviewErr({ epic_end: [[l]] }) ?? '', OLD_ID_MAP, `epic_end ${l}`)
    assert.match(reviewErr({ small_stage: { max_added_lines: 150, reviewers: 1, lenses: [[l]] } }, 'LARGE') ?? '', OLD_ID_MAP, `small ${l}`)
  }
  assert.match(reviewErr({ reviewers: 2, lenses: [['L1', 'L2'], ['L3', 'L4', 'L5']] }) ?? '', OLD_ID_MAP)
  assert.doesNotMatch(reviewErr({ lenses: [['correctness'], ['banana']] }) ?? '', OLD_ID_MAP) // a plain unknown id gets no map
})

test('D-3: epic_end is a list of lens groups; a malformed one is reported', () => {
  for (const e of [[['correctness'], ['design']], [['correctness', 'design']], [['correctness'], ['design'], ['security']]]) {
    assert.equal(reviewErr({ epic_end: e }), null, JSON.stringify(e))
  }
  for (const e of [[], [[]], ['design'], 'design', 7, null, {}, [['correctness'], 'design'], [['correctness'], ['correctness']], [['ux']], [[1]]]) {
    assert.match(reviewErr({ epic_end: e }) ?? '', /epic_end/, JSON.stringify(e))
  }
})

test('D-2: small_stage takes 0 reviewers, empty lenses and an optional exclude of top-level folders', () => {
  const small = (extra: object) => reviewErr({ small_stage: { max_added_lines: 150, reviewers: 0, lenses: [], ...extra } }, 'LARGE')
  assert.equal(small({}), null) // absent exclude: every line counts
  assert.equal(small({ exclude: [] }), null)
  assert.equal(small({ exclude: ['tests/', 'docs/'] }), null)
  assert.equal(small({ exclude: ['.github/', 'a b/'] }), null)
  for (const x of ['tests/', 7, null, {}, ['tests'], ['/tests/'], ['a/b/'], [''], ['/'], [1], ['tests/', 'docs'], ['tests//']]) {
    assert.match(small({ exclude: x }) ?? '', /small_stage.*exclude|exclude/, JSON.stringify(x))
  }
  assert.match(small({ reviewers: 1 }) ?? '', /small_stage/) // reviewers 1 with no group
  assert.match(small({ reviewers: 0, lenses: [['design']] }) ?? '', /small_stage/)
})

// Adversarial (stage 2, security lens): an exclude entry is a repository-controlled string.
const smallExclude = (exclude: unknown) =>
  reviewErr({ small_stage: { max_added_lines: 150, reviewers: 0, lenses: [], exclude } }, 'LARGE')

test('ATTACK exclude: entries with a separator inside (a path, option with a path, traversal, a command) are rejected naming the key', () => {
  for (const x of ['--output=/tmp/x/', '-o/tmp/x/', 'a/../b/', 'tests/../lib/', '../../etc/', '$(rm -rf ~)/x/', 'a;b/c/', '`x`/y/', 'a|b/c/', 'tests/\n', '/tmp/x/']) {
    assert.match(smallExclude([x]) ?? '', /small_stage\.exclude/, JSON.stringify(x))
  }
})

test('ATTACK exclude: a leading-dash entry is rejected (option lookalike, defence in depth)', () => {
  for (const x of ['-x/', '--output=x/', '-/']) assert.match(smallExclude([x]) ?? '', /small_stage\.exclude/, JSON.stringify(x))
})

test('ATTACK exclude: dot folders and control characters are not top-level folders', () => {
  for (const x of ['./', '../', '.\n/', 'a\nb/', 'a\tb/', 'a\rb/', ' /', 'a\u0000b/']) {
    assert.match(smallExclude([x]) ?? '', /small_stage\.exclude/, JSON.stringify(x))
  }
})

test('ATTACK exclude: a bad entry among good ones rejects the whole list, and a non-array never passes', () => {
  assert.match(smallExclude(['tests/', 'docs/', '-x/y/']) ?? '', /small_stage\.exclude/)
  for (const x of ['tests/', { 0: 'tests/', length: 1 }, new Set(['tests/']).size, [['tests/']], [['tests/'], 'docs/']]) {
    assert.match(smallExclude(x) ?? '', /small_stage\.exclude/, JSON.stringify(x))
  }
})

test('D-3: the T-4 sets are valid, from TINY to HUGE', () => {
  const base = { reviewers: 1, lenses: ['correctness', 'design'] }
  const epicEnd = [['correctness'], ['design']]
  const small = { max_added_lines: 150, reviewers: 0, lenses: [], exclude: ['tests/', 'docs/'] }
  assert.equal(reviewErr(base, 'TINY'), null)
  assert.equal(reviewErr(base, 'SMALL'), null)
  assert.equal(reviewErr({ ...base, epic_end: epicEnd }, 'MEDIUM'), null)
  for (const a of ['LARGE', 'VERY LARGE', 'HUGE']) {
    assert.equal(reviewErr({ ...base, epic_end: epicEnd, small_stage: small, risk_reviewers: 3 }, a), null, a)
  }
})

// INV-1: the navigator's ids equal the ids of the code-review skill's Lenses table.
test('INV-1: LENSES equals the ids of the Lenses table of meaningfy-code-review', () => {
  const lines = readFileSync(join(REPO, 'skills/meaningfy-code-review/SKILL.md'), 'utf8').split('\n')
  const start = lines.findIndex(l => l === '### Lenses')
  assert.ok(start >= 0, 'no "### Lenses" heading')
  const end = lines.findIndex((l, i) => i > start && /^#{1,6} /.test(l))
  const ids = lines.slice(start + 1, end < 0 ? undefined : end).flatMap(l => l.match(/^\| \*\*`([a-z]+)`/)?.[1] ?? [])
  assert.deepEqual([...LENSES].sort(), [...ids].sort())
  assert.deepEqual([...LENSES].sort(), ['correctness', 'design', 'security'])
})

const withCriteria = (criteria?: unknown) =>
  src('docs/navigator/c.workflow.json', minimal({ phases: [{ id: 'apply', owner: 'o', expect: [], enter: {},
    ...(criteria === undefined ? {} : { criteria }) }] }))

test('criteria is optional on a phase; valid criteria load (D-5)', () => {
  for (const c of [undefined, { succeeds: 'tests pass', fails: 'a test is red' }]) {
    assert.deepEqual(resolveWorkflows([], [withCriteria(c)]).errors, [], JSON.stringify(c))
  }
})

test('malformed criteria is a schema error naming the file and the phase (D-5)', () => {
  const bad = [{ succeeds: '' }, 'text', ['a'], null, { succeeds: 'a' }, { fails: 'b' },
    { succeeds: 'a', fails: 'b', extra: 'c' }, { succeeds: 'a', fails: '' }, { succeeds: 'a', fails: '   ' },
    { succeeds: 1, fails: 'b' },
    { succeeds: 'a', other: 'b' }]
  for (const c of bad) {
    assert.deepEqual(resolveWorkflows([], [withCriteria(c)]).errors,
      ['workflow file docs/navigator/c.workflow.json: phases[0].criteria must be {succeeds, fails}, each a non-empty string'],
      JSON.stringify(c))
  }
})

// ---------------------------------------------------------------- TC-16: the shipped defaults
const defaults = readdirSync(join(REPO, 'skills')).flatMap(skill => {
  const dir = join(REPO, 'skills', skill, 'assets', 'workflows')
  return existsSync(dir) ? readdirSync(dir).filter(f => f.endsWith('.workflow.json'))
    .map(f => src(`skills/${skill}/assets/workflows/${f}`, readFileSync(join(dir, f), 'utf8'))) : []
})

/** The `skills: [a, b]` lists of dependencies.yaml. shortcut: the inline form only, which the lint enforces (DD-28). */
const external = readFileSync(join(REPO, 'dependencies.yaml'), 'utf8').split('\n')
  .flatMap(line => line.match(/^(?:- | {2})skills:\s*\[([^\]]*)\]/)?.[1]?.split(',').map(s => s.trim()).filter(Boolean) ?? [])

const known = new Set([
  ...readdirSync(join(REPO, 'skills')),
  ...readdirSync(join(REPO, 'agents')).map(f => f.replace(/\.md$/, '')),
  ...external,
])

test('TC-16 every default workflow file parses and names only skills and agents that exist', () => {
  assert.deepEqual(defaults.map(d => d.path.split('/').at(-1)).sort(),
    ['architecting.workflow.json', 'contract.workflow.json', 'devops.workflow.json', 'documentation.workflow.json',
      'epic-delivery.workflow.json', 'epic-shaping.workflow.json', 'modelling.workflow.json', 'release.workflow.json',
      'sales.workflow.json'])
  assert.ok(external.includes('brainstorming') && external.includes('openspec-explore'))
  for (const d of defaults) {
    const r = parseWorkflow(d, 'default')
    assert.ok('workflow' in r, 'error' in r ? r.error : '')
    const unknown = namesIn((r as { workflow: Workflow }).workflow).filter(n => !known.has(n))
    assert.deepEqual(unknown, [], `${d.path} names unknown skills or agents`)
  }
})

test('TC-16 epic-delivery has a review set for each of the six appetites', () => {
  const r = parseWorkflow(defaults.find(d => d.path.endsWith('epic-delivery.workflow.json'))!, 'default')
  assert.deepEqual(Object.keys((r as { workflow: Workflow }).workflow.reviews ?? {}),
    ['TINY', 'SMALL', 'MEDIUM', 'LARGE', 'VERY LARGE', 'HUGE'])
})

const DEFAULT_SMALL_STAGE = { max_added_lines: 150, reviewers: 0, lenses: [], exclude: ['tests/', 'docs/'] }
const TESTER = 'Adversarial tester, on its condition (stage loop, Prepare)'

test('D-12 epic-delivery: LARGE and above carry the small_stage set; TINY, SMALL and MEDIUM do not; the tester is unchanged', () => {
  const r = parseWorkflow(defaults.find(d => d.path.endsWith('epic-delivery.workflow.json'))!, 'default')
  const reviews = (r as { workflow: Workflow }).workflow.reviews ?? {}
  for (const [name, set] of Object.entries(reviews)) {
    const sized = !['TINY', 'SMALL', 'MEDIUM'].includes(name)
    assert.deepEqual(set.small_stage, sized ? DEFAULT_SMALL_STAGE : undefined, name)
    assert.equal(set.tester, ['TINY', 'SMALL'].includes(name) ? null : TESTER, name)
  }
})

test('D-4 epic-delivery: the review sets as data, one pass at TINY and SMALL, the scoped epic end from MEDIUM, the deep review on a risk from LARGE', () => {
  const r = parseWorkflow(defaults.find(d => d.path.endsWith('epic-delivery.workflow.json'))!, 'default')
  const reviews = (r as { workflow: Workflow }).workflow.reviews ?? {}
  const LENSES = ['correctness', 'design']
  const EPIC_END = [['correctness'], ['design']]
  for (const name of ['TINY', 'SMALL']) {
    assert.deepEqual([reviews[name]?.reviewers, reviews[name]?.lenses, reviews[name]?.epic_end, reviews[name]?.risk_reviewers], [1, LENSES, undefined, undefined], name)
  }
  assert.deepEqual([reviews.MEDIUM?.reviewers, reviews.MEDIUM?.lenses, reviews.MEDIUM?.epic_end, reviews.MEDIUM?.risk_reviewers],
    [1, LENSES, EPIC_END, undefined])
  for (const name of ['LARGE', 'VERY LARGE', 'HUGE']) {
    assert.deepEqual([reviews[name]?.reviewers, reviews[name]?.lenses, reviews[name]?.epic_end, reviews[name]?.risk_reviewers, reviews[name]?.ux?.extra_reviewers],
      [1, LENSES, EPIC_END, 3, 1], name)
    assert.match(reviews[name]?.challenge ?? '', /deep review/i, name)
    assert.match(reviews[name]?.challenge ?? '', /small-stage limit/i, name)
  }
  for (const [name, set] of Object.entries(reviews)) {
    assert.doesNotMatch(set.challenge ?? '', /\bL[1-5]\b/, name)
  }
  assert.match(reviews.MEDIUM?.challenge ?? '', /epic-end/i)
})

test('roles.matrix: string values for declared roles pass; a non-string value or an undeclared role is refused naming the key', () => {
  const roles = { reviewer: { agents: ['code-reviewer'] }, checker: { describe: '\\bcheck(er)?\\b' } }
  const ok = (matrix?: object) => parseWorkflow(src('f', minimal({ roles: matrix ? { ...roles, matrix } : roles })), 'default')
  assert.ok('workflow' in ok({ reviewer: 'reviewer-single', checker: 'checker' }))
  assert.ok('workflow' in ok())
  const bad: [object, RegExp][] = [
    [{ reviewer: 1 }, /roles\.matrix\.reviewer/],
    [{ checker: null }, /roles\.matrix\.checker/],
    [{ tester: 'builder' }, /roles\.matrix\.tester/],
    [{ ghost: 'builder' }, /roles\.matrix\.ghost/],
  ]
  for (const [matrix, error] of bad) {
    const r = ok(matrix)
    assert.ok('error' in r && error.test(r.error), `${JSON.stringify(matrix)} → ${JSON.stringify(r)}`)
  }
})

test('a misspelt skill in a workflow is caught', () => {
  const w = JSON.parse(minimal({ owner: 'epic-deliverie' })) as Workflow
  assert.deepEqual(namesIn(w).filter(n => !known.has(n)), ['epic-deliverie'])
  assert.deepEqual(namesIn({ ...w, owner: 'superpowers:test-driven-development' }).filter(n => !known.has(n)), [])
})

// ---- workflow-contract stage 1 (D-2, D-3; INV-4, INV-5)
const phaseWith = (over: Record<string, unknown>) => ({ id: 'apply', owner: 'epic-delivery', expect: [], enter: {}, ...over })
const phaseErr = (over: Record<string, unknown>) =>
  workflowError(JSON.parse(minimal({ phases: [phaseWith(over)] })), 'default')

test('1.4 D-2: a phase with loads, proponent, opponent, model and next loads; one without them loads too (INV-5)', () => {
  assert.equal(phaseErr({}), null)
  assert.equal(phaseErr({ loads: ['epic-planning', 'guardrails/references/activity-tools.md'], proponent: 'planner',
    opponent: { human: 'developer' }, model: 'opus', next: [{ trigger: 'developer', phase: 'design' }] }), null)
  for (const o of [{ role: 'reviewer' }, { human: 'developer' }, { none_yet: 'release-opponents' }]) assert.equal(phaseErr({ opponent: o }), null)
  for (const m of ['fable', 'opus', 'sonnet', 'haiku']) assert.equal(phaseErr({ model: m }), null, m)
  assert.equal(phaseErr({ next: [{ trigger: 'none' }] }), null)
  assert.equal(phaseErr({ next: [{ trigger: 'ci', phase: 'a', when: 'green' }, { trigger: 'none', when: 'else' }] }), null)
})

test('1.4 D-2: each malformed new phase key is rejected, naming the key', () => {
  const bad: [Record<string, unknown>, RegExp][] = [
    [{ loads: [] }, /loads/], [{ loads: 'x' }, /loads/], [{ loads: ['Bad Name'] }, /loads/], [{ loads: ['a b/c'] }, /loads/], [{ loads: [''] }, /loads/],
    [{ proponent: '' }, /proponent/], [{ proponent: 3 }, /proponent/],
    [{ opponent: {} }, /opponent/], [{ opponent: 'human' }, /opponent/], [{ opponent: { role: '' } }, /opponent/],
    [{ opponent: { role: 'a', human: 'b' } }, /opponent/], [{ opponent: { agent: 'a' } }, /opponent/],
    [{ model: 'gpt' }, /model/], [{ model: 3 }, /model/],
    [{ next: [] }, /next/], [{ next: {} }, /next/], [{ next: [{ trigger: 'later', phase: 'a' }] }, /next/],
    [{ next: [{ phase: 'a' }] }, /next/], [{ next: [{ trigger: 'none', phase: 'a' }] }, /next/],
    [{ next: [{ trigger: 'continue' }] }, /next/], [{ next: [{ trigger: 'continue', phase: 'a', extra: 1 }] }, /next/],
    [{ next: [{ trigger: 'continue', phase: 'a' }, { trigger: 'ci', phase: 'b' }] }, /next.*when/],
    [{ next: [{ trigger: 'ci', phase: 'a', when: '' }] }, /next/],
  ]
  for (const [over, re] of bad) assert.match(phaseErr(over) ?? '', re, JSON.stringify(over))
})

test('1.5 D-2: decisions.escalate is accepted when a non-empty list of strings, and rejected otherwise', () => {
  const err = (decisions: unknown) => workflowError(JSON.parse(minimal({ decisions })), 'default')
  assert.equal(err({ escalate: ['scope change', 'breaking interface'] }), null)
  assert.equal(workflowError(JSON.parse(minimal()), 'default'), null)
  for (const d of [{ escalate: [] }, {}, [], 'x', { escalate: [''] }, { escalate: 'x' }, { escalate: ['a'], other: 1 }]) {
    assert.match(err(d) ?? '', /decisions/, JSON.stringify(d))
  }
})

const FULL = { challenge: 'c', reviewers: 1, lenses: ['correctness'], ux: null, check: 'c', checker: true, tester: null }
const reviewsFile = (reviews: object, over: object = {}) => minimal({ reviews, ...over })
const parsed = (text: string) => {
  const r = parseWorkflow(src('f', text), 'default')
  assert.ok('workflow' in r, JSON.stringify(r))
  return r.workflow
}

test('1.6 INV-4 create: an alias expands to a copy of its target, the keys stay as written', () => {
  const w = parsed(reviewsFile({ LARGE: { ...FULL, risk_reviewers: 2 }, 'VERY LARGE': { same_as: 'LARGE' } }))
  assert.deepEqual(w.reviews!['VERY LARGE'], w.reviews!.LARGE)
  assert.notEqual(w.reviews!['VERY LARGE'], w.reviews!.LARGE)
  assert.deepEqual(Object.keys(w.reviews!), ['LARGE', 'VERY LARGE'])
})

test('1.6 INV-4 update: editing the target moves the alias with it', () => {
  const at = (check: string) => parsed(reviewsFile({ LARGE: { ...FULL, check }, HUGE: { same_as: 'LARGE' } }))
  assert.equal(at('one').reviews!.HUGE!.check, 'one')
  assert.equal(at('two').reviews!.HUGE!.check, 'two')
})

test('1.6 INV-4 replace: a target replaced by an alias is an alias of an alias, and an error', () => {
  const r = parseWorkflow(src('f', reviewsFile({ LARGE: { same_as: 'HUGE' }, HUGE: FULL, 'VERY LARGE': { same_as: 'LARGE' } })), 'default')
  assert.ok('error' in r && r.error.includes("reviews.VERY LARGE: same_as 'LARGE' must name a full entry"), JSON.stringify(r))
})

test('1.6 INV-4 delete: an alias whose target was removed is an error', () => {
  const r = parseWorkflow(src('f', reviewsFile({ HUGE: { same_as: 'LARGE' } })), 'default')
  assert.ok('error' in r && r.error.includes("reviews.HUGE: same_as 'LARGE' must name a full entry"), JSON.stringify(r))
})

test('#574: an alias to a name every object inherits is no full entry', () => {
  for (const same_as of ['__proto__', 'constructor']) {
    const r = parseWorkflow(src('f', reviewsFile({ LARGE: FULL, HUGE: { same_as } })), 'default')
    assert.ok('error' in r && r.error.includes(`reviews.HUGE: same_as '${same_as}' must name a full entry`), JSON.stringify(r))
  }
})

test('1.6 an alias with another key, or a non-string target, is rejected', () => {
  for (const alias of [{ same_as: 'LARGE', check: 'x' }, { same_as: 3 }, { same_as: '' }]) {
    const r = parseWorkflow(src('f', reviewsFile({ LARGE: FULL, HUGE: alias })), 'default')
    assert.ok('error' in r && /reviews\.HUGE/.test(r.error), JSON.stringify(alias))
  }
})

test('1.6 INV-4 internal: an override expands after the merge, from its own reviews; without its own target it is an error', () => {
  const def = src('d', minimal({ reviews: { MEDIUM: FULL, LARGE: FULL } }))
  const ok = resolveWorkflows([def], [src('r', JSON.stringify({ name: 'epic-delivery', extends: 'epic-delivery',
    reviews: { LARGE: { ...FULL, check: 'own' }, HUGE: { same_as: 'LARGE' } } }))])
  assert.deepEqual(ok.errors, [])
  assert.deepEqual(Object.keys(ok.workflows[0]!.reviews!), ['LARGE', 'HUGE'])
  assert.equal(ok.workflows[0]!.reviews!.HUGE!.check, 'own')

  const bad = resolveWorkflows([def], [src('r', JSON.stringify({ name: 'epic-delivery', extends: 'epic-delivery',
    reviews: { HUGE: { same_as: 'LARGE' } } }))])
  assert.deepEqual(bad.errors, ["workflow file r: reviews.HUGE: same_as 'LARGE' must name a full entry"])
  assert.deepEqual(Object.keys(bad.workflows[0]!.reviews!), ['MEDIUM', 'LARGE'])
})
