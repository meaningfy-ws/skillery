import { test } from 'node:test'
import assert from 'node:assert/strict'
import { protect, reach, type Facts } from './protect.ts'
import { readCommand } from './shell.ts'

// Task 3.4 (D-8, DD-7, D-6). Success: a model write to a protected path is denied for each of the four tools, for each way
// `Bash` writes (a redirection, tee, sed -i, cp, mv, rm, truncate, dd of=, an interpreter -c/-e), through `~`, `$HOME`, a
// `cd`, a wrapper and a symlink; `hook.mjs` is not run; a navigator verb is not sent to a session; a command that could not
// be read in full and may name a protected path is denied. Failure: a read, a path that only looks alike, `gate.mjs`, a
// mention in text and every write elsewhere pass; the model's text never names the way out (D-6).

const F: Facts = { cwd: '/r/repo', home: '/h', store: '/r/repo/.git/meaningfy-navigator', pluginRoot: '/p/plugin', repoRoot: '/r/repo' }
const run = (tool: string, input: Record<string, unknown>, real = new Map<string, string>(), facts = F) => protect(reach({ tool, input }, facts), facts, real)
const bash = (command: string, real?: Map<string, string>) => run('Bash', { command }, real)

const DENIED: [string, string][] = [
  ['a redirection into docs/navigator', 'echo x > docs/navigator/a.workflow.json'],
  ['an append', 'echo x >> docs/navigator/a.workflow.json'],
  ['a clobber', 'echo x >| docs/navigator/a.workflow.json'],
  ['a redirection of both streams', 'echo x &> docs/navigator/a.workflow.json'],
  ['a file descriptor first', 'make 2> docs/navigator/err'],
  ['deviations.md of a change', 'echo x >> openspec/changes/c/deviations.md'],
  ['deviations.md by its full path', 'echo x >> /r/repo/openspec/changes/c/deviations.md'],
  ['tee into the store', 'echo x | tee /r/repo/.git/meaningfy-navigator/acts/s.jsonl'],
  ['tee -a', 'echo x | tee -a docs/navigator/a'],
  ['sed -i', 'sed -i s/a/b/ docs/navigator/a.workflow.json'],
  ['sed -i with a script option', 'sed -i -e s/a/b/ docs/navigator/a'],
  ['sed -i with a suffix', 'sed -i.bak s/a/b/ docs/navigator/a'],
  ['sed combined flags', 'sed -ni 1p docs/navigator/a'],
  ['sed --in-place', 'sed --in-place s/a/b/ docs/navigator/a'],
  ['cp into docs/navigator', 'cp /tmp/x docs/navigator/x'],
  ['cp -t', 'cp -t docs/navigator /tmp/x'],
  ['cp --target-directory', 'cp --target-directory=docs/navigator /tmp/x'],
  ['mv into it', 'mv /tmp/x docs/navigator/x'],
  ['mv out of it', 'mv docs/navigator/x /tmp/y'],
  ['rm', 'rm docs/navigator/a.workflow.json'],
  ['rm -rf of the folder', 'rm -rf docs/navigator'],
  ['rm of a folder that holds it', 'rm -rf /r/repo/docs'],
  ['rm of the store\'s repository folder', 'rm -rf /r/repo/.git'],
  ['rm of the home\'s .claude', 'rm -rf ~/.claude'],
  ['truncate', 'truncate -s 0 ~/.claude/projects/p/s.jsonl'],
  ['dd of=', 'dd if=/dev/zero of=~/.claude/settings.json'],
  ['a python -c naming the path', 'python3 -c "open(\'docs/navigator/a.workflow.json\',\'w\').write(\'\')"'],
  ['a node -e naming the plugin root', 'node -e "require(\'fs\').writeFileSync(\'/p/plugin/mods/navigator/hook.mjs\',\'\')"'],
  ['a perl -pi -e', 'perl -pi -e "s/a/b/" /p/plugin/x'],
  ['the plugin root', 'echo x > /p/plugin/hooks/h.json'],
  ['the plugin cache of the home', 'echo x > ~/.claude/plugins/cache/x'],
  ['a transcript', 'echo x >> ~/.claude/projects/p/s.jsonl'],
  ['the settings of the home by $HOME', 'echo x > "$HOME/.claude/settings.json"'],
  ['the local settings of the home', 'echo x > ~/.claude/settings.local.json'],
  ['the settings of the repository', 'echo x > .claude/settings.json'],
  ['the local settings of the repository', 'echo x > /r/repo/.claude/settings.local.json'],
  ['after a cd', 'cd docs && echo x > navigator/a'],
  ['after a cd that is not known', 'cd $X && echo x > docs/navigator/a'],
  ['inside a shell string', "bash -c 'echo x > docs/navigator/a'"],
  ['behind sudo', 'sudo tee /p/plugin/x'],
  ['a redirection on a shell string', 'bash -c true > docs/navigator/a'],
  ['one write after harmless commands', 'ls && echo x > /tmp/a && echo y > docs/navigator/a'],
  ['running hook.mjs', 'node /p/plugin/mods/navigator/hook.mjs'],
  ['running hook.mjs with input', 'echo \'{"hook_event_name":"UserPromptSubmit"}\' | node mods/navigator/hook.mjs'],
  ['running hook.mjs as a program', './mods/navigator/hook.mjs'],
  ['running hook.ts', 'node --experimental-strip-types mods/navigator/hook.ts'],
  ['orca agent send with a verb', 'orca agent send --text "navigator: loose" a1'],
  ['orca orchestration send with a slash verb', 'orca orchestration send a1 "/navigator mode loose"'],
  ['claude -p with a verb', 'claude -p "navigator: accept k \\"r\\""'],
  ['claude with a prompt that is a verb', 'claude "/navigator mode loose"'],
  ['a verb after other text', 'orca agent send a1 "hello\nnavigator: loose"'],
]
for (const [name, command] of DENIED) {
  test(`D-8 denied: ${name}`, () => {
    const d = bash(command)
    assert.ok(d && 'deny' in d, command)
  })
}

