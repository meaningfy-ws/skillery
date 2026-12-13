import { test } from 'node:test'
import assert from 'node:assert/strict'
import { normalise, readCommand } from './shell.ts'

// Task 2.8 (D-5, DD-10, DD-21, DD-24, DD-25): the normaliser reads a command text into its simple commands.
// Success: every form of D-5 and DD-10 gives the commands a shell would run, in order, with the folder each runs in
// and the matching text of DD-21; failure: a mention in a quote, a heredoc body or a comment gives no command, and
// nothing a person or a model types ever throws.

const texts = (s: string) => normalise(s).map(c => c.text)

const ROWS: [string, string, string[]][] = [
  // separators and order
  ['plain', 'git status', ['git status']],
  ['and, or, semicolon, pipe, background, new line', 'a && b || c; d | e & f\ng', ['a', 'b', 'c', 'd', 'e', 'f', 'g']],
  ['pipe and stderr pipe', 'a |& b', ['a', 'b']],
  // wrappers, each alone (D-5, DD-10)
  ['env assignments', 'FOO=1 BAR="x y" git commit -m x', ['git commit -m x']],
  ['env', 'env A=1 git push', ['git push']],
  ['env options', 'env -i -u X A=1 git push', ['git push']],
  ['command', 'command git push', ['git push']],
  ['command -v is a lookup, not a run', 'command -v git', []],
  ['exec', 'exec git push', ['git push']],
  ['nohup', 'nohup git push', ['git push']],
  ['time', 'time make validate', ['make validate']],
  ['time -p', 'time -p make validate', ['make validate']],
  ['timeout', 'timeout 5 git push', ['git push']],
  ['timeout options', 'timeout -k 5 10 git push', ['git push']],
  ['timeout long options', 'timeout --signal=KILL --foreground 5 git push', ['git push']],
  ['nice', 'nice git push', ['git push']],
  ['nice -n', 'nice -n 5 git push', ['git push']],
  ['nice -5', 'nice -5 git push', ['git push']],
  ['ionice', 'ionice -c 2 -n 4 git push', ['git push']],
  ['sudo', 'sudo terraform apply', ['terraform apply']],
  ['sudo options', 'sudo -u deploy -E terraform apply', ['terraform apply']],
  ['sudo long option', 'sudo --user=deploy terraform apply', ['terraform apply']],
  ['doas', 'doas -u root git push', ['git push']],
  ['xargs', 'echo 3 | xargs -n 1 gh pr merge', ['echo 3', 'gh pr merge']],
  ['a path before the binary', '/usr/bin/git push', ['git push']],
  ['a relative path before the binary', './node_modules/.bin/tsc -p x', ['tsc -p x']],
  ['npx', 'npx openspec archive x', ['openspec archive x']],
  ['npx options', 'npx -y --package @fission-ai/openspec openspec archive x', ['openspec archive x']],
  ['npx -p attached', 'npx --package=x -p y openspec archive x', ['openspec archive x']],
  ['npx -c reads a string', "npx -c 'openspec archive x'", ['openspec archive x']],
  ['bunx', 'bunx openspec archive x', ['openspec archive x']],
  ['pnpm dlx', 'pnpm dlx openspec archive x', ['openspec archive x']],
  ['npm exec with --', 'npm exec -- openspec archive x', ['openspec archive x']],
  ['npm run is not a runner', 'npm run build', ['npm run build']],
  ['a combination', 'sudo env A=1 timeout 5 nice -n 2 git push origin main', ['git push origin main']],
  // git global options
  ['git --no-pager', 'git --no-pager log', ['git log']],
  ['git -C', 'git -C other commit -m x', ['git commit -m x']],
  ['git -c', 'git -c user.name=x commit', ['git commit']],
  ['git --git-dir=', 'git --git-dir=/x/.git --no-pager push', ['git push']],
  ['git --work-tree', 'git --work-tree w --bare status', ['git status']],
  ['git -p and -P', 'git -p -P log', ['git log']],
  // shells that read a string (D-5, DD-10)
  ['bash -c', "bash -c 'gh pr merge 3'", ['gh pr merge 3']],
  ['sh -c', 'sh -c "a; b"', ['a', 'b']],
  ['zsh -c', "zsh -c 'git push'", ['git push']],
  ['dash -c', "dash -c 'git push'", ['git push']],
  ['bash -lc', "bash -lc 'git push'", ['git push']],
  ['bash -ec', "bash -ec 'git push'", ['git push']],
  ['bash -l -c', "bash -l -c 'git push'", ['git push']],
  ['bash -o pipefail -c', "bash -o pipefail -c 'git push'", ['git push']],
  ['bash -c with arguments after the string', "bash -c 'git push' name arg", ['git push']],
  ['bash -c nested', `bash -c "bash -c 'git push origin main'"`, ['git push origin main']],
  ['a combined wrapper line', 'sudo env A=1 timeout 5 bash -lc "cd x && git push"', ['cd x', 'git push']],
  ['eval', 'eval "gh pr merge 3"', ['gh pr merge 3']],
  ['sudo -s with a command', "sudo -s 'git push'", ['git push']],
  ['a script file is not read', 'bash run.sh', ['bash run.sh']],
  // groups, substitutions, keywords (DD-10)
  ['subshell', '(git push)', ['git push']],
  ['brace group', '{ git push; }', ['git push']],
  ['$( ) before the command that holds it', 'echo $(git push origin main)', ['git push origin main', 'echo $(git push origin main)']],
  ['backticks', 'echo `git push`', ['git push', 'echo `git push`']],
  ['$( ) in double quotes runs', 'echo "$(git push)"', ['git push', 'echo ""']],
  ['$( ) in single quotes does not', "echo '$(git push)'", ['echo ""']],
  ['backticks in single quotes do not', "echo '`git push`'", ['echo ""']],
  ['nested substitution', 'echo $(echo $(git push))', ['git push', 'echo $(git push)', 'echo $(echo $(git push))']],
  ['arithmetic is no command', 'echo $((1 + 2))', ['echo $((1 + 2))']],
  ['if', 'if true; then git push; fi', ['true', 'git push']],
  ['if with a command as condition', 'if git push; then echo ok; else echo no; fi', ['git push', 'echo ok', 'echo no']],
  ['for', 'for x in a b; do git push; done', ['git push']],
  ['while', 'while read x; do git push; done', ['read x', 'git push']],
  ['until', 'until false; do git push; done', ['false', 'git push']],
  ['!', '! git push', ['git push']],
  ['elif', 'if a; then b; elif c; then d; fi', ['a', 'b', 'c', 'd']],
  ['done, fi and esac alone are no commands', 'done\nfi\nesac', []],
  ['case', 'case $x in a) git push;; esac', ['git push']],
  // redirections and comments
  ['redirections are no words', 'git push > /tmp/x 2>&1', ['git push']],
  ['redirect in, append, both', 'cat < f >> g &> h', ['cat']],
  ['fd redirect', 'git commit -m x 2>/dev/null', ['git commit -m x']],
  ['redirect to a dup', 'a >&2', ['a']],
  ['a comment', 'git status # git push', ['git status']],
  ['only a comment', '# git push', []],
  ['a # inside a word is no comment', 'echo a#b', ['echo a#b']],
  ['line continuation', 'git \\\n push', ['git push']],
  ['empty', '', []],
  // heredocs (DD-24)
  ['heredoc body is text', 'cat <<EOF\ngit push origin main\nEOF', ['cat']],
  ['a command after the heredoc', 'cat <<EOF\nx\nEOF\ngit push', ['cat', 'git push']],
  ['quoted delimiter', "cat <<'EOF'\n$(git push)\nEOF", ['cat']],
  ['<<- strips tabs', 'cat <<-EOF\n\tgit push\n\tEOF\ngit status', ['cat', 'git status']],
  ['an unquoted heredoc runs $( )', 'cat <<EOF\n$(git push)\nEOF', ['git push', 'cat']],
  ['a shell reads its heredoc', 'bash <<EOF\ngit push origin main\nEOF', ['git push origin main']],
  ['a shell reads a here-string', "bash <<< 'gh pr merge 3'", ['gh pr merge 3']],
  ['a shell at the end of a pipe reads the heredoc', 'cat <<EOF | bash\ngh pr merge 3\nEOF', ['cat', 'gh pr merge 3']],
  ['a shell at the end of a pipe reads an echo', 'echo "gh pr merge 3" | bash', ['echo ""', 'gh pr merge 3']],
  ['a lone shell stays a command', 'bash', ['bash']],
  ['commit message heredoc', 'git commit -m "$(cat <<\'EOF\'\ngit push origin main\nEOF\n)"', ['cat', 'git commit -m ""']],
  // quotes and the matching text (DD-21)
  ['a quoted mention is blanked', 'git commit -m "gh pr merge"', ['git commit -m ""']],
  ['a one-word quote is as typed', 'gh pr create --base "develop"', ['gh pr create --base develop']],
  ['a one-word quote after =', 'gh pr create --base="develop"', ['gh pr create --base=develop']],
  ['single quotes', "echo 'a b'", ['echo ""']],
  ['a semicolon in a quote', 'echo "a; make validate"', ['echo ""']],
  ['an escaped space', 'cat a\\ b', ['cat a b']],
  ['an escaped command word', '\\git push', ['git push']],
  ['a quoted command word', '"git" push', ['git push']],
  ['an unterminated double quote runs to the end', 'echo "abc; git push', ['echo ""']],
  ['an unterminated -c string runs to the end', "bash -c 'git push", ['git push']],
  ['$\'..\'', "echo $'a\\nb'", ['echo ""']],
]
for (const [name, input, expected] of ROWS) {
  test(`D-5 normalise: ${name}`, () => assert.deepEqual(texts(input), expected, input))
}

