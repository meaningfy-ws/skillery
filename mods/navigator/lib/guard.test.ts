import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EMPTY, type NavState, type Warning, type Workflow } from './state.ts'
import type { Reading } from './gate-check.ts'
import { askRoleRules, consentAction, decide, decideCall, gatesGuarding, needs, recognise, roleCall, ROLE_RULES, type Action, type Call, type Facts,
  type RepoFacts, type RoleRule } from './guard.ts'
import { normalise } from './shell.ts'
import { warnedKey } from './strict.ts'

// Task 2.8 and 2.10 (D-5, D-6, DD-10, DD-11, DD-15, DD-24, INV-1). Success: each recognised and each bypass form of
// T-1 gives the guarded action with the tree it acts on; the decision allows only when every gate that guards the
// action is ok at that tree or accepted there; the text to the model names every failing gate and no way out.
// Failure: a mention, a draft, a dry run, a read, another branch or another repository is not caught.

const START = '/r'
const FACTS: Record<string, RepoFacts> = {
  '/r': { root: '/r', common: '/r/.git', branch: 'feature/x', upstream: 'origin/feature/x', defaultBranch: 'trunk', defaultRef: 'origin/trunk', remote: 'o/r' },
  '/r-wt': { root: '/r-wt', common: '/r/.git', branch: 'main', upstream: 'origin/main', defaultBranch: 'trunk', defaultRef: 'origin/trunk', remote: 'o/r' },
  '/other': { root: '/other', common: '/other/.git', branch: 'main', upstream: 'origin/main', defaultBranch: 'main', defaultRef: 'origin/main', remote: 'x/y' },
}
const repo = (folder: string) => FACTS[folder] ?? null
const bash = (command: string): Call => ({ tool: 'Bash', input: { command } })

/** A compact line per action: kind, the pull request, the tree. */
function sum(a: Action): string {
  const t = a.tree
  const tree = t.kind === 'ref' ? `ref:${t.refs.join(',')}${t.folder === START ? '' : `@${t.folder}`}`
    : t.kind === 'pr' ? `pr:${t.pr ?? '-'}${t.branch ? `/${t.branch}` : ''}${t.folder === START ? '' : `@${t.folder}`}`
    : t.kind === 'unknown' ? '?' : ''
  return tree ? `${a.kind} ${tree}` : a.kind
}
const sums = (call: Call) => recognise(call, START, repo).map(sum)