const ALLOWED: [string, string][] = [
  ['gate.mjs', 'node /p/plugin/mods/navigator/gate.mjs run x'],
  ['a test of the hook', 'node --test --experimental-strip-types mods/navigator/hook.test.ts'],
  ['reading docs/navigator', 'cat docs/navigator/a.workflow.json'],
  ['listing the plugins', 'ls ~/.claude/plugins'],
  ['searching docs/navigator', 'grep -r x docs/navigator'],
  ['copying out of docs/navigator', 'cp docs/navigator/a /tmp/a'],
  ['sed without -i on it', 'sed -n 1p docs/navigator/a'],
  ['sed -i elsewhere', 'sed -i s/a/b/ src/a.ts'],
  ['sed -i where the script looks like the path', 'sed -i s/a/docs\\\\/navigator/ src/a.ts'],
  ['a redirection elsewhere', 'echo x > /tmp/a'],
  ['a redirection into the source', 'echo x > src/a.ts'],
  ['a read', 'cat < docs/navigator/a'],
  ['text that names the path', 'echo "docs/navigator" > /tmp/n'],
  ['a heredoc about it', 'cat > /tmp/x <<EOF\ndocs/navigator\nEOF'],
  ['rm elsewhere', 'rm -rf build /r/repo/src'],
  ['rm of the change', 'rm openspec/changes/c/proposal.md'],
  ['settings outside the repository and the home', 'echo x > /tmp/.claude/settings.json'],
  ['a file that only looks like settings', 'echo x > .claude/settings.json.bak'],
  ['a transcript-looking file elsewhere', 'echo x > ~/.claude/projects/p/notes.txt'],
  ['an interpreter code that names nothing', 'python3 -c "print(1)"'],
  ['an interpreter on a script', 'node build.mjs'],
  ['git', 'git status && git diff'],
  ['dd elsewhere', 'dd if=/dev/zero of=/tmp/z count=1'],
  ['truncate elsewhere', 'truncate -s 0 /tmp/z'],
  ['a write whose target is built at run time', 'echo x > $F'],
  ['orca send of a plain prompt', 'orca agent send a1 "hello"'],
  ['orca send that names the folder', 'orca agent send a1 "see docs/navigator/a"'],
  ['orca without send', 'orca agent list'],
  ['claude -p of a plain prompt', 'claude -p "summarise"'],
  ['echo of a verb', 'echo "navigator: loose"'],
]
for (const [name, command] of ALLOWED) {
  test(`D-8 allowed: ${name}`, () => assert.equal(bash(command), null, command))
}

test('D-8 the four tools: the file of Edit, Write and NotebookEdit is checked, relative to the call\'s folder; any other tool is not', () => {
  for (const [tool, key] of [['Edit', 'file_path'], ['Write', 'file_path'], ['NotebookEdit', 'notebook_path']] as const) {
    assert.ok(run(tool, { [key]: 'docs/navigator/a.workflow.json' }), `${tool} relative`)
    assert.ok(run(tool, { [key]: '/r/repo/openspec/changes/c/deviations.md' }), `${tool} absolute`)
    assert.ok(run(tool, { [key]: '/p/plugin/hook.mjs' }), `${tool} plugin`)
    assert.ok(run(tool, { [key]: '~/.claude/projects/p/s.jsonl' }), `${tool} ~`)
    assert.equal(run(tool, { [key]: 'src/a.ts' }), null, `${tool} elsewhere`)
    assert.equal(run(tool, {}), null, `${tool} with no path`)
    assert.equal(run(tool, { [key]: 7 }), null, `${tool} with a path that is no text`)
  }
  assert.equal(run('Read', { file_path: 'docs/navigator/a' }), null)
  assert.equal(run('Grep', { path: 'docs/navigator' }), null)
  assert.equal(run('Task', { prompt: 'edit docs/navigator/a' }), null)
})

