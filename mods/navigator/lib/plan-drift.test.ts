import { test } from 'node:test'
import assert from 'node:assert/strict'
import { ADDED_CAP, parseDiffAdded, parseStatus, planDrift, smallAddedOf, type PlanInput } from './plan-drift.ts'
import { archiveCheck, appendDeviation, parseDeviations } from './deviations.ts'

const input = (over: Partial<PlanInput> = {}): PlanInput => ({
  changed: [], added: [], tasks: '', design: '', proposal: '', ignore: [], changeId: 'navigator', ...over })
const keys = (i: PlanInput) => planDrift(i).map(w => w.key)

test('TC-05 §6.4 worked example: uncovered path warns, archive check fails, passes after the deviation', () => {
  const i = input({
    tasks: '- [ ] 3.1 Build the band in `mods/navigator/lib/`\n',
    changed: ['mods/navigator/lib/view.ts', 'tools/repo_lint/lint.py'] })
  const ws = planDrift(i)
  assert.deepEqual(ws.map(w => w.key), ['plan:outside:tools/repo_lint/lint.py'])
  assert.equal(ws[0]!.remedy, 'openspec-update-change navigator')
  assert.equal(archiveCheck(ws, new Set()).ok, false)
  const text = appendDeviation(null, 'plan:outside:tools/repo_lint/lint.py', 'lint check added for DD-10', '2026-11-12')!
  const r = archiveCheck(ws, parseDeviations(text))
  assert.equal(r.ok, true)
  assert.deepEqual(r.open, [])
  assert.deepEqual(r.accepted, ['plan:outside:tools/repo_lint/lint.py'])
})

test('PL-1 coverage: exact path, parent folder of depth >= 2, stem >= 4 chars, ignore glob, the change folder', () => {
  const changed = ['a/b/c.ts', 'x/y/z/q.ts', 'docs/guide.md', 'p/q/ab.ts', 'build/out.js', 'openspec/changes/navigator/tasks.md', 'top/f.ts']
  const got = keys(input({ changed, tasks: 'see `a/b/c.ts` and x/y/ and the guide', design: 'top/', ignore: ['build/**'] }))
  // ab.ts: stem too short; top/f.ts: parent folder depth 1 does not cover
  assert.deepEqual(got, ['plan:outside:p/q/ab.ts', 'plan:outside:top/f.ts'])
})

test('PL-1 stem matches a whole word only', () => {
  assert.deepEqual(keys(input({ changed: ['src/x/view.ts'], proposal: 'a preview pane' })), ['plan:outside:src/x/view.ts'])
  assert.deepEqual(keys(input({ changed: ['src/x/view.ts'], proposal: 'the view band' })), [])
})

test('PL-2 ticked task whose path tokens did not change; unticked and token-less tasks are not judged', () => {
  const tasks = [
    '- [x] 1.1 Edit `lib/view.ts` and `README.md`',
    '- [x] 1.2 Write `lib/state.ts`',
    '- [ ] 1.3 Write `lib/other.ts`',
    '- [x] 1.4 Run `make validate`',
    '- [x] 1.5 Fill the folder `mods/navigator/docs/`',
  ].join('\n')
  const got = keys(input({ tasks, changed: ['mods/navigator/lib/view.ts', 'mods/navigator/docs/a.md'] }))
  assert.deepEqual(got, ['plan:ticked:1.2'])
})

test('PL-3 shortcut: or a new DD-/DEC- id that design.md does not mention, keyed by file:line', () => {
  const added = [
    { path: 'a/b/x.ts', line: 3, text: '// shortcut: no cache, add when slow' },
    { path: 'a/b/y.ts', line: 7, text: '// shortcut: fine, design names this file' },
    { path: 'a/b/z.ts', line: 9, text: '// DD-12 known, DEC-99 is new' },
    { path: 'a/b/w.ts', line: 1, text: '// per DD-12' },
    { path: 'build/gen.ts', line: 1, text: '// shortcut: ignored' },
  ]
  const got = keys(input({ added, design: 'a/b/y.ts DD-12 a/b/', ignore: ['build/**'] }))
  assert.deepEqual(got, ['plan:decision:a/b/x.ts:3', 'plan:decision:a/b/z.ts:9'])
})

