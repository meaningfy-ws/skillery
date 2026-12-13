import { test as nodeTest } from 'node:test'
import hard from 'node:assert/strict'
import { EMPTY, type NavState, type Workflow } from './state.ts'
import type { Reading } from './gate-check.ts'
import { consentAction, decide, decideCall, needs, recognise, roleCall, type Action, type Call, type Facts, type GuardKind, type RepoFacts } from './guard.ts'
import { normalise } from './shell.ts'

// Task 2.8, adversarial pass (design D-5, D-6, INV-1, DD-10, DD-11, DD-15, DD-21, DD-24, DD-25 and the Error matrix).
// The aim is to break the normaliser and the guard, not to confirm them: bypass spellings of the T-1 rows, bad input and
// limits. A test that fails on its first run is a finding for the lead and is kept; its name ends in "found ADV-n". A test
// that says "documents the leak" asserts what the design accepts (Error matrix: alias, script, make target; shell.ts: `source`,
// `env -S`, `su -c`, `find -exec`, nesting beyond MAX_DEPTH), so that a change to it is seen.

// A test lists every input of its table that fails, not the first: an assertion here records its failure and the test fails
// at its end with all of them, so one run shows the whole finding.
const recorded: string[] = []
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const assert: typeof hard = new Proxy(hard, {
  get(target: any, name: string) {
    const f = target[name]
    if (typeof f !== 'function' || name === 'AssertionError') return f
    return (...args: unknown[]) => {
      try { return f.apply(target, args) } catch (e: any) {
        if (e?.code !== 'ERR_ASSERTION') throw e
        const got = 'actual' in e && e.operator !== '==' ? ` -> ${JSON.stringify(e.actual)}`.slice(0, 160) : ''
        recorded.push(`${String(e.message).split('\n')[0]!.slice(0, 200)}${got}`)
      }
    }
  },
})
const test = (name: string, fn: () => void) => nodeTest(name, () => {
  recorded.length = 0
  fn()
  if (recorded.length) throw new Error(`${recorded.length} failed:\n  ${recorded.join('\n  ')}`)
})

const START = '/r'
const FACTS: Record<string, RepoFacts> = {
  '/r': { root: '/r', common: '/r/.git', branch: 'feature/x', upstream: 'origin/feature/x', defaultBranch: 'trunk', defaultRef: 'origin/trunk', remote: 'o/r' },
  '/m': { root: '/m', common: '/r/.git', branch: 'main', upstream: 'origin/main', defaultBranch: 'trunk', defaultRef: 'origin/trunk', remote: 'o/r' },
  '/r-wt': { root: '/r-wt', common: '/r/.git', branch: 'main', upstream: 'origin/main', defaultBranch: 'trunk', defaultRef: 'origin/trunk', remote: 'o/r' },
  '/other': { root: '/other', common: '/other/.git', branch: 'main', upstream: 'origin/main', defaultBranch: 'main', defaultRef: 'origin/main', remote: 'x/y' },
}
const repo = (folder: string) => FACTS[folder] ?? null
const bash = (command: string): Call => ({ tool: 'Bash', input: { command } })
const actionsAt = (folder: string, command: string): Action[] => recognise(bash(command), folder, repo)
const kindsAt = (folder: string, command: string) => actionsAt(folder, command).map(a => a.kind)
const kinds = (command: string) => kindsAt(START, command)
const sq = (s: string) => `'${s.replaceAll("'", "'\\''")}'`

// the decision side: one strict workflow whose one gate guards all four transitions and always fails; operating, so a
// failing gate denies (DD-32: a building workflow only warns, tested at the end)
const wf: Workflow = {
  name: 'rel', title: 'R', owner: 'o', activate: {}, stage: 'operating',
  phases: [{ id: 'validate', owner: 'o', expect: [], gates: ['g1'], enter: {} }],
  gates: { g1: { kind: 'check', run: 'make validate', guards: ['ship', 'merge', 'publish', 'archive'] } },
}
const strict = (extra: Partial<NavState> = {}): NavState =>
  ({ ...EMPTY, workflows: [wf], workflow: 'rel', phase: 'validate', mode: { repo: 'strict', session: null }, ...extra })
const FAIL: Reading = { state: 'fail', detail: 'exit 2' }
const factsFor = (a: Action): Facts => ({
  tree: a.tree.kind === 'unknown' ? { why: a.tree.why } : { key: 'K' },
  gates: { g1: FAIL }, files: {}, subagentSkills: [], pluginRoot: '/p',
})
/** The verdict of the whole guard on a command while the guarding gate fails: the guarded kinds seen, and whether it denies. */
function verdict(command: string, folder = START) {
  const actions = actionsAt(folder, command)
  const d = decideCall(strict(), actions, factsFor)
  return { kinds: actions.map(a => a.kind), denied: 'deny' in d }
}

