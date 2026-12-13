// Shared by the per-workflow tests of task 4.2 (plan-tables T-2): they drive the real workflow JSON through the guard's pure
// core. The hook's two readings are emulated from the same core functions it calls: a check gate's stored result through
// `readResult` at the action's tree key, and a file gate's glob through `fillPlaceholders` and `globRegex`.
// Not a test file: `make mods` runs `lib/*.test.ts` only, and tsc still type-checks this one.

import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { fillPlaceholders, makeRecord, readResult, type Reading } from './gate-check.ts'
import { decideCall, gatesGuarding, recognise, type Facts, type RepoFacts } from './guard.ts'
import { EMPTY, reduce, type NavState, type Signal, type Workflow } from './state.ts'
import { isWarned, type Decision } from './strict.ts'
import { globRegex, resolveWorkflows, safeChangeId, workflowOf, type Resolved, type Source } from './workflow.ts'

const ROOT = join(import.meta.dirname, '..', '..', '..')
export const source = (path: string): Source => ({ path, text: readFileSync(join(ROOT, path), 'utf8') })

/** The defaults, then the repository's overrides; the result must hold no error. */
export function load(defaults: string[], overrides: string[] = []): Resolved {
  const r = resolveWorkflows(defaults.map(source), overrides.map(source))
  if (r.errors.length) throw new Error(r.errors.join('; '))
  return r
}
export const workflowNamed = (r: Resolved, name: string): Workflow => r.workflows.find(w => w.name === name)!

let n = 0
export const id = () => `wg${++n}`
export const skill = (name: string, at: number): Signal => ({ kind: 'SkillLoaded', id: id(), name, at })
export const cmd = (command: string, at: number, ok = true): Signal => ({ kind: 'ToolRan', id: id(), command, ok, at })
export const write = (path: string, at: number): Signal => ({ kind: 'FileTouched', id: id(), path, at })
export const gatePassed = (workflow: string, gate: string, at: number, key = 'K'): Signal => ({ kind: 'GatePassed', id: id(), workflow, gate, key, at })
export const readChange = (change: NonNullable<Extract<Signal, { kind: 'ChangeRead' }>['change']>, at = 2): Signal =>
  ({ kind: 'ChangeRead', id: id(), change, openChanges: 1, at })

/** A session in strict mode (the default, D-6) that has read these workflows, then the signals. */
export function session(r: Resolved, ...signals: Signal[]): NavState {
  const start: Signal[] = [{ kind: 'Started', id: id(), sessionId: 's', interactive: true },
    { kind: 'WorkflowsRead', id: id(), workflows: r.workflows, errors: [], mode: 'strict', at: 1 }]
  return [...start, ...signals].reduce(reduce, EMPTY)
}

export const KEY = 'a'.repeat(40)
const OTHER = 'b'.repeat(40)
/** What a gate's stored result says at the action's tree: it passed, it failed, it is for an earlier tree, or there is none. */
export type Result = 'pass' | 'fail' | 'stale' | 'missing'

export type World = {
  /** The result of each check gate by id; a gate not named has no result. */
  gates?: Record<string, Result>
  /** The non-empty files of the repository, as paths. */
  files?: string[]
  /** The tree key of the action, or why there is none. */
  tree?: Facts['tree']
}

/** The facts the hook gathers for one action (DD-25), from this world. */
export function factsOf(s: NavState, world: World = {}): Facts {
  const w = workflowOf(s)
  const facts: Facts = { tree: world.tree ?? { key: KEY }, gates: {}, files: {}, subagentSkills: [], pluginRoot: '/p' }
  const key = 'key' in facts.tree ? facts.tree.key : null
  for (const [gate, g] of Object.entries(w?.gates ?? {})) {
    if (g.kind === 'file') {
      const glob = fillPlaceholders(g.glob, { change: safeChangeId(s) })
      facts.files[gate] = 'text' in glob && (world.files ?? []).some(f => globRegex(glob.text).test(f))
    } else if (g.kind === 'check' && key) {
      const result = world.gates?.[gate] ?? 'missing'
      if (g.inline) { // run live at the action, never stored (D-3)
        facts.gates[gate] = result === 'pass' ? { state: 'ok', detail: 'exit 0' } : result === 'fail' ? { state: 'fail', detail: 'exit 1' }
          : { state: 'open', detail: 'no result for this tree' }
      } else {
        const text = result === 'missing' ? null
          : JSON.stringify(makeRecord({ workflow: w!.name, gate, key: result === 'stale' ? OTHER : key, run: g.run, exit: result === 'fail' ? 2 : 0, at: 't' }))
        facts.gates[gate] = readResult(text, key, g.run)
      }
    }
  }
  return facts
}

const FACTS: RepoFacts = { root: '/r', common: '/r/.git', branch: 'feature/x', upstream: 'origin/feature/x', defaultBranch: 'develop',
  defaultRef: 'origin/develop', remote: 'o/r' }
const repoOf = (folder: string) => (folder === '/r' ? FACTS : null)

/** The decision on a shell command, through `recognise` and `decideCall`. */
export const judge = (s: NavState, command: string, world: World = {}): Decision =>
  decideCall(s, recognise({ tool: 'Bash', input: { command } }, '/r', repoOf), () => factsOf(s, world))
/** The decision on a call of another tool, such as the `Skill` tool that archives. */
export const judgeCall = (s: NavState, call: { tool: string; input: Record<string, unknown> }, world: World = {}): Decision =>
  decideCall(s, recognise(call, '/r', repoOf), () => factsOf(s, world))

export const denied = (d: Decision): d is Extract<Decision, { deny: string }> => 'deny' in d
export const warned = isWarned
/** Allowed with nothing said. */
export const clean = (d: Decision) => !denied(d) && !isWarned(d)
/** The ids of the gates a text names, as `workflow/gate`. */
export const names = (d: Decision) => (denied(d) ? d.deny : isWarned(d) ? d.warn : '')

/** Every gate of the workflow that guards an action, by action: what T-2 lists in its "Guards" column. */
export const guards = (s: NavState) =>
  Object.fromEntries((['ship', 'merge', 'publish', 'archive'] as const).map(k => [k, gatesGuarding(s, k).map(g => g.id).sort()]))