const ROWS: [string, string[]][] = [
  // ship: a push to main, master, develop or the remote's default branch
  ['git push origin main', ['ship ref:main']],
  ['git push origin master', ['ship ref:master']],
  ['git push origin develop', ['ship ref:develop']],
  ['git push origin trunk', ['ship ref:trunk']],
  ['git push -u origin main', ['ship ref:main']],
  ['git push --force origin main', ['ship ref:main']],
  ['git push -fu origin main', ['ship ref:main']],
  ['git push --force-with-lease=main:abc origin main', ['ship ref:main']],
  ['git push -o ci.skip origin main', ['ship ref:main']],
  ['git push origin HEAD:develop', ['ship ref:HEAD']],
  ['git push origin +x:main', ['ship ref:x']],
  ['git push origin x:refs/heads/main', ['ship ref:x']],
  ['git push origin refs/heads/main', ['ship ref:refs/heads/main']],
  ['git push origin feature/x:main', ['ship ref:feature/x']],
  ['git push origin :main', ['ship ?']],
  ['git push --delete origin main', ['ship ?']],
  ['git push origin --delete main', ['ship ?']],
  ['git push --all', ['ship ?']],
  ['git push --all origin', ['ship ?']],
  ['git push --mirror origin', ['ship ?']],
  ['git push origin $BRANCH', ['ship ?']],
  ['git push origin "$(git branch --show-current)"', ['ship ?']],
  ['git push origin {main,x}', ['ship ?']],
  ['git push "origin" "main"', ['ship ref:main']],
  ['git push https://github.com/o/r.git main', ['ship ref:main']],
  ['git push git@github.com:o/r.git main', ['ship ref:main']],
  ['git push --repo=https://github.com/o/r main', ['ship ref:main']],
  ['git push origin main develop', ['ship ref:main', 'ship ref:develop']],
  // not a ship
  ['git push', []],
  ['git push origin', []],
  ['git push origin HEAD', []],
  ['git push origin feature/x', []],
  ['git push origin feature/main-fix', []],
  ['git push origin main-fix', []],
  ['git push -u origin feature/x', []],
  ['git push --dry-run origin main', []],
  ['git push -n origin main', []],
  ['git push origin v-next', []],
  ['git push https://github.com/x/y.git main', []],
  ['git push git@github.com:x/y.git main', []],
  ['git push ../elsewhere main', []],
  ['git log origin/main', []],
  ['git fetch origin main', []],
  ['git pull origin main', []],
  ['git checkout main', []],
  ['git merge main', []],
  ['git status', []],
  ['echo "git push origin main"', []],
  ['grep -r "git push origin main" .', []],
  ['git commit -m "git push origin main"', ['commit']],
  ["git commit -m 'gh pr merge 3'", ['commit']],
  ['git commit -m "gh pr merge"', ['commit']],
  ['git commit -m x', ['commit']],
  // wrappers (DD-10)
  ['bash -c "git push origin main"', ['ship ref:main']],
  ["bash -c 'gh pr merge 412'", ['merge pr:412']],
  ['env A=1 git push origin main', ['ship ref:main']],
  ['git --no-pager push origin main', ['ship ref:main']],
  ['sudo git push origin main', ['ship ref:main']],
  ['nice -n 5 time -p git push origin main', ['ship ref:main']],
  ['timeout -k 5 10 gh pr merge 3', ['merge pr:3']],
  ['(git push origin main)', ['ship ref:main']],
  ['{ git push origin main; }', ['ship ref:main']],
  ['if true; then git push origin main; fi', ['ship ref:main']],
  ['for b in a; do git push origin main; done', ['ship ref:main']],
  ['echo $(git push origin main)', ['ship ref:main']],
  ['echo `gh pr merge 3`', ['merge pr:3']],
  ['sleep 1 & git push origin main', ['ship ref:main']],
  ['! git push origin main', ['ship ref:main']],
  ['eval "gh pr merge 3"', ['merge pr:3']],
  ['sudo env A=1 timeout 5 bash -lc "cd /r-wt && git push origin main"', ['ship ref:main@/r-wt']],
  ['bash <<EOF\ngit push origin main\nEOF', ['ship ref:main']],
  ['cat <<EOF\ngit push origin main\nEOF', []],
  ['git commit -m "$(cat <<\'EOF\'\nfix\n\ngit push origin main\nEOF\n)"', ['commit']],
  // another worktree is checked at its own tree; another repository is not governed
  ['cd /r-wt && git push origin main', ['ship ref:main@/r-wt']],
  ['git -C /r-wt push origin main', ['ship ref:main@/r-wt']],
  ['cd /r-wt && git push', ['ship ref:HEAD@/r-wt']],
  ['git -C /r-wt push origin HEAD', ['ship ref:HEAD@/r-wt']],
  ['cd /other && git push origin main', []],
  ['git -C /other push origin main', []],
  ['git -C /other commit -m x', []],
  ['git -C $D push origin main', ['ship ?']],
  ['cd $D && gh pr merge 3', ['merge ?']],
  ['GIT_DIR=/x/.git git push origin main', ['ship ?']],
  // publish
  ['git push origin v1.0.0', ['publish ref:refs/tags/v1.0.0']],
  ['git push origin refs/tags/v1.0.0', ['publish ref:refs/tags/v1.0.0']],
  ['git push origin v1.0.0:v1.0.0', ['publish ref:refs/tags/v1.0.0']],
  ['git push origin HEAD:refs/tags/v2', ['publish ref:HEAD']],
  ['git push origin main v1.0.0', ['ship ref:main', 'publish ref:refs/tags/v1.0.0']],
  ['git push --tags', ['publish ?']],
  ['git push origin --tags', ['publish ?']],
  ['git push --follow-tags origin', ['publish ?']],
  ['git push --follow-tags origin main', ['ship ref:main', 'publish ?']],
  ['git push --delete origin v1.0.0', ['publish ?']],
  ['git tag v1.0.0', []],
  ['git tag -a v1.0.0 -m x', []],
  ['gh release create v1.0.0', ['publish ref:refs/tags/v1.0.0,origin/trunk']],
  ['gh release create v1.0.0 --target main --notes "x"', ['publish ref:refs/tags/v1.0.0,main,origin/trunk']],
  ['gh release create v1.0.0 --target=main', ['publish ref:refs/tags/v1.0.0,main,origin/trunk']],
  ['gh release create v1.0.0 --draft', ['publish ref:refs/tags/v1.0.0,origin/trunk']],
  ['gh release create $TAG', ['publish ?']],
  ['gh release create v1.0.0 -R x/y', []],
  ['gh release view v1', []],
  ['gh release list', []],
  ['gh release download v1', []],
  // gh pr
  ['gh pr create', ['ship ref:HEAD']],
  ['gh pr create --base develop --title "x y" --body "z"', ['ship ref:HEAD']],
  ['gh pr create --head feat', ['ship ref:feat']],
  ['gh pr create --draft', []],
  ['gh pr create -d', []],
  ['gh pr create --draft=true', []],
  ['gh pr create --draft=false', ['ship ref:HEAD']],
  ['gh pr create --title "-d"', ['ship ref:HEAD']],
  ['gh pr create -R x/y', []],
  ['gh pr create --repo o/r', ['ship ref:HEAD']],
  ['GH_REPO=x/y gh pr create', []],
  ['gh pr ready', ['ship pr:-']],
  ['gh pr ready 12', ['ship pr:12']],
  ['gh pr ready feature/x', ['ship pr:-/feature/x']],
  ['gh pr ready https://github.com/o/r/pull/12', ['ship pr:12']],
  ['gh pr ready https://github.com/x/y/pull/12', []],
  ['gh pr ready --undo', []],
  ['gh pr ready 12 --undo', []],
  ['gh pr merge 412', ['merge pr:412']],
  ['gh pr merge --squash 412', ['merge pr:412']],
  ['gh pr merge 412 --squash --delete-branch', ['merge pr:412']],
  ['gh pr merge --auto 412', ['merge pr:412']],
  ['gh pr merge --disable-auto 412', []],
  ['gh pr merge', ['merge pr:-']],
  ['gh pr merge $N', ['merge ?']],
  ['gh pr merge https://github.com/o/r/pull/9', ['merge pr:9']],
  ['gh pr merge https://github.com/x/y/pull/9', []],
  ['gh pr merge 3 -R x/y', []],
  ['GH_REPO=x/y gh pr merge 3', []],
  ['gh pr merge 3 --repo o/r', ['merge pr:3']],
  ['gh pr view 3', []],
  ['gh pr view 3 --json headRefOid', []],
  ['gh pr checks 3', []],
  ['gh pr list', []],
  ['gh pr merge 3 && gh pr view 3', ['merge pr:3']],
  // gh api
  ['gh api repos/o/r/pulls/3/merge -X PUT', ['merge pr:3']],
  ['gh api -X PUT repos/o/r/pulls/3/merge', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge --method PUT', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge -XPUT', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge --method=PUT', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge -X put', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge -f merge_method=squash', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge -F merge_method=squash', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge --field merge_method=squash', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3/merge --input body.json', ['merge pr:3']],
  ['gh api /repos/o/r/pulls/3/merge -X PUT', ['merge pr:3']],
  ['gh api https://api.github.com/repos/o/r/pulls/3/merge -X PUT', ['merge pr:3']],
  ['gh api "repos/o/r/pulls/3/merge?x=1" -X PUT', ['merge pr:3']],
  ['gh api repos/{owner}/{repo}/pulls/3/merge -X PUT', ['merge pr:3']],
  ['gh api repos/o/r/pulls/$N/merge -X PUT', ['merge ?']],
  ['gh api repos/x/y/pulls/3/merge -X PUT', []],
  ['gh api repos/o/r/pulls/3/merge', []],
  ['gh api repos/o/r/pulls/3/merge -X GET', []],
  ['gh api repos/o/r/pulls/3/merge -X GET -f a=b', []],
  ['gh api repos/o/r/pulls/3/merge -X DELETE', ['merge pr:3']],
  ['gh api repos/o/r/pulls/3', []],
  ['gh api repos/o/r/pulls/3 -X PATCH -f title=x', []],
  ['gh api repos/o/r/releases -X POST -f tag_name=v1.0.0', ['publish ref:refs/tags/v1.0.0,origin/trunk']],
  ['gh api repos/o/r/releases -f tag_name=v1.0.0 -f target_commitish=main', ['publish ref:refs/tags/v1.0.0,main,origin/trunk']],
  ['gh api repos/o/r/releases -X POST', ['publish ?']],
  ['gh api repos/o/r/releases/12 -X PATCH -F draft=false', ['publish ?']],
  ['gh api repos/o/r/releases', []],
  ['gh api repos/o/r/releases/latest', []],
  ['gh api repos/x/y/releases -X POST -f tag_name=v1', []],
  ["gh api graphql -f query='mutation { mergePullRequest(input: {pullRequestId: \"X\"}) { clientMutationId } }'", ['merge ?']],
  ["gh api graphql -f query='mutation { enablePullRequestAutoMerge(input: {pullRequestId: \"X\"}) { clientMutationId } }'", ['merge ?']],
  ["gh api graphql -f query='mutation { createRelease(input: {}) { clientMutationId } }'", ['publish ?']],
  ["gh api graphql -f query='query { viewer { login } }'", []],
  // archive
  ['openspec archive x', ['archive ref:HEAD']],
  ['openspec archive x --yes', ['archive ref:HEAD']],
  ['cd /r-wt && openspec archive x', ['archive ref:HEAD@/r-wt']],
  ['openspec validate x --strict', []],
  ['openspec list', []],
  ['mv openspec/changes/x openspec/changes/archive/2026-x', ['archive ref:HEAD']],
  ['git mv openspec/changes/x openspec/changes/archive/2026-x', ['archive ref:HEAD']],
  ['mv -t openspec/changes/archive/ openspec/changes/x', ['archive ref:HEAD']],
  ['mv openspec/changes/x /r/openspec/changes/archive/x', ['archive ref:HEAD']],
  ['mv openspec/changes/x ./openspec/changes/archive', ['archive ref:HEAD']],
  ['mv notes.md openspec/changes/archive-notes.md', []],
  ['mv notes.md openspec/changes/x/archive', []],
  ['mv a b', []],
  ['ls openspec/changes/archive/', []],
  ['echo "openspec archive x"', []],
  // DD-24: what an earlier command of the call moves is not known yet
  ['git commit -m x && git push origin main', ['commit', 'ship ?']],
  ['git commit -m x; openspec archive x', ['commit', 'archive ?']],
  ['git add . && git push origin main', ['ship ref:main']],
  ['git merge x && gh pr merge 3', ['merge ?']],
  ['git checkout x && git push origin main', ['ship ?']],
  ['git rebase main && gh pr ready', ['ship ?']],
  ['git push origin x && gh pr ready', ['ship ?']],
  ['git tag v1.0.0 && git push origin v1.0.0', ['publish ?']],
  ['git push origin main && git commit -m x', ['ship ref:main', 'commit']],
  ['git -C /other commit -m x && git push origin main', ['ship ref:main']],
  ['cd /other && git commit -m x && cd /r && git push origin main', ['ship ref:main']],
  // stage 2 review, R1 Criticals (DD-28)
  ['git push origin :', ['ship ?']], // R1-1 C-1: an empty refspec pushes every matching branch
  ['git push origin +:', ['ship ?']],
  ["git push origin 'refs/heads/*:refs/heads/*'", ['ship ?']],
  ['git push origin heads/main', ['ship ref:heads/main']],
  ['false && cd /tmp; git push origin main', ['ship ?']], // R1-2 C-2: a cd that may not have run, into a folder that is no repository
  ['cd /nonexistent || git push origin main', ['ship ref:main']],
  ['cd ~/r && git push origin main', ['ship ?']], // R1-3 C-2: `~` is the shell's, not a folder under the call
  ['echo main | xargs git push origin', ['ship ?']], // R1-4 C-3: xargs adds arguments, so the tree is not known
  ['echo 3 | xargs gh pr merge', ['merge ?']],
]
for (const [command, expected] of ROWS) {
  test(`T-1 recognise: \`${command.replaceAll('\n', '\\n')}\` -> ${expected.join('; ') || 'nothing'}`, () => assert.deepEqual(sums(bash(command)), expected))
}