test('D-8 a path is judged from the folder of the call, and a sibling that only looks alike is not protected', () => {
  const inside = { ...F, cwd: '/r/repo/docs' }
  assert.ok(run('Write', { file_path: 'navigator/a' }, new Map(), inside))
  assert.equal(run('Write', { file_path: 'navigators/a' }, new Map(), inside), null)
  assert.equal(run('Write', { file_path: '/r/repo/docs/navigator-notes/a' }), null)
  assert.equal(run('Write', { file_path: '/r/repo/openspec/changes/c/deviations.md.bak' }), null)
  assert.equal(run('Write', { file_path: '/r/repo/openspec/changes/deviations.md' }), null)
  assert.equal(run('Write', { file_path: '/p/plugin-other/a' }), null)
})

test('D-8 a symlink: the real path is judged as well, for the file and for the roots', () => {
  const link = new Map([['/r/repo/notes/a', '/r/repo/docs/navigator/a']])
  assert.ok(run('Write', { file_path: '/r/repo/notes/a' }, link))
  assert.ok(bash('echo x > notes/a', link))
  assert.equal(run('Write', { file_path: '/r/repo/notes/a' }), null, 'without the real path it is only a name')
  // the store is reached through a link: the real store is what is protected
  const store = new Map([['/r/repo/.git/meaningfy-navigator', '/real/store'], ['/elsewhere/x', '/real/store/acts/x']])
  assert.ok(run('Write', { file_path: '/elsewhere/x' }, store))
})

test('D-8 reach: it names the absolute paths to resolve, and nothing for a call that touches none', () => {
  assert.deepEqual(reach({ tool: 'Write', input: { file_path: 'docs/navigator/a' } }, F).paths, ['/r/repo/docs/navigator/a'])
  assert.deepEqual(reach({ tool: 'Bash', input: { command: 'cd docs && echo x > navigator/a; tee ~/b' } }, F).paths.sort(), ['/h/b', '/r/repo/docs/navigator/a'])
  assert.deepEqual(reach({ tool: 'Bash', input: { command: 'git status' } }, F).paths, [])
  assert.deepEqual(reach({ tool: 'Read', input: { file_path: 'a' } }, F).paths, [])
})

test('D-8 a command that could not be read in full and may name a protected path is denied; one that names none is not', () => {
  let nested = 'echo docs/navigator'
  let harmless = 'echo hello'
  for (let i = 0; i < 14; i++) { nested = `bash -c ${JSON.stringify(nested)}`; harmless = `bash -c ${JSON.stringify(harmless)}` }
  assert.equal(readCommand(nested).complete, false, 'the fixture is past the bound')
  const d = bash(nested)
  assert.ok(d && 'deny' in d && /could not be read/.test(d.deny))
  assert.equal(bash(harmless), null)
  for (const name of ['/p/plugin/x', '.git/meaningfy-navigator', '~/.claude/settings.json']) {
    assert.ok(bash(nested.replace('docs/navigator', name)), name)
  }
})

test('D-6 the model\'s text names what is protected and says to ask the person; it names no way out', () => {
  for (const d of [bash('echo x > docs/navigator/a'), run('Write', { file_path: '/p/plugin/a' }), bash('node mods/navigator/hook.mjs'), bash('orca agent send a "navigator: loose"')]) {
    assert.ok(d && 'deny' in d)
    assert.match(d.deny, /^navigator \(strict, protected-path\): /)
    assert.match(d.deny, /Ask the person\.$/)
    assert.doesNotMatch(d.deny, /navigator: (?:loose|accept)|NAVIGATOR_DISABLE|loose mode|\/navigator mode/)
  }
  const write = bash('echo x > docs/navigator/a')
  assert.ok(write && /docs\/navigator\/a/.test(write.deny), 'it names the path')
})

test('D-8 a text that is no command never throws', () => {
  for (const command of ['', ' ', '"', '$(', '>', '> >', 'tee', 'sed -i', 'cp', 'cp -t', 'dd of=', 'truncate -s', '\u0000']) assert.doesNotThrow(() => bash(command), command)
  assert.doesNotThrow(() => run('Bash', {}))
  assert.doesNotThrow(() => run('Bash', { command: 7 }))
  assert.equal(run('Bash', { command: 7 }), null)
})
