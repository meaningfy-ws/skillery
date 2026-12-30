import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { EMPTY, type Workflow } from './state.ts'
import { advanceOn } from './phase.ts'
import { gatesAfterCommand, onCommand } from './process-drift.ts'
import { matchesCommand } from './workflow.ts'

// Task 2.6 (D-3): one rule of command matching for gates, consent and activation. Success: a pattern matches where a
// command starts and reads a quoted single-word argument as typed; failure: a typed or quoted mention matches nothing.

const REPO = join(import.meta.dirname, '..', '..', '..')

const MAKE = String.raw`\bmake validate\b`
const APPLY = 'terraform apply'
const BASE = String.raw`gh pr create\b.*(--base[ =]|-B )develop\b(?!-)`
const MERGE = String.raw`git merge(?=\s)[^&;|"']*\s(origin/)?(main|release/\S+|hotfix/\S+)(\s|$)`

const ROWS: [string, string, boolean][] = [
  [MAKE, 'make validate', true], [MAKE, 'FOO=1 make validate', true], [MAKE, 'cd x && make validate', true],
  [MAKE, 'echo make validate', false], [MAKE, 'git commit -m "make validate"', false], [MAKE, 'grep -rn "make validate" docs', false],
  [MAKE, 'echo "a; make validate"', false], [MAKE, "echo 'x' && make validate", true],
  [APPLY, 'terraform apply -auto-approve', true], [APPLY, 'grep "terraform apply" notes.md', false], [APPLY, 'echo terraform apply', false],
  [BASE, 'gh pr create --base develop', true], [BASE, 'gh pr create --base "develop"', true], [BASE, "gh pr create --base 'develop'", true],
  [BASE, 'gh pr create --base="develop"', true], [BASE, 'gh pr create --title "a b" --base "develop"', true],
  [BASE, 'gh pr create --base "develop-old"', false], [BASE, 'gh pr create --body "use --base develop"', false],
  [BASE, 'echo gh pr create --base develop', false],
  [MERGE, 'git merge --no-ff main', true], [MERGE, 'git merge feature/x -m "Merge into main"', false],
  // DD-21: a command behind a wrapper matches after the normaliser
  [APPLY, 'sudo terraform apply', true], [MAKE, 'time make validate', true], [MAKE, 'bash -c "cd x && make validate"', true],
  [MAKE, 'timeout 600 env A=1 make validate', true], [MAKE, 'bash -c "echo make validate"', false], [APPLY, 'sudo -u x grep terraform apply notes.md', false],
]
for (const [re, command, matches] of ROWS) {
  test(`D-3 matchesCommand: \`${command}\` ${matches ? 'matches' : 'does not match'} ${re}`, () => {
    assert.equal(matchesCommand(re, command), matches)
  })
}

const w: Workflow = {
  name: 'w', title: 'W', owner: 'o', activate: {},
  phases: [{ id: 'a', owner: 'o', expect: [], gates: ['g'], enter: {} }, { id: 'b', owner: 'o', expect: [], gates: ['c'], enter: {} },
    { id: 'c', owner: 'o', expect: [], enter: {} }],
  gates: { g: { kind: 'command', match: MAKE }, c: { kind: 'consent', shown: '^DECIDE:', before: APPLY } },
}

test('D-3 gatesAfterCommand: a typed or quoted mention records nothing; the command does', () => {
  for (const c of ['echo make validate', 'git commit -m "make validate"', 'grep -rn "make validate" docs']) {
    assert.deepEqual(gatesAfterCommand({}, w, c, true, 1), {}, c)
  }
  assert.equal(gatesAfterCommand({}, w, 'cd x && make validate', false, 1).g?.state, 'fail')
  assert.equal(gatesAfterCommand({}, w, 'make validate', true, 1).g?.state, 'ok')
})

test('D-3 onCommand: a consent `before` in a grep or an echo asks nothing and uses no consent up', () => {
  const s = { ...EMPTY, consent: { c: true } }
  for (const c of ['grep "terraform apply" notes.md', 'echo terraform apply']) {
    const r = onCommand(s, w, c)
    assert.deepEqual(r.warnings, [], c)
    assert.deepEqual(r.consent, { c: true }, c)
  }
  assert.equal(onCommand(EMPTY, w, 'terraform apply').warnings.length, 1)
  assert.deepEqual(onCommand(s, w, 'terraform apply').consent, { c: false })
})