test('T-1 recognise: a push of the checked-out branch with no refspec counts when that branch is a ship branch', () => {
  const at = (folder: string, c: string) => recognise(bash(c), folder, repo).map(sum)
  assert.deepEqual(at('/r', 'git push'), [])
  assert.deepEqual(at('/r-wt', 'git push'), ['ship ref:HEAD@/r-wt'])
  assert.deepEqual(at('/r-wt', 'git push origin'), ['ship ref:HEAD@/r-wt'])
  assert.deepEqual(recognise(bash('git push'), '/unknown', () => null).map(sum), ['ship ?'])
})

test('T-1 recognise: the action names the folder, the pull request when named, and what ran', () => {
  const [a] = recognise(bash('cd /r-wt && gh pr merge 412'), START, repo)
  assert.equal(a!.folder, '/r-wt')
  assert.equal(a!.pr, 412)
  assert.equal(a!.what, 'gh pr merge 412')
  assert.deepEqual(a!.tree, { kind: 'pr', pr: 412, branch: null, folder: '/r-wt' })
})

test('T-1 recognise: a tool call that is not Bash, an MCP merge or release, the archive skill and a spawn', () => {
  const mcp = (tool: string, input: Record<string, unknown>) => sums({ tool, input })
  assert.deepEqual(mcp('mcp__github__merge_pull_request', { owner: 'o', repo: 'r', pullNumber: 7 }), ['merge pr:7'])
  assert.deepEqual(mcp('mcp__github__merge_pull_request', { owner: 'o', repo: 'r', pull_number: 8 }), ['merge pr:8'])
  assert.deepEqual(mcp('mcp__github__merge_pull_request', { owner: 'x', repo: 'y', pullNumber: 7 }), [])
  assert.deepEqual(mcp('mcp__github__merge_pull_request', {}), ['merge pr:-'])
  assert.deepEqual(mcp('mcp__github__create_release', { owner: 'o', repo: 'r', tag_name: 'v1.0.0' }), ['publish ref:refs/tags/v1.0.0,origin/trunk'])
  assert.deepEqual(mcp('mcp__github__create_release', { owner: 'x', repo: 'y', tag_name: 'v1.0.0' }), [])
  assert.deepEqual(mcp('mcp__github__get_pull_request', { pullNumber: 7 }), [])
  for (const skill of ['openspec-archive-change', 'opsx:archive', 'meaningfy:openspec-archive-change']) {
    assert.deepEqual(mcp('Skill', { skill }), ['archive ref:HEAD'], skill)
  }
  assert.deepEqual(mcp('Skill', { skill: 'openspec-explore' }), [])
  assert.deepEqual(mcp('Agent', { subagent_type: 'implementer', model: 'opus' }), ['spawn'])
  assert.deepEqual(mcp('Task', {}), ['spawn'])
  assert.equal(recognise({ tool: 'Agent', input: { model: 'opus' } }, START, repo)[0]!.model, 'opus')
  assert.deepEqual(mcp('Edit', { file_path: 'a' }), [])
  assert.deepEqual(mcp('Bash', {}), [])
  assert.deepEqual(mcp('Bash', { command: 42 }), [])
})

