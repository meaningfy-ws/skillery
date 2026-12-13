// The check gate (design D-3, DD-15, DD-17): the tree key, the stored result, placeholders and the runner command.
// Core: it imports no skillery-specific module, so the runner and the hook of stage 3 decide on the same facts.
// The only I/O is the temporary index of `treeKey`; git itself comes in as a function.

import { copyFile, rm } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { randomUUID } from 'node:crypto'
import type { Gate, Workflow } from './state.ts'
import { CHECK_TIMEOUT_S, matchesCommand } from './workflow.ts'

/** Arguments and extra environment in, standard output out; a failed git throws. The caller binds the folder. */
export type Git = (args: string[], env?: Record<string, string>) => Promise<string>

/** A name that is safe in a path and in a command line: never an option, never a path (DD-41, D-3). */
const SAFE = /^\w[\w.-]*$/
const KEY = /^[0-9a-f]{40}(?:[0-9a-f]{24})?$/

/** The variables a git hook leaves in the environment; each would point git at the hook's repository or index. */
const REPO_VARS = ['GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_PREFIX', 'GIT_COMMON_DIR', 'GIT_OBJECT_DIRECTORY',
  'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_NAMESPACE']

/** The environment for a git call: the caller's without the variables that name a repository or an index. */
export function cleanGitEnv(env: Readonly<Record<string, string | undefined>>): Record<string, string> {
  return Object.fromEntries(Object.entries(env).filter((e): e is [string, string] => e[1] !== undefined && !REPO_VARS.includes(e[0])))
}

// ---------------------------------------------------------------- the tree key (D-3)

/** `openspec/changes/<one folder>/handover.md`, from the top of the repository whatever the folder git runs in (Q-14). */
const HANDOVER = ':(top,glob)openspec/changes/*/handover.md'

/** The git tree of the tracked content, without hand-over notes: of the worktree (a copy of the index after
 *  `git add -u`) or of a commit. Committing exactly the content checked gives the same key. The user's index and
 *  files are never touched: git works on a temporary index in the same git folder. */
export async function treeKey(git: Git, at: { commit: string } | null = null): Promise<string> {
  const index = (await git(['rev-parse', '--path-format=absolute', '--git-path', 'index'])).trim()
  const temp = join(dirname(index), `navigator-key-${process.pid}-${randomUUID()}`)
  const env = { GIT_INDEX_FILE: temp }
  try {
    if (at) {
      // A ref is a name here, even one that starts with a dash.
      const tree = (await git(['rev-parse', '--verify', '--end-of-options', `${at.commit}^{tree}`])).trim()
      await git(['read-tree', tree], env)
    } else {
      await copyFile(index, temp).catch((e: NodeJS.ErrnoException) => { if (e.code !== 'ENOENT') throw e }) // no index: empty
      await git(['add', '-u'], env)
    }
    await git(['rm', '--cached', '-q', '--ignore-unmatch', '--', HANDOVER], env)
    return (await git(['write-tree'], env)).trim()
  } finally {
    await rm(temp, { force: true })
    await rm(`${temp}.lock`, { force: true })
  }
}

// ---------------------------------------------------------------- the result of a run (D-3)

export type Reason = 'timeout' | 'tree changed'
/** One stored result. `exit` is null only for a timeout. */
export type GateRecord = { workflow: string; gate: string; key: string; run: string; exit: number | null; reason?: Reason; at: string }
/** What a record says at a tree: `ok` (exit 0 there), `fail` (another exit, timeout, tree changed) or `open` (no usable record). */
export type Reading = { state: 'ok' | 'fail' | 'open'; detail: string }

export const makeRecord = (r: { workflow: string; gate: string; key: string; run: string; exit: number | null; reason?: Reason; at: string }): GateRecord =>
  ({ workflow: r.workflow, gate: r.gate, key: r.key, run: r.run, exit: r.exit, ...(r.reason ? { reason: r.reason } : {}), at: r.at })

/** `<store>/results/<workflow>/<gate>`, where a gate's records are, or null when a part is no safe name. */
export const resultDir = (store: string, workflow: string, gate: string): string | null =>
  SAFE.test(workflow) && SAFE.test(gate) ? `${store}/results/${workflow}/${gate}` : null

/** `<store>/results/<workflow>/<gate>/<key>.json`, or null when a part is no safe name. */
export function resultPath(store: string, workflow: string, gate: string, key: string): string | null {
  return SAFE.test(workflow) && SAFE.test(gate) && KEY.test(key) ? `${store}/results/${workflow}/${gate}/${key}.json` : null
}