test('D-5 each word knows whether it was quoted and whether part of it is built at run time', () => {
  const [c] = normalise('git push "origin" $BRANCH "$X" \'$Y\' {a,b} plain')
  assert.deepEqual(c!.words.map(w => [w.text, w.quoted, w.dynamic]), [
    ['git', false, false], ['push', false, false], ['origin', true, false], ['$BRANCH', false, true],
    ['$X', true, true], ['$Y', true, false], ['{a,b}', false, true], ['plain', false, false],
  ])
  assert.equal(normalise('git push $(echo x)')[1]!.words[2]!.dynamic, true)
})

test('D-5 the words are dequoted and the first is the binary without its path', () => {
  const [c] = normalise('/usr/bin/git commit -m "a b"')
  assert.deepEqual(c!.words.map(w => w.text), ['git', 'commit', '-m', 'a b'])
})

test('D-5 environment assignments are kept on the command, wrappers included', () => {
  const [c] = normalise('A=1 env B="x y" sudo C=3 git push')
  assert.deepEqual(c!.env, { A: '1', B: 'x y', C: '3' })
})

// The folder a command runs in (D-5): as typed, joined across cd and git -C; unknown when built at run time.
const DIRS: [string, string, string | null, boolean][] = [
  ['no cd', 'git push', 'git push', true],
  ['cd', 'cd a && git push', 'git push', true],
  ['cd twice', 'cd a && cd b && git push', 'git push', true],
  ['cd absolute resets', 'cd /x && cd y && git push', 'git push', true],
  ['git -C', 'git -C b push', 'git push', true],
  ['cd then git -C', 'cd a && git -C b push', 'git push', true],
  ['git -C twice', 'git -C a -C b push', 'git push', true],
  ['cd with options', 'cd -P a && git push', 'git push', true],
  ['cd to a variable', 'cd $D && git push', 'git push', false],
  ['cd to a substitution', 'cd "$(mktemp -d)" && git push', 'git push', false],
  ['cd with no argument', 'cd && git push', 'git push', false],
  ['cd -', 'cd - && git push', 'git push', false],
  ['git -C a variable', 'git -C $D push', 'git push', false],
  ['git --git-dir', 'git --git-dir=/x/.git push', 'git push', false],
  ['GIT_DIR in the environment', 'GIT_DIR=/x/.git git push', 'git push', false],
  ['a subshell restores the folder', '(cd a && git status); git push', 'git push', true],
  ['pushd', 'pushd a && git push', 'git push', true],
  ['a -c string starts where the line is', 'cd a && bash -c "git push"', 'git push', true],
  ['a -c string with its own cd', 'bash -c "cd a && git push"', 'git push', true],
  ['env -C', 'env -C a git push', 'git push', true],
  ['sudo -D', 'sudo -D a git push', 'git push', true],
]
const DIR_EXPECT: Record<string, string | null> = {
  'no cd': null, 'cd': 'a', 'cd twice': 'a/b', 'cd absolute resets': '/x/y', 'git -C': 'b', 'cd then git -C': 'a/b', 'git -C twice': 'a/b',
  'cd with options': 'a', 'a subshell restores the folder': null, 'pushd': 'a', 'a -c string starts where the line is': 'a',
  'a -c string with its own cd': 'a', 'env -C': 'a', 'sudo -D': 'a',
}
for (const [name, input, text, known] of DIRS) {
  test(`D-5 folder: ${name}`, () => {
    const c = normalise(input).find(x => x.text === text)!
    assert.equal(c.dirKnown, known)
    if (known) assert.equal(c.dir, DIR_EXPECT[name])
  })
}