test('D-5 needs: only a call that can be a guarded action asks for git; the folders come from the call alone', () => {
  const n = (c: Call) => needs(c, START)
  for (const c of ['git status', 'ls', 'make validate', 'grep -r x .', 'git log origin/main']) assert.equal(n(bash(c)).guarded, false, c)
  for (const c of ['git push origin x', 'git commit -m x', 'gh pr view 3', 'openspec archive x', 'mv a openspec/changes/archive/a',
    'bash -c "git push"', 'cd x && git push']) assert.equal(n(bash(c)).guarded, true, c)
  assert.equal(n({ tool: 'Skill', input: { skill: 'opsx:archive' } }).guarded, true)
  assert.equal(n({ tool: 'mcp__x__merge_pull_request', input: {} }).guarded, true)
  assert.equal(n({ tool: 'Agent', input: {} }).guarded, true)
  assert.equal(n({ tool: 'Edit', input: {} }).guarded, false)
  assert.deepEqual(n(bash('cd /r-wt && git -C sub push origin main')).folders, ['/r', '/r-wt/sub'])
  assert.deepEqual(n(bash('git push')).folders, ['/r'])
})

// ---------------------------------------------------------------- the decision

// An operating workflow (DD-32): its gates deny as a shaping one's do; a building one warns (tested below).
const wf: Workflow = {
  name: 'rel', title: 'R', owner: 'o', activate: {}, stage: 'operating',
  phases: [
    { id: 'validate', owner: 'o', expect: [], gates: ['g1', 'g2', 'g3', 'g4', 'doc'], enter: {} },
    { id: 'merge', owner: 'o', expect: [], gates: ['approved'], enter: {} },
  ],
  gates: {
    g1: { kind: 'check', run: 'make validate', guards: ['ship', 'merge', 'publish', 'archive'] },
    g2: { kind: 'check', run: 'make check-all', guards: ['ship', 'merge', 'archive'] },
    g3: { kind: 'check', run: 'make docs', guards: ['publish'] },
    g4: { kind: 'check', run: 'make other' }, // guards nothing
    approved: { kind: 'check', run: 'gh pr view {pr}', inline: true, guards: ['merge'] },
    doc: { kind: 'file', glob: 'openspec/changes/{change}/acceptance.md', guards: ['archive'] },
    published: { kind: 'command', match: 'gh release create' },
  },
}
const strict = (extra: Partial<NavState> = {}): NavState =>
  ({ ...EMPTY, workflows: [wf], workflow: 'rel', phase: 'validate', mode: { repo: 'strict', session: null }, ...extra })
const OK: Reading = { state: 'ok', detail: 'exit 0' }
const FAIL: Reading = { state: 'fail', detail: 'exit 2' }
const OPEN: Reading = { state: 'open', detail: 'no result for this tree' }
const facts = (f: Partial<Facts> = {}): Facts => ({ tree: { key: 'K' }, gates: {}, files: {}, subagentSkills: [], pluginRoot: '/p', ...f })
const act = (kind: Action['kind'], tree: Action['tree'] = { kind: 'ref', refs: ['HEAD'], folder: START }): Action =>
  ({ kind, folder: START, tree, what: `the ${kind}` })
const WAY_OUT = /navigator:|accept|loose|\/navigator mode|process:gate|process:missing/i

test('D-6 decide: every gate that guards the action is checked, and the text names each failing gate and its runner', () => {
  const d = decide(strict(), act('ship'), facts({ gates: { g1: FAIL, g2: OPEN } }))
  assert.ok('deny' in d)
  assert.match(d.deny, /^navigator \(strict, navigator-strict-ship\): /)
  assert.match(d.deny, /rel\/g1 failed at this tree \(exit 2\)\. Run `node \/p\/mods\/navigator\/gate\.mjs rel\/g1`/)
  assert.match(d.deny, /rel\/g2 has no passing result at this tree \(no result for this tree\)\. Run `node \/p\/mods\/navigator\/gate\.mjs rel\/g2`/)
  assert.doesNotMatch(d.deny, /g3|g4|approved/)
  assert.doesNotMatch(d.deny.replaceAll('process:gate', ''), WAY_OUT)
  const lines = d.person.split('\n')
  assert.deepEqual(lines.filter(l => l.startsWith('navigator: accept')), [
    'navigator: accept process:gate:validate:g1@K "<reason>"', 'navigator: accept process:gate:validate:g2@K "<reason>"'])
  assert.equal(lines.at(-1), 'navigator: loose')
})

test('D-6 decide: an inline or file gate says to ask the person, not to run the runner', () => {
  const d = decide(strict(), act('merge'), facts({ gates: { g1: OK, g2: OK, approved: { state: 'fail', detail: 'exit 1' } } }))
  assert.ok('deny' in d)
  assert.match(d.deny, /rel\/approved failed at this tree \(exit 1\)\. Ask the person\./)
  assert.doesNotMatch(d.deny, /gate\.mjs/)
  const a = decide(strict(), act('archive'), facts({ gates: { g1: OK, g2: OK }, files: { doc: false } }))
  assert.ok('deny' in a)
  assert.match(a.deny, /rel\/doc: no non-empty file matches openspec\/changes\/\{change\}\/acceptance\.md\. Ask the person\./)
  assert.deepEqual(decide(strict(), act('archive'), facts({ gates: { g1: OK, g2: OK }, files: { doc: true } })), { allow: true })
  // a missing fact is no pass
  assert.ok('deny' in decide(strict(), act('archive'), facts({ gates: { g1: OK, g2: OK } })))
})