/** What the stored text says at `key` for the gate's present `run`. Null text is no result (absent or unreadable). */
export function readResult(text: string | null, key: string, run: string): Reading {
  const open = (detail: string): Reading => ({ state: 'open', detail })
  if (text === null) return open('no result for this tree')
  let r: unknown
  try { r = JSON.parse(text) } catch { return open('malformed result') }
  if (!r || typeof r !== 'object' || Array.isArray(r)) return open('malformed result')
  const { key: k, run: ran, exit, reason } = r as Record<string, unknown>
  const exitOk = exit === null || Number.isInteger(exit)
  const reasonOk = reason === undefined || reason === 'timeout' || reason === 'tree changed'
  if (typeof k !== 'string' || typeof ran !== 'string' || !exitOk || !reasonOk || (exit === null && reason !== 'timeout')) {
    return open('malformed result')
  }
  if (k !== key) return open('result is for another tree')
  if (ran !== run) return open('result is for another command')
  if (reason) return { state: 'fail', detail: reason }
  return exit === 0 ? { state: 'ok', detail: 'exit 0' } : { state: 'fail', detail: `exit ${String(exit)}` }
}

/** What a finished run records and what the runner exits with: the exit passed through, a timeout as 124, and a tree
 *  that changed during the run as a failure even when the command passed. */
export function outcomeOf(run: { code: number; timedOut: boolean }, before: string, after: string):
  { exit: number | null; reason?: Reason; status: number } {
  if (run.timedOut) return { exit: null, reason: 'timeout', status: 124 }
  if (after !== before) return { exit: run.code, reason: 'tree changed', status: run.code === 0 ? 1 : run.code }
  return { exit: run.code, status: run.code }
}

// ---------------------------------------------------------------- placeholders and the runner (D-3)

type Values = { change?: string | number | null; pr?: string | number | null }

/** `{change}` and `{pr}` in a `run` or a glob, each filled with a safe name; one with no value or an unsafe one gives
 *  the reason, naming it. Any other `{...}` text stays. */
export function fillPlaceholders(text: string, values: Values): { text: string } | { reason: string } {
  let out = text
  for (const name of ['change', 'pr'] as const) {
    const token = `{${name}}`
    if (!out.includes(token)) continue
    const v = values[name]
    if (v === null || v === undefined) return { reason: `placeholder ${token} is not resolved` }
    if (!SAFE.test(String(v))) return { reason: `placeholder ${token} is not a safe name: ${JSON.stringify(String(v))}` }
    out = out.replaceAll(token, String(v))
  }
  return { text: out }
}

const quote = (s: string) => (/^[\w@%+=:,./-]+$/.test(s) ? s : `'${s.replaceAll("'", `'\\''`)}'`)

/** The command line that runs a gate by its runner, as the denial and the reminder print it. */
export const runnerCommand = (pluginRoot: string, workflow: string, gate: string) =>
  `node ${quote(`${pluginRoot.replace(/\/+$/, '')}/mods/navigator/gate.mjs`)} ${workflow}/${gate}`

/** The runner's one argument, `<workflow>/<gate>`, or why it is not one. */
export function parseGateArg(args: readonly string[]): { workflow: string; gate: string } | { reason: string } {
  if (args.length !== 1) return { reason: `expected one argument, <workflow>/<gate>; got ${args.length}` }
  const m = /^([^/]*)\/([^/]*)$/.exec(args[0]!)
  if (!m || !SAFE.test(m[1]!) || !SAFE.test(m[2]!)) return { reason: `'${args[0]}' is not <workflow>/<gate> of plain names` }
  return { workflow: m[1]!, gate: m[2]! }
}

/** The gate the runner may run: a non-inline `check` gate of a resolved workflow, with its kill limit in seconds. */
export function findCheck(workflows: readonly Workflow[], workflow: string, gate: string): { run: string; timeout: number } | { reason: string } {
  const w = workflows.find(x => x.name === workflow)
  if (!w) return { reason: `no workflow '${workflow}'` }
  const g = w.gates?.[gate]
  if (!g) return { reason: `workflow '${workflow}' has no gate '${gate}'` }
  if (g.kind !== 'check') return { reason: `gate '${workflow}/${gate}' is a ${g.kind} gate, not a check` }
  if (g.inline) return { reason: `gate '${workflow}/${gate}' is inline: the hook runs it, the runner does not` }
  return { run: g.run, timeout: g.timeout ?? CHECK_TIMEOUT_S }
}

// ---------------------------------------------------------------- a typed command that is the check (DD-17)

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

/** Whether a typed command is the gate's `run` as typed (a placeholder reads as a safe name) or its runner command.
 *  Used where a count, not a pass, is wanted: a typed command passes nothing (DEC-7). */
export function checkMatches(workflow: string, id: string, g: Extract<Gate, { kind: 'check' }>, command: string): boolean {
  const run = g.run.split(/(\{change\}|\{pr\})/).map(p => (p === '{change}' || p === '{pr}' ? '\\w[\\w.-]*' : esc(p).replace(/\s+/g, '\\s+'))).join('')
  // A dry run of a `make` check is no run of it, as the command gates this replaces already said; `-n` of another tool is its own.
  const dry = /^make\s/.test(g.run) ? String.raw`(?![^&;|]*\s(?:-n|--dry-run|--just-print)(?![\w-]))` : ''
  // A quoted path with a space is blanked by the matcher, so the runner's path may be `""`.
  const runner = String.raw`node\s+(?:\S*gate\.mjs|"")\s+${esc(workflow)}/${esc(id)}`
  return matchesCommand(`(?:${run}(?![\\w.-])${dry}|${runner}(?![\\w.-]))`, command)
}