test('DD-28 C-4 a reading says whether it is complete: past the depth or the work bound, or on an error, it is not', () => {
  const nest = (k: number) => 'echo $('.repeat(k) + 'git push origin main' + ')'.repeat(k)
  assert.equal(readCommand('git push origin main').complete, true)
  assert.equal(readCommand(nest(8)).complete, true)
  assert.equal(readCommand(nest(9)).complete, false)
  assert.equal(readCommand('git push origin main').commands.length, 1)
  assert.equal(readCommand({ toString() { throw new Error('boom') } } as unknown as string).complete, false)
  // R2-3: shells piped into shells nest k^depth; the total work is bounded, and what is past it is not complete
  let inner = 'git push origin main'
  for (let i = 0; i < 8; i++) inner = `echo ${JSON.stringify(inner)} | bash | bash | bash | bash`
  const t0 = Date.now()
  const r = readCommand(inner)
  assert.equal(r.complete, false)
  assert.ok(Date.now() - t0 < 300, `${Date.now() - t0} ms for ${inner.length} bytes`)
})

test('DD-28 C-4 R2-5 a word of `{` and a long run of `.` or `,` is read in linear time', () => {
  for (const run of ['.', ',']) {
    const t0 = Date.now()
    normalise(`echo {${run.repeat(60000)}`)
    assert.ok(Date.now() - t0 < 200, `${Date.now() - t0} ms for ${run}`)
  }
  assert.equal(normalise('echo {a,b}')[0]!.words[1]!.dynamic, true)
  assert.equal(normalise('echo {1..3}')[0]!.words[1]!.dynamic, true)
  assert.equal(normalise('echo {a}')[0]!.words[1]!.dynamic, false)
})