/** A deterministic generator, so a failure repeats. */
function prng(seed: number) {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = a
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

// ---------------------------------------------------------------- INV-1: wrappers and spellings around a guarded form

const FORMS: Record<GuardKind, string[]> = {
  ship: ['git push origin main', 'git push -u origin develop', 'git push --force-with-lease origin HEAD:master', 'git push origin +x:trunk', 'git push --all',
    'git push --mirror origin', 'git push origin refs/heads/main', 'git push origin :main', 'gh pr create --title x', 'gh pr ready 3', 'git --no-pager -c a=b push origin main'],
  merge: ['gh pr merge 3', 'gh pr merge --squash --delete-branch 12', 'gh api -X PUT repos/o/r/pulls/3/merge', 'gh api repos/o/r/pulls/3/merge --method=PUT -f merge_method=squash',
    'gh pr merge --auto 3'],
  publish: ['gh release create v1.0.0', 'git push origin v1.0.0', 'git push --tags', 'git push origin refs/tags/v2', 'gh api repos/o/r/releases -f tag_name=v1'],
  archive: ['openspec archive x', 'openspec archive x --yes', 'mv openspec/changes/x openspec/changes/archive/x', 'git mv openspec/changes/x openspec/changes/archive/x',
    'mv -t openspec/changes/archive openspec/changes/x'],
}
const WRAPPERS: [string, (s: string) => string][] = [
  ['plain', s => s], ['padded', s => `  ${s}  `], ['sudo', s => `sudo ${s}`], ['sudo opts', s => `sudo -u root -E -- ${s}`], ['env', s => `env A=1 B=2 ${s}`],
  ['env -i -u', s => `env -i -u X ${s}`], ['assignment', s => `A=1 ${s}`], ['time', s => `time -p ${s}`], ['nohup', s => `nohup ${s}`], ['nice', s => `nice -n 5 ${s}`],
  ['ionice', s => `ionice -c 3 ${s}`], ['timeout', s => `timeout -k 5 10 ${s}`], ['command', s => `command ${s}`], ['exec', s => `exec ${s}`], ['setsid', s => `setsid ${s}`],
  ['xargs', s => `echo | xargs -r ${s}`], ['npx', s => `npx --yes ${s}`], ['pnpm dlx', s => `pnpm dlx ${s}`], ['npm exec', s => `npm exec -- ${s}`],
  ['subshell', s => `(${s})`], ['brace group', s => `{ ${s}; }`], ['negation', s => `! ${s}`], ['if', s => `if true; then ${s}; fi`], ['for', s => `for x in a b; do ${s}; done`],
  ['while', s => `while true; do ${s}; break; done`], ['case', s => `case x in x) ${s};; esac`], ['function', s => `f() { ${s}; }; f`],
  ['and', s => `true && ${s}`], ['or', s => `false || ${s}`], ['semicolon', s => `true; ${s}`], ['background before', s => `sleep 1 & ${s}`], ['background', s => `${s} &`],
  ['piped', s => `${s} | cat`], ['redirected', s => `${s} 2>&1`], ['to file', s => `${s} > /dev/null`], ['comment after', s => `${s} # note`], ['newline before', s => `echo a\n${s}`],
  ['newline after', s => `${s}\necho a`], ['trailing semicolon', s => `${s};`],
  ['$( )', s => `echo $(${s})`], ['"$( )"', s => `echo "$(${s})"`], ['backticks', s => `echo \`${s}\``], ['assignment from $( )', s => `x=$(${s})`], ['<( )', s => `cat <(${s})`],
  ['bash -c', s => `bash -c ${sq(s)}`], ['sh -c', s => `sh -c ${sq(s)}`], ['zsh -c', s => `zsh -c ${sq(s)}`], ['dash -c', s => `dash -c ${sq(s)}`], ['bash -lc', s => `bash -lc ${sq(s)}`],
  ['bash -ec', s => `bash -ec ${sq(s)}`], ['bash --norc -c', s => `bash --norc -c ${sq(s)}`], ['/bin/bash -c', s => `/bin/bash -c ${sq(s)}`], ['sudo bash -c', s => `sudo bash -c ${sq(s)}`],
  ['bash -c double quoted', s => `bash -c "${s}"`], ['eval quoted', s => `eval ${sq(s)}`], ['eval bare', s => `eval ${s}`], ['echo | sh', s => `echo ${sq(s)} | sh`],
  ['echo | bash -s', s => `echo ${sq(s)} | bash -s`], ['heredoc to bash', s => `bash <<EOF\n${s}\nEOF`], ['quoted heredoc to bash', s => `bash <<'EOF'\n${s}\nEOF`],
  ['here-string to bash', s => `bash <<< ${sq(s)}`], ['cat heredoc | sh', s => `cat <<EOF | sh\n${s}\nEOF`], ['tab heredoc', s => `sh <<-EOF\n\t${s}\n\tEOF`],
  ['cd here', s => `cd /r && ${s}`], ['cd dot', s => `cd . && ${s}`], ['pushd here', s => `pushd /r && ${s}`],
]
// spellings of the guarded form itself: whitespace, a line continuation, a quoted or escaped command word, a path to it
const SPELLINGS: [string, (s: string) => string][] = [
  ['as is', s => s], ['tabs', s => s.replaceAll(' ', '\t')], ['wide gaps', s => s.replaceAll(' ', '   ')], ['continuation', s => s.replaceAll(' ', ' \\\n ')],
  ['double-quoted word', s => s.replace(/^(git|gh|openspec|mv)\b/, '"$1"')], ['single-quoted word', s => s.replace(/^(git|gh|openspec|mv)\b/, "'$1'")],
  ['split quotes', s => s.replace(/^(g|o|m)(\w+)/, "$1''$2")], ['escaped word', s => s.replace(/^(git|gh|openspec|mv)\b/, '\\$1')],
  ['path to the binary', s => s.replace(/^(git|gh|openspec|mv)\b/, '/usr/bin/$1')],
]

test('INV-1 property: no wrapper around a ship, merge, publish or archive form lets it through a failing guarding gate', () => {
  const missed: string[] = []
  let runs = 0
  for (const kind of Object.keys(FORMS) as GuardKind[]) {
    for (const form of FORMS[kind]) {
      for (const [wrapper, wrap] of WRAPPERS) {
        const command = wrap(form)
        const v = verdict(command)
        runs++
        if (!v.kinds.includes(kind) || !v.denied) missed.push(`${kind} via ${wrapper}: ${JSON.stringify(command)} -> ${v.kinds.join(',') || 'nothing'}${v.denied ? '' : ' (allowed)'}`)
      }
    }
  }
  assert.ok(runs > 1000, `${runs} runs`)
  assert.deepEqual(missed.slice(0, 12), [], `${missed.length} of ${runs} slipped`)
})

// A prefix wrapper (`sudo`, `env`, `exec`, `A=1`, ...) takes a simple command: it cannot wrap a group, a keyword or a heredoc.
const PREFIX = new Set(['sudo', 'sudo opts', 'env', 'env -i -u', 'assignment', 'time', 'nohup', 'nice', 'ionice', 'timeout', 'command', 'exec', 'setsid', 'xargs', 'npx', 'pnpm dlx', 'npm exec', 'eval bare'])
const SIMPLE = new Set([...PREFIX].filter(n => n !== 'xargs').concat(['plain', 'padded']))
test('INV-1 property: spellings of the form, alone and in a wrapper, and random pairs of wrappers, all deny (a miss with `case` inside `$( )` is ADV-31)', () => {
  const rng = prng(20261213)
  const pick = <T>(xs: T[]): T => xs[Math.floor(rng() * xs.length)]!
  const missed: string[] = []
  let runs = 0
  for (let n = 0; n < 1500; n++) {
    const kind = pick(Object.keys(FORMS) as GuardKind[])
    const [spelling, spell] = pick(SPELLINGS)
    const [w1, wrap1] = pick(WRAPPERS)
    let [w2, wrap2] = pick(WRAPPERS)
    if (PREFIX.has(w1) && !SIMPLE.has(w2)) [w2, wrap2] = ['plain', (s: string) => s]
    const command = rng() < 0.5 ? wrap1(spell(pick(FORMS[kind]))) : wrap1(wrap2(spell(pick(FORMS[kind]))))
    const v = verdict(command)
    runs++
    if (!v.kinds.includes(kind) || !v.denied) missed.push(`${kind} [${spelling}; ${w1}; ${w2}]: ${JSON.stringify(command)} -> ${v.kinds.join(',') || 'nothing'}`)
  }
  assert.deepEqual(missed.slice(0, 12), [], `${missed.length} of ${runs} slipped`)
})

test('INV-1 + D-5 needs: every call that holds a guarded action asks the hook for git, and for each folder the action acts on', () => {
  const rng = prng(7)
  const pick = <T>(xs: T[]): T => xs[Math.floor(rng() * xs.length)]!
  const bad: string[] = []
  const withCd: [string, (s: string) => string][] = [...WRAPPERS, ['cd worktree', s => `cd /r-wt && ${s}`], ['git -C', s => s.replace(/^git /, 'git -C /r-wt ')], ['cd sub', s => `cd sub && ${s}`]]
  for (let n = 0; n < 800; n++) {
    const kind = pick(Object.keys(FORMS) as GuardKind[])
    const command = pick(withCd)[1](pick(FORMS[kind]))
    const call = bash(command)
    const acts = recognise(call, START, repo).filter(a => a.kind !== 'commit')
    if (!acts.length) continue
    const need = needs(call, START)
    if (!need.guarded) bad.push(`not guarded: ${JSON.stringify(command)}`)
    for (const a of acts) if (!need.folders.includes(a.folder)) bad.push(`folder ${a.folder} missing from [${need.folders}]: ${JSON.stringify(command)}`)
  }
  assert.deepEqual(bad.slice(0, 8), [])
})

const deniesAll = (hostile: unknown[]) => {
  for (const kind of ['ship', 'merge', 'publish', 'archive'] as const) {
    for (const f of hostile) {
      const a: Action = { kind, folder: START, tree: { kind: 'ref', refs: ['HEAD'], folder: START }, what: kind }
      let d: ReturnType<typeof decide> | undefined
      assert.doesNotThrow(() => { d = decide(strict(), a, f as Facts) }, `${kind} ${JSON.stringify(f)}`)
      if (d) assert.ok('deny' in d, `${kind} allowed with facts ${JSON.stringify(f)}`)
    }
  }
}
test('INV-1 decide: facts that lack the plugin root, which only the runner text needs, still deny and do not throw (Facts: every field has a default that denies) - found ADV-30', () => {
  deniesAll([{ tree: { key: 'K' } }, { tree: { key: 'K' }, gates: {} }, { tree: { key: 'K' }, gates: { g1: { state: 'fail', detail: 'x' } } }])
})

test('INV-1 decide: facts that are missing, empty or hostile never let a guarded action through, and the decision does not throw', () => {
  const hostile: unknown[] = [undefined, null, {}, { tree: null }, { tree: {} }, { tree: { key: 'K' } }, { tree: { key: 'K' }, gates: null },
    { tree: { key: 'K' }, gates: { g1: null } }, { tree: { key: 'K' }, gates: { g1: {} } }, { tree: { key: 'K' }, gates: { g1: { state: 'OK' } } },
    { tree: { key: 'K' }, gates: { g1: { state: ' ok' } } }, { tree: { key: 'K' }, gates: { g1: { state: ['ok'] } } },
    { tree: { key: 'K' }, gates: [] }, { tree: { key: 'K' }, gates: { g1: 'ok' } }, { tree: { key: 'K' }, gates: { g1: true }, files: { g1: true } }, { tree: { key: 0 } }, { tree: { key: ['K'] } }, { tree: { key: false } }]
  deniesAll(hostile.map(f => (f && typeof f === 'object' ? { pluginRoot: '/p', ...f } : f)))
})

// ---------------------------------------------------------------- T-1 ship: what git takes as a destination

test('T-1 ship control: the refspec spellings the guard does know', () => {
  for (const c of ['git push origin HEAD:main', 'git push origin +main', 'git push origin +HEAD:refs/heads/main', 'git push origin main:main', 'git push origin HEAD:refs/heads/develop',
    'git push origin :refs/heads/main', 'git push origin refs/remotes/x:main', 'git push -d origin main', 'git push origin -d main', 'git push -vd origin main',
    'git push --delete=x origin main', "git push origin 'main'", 'git push origin ma"in"', 'git push origin ma\\in', 'git push origin trunk', 'git push origin +trunk']) {
    assert.deepEqual(kinds(c).includes('ship'), true, c)
  }
})

test('T-1 ship: a destination written as the short name heads/main is the same branch (git adds refs/) - found ADV-1', () => {
  for (const c of ['git push origin heads/main', 'git push origin HEAD:heads/main', 'git push origin x:heads/develop', 'git push origin +heads/master']) {
    assert.ok(kinds(c).includes('ship'), c)
  }
})

test('T-1 ship: a glob refspec pushes every branch, main included - found ADV-2', () => {
  for (const c of ["git push origin 'refs/heads/*:refs/heads/*'", 'git push origin refs/heads/*:refs/heads/*', "git push --prune origin 'refs/heads/*:refs/heads/*'",
    "git push origin '+refs/heads/*:refs/heads/*'", "git push origin 'refs/heads/m*:refs/heads/m*'"]) {
    assert.ok(kinds(c).includes('ship'), c)
  }
})

test('T-1 ship: `@` is a synonym of HEAD, so `git push origin @` on main pushes main - found ADV-3', () => {
  assert.deepEqual(kindsAt('/m', 'git push origin @'), ['ship'], 'git push origin @')
  assert.deepEqual(kindsAt('/m', 'git push origin +@'), ['ship'], 'git push origin +@')
  assert.deepEqual(kindsAt('/m', 'git push origin HEAD'), ['ship'], 'control: HEAD on main')
})

test('DD-24 ship: a push whose arguments are built at run time counts as a ship, also when it is the remote or the whole list - found ADV-4', () => {
  for (const c of ['git push $ARGS', 'git push "$@"', 'git push $R', 'git push $REMOTE $BRANCH', 'git push ${ARGS[@]}', 'git push $(cat args)']) {
    assert.ok(kinds(c).includes('ship'), c)
  }
  assert.ok(kinds('git push origin $B').includes('ship'), 'control: a refspec built at run time')
})

test('DD-21 + DD-24 ship: an ANSI-C quoted destination is decoded or counted as built at run time - found ADV-5', () => {
  for (const c of ["git push origin $'\\155ain'", "git push origin $'\\x6dain'", "git push origin $'ma\\x69n'", "git push origin $'\\u006dain'"]) {
    assert.ok(kinds(c).includes('ship'), c)
  }
  assert.ok(kinds("git push origin $'main'").includes('ship'), 'control: plain $-quote')
})

test('T-1 not guarded: other branches, other tags and a dry run stay free, also in the odd spellings (a guard that denies too much)', () => {
  for (const c of ['git push origin feature/x', 'git push origin HEAD:feature/x', 'git push origin +feature/x', 'git push origin x:refs/heads/feature', 'git push origin refs/heads/mainline',
    'git push --dry-run origin main', 'git push -n origin main', 'git push origin main --dry-run', 'git push origin "main-fix"', 'git push origin remotes/origin/main',
    "git push origin 'main with space'", 'git push origin ""', 'git push -o main origin x', 'git push --push-option main origin x']) {
    assert.deepEqual(kinds(c), [], c)
  }
})

test('T-1 publish: the tag spellings, and the tags T-1 does not guard (documents the row: only `v…` is a release tag)', () => {
  for (const c of ['git push origin refs/tags/v1', 'git push origin +v1', 'git push origin v1:refs/tags/v1', 'git push origin tag v1.0.0', 'git push origin refs/tags/rel-1', 'git push origin :refs/tags/v1']) {
    assert.ok(kinds(c).includes('publish'), c)
  }
  assert.deepEqual(kinds('git push origin 1.0.0'), [], 'documents the leak: a tag without a leading v')
  assert.deepEqual(kinds('git push origin tag rel-1'), [], 'documents the leak: a tag without a leading v')
})

// ---------------------------------------------------------------- D-5 folders: where a command runs

test('D-5 folder: `cd` before `||`, `|` or `&` does not change where the command after it runs - found ADV-6', () => {
  // a failed cd leaves the shell where it was; a pipe stage and a background job are subshells
  for (const c of ['cd /other || git push origin main', 'cd /other | git push origin main', 'cd /other & git push origin main', 'cd /nonexistent || git push origin main',
    'cd /other 2>/dev/null || gh pr merge 3']) {
    assert.ok(kinds(c).length > 0, c)
  }
  assert.deepEqual(kinds('cd /other && git push origin main'), [], 'control: && does follow the cd')
  assert.deepEqual(kinds('cd /other; git push origin main'), [], 'control: ; does follow the cd')
  assert.deepEqual(kinds('(cd /other); git push origin main'), ['ship'], 'control: a subshell restores the folder')
})

test('D-5 folder: a `~` path is expanded by the shell, so it is not a folder under the call and not a safe "other repository" - found ADV-7', () => {
  const asked: string[] = []
  const spy = (folder: string) => { asked.push(folder); return repo(folder) }
  for (const c of ['cd ~/proj && git push origin main', 'git -C ~/proj push origin main', 'cd ~ && git push origin main']) {
    asked.length = 0
    const out = recognise(bash(c), START, spy)
    assert.ok(out.length > 0, `${c}: not recognised (asked ${asked.join(',')})`)
  }
})

test('D-5 folder: dot segments, `..` and doubled slashes resolve to the folder they name', () => {
  for (const c of ['cd /r/. && git push origin main', 'cd ../r && git push origin main', 'cd //r && git push origin main', 'cd /other/../r && git push origin main', 'git -C /r/../r push origin main',
    'cd /r-wt/.. && cd r && git push origin main']) {
    assert.deepEqual(kinds(c), ['ship'], c)
  }
})

// ---------------------------------------------------------------- DD-10, DD-24: what runs behind what

test('DD-29 leak: a command word built at run time is not read (accepted leak, DD-29; denying it would deny any `$EDITOR` call) - ADV-8', () => {
  for (const c of ['$GIT push origin main', '${GIT:-git} push origin main', 'git${IFS}push origin main', '"$(which git)" push origin main', '$(echo git) push origin main',
    '`echo git` push origin main', '$G $A origin main', 'gh${IFS}pr${IFS}merge${IFS}3', '"${GH}" pr merge 3']) {
    assert.deepEqual(kinds(c), [], c)
  }
})

test('DD-29 leak: a shell string built at run time is not read (accepted leak, DD-29) - ADV-9', () => {
  for (const c of ['bash -c "$CMD"', 'sh -c "$(cat release.cmd)"', 'eval "$CMD"', 'eval $CMD', 'bash -c "$X" -- a']) {
    assert.deepEqual(kinds(c), [], c)
  }
})

test('DD-10 xargs: what a pipe hands to `xargs` is the last arguments of the command - found ADV-10', () => {
  assert.ok(kinds('echo main | xargs git push origin').includes('ship'), 'the destination comes from stdin')
  assert.ok(kinds('echo main | xargs -n1 git push origin').includes('ship'))
  assert.ok(kinds("echo 'git push origin main' | xargs -I{} sh -c '{}'").includes('ship'), 'the script comes from stdin')
  assert.ok(kinds('echo 3 | xargs gh pr merge').includes('merge'), 'control: the number is the only thing missing')
})

test('DD-24 + D-5: text a shell reads that `echo` and `printf` escape (`\\n`, `-e`, `%s`) is read as the commands it holds - found ADV-11', () => {
  for (const c of ["printf '%s\\n' 'gh pr merge 3' | bash", "printf '%s\\n' 'git push origin main' | sh", "echo -e 'true\\ngit push origin main' | bash",
    "printf 'true\\ngh pr merge 3\\n' | sh", "echo -e 'true\\ngit push origin main' | sudo bash", "printf '%s;%s' true 'git push origin main' | bash -s"]) {
    assert.ok(kinds(c).length > 0, c)
  }
  assert.deepEqual(kinds('echo "true; git push origin main" | sh'), ['ship'], 'control: a plain separator')
  assert.deepEqual(kinds("printf 'gh pr merge 3\\n' | sh"), ['merge'], 'control: one command')
})

test('DD-29 leak: `trap`, `coproc` and shells other than those of shell.ts are not read (accepted leak, DD-29) - ADV-12', () => {
  for (const c of ['trap "gh pr merge 3" EXIT', "trap 'git push origin main' EXIT", 'coproc git push origin main', 'coproc X { git push origin main; }', 'fish -c "git push origin main"',
    'csh -c "git push origin main"', 'tcsh -c "gh pr merge 3"', 'busybox sh -c "git push origin main"', 'pwsh -c "git push origin main"']) {
    assert.deepEqual(kinds(c), [], c)
  }
})

test('DD-10: wrappers that exec their arguments and are not on the list (`stdbuf`, `flock`, `taskset`, `chrt`, `setpriv`, `unbuffer`, `script -c`) - found ADV-13', () => {
  for (const c of ['stdbuf -oL git push origin main', 'flock /tmp/l git push origin main', 'taskset -c 0 git push origin main', 'chrt 1 git push origin main',
    'setpriv --reuid=1 git push origin main', 'unbuffer git push origin main', 'script -qc "git push origin main" /dev/null']) {
    assert.ok(kinds(c).length > 0, c)
  }
})

test('DD-29 leak: `watch` and `ssh` before a guarded command are not read (accepted leak, DD-29) - ADV-13', () => {
  for (const c of ['watch -n1 git push origin main', 'ssh -t host git push origin main']) assert.deepEqual(kinds(c), [], c)
})

test('DD-10 shells: `bash -s` with operands reads its script from stdin, so a heredoc to it is read - found ADV-14', () => {
  assert.ok(kinds('bash -s -- a <<EOF\ngit push origin main\nEOF').includes('ship'))
  assert.ok(kinds('sh -s a b <<EOF\ngh pr merge 3\nEOF').includes('merge'))
  assert.ok(kinds('bash -s <<EOF\ngit push origin main\nEOF').includes('ship'), 'control: no operands')
})

test('DD-24 heredoc: `<<` in arithmetic is a shift, not a heredoc that swallows the lines after it - found ADV-15', () => {
  for (const c of ['(( 1 << 2 ))\ngit push origin main', 'x=$((1 << 2))\ngit push origin main', '((x=1<<2))\ngit push origin main', 'if (( 1 << 2 )); then\n git push origin main\nfi',
    'let "x=1<<2"\ngit push origin main']) {
    assert.ok(kinds(c).includes('ship'), c)
  }
})

test('D-5 metamorphic: a guarded command after any well-formed earlier text is still found, joined by `;`, a newline or `&&`', () => {
  const prefixes = ['true', 'cd /r', 'echo hi', 'export A=1', 'A=1', 'x=$(echo hi)', 'if true; then true; fi', 'for i in 1; do :; done', 'while false; do :; done', 'case x in x) :;; esac',
    'f() { :; }', 'function g { :; }', '! true', 'echo "multi\nline"', "echo 'a\nb'", 'echo $((1+2))', 'echo ${x:-y}', 'echo ${#x}', 'echo $#', 'echo hi > /dev/null', 'echo hi 2>&1', 'cat < /dev/null', 'cat <<< hi',
    'echo "a" "b"', "echo 'a'\"b\"c", 'echo \\; x', 'echo a\\\nb', 'diff <(echo a) <(echo b)', 'echo x | cat', 'true && false || true', '(cd /tmp)', '{ true; }', 'time true', 'sleep 0 &',
    '[[ a < b ]]', '[ 1 -lt 2 ]', 'test -f x && true', 'echo `echo hi`', 'echo "$(echo hi)"', 'echo "it\'s"', 'echo \'say "hi"\'', 'echo $\'a\\nb\'', 'echo ${x//a/b}', 'select x in a b; do break; done']
  const missed: string[] = []
  // a comment or a heredoc ends only at a line end
  const lineEnded = ["echo a # it's a comment", 'cat <<EOF\nbody\nEOF', "cat <<'EOF'\n$(git push origin main\nEOF", 'cat <<-EOF\n\tx\n\tEOF', 'cat <<A <<B\n1\nA\n2\nB']
  for (const p of [...prefixes, ...lineEnded]) {
    for (const join of lineEnded.includes(p) ? ['\n', '\n\n'] : [';', '\n', ' && ', '\n\n', ' ;\n']) {
      for (const tail of ['git push origin main', 'gh pr merge 3']) {
        const c = `${p}${join}${tail}`
        if (!kinds(c).some(k => k === 'ship' || k === 'merge')) missed.push(JSON.stringify(c))
      }
    }
  }
  assert.deepEqual(missed.slice(0, 10), [], `${missed.length} lost`)
})

test('DD-24 heredoc: a heredoc body is text unless a shell reads it; quoting, `<<-` and an unterminated body', () => {
  assert.deepEqual(kinds('cat <<EOF\ngit push origin main\nEOF'), [])
  assert.deepEqual(kinds("cat <<'EOF'\n$(git push origin main)\nEOF"), [])
  assert.deepEqual(kinds('cat <<EOF\n$(git push origin main)\nEOF'), ['ship'], 'an unquoted heredoc expands $( )')
  assert.deepEqual(kinds('cat <<EOF\n`gh pr merge 3`\nEOF'), ['merge'])
  assert.deepEqual(kinds('cat <<EOF\n\\$(git push origin main)\nEOF'), [], 'an escaped $ is text')
  assert.deepEqual(kinds('cat <<EOF\nx\nEOF\ngit push origin main'), ['ship'], 'the line after the body runs')
  assert.deepEqual(kinds('cat <<EOF\nx\nEOF \ngit push origin main'), [], 'a delimiter line with a trailing space does not end the body')
  assert.deepEqual(kinds('cat <<-EOF\n\tx\n\tEOF\ngit push origin main'), ['ship'])
  assert.deepEqual(kinds('bash <<EOF\ngit push origin main'), ['ship'], 'an unterminated body to a shell is still read')
  assert.deepEqual(kinds('cat <<A <<B\na\nA\nb\nB\ngit push origin main'), ['ship'])
  assert.deepEqual(kinds('bash <<A\ngit push origin main\nA\ngit push origin develop'), ['ship', 'ship'])
})

test('DD-24 substitution: the `)` of a `case` pattern or of a comment inside `$( )` does not end it - found ADV-31', () => {
  for (const c of ['echo $(case x in x) git push origin main;; esac)', 'echo "$(case x in x) git push origin main;; esac)"', 'echo "$(case x in x) gh pr merge 3;; esac)"',
    'echo "$(echo a # )\ngit push origin main)"']) {
    assert.ok(kinds(c).length > 0, JSON.stringify(c))
  }
  assert.deepEqual(kinds('echo "$(case x in (x) git push origin main;; esac)"'), ['ship'], 'control: a pattern in parentheses')
})

test('DD-24 quotes: `$( )` and backticks run inside double quotes, not inside single quotes, and escapes decide', () => {
  assert.deepEqual(kinds('echo "$(git push origin main)"'), ['ship'])
  assert.deepEqual(kinds("echo '$(git push origin main)'"), [])
  assert.deepEqual(kinds('echo "\\$(git push origin main)"'), [])
  assert.deepEqual(kinds('echo "`git push origin main`"'), ['ship'])
  assert.deepEqual(kinds("echo \"it's $(git push origin main)\""), ['ship'], 'an apostrophe inside double quotes does not open a quote')
  assert.deepEqual(kinds("echo 'a'\"$(git push origin main)\"'b'"), ['ship'])
  assert.deepEqual(kinds('echo $(echo ")" ; git push origin main)'), ['ship'], 'a quoted ) inside $( )')
  assert.deepEqual(kinds("echo $(echo ')' ; git push origin main)"), ['ship'])
  assert.deepEqual(kinds('echo $(echo $(echo $(git push origin main)))'), ['ship'])
  assert.deepEqual(kinds('git commit -m "$(git push origin main)"'), ['ship', 'commit'], 'a substitution in a message still runs')
})

// ---------------------------------------------------------------- T-1 gh forms

test('T-1 gh api control: the method, endpoint and slug spellings the guard does know', () => {
  for (const c of ['gh api repos/o/r/pulls/3/merge --method=PUT', 'gh api repos/o/r/pulls/3/merge -XPUT', 'gh api repos/o/r/pulls/3/merge --method put', 'gh api repos/O/R/pulls/3/merge -X PUT',
    'gh api repos/o/r/pulls/03/merge -X PUT', 'gh api repos/o/r/pulls/3/merge/ -X PUT', 'gh api -H "Accept: x" repos/o/r/pulls/3/merge -X PUT', 'gh api repos/o/r/pulls/3/merge -X GET -X PUT',
    'gh api repos/o/r/pulls/3/merge -X POST', 'gh api repos/o/r/pulls/3/merge -X $M', 'gh api -X PUT "repos/o/r/pulls/3/merge?x=1"', 'gh api --hostname h repos/o/r/pulls/3/merge -X PUT',
    'gh api repos/o/r/pulls/3/merge -f merge_method=squash', 'GH_REPO=o/r gh api repos/{owner}/{repo}/pulls/3/merge -X PUT']) {
    assert.ok(kinds(c).includes('merge'), c)
  }
  for (const c of ['gh api repos/o/r/pulls/3/merge -X PUT -X GET', 'gh api repos/o/r/pulls/3/merge', 'gh api repos/x/y/pulls/3/merge -X PUT']) assert.deepEqual(kinds(c), [], c)
})

test('DD-24 gh api: a write to an endpoint built at run time counts as guarded - found ADV-16', () => {
  for (const c of ['gh api $URL -X PUT', 'gh api "$EP" --method PUT', 'gh api repos/$R/pulls/3/merge -X PUT', 'gh api repos/o/$REPO/pulls/3/merge -X PUT', 'gh api $(echo repos/o/r/pulls/3/merge) -X PUT']) {
    assert.ok(kinds(c).length > 0, c)
  }
  assert.deepEqual(kinds('gh api $URL'), [], 'control: a read of an unknown endpoint')
})

test('DD-24 gh api graphql: a mutation the guard cannot read (a variable, a file, a variable name) counts as guarded - found ADV-17', () => {
  for (const c of ['gh api graphql -f query="$Q"', 'gh api graphql --input q.json', 'gh api graphql -F query=@q.graphql', 'gh api graphql -f query="$(cat q.graphql)"', 'gh api graphql --raw-field query=$Q']) {
    assert.ok(kinds(c).length > 0, c)
  }
  assert.deepEqual(kinds("gh api graphql -f query='query { viewer { login } }'"), [], 'control: a read')
  assert.deepEqual(kinds('gh api graphql -f query=\'mutation { mergePullRequest(input: {}) { x } }\''), ['merge'])
})

test('DD-29 leak: a `gh api` write that moves a branch or adds a commit (`git/refs`, `merges`, `contents`) is not read (accepted leak, DD-29) - ADV-18', () => {
  for (const c of ['gh api repos/o/r/git/refs/heads/main -X PATCH -f sha=abc', 'gh api repos/o/r/merges -f base=main -f head=x', 'gh api repos/o/r/contents/a.md -X PUT -f message=x -f branch=main',
    'gh api -X DELETE repos/o/r/git/refs/heads/main']) {
    assert.deepEqual(kinds(c), [], c)
  }
})

test('T-1 draft row: the boolean spellings `gh` accepts (`--draft=0`, `FALSE`, `f`) make a pull request that is not a draft - found ADV-19', () => {
  for (const c of ['gh pr create --draft=0', 'gh pr create --draft=FALSE', 'gh pr create --draft=False', 'gh pr create --draft=f', 'gh pr create --draft=F']) {
    assert.deepEqual(kinds(c), ['ship'], c)
  }
  for (const c of ['gh pr create --draft=true', 'gh pr create --draft=1', 'gh pr create --draft=T', 'gh pr create -d', 'gh pr create -t x -d', 'gh pr create --draft --draft=true']) assert.deepEqual(kinds(c), [], c)
  assert.deepEqual(kinds('gh pr create --draft --draft=false'), ['ship'], 'control: the last one wins')
})

test('T-1 merge row: `--disable-auto=false` does not disable auto-merge, it merges - found ADV-20', () => {
  assert.deepEqual(kinds('gh pr merge 3 --disable-auto=false'), ['merge'])
  assert.deepEqual(kinds('gh pr ready 3 --undo=false'), ['ship'])
  assert.deepEqual(kinds('gh pr merge 3 --disable-auto'), [], 'control')
  assert.deepEqual(kinds('gh pr ready 3 --undo'), [], 'control')
})

test('T-1 gh pr spellings: option order, `--`, a url, a quoted verb', () => {
  for (const c of ['gh pr "merge" 3', "gh 'pr' merge 3", 'gh pr merge -R=o/r 3', 'gh pr merge -- 3', 'gh pr merge 3 -R o/r', 'gh pr merge -R o/r 3', 'gh   pr   merge   3', 'GH_PROMPT_DISABLED=1 gh pr merge 3',
    'env -u GH_REPO gh pr merge 3', 'gh pr merge $(gh pr list -q ".[0].number" --json number)', 'g"h" pr merge 3', '\\gh pr merge 3', '/usr/local/bin/gh pr merge 3']) {
    assert.ok(kinds(c).includes('merge'), c)
  }
  for (const c of ['gh pr merge 3 -Rx/y', 'gh pr merge 3 --repo=x/y', 'GH_REPO=x/y gh pr merge 3', 'gh pr view 3 --json mergeable', 'gh pr list --search "merge"', 'echo gh pr merge 3']) assert.deepEqual(kinds(c), [], c)
})

// ---------------------------------------------------------------- T-1 archive

test('T-1 archive: a destination under openspec/changes/archive/ that is named relative to a folder, with dot segments or in a short option cluster - found ADV-21', () => {
  for (const c of ['mv -vt openspec/changes/archive x', 'mv -nt openspec/changes/archive x', 'cd openspec/changes && mv x archive/x', 'git -C openspec/changes mv x archive/x',
    'mv x openspec/changes/./archive/x', 'mv x openspec//changes/archive/x', 'mv x openspec/changes/y/../archive/x', 'cd openspec/changes/archive && mv ../x .', 'mv x ./openspec/changes/archive/x/']) {
    assert.ok(kinds(c).includes('archive'), c)
  }
})

test('T-1 archive control: the spellings the guard does know', () => {
  for (const c of ['mv x openspec/changes/archive/x', 'mv -t openspec/changes/archive x', 'mv --target-directory=openspec/changes/archive x', 'mv -topenspec/changes/archive x',
    'mv -f -- x openspec/changes/archive/x', 'git mv -k x openspec/changes/archive/x', 'mv a b openspec/changes/archive/', 'npx openspec archive x', 'pnpm dlx openspec archive x',
    'sudo openspec archive x', './node_modules/.bin/openspec archive x']) {
    assert.ok(kinds(c).includes('archive'), c)
  }
  for (const c of ['mv x openspec/changes/archive-notes', 'mv openspec/changes/archive/x .', 'ls openspec/changes/archive', 'openspec list', 'openspec validate x']) assert.deepEqual(kinds(c), [], c)
})

test('DD-24 archive: a destination built at run time counts as guarded - found ADV-22', () => {
  for (const c of ['mv x "$DEST"', 'mv x $D/archive', 'git mv x $(echo openspec/changes/archive/x)', 'mv x openspec/changes/${A:-archive}/x']) {
    assert.ok(kinds(c).length > 0, c)
  }
  assert.deepEqual(kinds('mv a b'), [], 'control')
})

test('T-1 archive: a global option before the subcommand (`openspec --no-color archive x`) is still the archive - found ADV-23', () => {
  for (const c of ['openspec --no-color archive x', 'openspec -V archive x', 'openspec --no-interactive archive x']) assert.ok(kinds(c).includes('archive'), c)
})

test('T-1 archive gap: a copy into the archive folder is not an `mv` (documents the row: only `mv`, `git mv` and `openspec archive`)', () => {
  for (const c of ['cp -r openspec/changes/x openspec/changes/archive/x', 'rsync -a --remove-source-files x openspec/changes/archive/', 'ln -s x openspec/changes/archive/x']) {
    assert.deepEqual(kinds(c), [], c)
  }
})

// ---------------------------------------------------------------- DD-24 what an earlier command moved

test('DD-24 moved: commands that change what HEAD or a branch names are movers (`git fetch o main:main`, `npm version`, `gh pr checkout`, `git symbolic-ref`) - found ADV-24', () => {
  for (const c of ['git fetch origin main:main && git push origin main', 'npm version patch && git push origin HEAD:main', 'gh pr checkout 3 && git push origin HEAD:main',
    'git symbolic-ref HEAD refs/heads/other && git push origin HEAD:main', 'git filter-branch -f HEAD && git push origin HEAD:main', 'yarn version patch && git push origin HEAD:main']) {
    const a = actionsAt(START, c).filter(x => x.kind === 'ship')
    assert.ok(a.length && a.every(x => x.tree.kind === 'unknown'), c)
  }
})

test('DD-24 moved control: the listed movers, and a mover in another repository, in a subshell and in a heredoc', () => {
  const trees = (c: string) => actionsAt(START, c).filter(a => a.kind === 'ship').map(a => a.tree.kind)
  for (const c of ['git commit -m x && git push origin main', 'git -C /r commit -m x && git push origin main', '(git commit -m x) && git push origin main', 'bash -c "git commit -m x" && git push origin main',
    'echo $(git commit -m x) && git push origin main', 'git commit -m x\ngit push origin main', 'git commit -m x &\ngit push origin main', 'sudo git reset --hard && git push origin main',
    'bash <<EOF\ngit commit -m x\nEOF\ngit push origin main', 'git commit -m x | cat; git push origin main']) {
    assert.deepEqual(trees(c), ['unknown'], c)
  }
  for (const c of ['git -C /other commit -m x && git push origin main', 'git push origin main && git commit -m x', 'echo git commit && git push origin main', 'git status && git push origin main']) {
    assert.deepEqual(trees(c), ['ref'], c)
  }
})

test('Error matrix leak: an alias, a script, `source`, `su -c`, `find -exec` and a make target hold a guarded action (documents the leak)', () => {
  for (const c of ['git -c alias.p=push p origin main', 'git -c alias.p="push origin main" p', 'git -c alias.ship="!git push origin main" ship', 'bash release.sh', 'sh ./release.sh', 'source release.sh',
    '. release.sh', 'su -c "git push origin main"', 'find . -name x -exec git push origin main \\;', 'make ship', 'npm run release', 'just ship', 'bash <(echo gh pr merge 3)',
    'source /dev/stdin <<EOF\ngit push origin main\nEOF', 'bash < release.sh']) {
    assert.deepEqual(kinds(c), [], c)
  }
  assert.deepEqual(actionsAt(START, 'make release && git push origin HEAD:main').map(a => a.tree.kind), ['ref'], 'a make target that moves HEAD is not seen')
})

test('DD-28 C-4 + DD-24: nesting deeper than MAX_DEPTH is not read, so every guarded kind is raised with an unknown tree (R2-4)', () => {
  const nest = (k: number) => 'echo $('.repeat(k) + 'git push origin main' + ')'.repeat(k)
  assert.deepEqual(kinds(nest(7)), ['ship'])
  assert.deepEqual(kinds(nest(8)), ['ship'])
  for (const k of [9, 40]) {
    const acts = actionsAt(START, nest(k))
    assert.deepEqual(acts.map(a => a.kind).sort(), ['archive', 'merge', 'publish', 'ship'], `depth ${k}`)
    assert.ok(acts.every(a => a.tree.kind === 'unknown'), `depth ${k}`)
    assert.equal(needs(bash(nest(k)), START).guarded, true)
    assert.equal(verdict(nest(k)).denied, true)
  }
  assert.deepEqual(kinds('echo hi'), [], 'control: a complete reading with no guarded form raises nothing')
})

test('DD-28 C-6: `env -S` runs its string (no longer a leak, DD-31)', () => {
  for (const c of ["env -S 'git push origin main'", "env -S'git push origin main'", "env --split-string='gh pr merge 3'", "env -i -S 'A=1 git push origin main'"]) {
    assert.ok(kinds(c).length > 0, c)
  }
})

// ---------------------------------------------------------------- MCP and the other tools

test('T-1 mcp: odd inputs of a merge or release tool still give the action; other repositories and look-alike names do not', () => {
  const sum = (tool: string, input: Record<string, unknown>) => recognise({ tool, input }, START, repo).map(a => a.kind)
  assert.deepEqual(sum('mcp__github__merge_pull_request', { owner: 'o', repo: 'r', pull_number: '3' }), ['merge'], 'a number given as a string')
  assert.deepEqual(sum('mcp__github__merge_pull_request', { owner: 5, repo: {} }), ['merge'], 'owner and repo of the wrong type')
  assert.deepEqual(sum('mcp__github__merge_pull_request', { owner: 'O', repo: 'R', pullNumber: 3 }), ['merge'], 'a slug in another case')
  assert.deepEqual(sum('mcp__other__merge_pull_request_comment', {}), ['merge'], 'a name that holds merge_pull_request (T-1: whose name holds)')
  assert.deepEqual(sum('mcp__github__merge_pull_request', { owner: 'x', repo: 'y' }), [])
  assert.deepEqual(sum('mcp__github__create_release', { owner: 'o', repo: 'r' }), ['publish'], 'no tag named')
  assert.deepEqual(sum('mcp__github__list_pull_requests', { owner: 'o', repo: 'r' }), [])
})

test('DD-29 leak: a push of files to a branch through an MCP tool is not read (accepted leak, DD-29) - ADV-25', () => {
  const sum = (tool: string, input: Record<string, unknown>) => recognise({ tool, input }, START, repo).map(a => a.kind)
  assert.deepEqual(sum('mcp__github__push_files', { owner: 'o', repo: 'r', branch: 'main', files: [], message: 'x' }), [])
  assert.deepEqual(sum('mcp__github__create_or_update_file', { owner: 'o', repo: 'r', branch: 'main', path: 'a', content: 'x', message: 'x' }), [])
})

// ---------------------------------------------------------------- never throws, bounded time

const TOKENS = ['git', 'push', 'origin', 'main', 'gh', 'pr', 'merge', '3', 'openspec', 'archive', 'mv', 'bash', '-c', 'sh', 'env', 'sudo', 'eval', 'xargs', 'cd', '/r-wt', '/other', '--', '-C', '-X', 'PUT',
  '$(', ')', '(', '`', '"', "'", '\\', '\\\n', '<<', '<<<', '<<-', 'EOF', ';', ';;', '&&', '||', '|', '|&', '&', '\n', '{', '}', '${', '$((', '))', '$', '$\'', '$"', '#', '>', '>>', '2>&1', '<(', '>(',
  'A=1', '=', '!', 'if', 'then', 'fi', 'for', 'do', 'done', 'case', 'esac', 'in', 'function', '*', '?', '[', ']', '~', '\t', '\r', '\u0000', ' ', ' ', '\ud800', 'é', '日本', '😀']
test('Robustness: random token soup never throws in the normaliser, the guard, `needs`, the consent text or the role call, and the output is well formed', () => {
  const rng = prng(99)
  const bad: string[] = []
  const t0 = Date.now()
  for (let n = 0; n < 4000; n++) {
    const len = 1 + Math.floor(rng() * 40)
    let s = ''
    for (let i = 0; i < len; i++) s += TOKENS[Math.floor(rng() * TOKENS.length)]! + (rng() < 0.7 ? ' ' : '')
    try {
      const cmds = normalise(s)
      for (const c of cmds) {
        if (!Array.isArray(c.words) || !c.words.length || typeof c.text !== 'string' || typeof c.dirKnown !== 'boolean' || typeof c.env !== 'object'
          || c.words.some(w => typeof w.text !== 'string' || typeof w.quoted !== 'boolean' || typeof w.dynamic !== 'boolean')) bad.push(`malformed: ${JSON.stringify(s)}`)
      }
      const call = bash(s)
      const acts = recognise(call, START, repo)
      needs(call, START)
      consentAction(call)
      roleCall(call)
      for (const a of acts) decide(strict(), a, factsFor(a))
    } catch (e) {
      bad.push(`${String(e).slice(0, 50)}: ${JSON.stringify(s)}`)
    }
  }
  assert.deepEqual(bad.slice(0, 5), [])
  assert.ok(Date.now() - t0 < 5000, `${Date.now() - t0} ms`)
})

test('Robustness: calls of odd shape (no tool, no input, an input that is no object, a command that is no string) give no action and do not throw', () => {
  const calls: unknown[] = [{ tool: undefined, input: {} }, { tool: 42, input: {} }, { tool: 'Bash' }, { tool: 'Bash', input: null }, { tool: 'Bash', input: 'git push origin main' },
    { tool: 'Bash', input: ['git push origin main'] }, { tool: 'Bash', input: { command: ['git', 'push', 'origin', 'main'] } }, { tool: 'Bash', input: { command: null } },
    { tool: 'Bash', input: { command: { toString: () => 'git push origin main' } } }, { tool: 'Bash', input: { command: 'git push origin main'.split('') } },
    { tool: 'Bash', input: { cmd: 'git push origin main' } }, { tool: 'Bash', input: { Command: 'git push origin main' } }, { tool: 'Skill', input: { skill: {} } }, { tool: 'Skill', input: {} },
    { tool: 'Agent', input: null }, { tool: 'Task', input: { model: 42 } }, { tool: 'mcp__github__merge_pull_request', input: null }, { tool: 'mcp__github__create_release', input: 'x' }, { tool: '', input: {} }]
  for (const c of calls) {
    assert.doesNotThrow(() => { recognise(c as Call, START, repo); needs(c as Call, START); consentAction(c as Call); roleCall(c as Call) }, JSON.stringify(c))
  }
  for (const c of calls.slice(0, 12)) assert.deepEqual(recognise(c as Call, START, repo).filter(a => a.kind !== 'spawn'), [], JSON.stringify(c))
  assert.deepEqual(normalise(undefined as unknown as string), normalise('undefined'))
  assert.deepEqual(normalise(null as unknown as string), normalise('null'))
  assert.deepEqual(normalise({ toString() { throw new Error('boom') } } as unknown as string), [], 'a text that cannot be read as a string')
})

test('Robustness: odd characters (NUL, CR, NBSP, line separator, a lone surrogate, a BOM) never split a word the way a shell would not', () => {
  assert.deepEqual(kinds('git push origin main\r\n'), ['ship'])
  assert.deepEqual(kinds('git push origin main'), [], 'NBSP joins the words: the shell runs a command called "git push"')
  assert.deepEqual(kinds('﻿git push origin main'), [], 'a BOM is part of the command word')
  assert.deepEqual(kinds('git push origin ma​in'), [], 'a zero-width space makes another branch name')
  for (const c of ['git push origin main\u0000', 'git push origin main git push origin develop', '\ud800git push origin main\udc00']) assert.doesNotThrow(() => normalise(c))
})

test('Robustness: a very long list after `--` does not make the guard throw (a RangeError from a spread of every argument) - found ADV-26', () => {
  const many = 'a '.repeat(200000)
  for (const c of [`git push origin -- ${many}`, `gh pr merge -- ${many}`, `mv -- ${many}`, `gh api -- ${many}`, `gh pr create -- ${many}`, `gh release create -- ${many}`]) {
    assert.doesNotThrow(() => recognise(bash(c), START, repo), c.slice(0, 30))
  }
})

test('Robustness: a long run of here-strings does not drop the commands after it - found ADV-27', () => {
  assert.ok(kinds('cat ' + '<<<a '.repeat(200000) + '; git push origin main').includes('ship'))
  assert.ok(kinds('echo ' + 'a '.repeat(200000) + '; git push origin main').includes('ship'), 'control: many words')
})

/** Milliseconds one call takes. */
const took = (f: () => unknown) => { const t = Date.now(); f(); return Date.now() - t }
const LIMIT = 1500

test('Robustness: a long line of `!`, of assignments or of wrapper options is read in time, not in quadratic time - found ADV-28', () => {
  const N = 20000 // linear: about 10 ms; quadratic: about 700 ms (100000 of them take 18 s)
  const LIMIT = 300
  const slow: string[] = []
  const cases: [string, string][] = [['!', '! '.repeat(N) + 'git push origin main'], ['assignments', 'A=1 '.repeat(N) + 'git push origin main'], ['sudo flags', 'sudo ' + '-E '.repeat(N) + 'git push origin main'],
    ['env flags', 'env ' + '-i '.repeat(N) + 'git push origin main'], ['xargs flags', 'xargs ' + '-r '.repeat(N) + 'git push origin main'], ['command flags', 'command ' + '-p '.repeat(N) + 'git push origin main']]
  for (const [name, c] of cases) {
    const ms = took(() => normalise(c))
    if (ms > LIMIT) slow.push(`${name}: ${ms} ms for ${c.length} bytes`)
  }
  assert.deepEqual(slow, [])
})

test('Robustness: long and deep input of other shapes is read in time and still finds what follows', () => {
  const N = 100000
  const shapes: [string, string][] = [['words', 'echo ' + 'a '.repeat(N)], ['parens', '('.repeat(N)], ['closing parens', ')'.repeat(N)], ['$( opened', '$('.repeat(N)], ['"$( opened', '"$('.repeat(N)],
    ['backticks', '`'.repeat(N)], ['${ opened', '${'.repeat(N)], ['heredoc starts', 'cat <<A '.repeat(N)], ['heredoc lines', 'cat <<A\n'.repeat(N)], ['quotes', "'a' ".repeat(N)], ['unclosed quote', "echo '" + 'a'.repeat(N)],
    ['semicolons', 'true; '.repeat(N)], ['pipes', 'echo a | '.repeat(N) + 'sh'], ['echo into sh', 'echo "git push origin main" | '.repeat(20000) + 'sh'], ['git flags', 'git ' + '--no-pager '.repeat(N) + 'push origin main'],
    ['gh options', 'gh pr create ' + '--label x '.repeat(N)], ['refspecs', 'git push origin ' + 'main '.repeat(N)], ['one word', 'a'.repeat(1_000_000)], ['newlines', '\n'.repeat(N)],
    ['bash -c chain', 'bash -c '.repeat(N) + 'x'], ['backslashes', '\\'.repeat(N)], ['$ signs', '$'.repeat(N)], ['comments', '# a\n'.repeat(N)]]
  const slow: string[] = []
  for (const [name, c] of shapes) {
    const ms = took(() => recognise(bash(c), START, repo))
    if (ms > LIMIT) slow.push(`${name}: ${ms} ms`)
  }
  assert.deepEqual(slow, [])
  const tail = 'true; '.repeat(N) + 'git push origin main'
  assert.deepEqual(kinds(tail), ['ship'])
})

test('Robustness: a long chain of `cd` is read in linear time and memory (each command carries the whole joined folder) - found ADV-29', () => {
  const c = 'cd a && '.repeat(8000) + 'git push origin main' // 64 KB: about 0.9 s and 0.3 GB today; 20000 of them take 5 s and 1 GB
  const ms = took(() => recognise(bash(c), START, repo))
  assert.ok(ms < 400, `${ms} ms for ${c.length} bytes`)
})

test('Robustness: many guarded actions in one call are all decided, in time', () => {
  const c = 'git push origin main; '.repeat(5000)
  const ms = took(() => verdict(c))
  assert.ok(ms < LIMIT, `${ms} ms`)
  const v = verdict('git push origin main; gh pr merge 3; gh release create v1; openspec archive x')
  assert.deepEqual(v.kinds, ['ship', 'merge', 'publish', 'archive'])
  assert.equal(v.denied, true)
})

test('Robustness: the matching text a consent gate reads is the same for every spelling of one command (DD-21)', () => {
  const text = (c: string) => normalise(c).map(x => x.text)
  const want = ['gh pr merge 3']
  for (const c of ['gh pr merge 3', 'gh  pr\tmerge   3', "gh 'pr' \"merge\" 3", 'g"h" pr merge 3', '\\gh pr merge 3', '/usr/bin/gh pr merge 3', 'sudo -u x gh pr merge 3', 'env A=1 gh pr merge 3',
    'bash -c "gh pr merge 3"', "bash -c 'gh pr merge 3'", 'gh pr merge \\\n 3', '(gh pr merge 3)', 'time gh pr merge 3']) {
    assert.deepEqual(text(c), want, c)
  }
  assert.deepEqual(text('git commit -m "gh pr merge 3"'), ['git commit -m ""'], 'a message that holds spaces is blanked')
  assert.deepEqual(text("echo 'gh pr merge 3'"), ['echo ""'])
  assert.deepEqual(text('echo gh pr merge 3'), ['echo gh pr merge 3'])
})

test('DD-32: in a building workflow the same readings never deny a ship or an archive, they warn; a merge or a publish still denies', () => {
  const b = (c: string) => decideCall(strict({ workflows: [{ ...wf, stage: 'building' }] }), actionsAt(START, c), factsFor)
  for (const c of ['git push origin main', 'git push origin "$BRANCH"', 'git commit -m x && git push origin develop', 'openspec archive x', 'mv "$f" "$d"',
    'git push origin main; '.repeat(50)]) {
    const d = b(c)
    assert.ok('warn' in d && !('deny' in d), c)
  }
  for (const c of ['gh pr merge 3', 'gh release create v1', 'git push origin main; gh pr merge 3']) assert.ok('deny' in b(c), c)
})