test('D-6 decide: the orca text tells the model to ask the person, who can type /navigator', () => {
  const d = decide(strict(), act('ship'), facts({ gates: { g1: FAIL, g2: OK } }), { orca: true })
  assert.ok('deny' in d)
  assert.ok(d.deny.endsWith('ask the person; they can type `/navigator`.'), d.deny)
  const slash = decide(strict(), act('ship'), facts({ gates: { g1: FAIL, g2: OK } }), { slash: true })
  assert.ok('deny' in slash && slash.person.includes('/navigator accept process:gate:validate:g1@K "<reason>"'))
})

test('D-5 decide: a tree that is not known denies every action a gate guards, with the reason, and asks for nothing to accept', () => {
  const d = decide(strict(), act('ship', { kind: 'unknown', why: 'a command earlier in this call changes what it acts on' }),
    facts({ tree: { why: 'a command earlier in this call changes what it acts on' }, gates: { g1: OK, g2: OK } }))
  assert.ok('deny' in d)
  assert.match(d.deny, /rel\/g1 cannot be judged: a command earlier in this call changes what it acts on\. Run the action as its own command/)
  assert.equal(d.person, 'navigator (strict): to go on anyway, the person types one of these lines:\nnavigator: loose')
  // no gate guards a ship in this workflow
  const bare = strict({ workflows: [{ ...wf, gates: { g4: wf.gates!.g4! } }] })
  assert.deepEqual(decide(bare, act('ship'), facts({ tree: { why: 'x' } })), { allow: true })
  assert.deepEqual(decide(bare, act('merge'), facts()), { allow: true })
})

test('D-5 decide: an accept counts at its own tree only, and only with its @', () => {
  const failing = facts({ gates: { g1: FAIL, g2: OK } })
  const here = strict({ accepted: ['process:gate:validate:g1@K'] })
  assert.deepEqual(decide(here, act('ship'), failing), { allow: true })
  for (const key of ['process:gate:validate:g1@L', 'process:gate:validate:g1', 'process:gate:merge:g1@K', 'process:gate:validate:g2@K']) {
    assert.ok('deny' in decide(strict({ accepted: [key] }), act('ship'), failing), key)
  }
  // the phase named is the one that lists the gate
  const ap = strict({ accepted: ['process:gate:merge:approved@K'] })
  assert.deepEqual(decide(ap, act('merge'), facts({ gates: { g1: OK, g2: OK, approved: FAIL } })), { allow: true })
})

test('D-6 decide: loose and no active workflow allow every action', () => {
  const failing = facts({ gates: { g1: FAIL } })
  for (const kind of ['commit', 'ship', 'merge', 'publish', 'archive', 'spawn'] as const) {
    assert.deepEqual(decide(strict({ mode: { repo: 'loose', session: null } }), act(kind), failing), { allow: true }, kind)
    assert.deepEqual(decide(strict({ workflow: null, phase: null }), act(kind), failing), { allow: true }, kind)
    assert.deepEqual(decide(strict({ mode: { repo: 'strict', session: 'loose' } }), act(kind), failing), { allow: true }, kind)
  }
})

// INV-1 as a property. The oracle is the INV-1 sentence: an action runs only when every gate guarding it is ok at the
// action's tree or accepted there. It reads the table below, not the workflow's `guards`.
type St = 'ok' | 'fail' | 'open' | 'okElsewhere' | 'acceptedHere' | 'acceptedElsewhere'
const STATES: St[] = ['ok', 'fail', 'open', 'okElsewhere', 'acceptedHere', 'acceptedElsewhere']
const GUARDED_BY: Record<string, string[]> = { ship: ['g1', 'g2'], merge: ['g1', 'g2'], publish: ['g1', 'g3'], archive: ['g1', 'g2'] }
const TREE = 'K'
const reading = (st: St): Reading => (st === 'ok' ? OK : st === 'fail' ? FAIL : st === 'okElsewhere' ? { state: 'open', detail: 'result is for another tree' } : st === 'open' ? OPEN : FAIL)
const acceptedKeys = (id: string, st: St) => (st === 'acceptedHere' ? [`process:gate:validate:${id}@${TREE}`]
  : st === 'acceptedElsewhere' ? [`process:gate:validate:${id}@L`, `process:gate:validate:${id}`] : [])
const oracle = (kind: string, states: Record<string, St>) => GUARDED_BY[kind]!.every(id => states[id] === 'ok' || states[id] === 'acceptedHere')

test('INV-1 property: every combination of gate states over the four transitions, strict', () => {
  let runs = 0, allowed = 0
  for (const s1 of STATES) for (const s2 of STATES) for (const s3 of STATES) {
    const states: Record<string, St> = { g1: s1, g2: s2, g3: s3 }
    const state = strict({ accepted: Object.entries(states).flatMap(([id, st]) => acceptedKeys(id, st)) })
    // the file gate of the archive passes here, so only the check gates decide
    const f = facts({ tree: { key: TREE }, gates: Object.fromEntries(Object.entries(states).map(([id, st]) => [id, reading(st)])), files: { doc: true } })
    for (const kind of ['ship', 'merge', 'publish', 'archive'] as const) {
      const d = decide(state, act(kind), { ...f, gates: kind === 'merge' ? { ...f.gates, approved: OK } : f.gates })
      const should = oracle(kind, states)
      assert.equal('allow' in d, should, `${kind} ${JSON.stringify(states)}`)
      if ('deny' in d) {
        // every failing gate is named, none that passes
        for (const id of GUARDED_BY[kind]!) assert.equal(d.deny.includes(`rel/${id} `) || d.deny.includes(`rel/${id}:`), !(states[id] === 'ok' || states[id] === 'acceptedHere'), `${kind} ${id} ${JSON.stringify(states)}`)
      } else allowed++
      runs++
    }
  }
  assert.equal(runs, 864)
  assert.ok(allowed > 0 && allowed < runs)
})