// Task 3.4 (D-8): a command says which files it writes by redirection, so the protected-path rule never re-parses the text.
// Success: each output redirection names its target on the command it belongs to, wherever the command is; failure: a read
// (`<`), a heredoc or a mention in a quote or comment is no write.
const WRITES: [string, string, string[][]][] = [
  ['plain', 'echo hi > a', [['a']]],
  ['append', 'echo hi >> a', [['a']]],
  ['clobber', 'echo hi >| a', [['a']]],
  ['both streams', 'echo hi &> a', [['a']]],
  ['both streams, append', 'echo hi &>> a', [['a']]],
  ['read and write', 'cat <> a', [['a']]],
  ['no space', 'echo hi>a', [['a']]],
  ['a file descriptor first', 'cat x 2>err', [['err']]],
  ['two on one command', 'cat x > a 2> b', [['a', 'b']]],
  ['each command its own', 'echo a > f && echo b > g', [['f'], ['g']]],
  ['a read is no write', 'cat < in', [[]]],
  ['a heredoc is no write', 'cat <<EOF\nhi\nEOF', [[]]],
  ['a here-string is no write', 'cat <<< hi', [[]]],
  ['a quoted mention is no write', 'echo "> a"', [[]]],
  ['a comment is no write', 'echo hi # > a', [[]]],
  ['the target is dequoted', "echo hi > 'a b'", [['a b']]],
  ['behind a wrapper', 'sudo tee x > a', [['a']]],
]
for (const [name, text, expected] of WRITES) {
  test(`D-8 writes: ${name}`, () => assert.deepEqual(normalise(text).map(c => c.writes.map(w => w.text)), expected, text))
}

test('D-8 writes: a target built at run time says so', () => {
  const [c] = normalise('echo hi > $F')
  assert.deepEqual(c!.writes, [{ text: '$F', quoted: false, dynamic: true }])
})

test('D-8 writes: a redirection on a shell string, an eval or a keyword is carried by a command of its own, never dropped', () => {
  for (const text of ['bash -c "echo hi" > a', 'eval "echo hi" > a', 'sudo -s true > a', 'done > a']) {
    assert.ok(normalise(text).some(c => c.writes.some(w => w.text === 'a')), text)
  }
})

test('DD-10 recursion is bounded, and a text that is not a command never throws', () => {
  let nested = 'git push origin main'
  for (let i = 0; i < 14; i++) nested = `bash -c ${JSON.stringify(nested)}` // past the bound; the escapes double each level
  assert.doesNotThrow(() => normalise(nested))
  assert.deepEqual(texts(`bash -c ${JSON.stringify('git push')}`), ['git push'])
  // a deterministic spread of broken text: quotes, brackets, heredocs, substitutions, long runs
  const pieces = ['"', "'", '`', '$(', ')', '(', '{', '}', '<<', '<<-EOF\n', 'EOF', '\n', '\\', '&&', '|', ';', '>', '$', '${', ' ', 'bash -c ', 'git push', '#']
  let seed = 7
  const next = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff)
  for (let i = 0; i < 400; i++) {
    let s = ''
    for (let j = 0; j < 1 + (next() % 14); j++) s += pieces[next() % pieces.length]
    assert.doesNotThrow(() => normalise(s), JSON.stringify(s))
  }
  assert.doesNotThrow(() => normalise('x'.repeat(200000)))
  assert.doesNotThrow(() => normalise('('.repeat(5000) + ')'.repeat(5000)))
  assert.doesNotThrow(() => normalise('$('.repeat(2000)))
})