test('PL-3 reads at most the first 2 000 added lines', () => {
  const added = Array.from({ length: ADDED_CAP + 5 }, (_, n) => ({ path: 'a/b/x.ts', line: n + 1, text: 'shortcut: s' }))
  assert.equal(planDrift(input({ added, design: '' })).length, ADDED_CAP)
})

test('parseDiffAdded reads git diff -U0 into added lines and caps them', () => {
  const diff = [
    'diff --git a/a/x.ts b/a/x.ts', '--- a/a/x.ts', '+++ b/a/x.ts',
    '@@ -1,0 +2,2 @@', '+one', '+two',
    '@@ -9 +10 @@', '-old', '+ten',
    'diff --git a/gone.ts b/gone.ts', '--- a/gone.ts', '+++ /dev/null', '@@ -1 +0,0 @@', '-bye',
  ].join('\n')
  const r = parseDiffAdded(diff)
  assert.deepEqual(r.added, [
    { path: 'a/x.ts', line: 2, text: 'one' }, { path: 'a/x.ts', line: 3, text: 'two' }, { path: 'a/x.ts', line: 10, text: 'ten' }])
  assert.equal(r.truncated, false)
  const big = ['+++ b/f.ts', '@@ -0,0 +1,2001 @@', ...Array.from({ length: ADDED_CAP + 1 }, () => '+l')].join('\n')
  const c = parseDiffAdded(big)
  assert.equal(c.added.length, ADDED_CAP)
  assert.equal(c.truncated, true)
})

test('parseStatus reads git status --porcelain paths, renames to the new path', () => {
  assert.deepEqual(parseStatus(' M a/x.ts\n?? new.md\nR  old.ts -> b/new.ts\n M "sp ace.ts"\n'),
    ['a/x.ts', 'new.md', 'b/new.ts', 'sp ace.ts'])
})

// review-restructure task 2.2 (D-2): the small-stage count is `git diff --numstat`, uncapped, minus the excluded folders.
const numstat = (...rows: ([string, string | number] | [string, string | number, string | number])[]) =>
  rows.map(([path, added, deleted]) => `${added}\t${deleted ?? 0}\t${path}`).join('\n') + '\n'

test('D-2 smallAdded: Markdown outside the excluded folders counts, lines under them do not', () => {
  const exclude = ['tests/', 'docs/']
  assert.equal(smallAddedOf(numstat(['skills/x/SKILL.md', 1044]), exclude), 1044)
  assert.equal(smallAddedOf(numstat(['tests/unit/a.py', 300]), exclude), 0)
  assert.equal(smallAddedOf(numstat(['docs/a.md', 40], ['src/a.py', 7], ['tests/b.py', 9]), exclude), 7)
  assert.equal(smallAddedOf(numstat(['a.py', 10, 99]), exclude), 10) // only the added column
  assert.equal(smallAddedOf('', exclude), 0)
})

test('D-2 smallAdded: uncapped, and a binary file counts 0', () => {
  assert.ok(2500 > ADDED_CAP, 'the cap is below the count this test needs')
  assert.equal(smallAddedOf(numstat(['big/a.txt', 2500]), ['tests/']), 2500)
  assert.equal(smallAddedOf(numstat(['img.png', '-', '-'], ['a.py', 3]), []), 3)
})

test('D-2 smallAdded: absent or empty exclude counts every line; an entry is a whole top-level folder', () => {
  const rows = numstat(['tests/a.py', 5], ['docs/b.md', 6], ['src/c.py', 7])
  assert.equal(smallAddedOf(rows, undefined), 18)
  assert.equal(smallAddedOf(rows, []), 18)
  assert.equal(smallAddedOf(numstat(['tests-extra/a.py', 4], ['mytests/a.py', 2], ['tests', 1]), ['tests/']), 7)
  assert.equal(smallAddedOf(numstat(['tests/a/b/c.py', 4]), ['tests/']), 0) // a nested path is under the folder
})