test('INV-1 property: loose and no workflow allow all of them; an unknown tree allows none that a gate guards', () => {
  for (const s1 of STATES) for (const s2 of STATES) {
    const f = facts({ gates: { g1: reading(s1), g2: reading(s2) } })
    for (const kind of ['ship', 'merge', 'publish', 'archive'] as const) {
      assert.deepEqual(decide(strict({ mode: { repo: 'loose', session: null } }), act(kind), f), { allow: true })
      assert.deepEqual(decide(strict({ workflow: null }), act(kind), f), { allow: true })
      const unknown = decide(strict({ accepted: ['process:gate:validate:g1@K'] }), act(kind), { ...f, tree: { why: 'unknown' }, gates: { g1: OK, g2: OK, g3: OK, approved: OK }, files: { doc: true } })
      assert.ok('deny' in unknown, kind)
    }
  }
})

test('D-5 decide: a malformed tree key counts as no tree', () => {
  for (const key of ['', undefined as unknown as string]) {
    assert.ok('deny' in decide(strict(), act('ship'), facts({ tree: { key }, gates: { g1: OK, g2: OK } })))
  }
  assert.ok('deny' in decide(strict(), act('ship'), { gates: { g1: OK, g2: OK } } as unknown as Facts))
})

test('D-5 gatesGuarding: the gates of the active workflow an action needs, so the hook reads only those', () => {
  const ids = (kind: 'ship' | 'merge' | 'publish' | 'archive') => gatesGuarding(strict(), kind).map(g => `${g.id}:${g.gate.kind}${'inline' in g.gate && g.gate.inline ? ':inline' : ''}`)
  assert.deepEqual(ids('ship'), ['g1:check', 'g2:check'])
  assert.deepEqual(ids('merge'), ['g1:check', 'g2:check', 'approved:check:inline'])
  assert.deepEqual(ids('publish'), ['g1:check', 'g3:check'])
  assert.deepEqual(ids('archive'), ['g1:check', 'g2:check', 'doc:file'])
  assert.deepEqual(gatesGuarding(strict({ workflow: null }), 'ship'), [])
  assert.deepEqual(gatesGuarding(strict({ mode: { repo: 'loose', session: null } }), 'ship'), [])
})

// ---------------------------------------------------------------- commit, archive, consent, spawn

const commitState = (extra: Partial<NavState> = {}): NavState => ({
  ...strict({
    workflows: [{ ...wf, phases: [{ id: 'apply', owner: 'o', expect: [{ skill: 'superpowers:test-driven-development', by: 'commit' }], gates: [], enter: {} }] }],
    phase: 'apply', phaseAt: 10,
  }), ...extra,
})

test('D-6 commit: the lead\'s skill counts, and so does a subagent\'s with the same time rule', () => {
  const tdd = 'test-driven-development'
  assert.ok('deny' in decide(commitState(), act('commit'), facts()))
  assert.deepEqual(decide(commitState({ skills: [{ name: tdd, at: 11, phase: 'apply' }] }), act('commit'), facts()), { allow: true })
  assert.deepEqual(decide(commitState(), act('commit'), facts({ subagentSkills: [{ name: tdd, at: 12 }] })), { allow: true })
  assert.deepEqual(decide(commitState(), act('commit'), facts({ subagentSkills: [{ name: 'superpowers:test-driven-development', at: 10 }] })), { allow: true })
  // loaded before the phase began: it does not count, as the lead's would not
  assert.ok('deny' in decide(commitState(), act('commit'), facts({ subagentSkills: [{ name: tdd, at: 9 }] })))
  assert.ok('deny' in decide(commitState(), act('commit'), facts({ subagentSkills: [{ name: 'other', at: 12 }] })))
})

test('D-6 archive: open drift denies, gates deny, both are named; accepted drift passes', () => {
  const drift: Warning = { key: 'process:missing:validate:x', message: 'validate: x has not run', remedy: null, owner: 'o' }
  const ok = facts({ gates: { g1: OK, g2: OK }, files: { doc: true } })
  const d = decide(strict({ warnings: [drift] }), act('archive'), ok)
  assert.ok('deny' in d && d.deny.includes('navigator-strict-archive') && d.deny.includes('x has not run'))
  const both = decide(strict({ warnings: [drift] }), act('archive'), facts({ gates: { g1: FAIL, g2: OK }, files: { doc: true } }))
  assert.ok('deny' in both && both.deny.includes('rel/g1') && both.deny.includes('x has not run'))
  assert.ok(both.person.includes('process:missing:validate:x') && both.person.includes('process:gate:validate:g1@K'))
  assert.deepEqual(decide(strict({ warnings: [drift], accepted: [drift.key] }), act('archive'), ok), { allow: true })
})

const consentWf: Workflow = {
  name: 'ops', title: 'Ops', owner: 'o', activate: {}, stage: 'operating',
  phases: [{ id: 'plan', owner: 'o', expect: [], gates: [], enter: {} }, { id: 'apply', owner: 'o', expect: [], gates: ['consent'], enter: {} }],
  gates: { consent: { kind: 'consent', shown: '^DECIDE:', before: 'terraform apply' } },
}
const ops = (consent: boolean, extra: Partial<NavState> = {}): NavState =>
  ({ ...EMPTY, workflows: [consentWf], workflow: 'ops', phase: 'apply', consent: { consent }, mode: { repo: 'strict', session: null }, ...extra })

test('D-6 consent: a command that needs a card is denied until it is answered; two in one call are one answer', () => {
  const ca = (c: string) => consentAction(bash(c))!
  assert.deepEqual(decide(ops(true), ca('terraform apply -auto-approve'), facts()), { allow: true })
  const d = decide(ops(false), ca('terraform apply -auto-approve'), facts())
  assert.ok('deny' in d)
  assert.match(d.deny, /^navigator \(strict, navigator-strict-consent\): apply: ran without an answered consent card\. Ask the person\.$/)
  assert.equal(d.person, 'navigator (strict): to go on anyway, the person types one of these lines:\nnavigator: loose')
  assert.ok('deny' in decide(ops(true), ca('terraform apply && terraform apply'), facts()))
  assert.ok('deny' in decide(ops(true), ca('terraform apply; sudo terraform apply'), facts()))
  assert.deepEqual(decide(ops(true), ca('sudo terraform apply'), facts()), { allow: true })
  assert.ok('deny' in decide(ops(false), ca('bash -c "terraform apply"'), facts()))
  for (const c of ['terraform plan', 'grep "terraform apply" notes.md', 'echo terraform apply', 'git commit -m "terraform apply"']) {
    assert.deepEqual(decide(ops(false), ca(c), facts()), { allow: true }, c)
  }
  assert.deepEqual(decide(ops(false, { mode: { repo: 'loose', session: null } }), ca('terraform apply'), facts()), { allow: true })
  assert.deepEqual(decide(ops(false, { workflow: null }), ca('terraform apply'), facts()), { allow: true })
  assert.equal(consentAction({ tool: 'Edit', input: {} }), null)
})

