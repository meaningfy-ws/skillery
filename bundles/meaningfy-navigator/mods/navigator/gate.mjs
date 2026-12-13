// The gate runner (design D-3): `node gate.mjs <workflow>/<gate>` runs a non-inline check gate of a resolved workflow
// at the repository root and stores its result under the tree key. I/O only; the decisions are in lib/gate-check.ts.
// Exit: the command's own; 2 nothing was run (bad name, no repository); 3 the record could not be written; 124 timeout.

import { execFile, spawn } from 'node:child_process'
import { constants } from 'node:os'
import { mkdir, readdir, readFile, rename, rm, writeFile } from 'node:fs/promises'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'
import { promisify } from 'node:util'
import { cleanGitEnv, fillPlaceholders, findCheck, makeRecord, outcomeOf, parseGateArg, resultPath, treeKey } from './lib/gate-check.ts'
import { resolveWorkflows } from './lib/workflow.ts'

const exec = promisify(execFile)
const say = message => process.stderr.write(`gate: ${message}\n`)
const stop = (code, message) => { say(message); process.exit(code) }
const git = (args, env) => exec('git', args, { env: { ...cleanGitEnv(process.env), ...env }, maxBuffer: 1 << 26 }).then(r => r.stdout)

const sources = async dir => {
  const names = (await readdir(dir).catch(() => [])).filter(n => n.endsWith('.workflow.json')).sort()
  return Promise.all(names.map(async n => ({ path: join(dir, n), text: await readFile(join(dir, n), 'utf8') })))
}

/** Defaults: `<plugin root>/data/workflows` when installed, else the host skills' assets in this source repository. */
async function defaults(pluginRoot) {
  const installed = await sources(join(pluginRoot, 'data', 'workflows'))
  if (installed.length) return installed
  const skills = await readdir(join(pluginRoot, 'skills')).catch(() => [])
  return (await Promise.all(skills.sort().map(s => sources(join(pluginRoot, 'skills', s, 'assets', 'workflows'))))).flat()
}

const arg = parseGateArg(process.argv.slice(2))
if ('reason' in arg) stop(2, `${arg.reason}; usage: gate.mjs <workflow>/<gate>`)
const { workflow, gate } = arg

const top = (await git(['rev-parse', '--show-toplevel']).catch(() => '')).trim()
if (!top) stop(2, 'not inside a git repository with a working tree; nothing was run')
const common = (await git(['rev-parse', '--path-format=absolute', '--git-common-dir'])).trim()
const store = join(common, 'meaningfy-navigator')

const pluginRoot = join(dirname(fileURLToPath(import.meta.url)), '..', '..')
const repoFiles = (await sources(join(top, 'docs', 'navigator'))).map(f => ({ ...f, path: relative(top, f.path) }))
const resolved = resolveWorkflows(await defaults(pluginRoot), repoFiles)
for (const e of resolved.errors) say(`note: ${e}`)

const found = findCheck(resolved.workflows, workflow, gate)
if ('reason' in found) stop(2, `${found.reason}; nothing was run`)
// `{change}` and `{pr}` need the followed change or the action's pull request: the runner knows neither for certain.
const filled = fillPlaceholders(found.run, {})
if ('reason' in filled) stop(2, `${workflow}/${gate}: ${filled.reason}; the runner cannot know it, nothing was run`)
const run = filled.text

const before = await treeKey(git).catch(e => stop(2, `cannot compute the tree key (${e.message}); nothing was run`))
const path = resultPath(store, workflow, gate, before)
if (!path) stop(2, `no safe result path for ${workflow}/${gate}; nothing was run`)

const child = spawn(run, { shell: true, detached: true, stdio: 'inherit', cwd: top })
const killTree = () => { try { process.kill(-child.pid, 'SIGKILL') } catch { /* already gone */ } }
let timedOut = false
let interrupted = null
const timer = setTimeout(() => { timedOut = true; killTree() }, found.timeout * 1000)
for (const sig of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(sig, () => { interrupted = sig; killTree() })
const code = await new Promise(done => {
  child.on('error', e => { say(`cannot start the command: ${e.message}`); done(127) })
  child.on('close', (c, s) => done(c ?? 128 + (constants.signals[s] ?? 1)))
})
clearTimeout(timer)
if (interrupted) stop(128 + constants.signals[interrupted], `${interrupted}: the command was ended, no result recorded`)

const after = await treeKey(git).catch(() => null)
if (after === null) stop(3, 'cannot compute the tree key after the run; no result recorded')
const untracked = (await git(['ls-files', '--others', '--exclude-standard', '-z']).catch(() => '')).split('\0').filter(Boolean)
if (untracked.length) say(`note: ${untracked.length} untracked file(s) are not in the tree key: ${untracked.slice(0, 20).join(', ')}${untracked.length > 20 ? ', ...' : ''}`)

const result = outcomeOf({ code, timedOut }, before, after)
const record = makeRecord({ workflow, gate, key: before, run, exit: result.exit, reason: result.reason, at: new Date().toISOString() })
const temp = `${path}.${process.pid}.tmp`
try {
  await mkdir(dirname(path), { recursive: true })
  await writeFile(temp, `${JSON.stringify(record)}\n`)
  await rename(temp, path)
} catch (e) {
  await rm(temp, { force: true }).catch(() => {})
  stop(3, `cannot write the record ${path}: ${e.message}`)
}
say(`${workflow}/${gate} ${result.status === 0 ? 'passed' : `failed (${result.reason ?? `exit ${result.exit}`})`} at tree ${before}`)
process.exit(result.status)