test('D-2 smallAdded: a rename is judged by its new path', () => {
  assert.equal(smallAddedOf(numstat(['tests/{a => b}/x.py', 5], ['src/{old => new}/y.py', 3], ['src/old.py => tests/new.py', 2]), ['tests/']), 3)
})

// Adversarial (stage 2, security lens): paths that slip through `exclude`, or are excluded wrongly.
const EX = ['tests/']

test('ATTACK exclude escape: a rename out of the excluded folder counts, by brace and by arrow form', () => {
  assert.equal(smallAddedOf(numstat(['{tests => lib}/x.py', 4]), EX), 4)
  assert.equal(smallAddedOf(numstat(['tests/a.py => lib/a.py', 4]), EX), 4)
  assert.equal(smallAddedOf(numstat(['{ => lib}/x.py', 4]), EX), 4)
  assert.equal(smallAddedOf(numstat(['tests/{sub => }/x.py', 4]), EX), 0) // stays under tests/ (empty new part)
  assert.equal(smallAddedOf(numstat(['{lib => tests}/x.py', 4]), EX), 0) // moved into tests/: new path decides
  assert.equal(smallAddedOf(numstat(['{ => tests}/x.py', 4]), EX), 0)
})

test('ATTACK exclude escape: near-miss names do not hide lines (no slash, longer name, dot-slash, other case)', () => {
  assert.equal(smallAddedOf(numstat(['tests', 3], ['testsuite/x.py', 5], ['Tests/x.py', 7], ['a/tests/x.py', 11], ['xtests/y.py', 13]), EX), 39)
})

test('ATTACK exclude escape: a dot-segment path is resolved before the prefix test (docs/../lib/x counts)', () => {
  assert.equal(smallAddedOf(numstat(['docs/../lib/x.py', 9]), ['docs/']), 9)
  assert.equal(smallAddedOf(numstat(['./tests/x.py', 9]), EX), 0) // a leading ./ is the same folder
})

test('ATTACK exclude escape: a quoted unusual path under an excluded folder is excluded (git quotes non-ASCII)', () => {
  assert.equal(smallAddedOf(numstat(['"tests/\\303\\251.py"', 6]), EX), 0)
  assert.equal(smallAddedOf(numstat(['"lib/\\303\\251.py"', 6]), EX), 6)
  assert.equal(smallAddedOf(numstat(['"lib/\\303\\251.py" => "tests/\\303\\251.py"', 6]), EX), 0) // a quoted rename: the new path decides
})

test('ATTACK exclude escape: binary rows count 0 whatever the folder; a CRLF feed and blank rows do not break the count', () => {
  assert.equal(smallAddedOf('-\t-\ttests/a.png\n-\t-\tsrc/b.png\n', EX), 0)
  assert.equal(smallAddedOf('5\t0\tsrc/a.py\r\n3\t0\ttests/b.py\r\n\n\n', EX), 5)
})

test('ATTACK exclude escape: an empty or slash-only exclude entry, were it to reach the count, must not hide everything', () => {
  assert.equal(smallAddedOf(numstat(['src/a.py', 5]), ['']), 5)
  assert.equal(smallAddedOf(numstat(['src/a.py', 5]), ['/']), 5)
})

test('ATTACK numstat garbage: a row whose added column is not a number is not silently a small stage', () => {
  // safe behaviour: unreadable input is not a count of 0 (the caller shows a 0-reviewer allowance for 0)
  assert.notEqual(smallAddedOf('garbage without tabs\n', EX), 0)
  assert.notEqual(smallAddedOf('x\t0\tsrc/a.py\n', EX), 0)
})