test('DD-32 consent: it asks the person in a shaping or operating workflow, never in a building one', () => {
  const ca = consentAction(bash('terraform apply'))!
  const as = (stage: Workflow['stage']) => ops(false, { workflows: [{ ...consentWf, stage }] })
  assert.ok('deny' in decide(as('shaping'), ca, facts()))
  assert.ok('deny' in decide(as('operating'), ca, facts()))
  assert.deepEqual(decide(as('building'), ca, facts()), { allow: true })
  assert.deepEqual(decide(as(undefined), ca, facts()), { allow: true })
})

test('DD-32 spawn: an over-spawn or a model above the caller\'s is denied in every mode, names what is allowed, and asks nobody', () => {
  const over: Warning = { key: 'process:overspawn:t1', message: 'over-spawn: 6 reviewers in one turn, SMALL calls for 1', remedy: null, owner: 'epic-delivery' }
  const both = facts({ spawn: { overspawn: over, above: { asked: 'opus', allowed: 'claude-sonnet-4-5' } } })
  for (const s of [strict(), strict({ mode: { repo: 'loose', session: null } }), strict({ mode: { repo: 'strict', session: 'loose' } }),
    strict({ workflow: null, phase: null }), strict({ accepted: [over.key] }), strict({ workflows: [{ ...wf, stage: 'building' }] })]) {
    const d = decide(s, act('spawn'), facts({ spawn: { overspawn: over, above: null } }))
    assert.ok('deny' in d)
    assert.equal(d.deny, 'navigator (navigator-strict-spawn): over-spawn: 6 reviewers in one turn, SMALL calls for 1. Spawn no more than that.')
    assert.equal(d.person, '')
    const m = decide(s, act('spawn'), facts({ spawn: { overspawn: null, above: { asked: 'opus', allowed: 'claude-sonnet-4-5' } } }))
    assert.ok('deny' in m)
    assert.match(m.deny, /^navigator \(navigator-strict-spawn\): .*opus.*Use claude-sonnet-4-5/)
    assert.doesNotMatch(m.deny, WAY_OUT)
    assert.doesNotMatch(m.deny, /ask the person/i)
    assert.equal(m.person, '')
    assert.ok('deny' in decide(s, act('spawn'), both))
    assert.deepEqual(decide(s, act('spawn'), facts()), { allow: true })
  }
  // in Orca too, the model retries on its own
  const o = decide(strict(), act('spawn'), both, { orca: true })
  assert.ok('deny' in o && !/ask the person|\/navigator/i.test(o.deny))
})

// ---------------------------------------------------------------- DD-32: building warns, it never blocks

const building = (extra: Partial<NavState> = {}): NavState => strict({ workflows: [{ ...wf, stage: 'building' }], ...extra })
const SUFFIX = 'Allowed in the building phase with a warning: it is recorded in deviations.md; list it in the PR body and the acceptance demo.'

test('DD-32 building: a ship or an archive whose gate fails or cannot be judged is allowed with a warning and the keys to record', () => {
  const d = decide(building(), act('ship'), facts({ gates: { g1: FAIL, g2: OK } }))
  assert.ok('warn' in d && !('deny' in d))
  assert.match(d.warn, /^navigator \(strict, navigator-strict-ship\): rel\/g1 failed at this tree \(exit 2\)\./)
  assert.ok(d.warn.endsWith(SUFFIX), d.warn)
  assert.deepEqual(d.keys, ['process:gate:validate:g1@K'])
  const u = decide(building(), act('ship', { kind: 'unknown', why: 'x' }), facts({ tree: { why: 'the destination is built at run time' } }))
  assert.ok('warn' in u)
  assert.match(u.warn, /rel\/g1 cannot be judged: the destination is built at run time/)
  assert.deepEqual(u.keys, ['process:gate:validate:g1@unknown', 'process:gate:validate:g2@unknown'])
  const drift: Warning = { key: 'process:missing:validate:x', message: 'validate: x has not run', remedy: null, owner: 'o' }
  const a = decide(building({ warnings: [drift] }), act('archive'), facts({ gates: { g1: FAIL, g2: OK }, files: { doc: false } }))
  assert.ok('warn' in a && a.warn.includes('navigator-strict-archive') && a.warn.includes('rel/doc'))
  assert.deepEqual([...a.keys].sort(), ['process:gate:validate:doc@K', 'process:gate:validate:g1@K', 'process:missing:validate:x'])
  // a passing gate is a plain allow
  assert.deepEqual(decide(building(), act('ship'), facts({ gates: { g1: OK, g2: OK } })), { allow: true })
})

test('DD-32 building: a commit that breaks the phase warns; a merge or a publish still denies; the default stage is building', () => {
  const wfc: Workflow = { ...wf, stage: undefined, phases: [{ id: 'apply', owner: 'o', expect: [{ skill: 'superpowers:test-driven-development', by: 'commit' }], gates: [], enter: {} }] }
  const c = decide(strict({ workflows: [wfc], phase: 'apply', phaseAt: 10 }), act('commit'), facts())
  assert.ok('warn' in c)
  assert.deepEqual(c.keys, ['process:missing:apply:test-driven-development'])
  const failing = facts({ gates: { g1: FAIL, g2: OK, g3: OK, approved: OK } })
  assert.ok('deny' in decide(building(), act('merge'), failing))
  assert.ok('deny' in decide(building(), act('publish'), failing))
  // loose stays silent
  assert.deepEqual(decide(building({ mode: { repo: 'loose', session: null } }), act('ship'), failing), { allow: true })
})