test('D-3 advanceOn: a typed mention moves no phase; the command moves it', () => {
  const phases = w.phases
  for (const command of ['echo make validate', 'grep "make validate" x']) assert.equal(advanceOn(w, phases, 'a', { command }), null, command)
  assert.equal(advanceOn(w, phases, 'a', { command: 'make validate' }), 'b')
  assert.equal(advanceOn(w, phases, 'b', { command: 'echo terraform apply' }), null)
  assert.equal(advanceOn(w, phases, 'b', { command: 'terraform apply' }), 'c')
})

// Every pattern of the eight default files and the two of docs/navigator still matches the command it is meant for.
const MEANT: Record<string, string[]> = {
  'modelling:generate': ['make generate-models', 'cd x && make generate-models'],
  'epic-delivery:full-gates': ['make check-all', 'FOO=1 make check-all'],
  'epic-delivery:openspec': ['openspec validate x --strict', 'openspec validate "x" --strict'],
  'devops:dry-run': ['terraform plan', 'ansible-playbook site.yml --check'],
  'devops:consent': ['terraform apply -auto-approve', 'ansible-playbook site.yml', 'docker stack deploy -c s.yml s'],
  'release:activate': ['git switch -c release/3.11.0', 'git checkout -b hotfix/1.0.1', 'gh release create v3.11.0', 'git push origin v3.11.0'],
  'release:cut': ['git switch -c release/3.11.0', 'git checkout -b "hotfix/1.0.1"'],
  'release:validated': ['make validate'],
  'release:merged': ['gh pr merge 160', 'gh pr merge --squash 160'],
  'release:published': ['gh release create v3.11.0', 'git tag -a v1.0.0 -m "x"', 'git push origin v3.11.0', 'git push --tags'],
  'release:back': ['gh pr create --base develop', 'gh pr create --base "develop"', 'gh pr create -B develop --title "x y"', 'git merge --no-ff main'],
  'documentation:docs-gate': ['make build-docs'],
  'documentation:published': ['gh pr create --base develop', 'gh pr create --base "develop" --title "x"'],
  'docs/epic-delivery:full-gates': ['make validate'],
  'docs/epic-delivery:openspec': ['openspec validate x --strict'],
  'docs/documentation:docs-gate': ['make validate'],
  'docs/documentation:published': ['gh pr create --base develop', 'gh pr create --base "develop" --title "x"'],
}

function files(): { key: string; w: Workflow }[] {
  const read = (path: string, prefix: string) => ({ key: prefix, w: JSON.parse(readFileSync(join(REPO, path), 'utf8')) as Workflow })
  const defaults = readdirSync(join(REPO, 'skills')).flatMap(skill => {
    const dir = join(REPO, 'skills', skill, 'assets', 'workflows')
    try { return readdirSync(dir).filter(f => f.endsWith('.workflow.json')).map(f => read(join('skills', skill, 'assets', 'workflows', f), '')) } catch { return [] }
  })
  const docs = readdirSync(join(REPO, 'docs', 'navigator')).filter(f => f.endsWith('.workflow.json')).map(f => read(join('docs', 'navigator', f), 'docs/'))
  return [...defaults, ...docs]
}

test('D-3 the eight default workflow files and the two of docs/navigator: every command pattern matches what it is meant for', () => {
  const all = files()
  assert.equal(all.length, 10)
  for (const { key, w } of all) {
    const prefix = `${key}${w.name}`
    const patterns: [string, string][] = [
      // a docs/navigator file that extends a default is partial: it may have no `activate`
      ...[w.activate, ...(w.variants ?? []).map(v => v.activate)].flatMap(a => (a?.commands ?? []).map((re): [string, string] => [`${prefix}:activate`, re])),
      ...Object.entries(w.gates ?? {}).flatMap(([id, g]): [string, string][] =>
        g.kind === 'command' ? [[`${prefix}:${id}`, g.match]] : g.kind === 'consent' ? [[`${prefix}:${id}`, g.before]] : []),
    ]
    for (const [name, re] of patterns) {
      const meant = MEANT[name]
      assert.ok(meant, `${name}: no command listed for ${re}`)
      // an activate list holds several patterns; each command is meant for at least one of them
      if (name.endsWith(':activate')) continue
      for (const command of meant) assert.ok(matchesCommand(re, command), `${name}: ${command} must match ${re}`)
    }
    const activate = patterns.filter(([n]) => n.endsWith(':activate')).map(([, re]) => re)
    for (const command of MEANT[`${prefix}:activate`] ?? []) {
      assert.ok(activate.some(re => matchesCommand(re, command)), `${prefix}:activate: ${command} matches none of ${activate.length}`)
    }
  }
})