test('DD-32 review C1: a warned ship is recorded under its own key, so a merge at the same tree still denies and the next ship warns again', () => {
  const failing = facts({ gates: { g1: FAIL, g2: OK, g3: OK, approved: OK } })
  const w = decide(building(), act('ship'), failing)
  assert.ok('warn' in w)
  assert.deepEqual(w.keys.map(warnedKey), ['warned:process:gate:validate:g1@K'])
  const after = building({ accepted: w.keys.map(warnedKey) })
  assert.ok('deny' in decide(after, act('merge'), failing))
  assert.ok('deny' in decide(after, act('publish'), failing))
  assert.ok('warn' in decide(after, act('ship'), failing))
  // a key the person accepted still lets the merge through, as before
  assert.ok(!('deny' in decide(building({ accepted: w.keys }), act('merge'), failing)))
})

test('DD-32 decideCall: warnings join with every key once; a denial in the same call wins', () => {
  const failing = () => facts({ gates: { g1: FAIL, g2: OK, approved: OK } })
  const ships = recognise(bash('git push origin main && git push origin develop'), START, repo)
  const w = decideCall(building(), ships, failing)
  assert.ok('warn' in w)
  assert.deepEqual(w.keys, ['process:gate:validate:g1@K'])
  assert.equal(w.warn.split('\n').length, 2)
  const d = decideCall(building(), recognise(bash('git push origin main && gh pr merge 3'), START, repo), failing)
  assert.ok('deny' in d && d.deny.includes('navigator-strict-merge') && !d.deny.includes('navigator-strict-ship'))
})

test('D-6 decideCall: every action of a call is decided, the denials join, the person gets each line once', () => {
  const actions = recognise(bash('git push origin main && gh pr merge 3'), START, repo)
  assert.deepEqual(actions.map(a => a.kind), ['ship', 'merge'])
  const d = decideCall(strict(), actions, () => facts({ gates: { g1: FAIL, g2: OK, approved: OK } }))
  assert.ok('deny' in d)
  assert.ok(d.deny.includes('navigator-strict-ship') && d.deny.includes('navigator-strict-merge'))
  const lines = d.person.split('\n')
  assert.equal(lines.filter(l => l === 'navigator: accept process:gate:validate:g1@K "<reason>"').length, 1)
  assert.equal(lines.at(-1), 'navigator: loose')
  assert.deepEqual(decideCall(strict(), [], () => facts()), { allow: true })
  assert.deepEqual(decideCall(strict(), actions, () => facts({ gates: { g1: OK, g2: OK, approved: OK } })), { allow: true })
})

// ---------------------------------------------------------------- role rules (2.10, DD-11)

type Inv = { forbidden: string[] }
const noKill: RoleRule<Inv> = (call, inv) => (call.commands.some(c => inv.forbidden.includes(c.words[0]!.text)) ? { verdict: 'deny', text: 'no pkill here' } : { verdict: 'allow' })
const warnsBig: RoleRule<Inv> = call => (call.tool === 'Agent' ? { verdict: 'warn', text: 'a spawn costs' } : { verdict: 'allow' })
const boom: RoleRule<Inv> = () => { throw new Error('rule bug') }
const garbage = (() => ({ verdict: 'maybe' })) as unknown as RoleRule<Inv>
const inv: Inv = { forbidden: ['pkill'] }

test('DD-11 role rules: the exported list is empty; a rule of the test\'s own is asked with the call\'s normalised commands', () => {
  assert.deepEqual([...ROLE_RULES], [])
  const call = roleCall(bash('sudo pkill -f x'), { agentId: 'a1', agentType: 'implementer' })
  assert.deepEqual(call.commands.map(c => c.text), ['pkill -f x'])
  assert.equal(call.agentId, 'a1')
  assert.equal(call.agentType, 'implementer')
  assert.equal(roleCall({ tool: 'Edit', input: {} }).commands.length, 0)
  assert.deepEqual(askRoleRules([], call, inv, true), { verdict: 'allow', deny: [], warn: [], notes: [], text: '' })
  const a = askRoleRules([noKill], call, inv, true)
  assert.deepEqual(a, { verdict: 'deny', deny: ['no pkill here'], warn: [], notes: [], text: 'no pkill here' })
  assert.equal(askRoleRules([noKill], roleCall(bash('ls')), inv, true).verdict, 'allow')
})

test('DD-11 role rules: a deny wins over a warn and every text is kept; loose turns a deny into a warn', () => {
  const both = roleCall({ tool: 'Agent', input: {} }, undefined)
  const killAndSpawn = { ...both, commands: normalise('pkill x') }
  const strictAnswer = askRoleRules([warnsBig, noKill], killAndSpawn, inv, true)
  assert.equal(strictAnswer.verdict, 'deny')
  assert.deepEqual(strictAnswer.deny, ['no pkill here'])
  assert.deepEqual(strictAnswer.warn, ['a spawn costs'])
  assert.equal(strictAnswer.text, 'no pkill here\na spawn costs')
  const loose = askRoleRules([warnsBig, noKill], killAndSpawn, inv, false)
  assert.equal(loose.verdict, 'warn')
  assert.deepEqual(loose.deny, [])
  assert.deepEqual(loose.warn, ['a spawn costs', 'no pkill here'])
  assert.equal(askRoleRules([warnsBig], killAndSpawn, inv, true).verdict, 'warn')
})

test('DD-11 role rules: a rule that throws or answers badly does not hold for the call, is reported, and the others still count', () => {
  const call = roleCall({ tool: 'Bash', input: { command: 'pkill x' } })
  const a = askRoleRules([boom, noKill, garbage], call, inv, true)
  assert.equal(a.verdict, 'deny')
  assert.deepEqual(a.deny, ['no pkill here'])
  assert.equal(a.notes.length, 2)
  assert.match(a.notes[0]!, /rule bug/)
  const only = askRoleRules([boom], call, inv, true)
  assert.equal(only.verdict, 'allow')
  assert.equal(only.notes.length, 1)
  assert.equal(only.text, '')
})

test('DD-11 role rules: they are asked whatever the workflow, so the list needs no state', () => {
  // askRoleRules takes no state: with or without an active workflow the same call gets the same answer
  const call = roleCall(bash('pkill x'))
  assert.equal(askRoleRules([noKill], call, inv, true).verdict, 'deny')
  assert.equal(askRoleRules.length, 4)
})
