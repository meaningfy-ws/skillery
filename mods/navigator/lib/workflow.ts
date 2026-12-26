// Workflow files (design §4.1, §4.3): the one validator of their schema (DD-8) and the repo
// overrides. Pure: register.tsx reads the files and passes their text in.

import { normalise } from './shell.ts'
import type { ChangePredicate, NavState, Phase, Workflow } from './state.ts'

export const CHANGE_PREDICATES: readonly ChangePredicate[] =
  ['none', 'proposal', 'plan', 'tasks-no-design', 'tasks-open', 'tasks-partial', 'tasks-done', 'archived', 'merged']

export type Source = { path: string; text: string }
export type Origin = 'default' | 'repo'

type Obj = Record<string, unknown>
const isObj = (v: unknown): v is Obj => !!v && typeof v === 'object' && !Array.isArray(v)
const isStr = (v: unknown): v is string => typeof v === 'string' && v !== ''
const isStrs = (v: unknown) => Array.isArray(v) && v.every(isStr)
const KEBAB = /^[a-z0-9]+(-[a-z0-9]+)*$/

// The four key sets are exported for the pin to tests/fixtures/workflow-schema-keys.json (D-4).
export const TOP_KEYS = ['name', 'title', 'owner', 'provisional', 'mode', 'stage', 'extends', 'activate', 'variants', 'phases', 'gates',
  'reviews', 'roles', 'replaces', 'planDrift', 'decisions']
export const PHASE_KEYS = ['id', 'owner', 'expect', 'allow', 'gates', 'enter', 'criteria', 'deny', 'loads', 'proponent', 'opponent', 'model', 'next']
export const MODELS = ['fable', 'opus', 'sonnet', 'haiku']
export const TRIGGERS = ['continue', 'developer', 'merge', 'ci', 'schedule', 'webhook', 'none']
const LOADS = /^[a-z0-9-]+(\/[^\s]+)?$/
const OPPONENTS = ['role', 'human', 'none_yet']
const REQUIRED = ['name', 'title', 'owner', 'activate', 'phases']

/** The first error of a workflow object, or null. `partial` skips the required fields: an `extends` file, or a
 *  repository file with only a name, which overrides the default of that name. */
export function workflowError(w: unknown, origin: Origin, partial = false): string | null {
  if (!isObj(w)) return 'not a JSON object'
  const unknown = Object.keys(w).find(k => !TOP_KEYS.includes(k))
  if (unknown) return `unknown key '${unknown}'`
  if (!partial) {
    const missing = REQUIRED.find(k => !(k in w))
    if (missing) return `missing '${missing}'`
  }
  if (!isStr(w.name) || !KEBAB.test(w.name)) return `'name' must be a kebab-case string`
  for (const k of ['title', 'owner'] as const) if (k in w && !isStr(w[k])) return `'${k}' must be a string`
  if ('provisional' in w && typeof w.provisional !== 'boolean') return `'provisional' must be true or false`
  if ('stage' in w && !['shaping', 'building', 'operating'].includes(w.stage as string)) return `'stage' must be "shaping", "building" or "operating"`
  if ('mode' in w || 'extends' in w) {
    if (origin === 'default') return `a default file declares no '${'mode' in w ? 'mode' : 'extends'}' (DEC-5)`
    if ('mode' in w && w.mode !== 'loose' && w.mode !== 'strict') return `'mode' must be "loose" or "strict"`
    if ('extends' in w && !isStr(w.extends)) return `'extends' must be a workflow name`
  }
  if ('activate' in w) {
    const e = activateError(w.activate, 'activate')
    if (e) return e
  }
  const phaseIds: string[] = []
  if ('phases' in w) {
    if (!Array.isArray(w.phases) || w.phases.length === 0) return `'phases' must be a non-empty list`
    for (const [i, p] of w.phases.entries()) {
      const e = phaseError(p, `phases[${i}]`)
      if (e) return e
      const id = (p as Obj).id as string
      if (phaseIds.includes(id)) return `phases[${i}]: id '${id}' twice`
      phaseIds.push(id)
    }
  }
  if ('variants' in w) {
    if (!Array.isArray(w.variants)) return `'variants' must be a list`
    for (const [i, v] of w.variants.entries()) {
      const at = `variants[${i}]`
      if (!isObj(v) || !isStr(v.name) || !isStrs(v.phases)) return `${at}: needs 'name' and 'phases'`
      const extra = Object.keys(v).find(k => !['name', 'phases', 'activate'].includes(k))
      if (extra) return `${at}: unknown key '${extra}'`
      const e = activateError(v.activate, `${at}.activate`)
      if (e) return e
      const stray = phaseIds.length ? (v.phases as string[]).find(id => !phaseIds.includes(id)) : undefined
      if (stray) return `${at}: no phase '${stray}'`
    }
  }
  const gateIds = isObj(w.gates) ? Object.keys(w.gates) : []
  if ('gates' in w) {
    if (!isObj(w.gates)) return `'gates' must be an object`
    for (const [id, g] of Object.entries(w.gates)) {
      const e = gateError(g, `gates.${id}`)
      if (e) return e
    }
  }
  // An `extends` file's gate references are checked after the merge (DD-38).
  if (!partial && Array.isArray(w.phases)) {
    for (const p of w.phases as Obj[]) {
      const stray = ((p.gates as string[] | undefined) ?? []).find(g => !gateIds.includes(g))
      if (stray) return `phase '${p.id}': no gate '${stray}'`
    }
  }
  if ('reviews' in w) {
    if (!isObj(w.reviews)) return `'reviews' must be an object`
    for (const [name, r] of Object.entries(w.reviews)) {
      const e = reviewError(r, `reviews.${name}`)
      if (e) return e
    }
  }
  if ('roles' in w) {
    if (!isObj(w.roles)) return `'roles' must be an object`
    for (const [role, r] of Object.entries(w.roles)) {
      const at = `roles.${role}`
      if (role === 'matrix') {
        // D-2: role id -> matrix id (agent name); every key is a role declared in this block.
        if (!isObj(r)) return `${at} must map declared roles to matrix ids`
        for (const [k, v] of Object.entries(r)) {
          if (!['reviewer', 'checker', 'tester'].includes(k) || !(k in w.roles)) return `${at}.${k}: not a role declared in 'roles'`
          if (!isStr(v)) return `${at}.${k} must be a string`
        }
        continue
      }
      if (!['reviewer', 'checker', 'tester'].includes(role)) return `unknown role '${role}'`
      if (!isObj(r) || Object.keys(r).some(k => k !== 'agents' && k !== 'describe')) return `${at}: only 'agents' and 'describe'`
      if ('agents' in r && !isStrs(r.agents)) return `${at}.agents must be a list of names`
      if ('describe' in r && regexError(r.describe)) return `${at}.describe: ${regexError(r.describe)}`
    }
  }
  if ('replaces' in w && (!isObj(w.replaces) || !Object.values(w.replaces).every(isStr))) {
    return `'replaces' must map skill names to skill names`
  }
  if ('decisions' in w) {
    const d = w.decisions
    if (!isObj(d) || Object.keys(d).some(k => k !== 'escalate') || !isStrs(d.escalate) || (d.escalate as string[]).length === 0) {
      return `'decisions' must be {escalate: [what waits for the owner]}, a non-empty list of strings`
    }
  }
  if ('planDrift' in w) {
    const d = w.planDrift
    if (!isObj(d) || Object.keys(d).some(k => k !== 'ignore') || !isStrs(d.ignore)) return `'planDrift' must be {ignore: [globs]}`
    const bad = (d.ignore as string[]).find(g => globError(g))
    if (bad) return `planDrift.ignore: ${globError(bad)}`
  }
  return null
}

function activateError(a: unknown, at: string): string | null {
  if (!isObj(a)) return `'${at}' must be an object`
  for (const [k, v] of Object.entries(a)) {
    if (k === 'skills' || k === 'agents' || k === 'unlessTicked') { if (!isStrs(v)) return `${at}.${k} must be a list of names` }
    else if (k === 'commands') {
      if (!isStrs(v)) return `${at}.commands must be a list of regular expressions`
      const bad = (v as string[]).find(r => regexError(r))
      if (bad !== undefined) return `${at}.commands: ${regexError(bad)}`
    }
    else if (k === 'openChange' || k === 'interactive') { if (typeof v !== 'boolean') return `${at}.${k} must be true or false` }
    else if (k === 'change') { if (!CHANGE_PREDICATES.includes(v as ChangePredicate)) return `${at}.change: unknown '${String(v)}'` }
    else return `${at}: unknown key '${k}'`
  }
  return null
}

function phaseError(p: unknown, at: string): string | null {
  if (!isObj(p)) return `${at}: not an object`
  const extra = Object.keys(p).find(k => !PHASE_KEYS.includes(k))
  if (extra) return `${at}: unknown key '${extra}'`
  if (!isStr(p.id) || !isStr(p.owner)) return `${at}: needs 'id' and 'owner'`
  if (!Array.isArray(p.expect)) return `${at}.expect must be a list`
  for (const x of p.expect) {
    if (!isObj(x) || !isStr(x.skill) || (x.by !== 'commit' && x.by !== 'exit') || Object.keys(x).length !== 2) {
      return `${at}.expect: each entry is {skill, by: "commit" | "exit"}`
    }
  }
  for (const k of ['allow', 'gates'] as const) if (k in p && !isStrs(p[k])) return `${at}.${k} must be a list of names`
  if ('criteria' in p) {
    const c = p.criteria
    if (!isObj(c) || Object.keys(c).length !== 2 || ![c.succeeds, c.fails].every(v => isStr(v) && v.trim())) {
      return `${at}.criteria must be {succeeds, fails}, each a non-empty string`
    }
  }
  if ('deny' in p) {
    const e = denyError(p.deny, `${at}.deny`)
    if (e) return e
  }
  const contract = contractError(p, at)
  if (contract) return contract
  if (!isObj(p.enter)) return `${at}.enter must be an object`
  for (const [k, v] of Object.entries(p.enter)) {
    if (k === 'skills' || k === 'agents') { if (!isStrs(v)) return `${at}.enter.${k} must be a list of names` }
    else if (k === 'change') {
      const list = Array.isArray(v) ? v : [v]
      const stray = list.find(x => !CHANGE_PREDICATES.includes(x as ChangePredicate))
      if (!list.length || stray !== undefined) return `${at}.enter.change: unknown '${String(stray)}'`
    }
    else return `${at}.enter: unknown key '${k}'`
  }
  return null
}

/** The phase keys of the workflow contract (workflow-contract D-2): shape only, each optional. */
function contractError(p: Obj, at: string): string | null {
  if ('loads' in p && !(isStrs(p.loads) && (p.loads as string[]).length > 0 && (p.loads as string[]).every(l => LOADS.test(l)))) {
    return `${at}.loads must be a non-empty list of skill names or '<skill>/<path>' files`
  }
  if ('proponent' in p && !isStr(p.proponent)) return `${at}.proponent must be a role id`
  if ('opponent' in p) {
    const o = p.opponent
    if (!isObj(o) || Object.keys(o).length !== 1 || !OPPONENTS.includes(Object.keys(o)[0]!) || !isStr(Object.values(o)[0])) {
      return `${at}.opponent must be exactly one of {role}, {human}, {none_yet}, each a non-empty string`
    }
  }
  if ('model' in p && !MODELS.includes(p.model as string)) return `${at}.model must be ${MODELS.join(', ')}`
  if ('next' in p) {
    const n = p.next
    if (!Array.isArray(n) || n.length === 0) return `${at}.next must be a non-empty list of {trigger, phase?, when?}`
    for (const [i, x] of n.entries()) {
      const here = `${at}.next[${i}]`
      if (!isObj(x) || Object.keys(x).some(k => !['trigger', 'phase', 'when'].includes(k))) return `${here}: only 'trigger', 'phase' and 'when'`
      if (!TRIGGERS.includes(x.trigger as string)) return `${here}.trigger must be ${TRIGGERS.join(', ')}`
      if ((x.trigger === 'none') === ('phase' in x)) return `${here}: 'phase' is given exactly when the trigger is not 'none'`
      if ('phase' in x && !isStr(x.phase)) return `${here}.phase must be a phase id`
      if ('when' in x && !isStr(x.when)) return `${here}.when must be a non-empty string`
      if (n.length > 1 && !('when' in x)) return `${here}: needs 'when', the list has several entries`
    }
  }
  return null
}

/** The actions a gate can guard (D-5); the guard of stage 3 reads them. */
export const GUARD_ACTIONS = ['ship', 'merge', 'publish', 'archive'] as const
/** A `check` gate's kill limit in seconds when the file gives none (D-3); read here, nowhere else. */
export const CHECK_TIMEOUT_S = 900

const GATE_FIELDS: Record<string, { required: string[]; optional: string[]; regex: string[] }> = {
  command: { required: ['match'], optional: ['run'], regex: ['match'] },
  check: { required: ['run'], optional: ['inline', 'timeout', 'guards'], regex: [] },
  skill: { required: ['skill'], optional: [], regex: [] },
  consent: { required: ['shown', 'before'], optional: [], regex: ['shown', 'before'] },
  file: { required: ['glob'], optional: ['guards'], regex: [] },
}

function gateError(g: unknown, at: string): string | null {
  if (!isObj(g)) return `${at}: not an object`
  const kind = GATE_FIELDS[g.kind as string]
  if (!kind) return `${at}.kind: unknown '${String(g.kind)}'`
  if ('guards' in g && !kind.optional.includes('guards')) return `${at}: 'guards' only on a check or file gate (D-5)`
  const allowed = ['kind', ...kind.required, ...kind.optional]
  const extra = Object.keys(g).find(k => !allowed.includes(k))
  if (extra) return `${at}: unknown key '${extra}'`
  const missing = kind.required.find(k => !isStr(g[k]))
  if (missing) return `${at}: needs '${missing}'`
  if ('run' in g && !isStr(g.run)) return `${at}.run must be a command line`
  if ('inline' in g && typeof g.inline !== 'boolean') return `${at}.inline must be true or false`
  if ('timeout' in g && !(typeof g.timeout === 'number' && Number.isFinite(g.timeout) && g.timeout > 0)) {
    return `${at}.timeout must be a positive number of seconds`
  }
  if ('guards' in g) {
    const list = g.guards
    const bad = Array.isArray(list) ? list.find(a => !(GUARD_ACTIONS as readonly unknown[]).includes(a)) : undefined
    if (!Array.isArray(list) || list.length === 0 || bad !== undefined) {
      return `${at}.guards must be a non-empty list of ${GUARD_ACTIONS.join(', ')}${bad !== undefined ? `; unknown '${String(bad)}'` : ''}`
    }
  }
  for (const k of kind.regex) if (regexError(g[k])) return `${at}.${k}: ${regexError(g[k])}`
  if (g.kind === 'file' && globError(g.glob as string)) return `${at}.glob: ${globError(g.glob as string)}`
  return null
}

/** Phase `deny` rules (D-9): `{tools, paths, except?}`, lists of names and globs. */
function denyError(d: unknown, at: string): string | null {
  if (!Array.isArray(d)) return `${at} must be a list of rules`
  for (const [i, r] of d.entries()) {
    const here = `${at}[${i}]`
    if (!isObj(r)) return `${here}: not an object`
    const extra = Object.keys(r).find(k => !['tools', 'paths', 'except'].includes(k))
    if (extra) return `${here}: unknown key '${extra}'`
    for (const k of ['tools', 'paths'] as const) {
      if (!isStrs(r[k]) || (r[k] as string[]).length === 0) return `${here}.${k} must be a non-empty list of strings`
    }
    if ('except' in r && !isStrs(r.except)) return `${here}.except must be a list of globs`
    const bad = [...(r.paths as string[]), ...((r.except as string[] | undefined) ?? [])].find(g => globError(g))
    if (bad !== undefined) return `${here}.${(r.paths as string[]).includes(bad) ? 'paths' : 'except'}: ${globError(bad)}`
  }
  return null
}

/** The review lenses (INV-1: the ids of meaningfy-code-review's Lenses table). */
export const LENSES = ['correctness', 'design', 'security']
const RISK_APPETITES = ['LARGE', 'VERY LARGE', 'HUGE']

/** D-4: how the retired ids map to the lenses; the one place the navigator says it. */
const LENS_MAP = 'L1→security, L2→correctness, L3/L4/L5 and their groups→design, ' +
  'L1+L2→correctness (plus security only on a named surface or risk), L2+L3→correctness+design'
const retiredLens = (v: unknown) => [v].flat(2).some(l => typeof l === 'string' && /^L[1-5]$/.test(l))
const retiredLensError = (at: string) => `${at} names a retired lens id (L1 to L5); use ${LENSES.join(', ')}: ${LENS_MAP}`

/** The lens groups of a `lenses` value (a flat list is one group), or null when a group is empty, a lens is outside
 *  `LENSES`, or a lens is named twice. */
function lensGroups(v: unknown): string[][] | null {
  const groups = isStrs(v) ? [v as string[]] : Array.isArray(v) && v.every(isStrs) ? (v as string[][]) : null
  if (!groups) return null
  const flat = groups.flat()
  return groups.some(g => g.length === 0) || flat.some(l => !LENSES.includes(l)) || new Set(flat).size !== flat.length ? null : groups
}
const lensGroupsError = (at: string) =>
  `${at} must be a list of lens groups: non-empty, each lens one of ${LENSES.join(', ')} and in one group only`

/** The review set of the change in view: its appetite's entry in the first workflow that has `reviews`. */
export const reviewOf = (s: NavState) => s.change?.appetite ? s.workflows.find(w => w.reviews)?.reviews?.[s.change.appetite] : undefined

const SMALL_STAGE_KEYS = ['max_added_lines', 'reviewers', 'lenses', 'exclude']
/** One folder name and its slash: no `./` or `../`, no leading dash or space, no control character. */
const TOP_FOLDER = /^(?!\.{1,2}\/)[^-\s/\x00-\x1f\x7f][^/\x00-\x1f\x7f]*\/$/

const aliasError = (r: Obj, at: string) =>
  Object.keys(r).length !== 1 || !isStr(r.same_as) ? `${at}: an alias is {"same_as": "<key>"} alone` : null

/** DEC-10, D-3: each `{same_as: k}` review entry becomes a copy of the full entry `k` of the same `reviews`. The target
 *  is looked up before any expansion, so an alias of an alias, a missing key and an alias with no target of its own
 *  (an override's `reviews` replaces the default's whole) are errors. */
export function expandReviews<W>(w: W): { workflow: W } | { error: string } {
  const reviews = isObj(w) ? w.reviews : undefined
  if (!isObj(reviews)) return { workflow: w }
  const out: Obj = {}
  for (const [k, r] of Object.entries(reviews)) {
    if (!isObj(r) || !('same_as' in r)) { out[k] = r; continue }
    const bad = aliasError(r, `reviews.${k}`)
    if (bad) return { error: bad }
    const t = Object.hasOwn(reviews, r.same_as as string) ? reviews[r.same_as as string] : undefined
    if (!isObj(t) || 'same_as' in t) return { error: `reviews.${k}: same_as '${String(r.same_as)}' must name a full entry` }
    out[k] = structuredClone(t)
  }
  return { workflow: { ...w, reviews: out } }
}

function reviewError(r: unknown, at: string): string | null {
  if (!isObj(r)) return `${at}: not an object`
  if ('same_as' in r) return aliasError(r, at) // an `extends` file's alias is expanded after the merge
  const fields = ['challenge', 'reviewers', 'risk_reviewers', 'lenses', 'epic_end', 'small_stage', 'ux', 'check', 'checker', 'tester']
  const extra = Object.keys(r).find(k => !fields.includes(k))
  if (extra) return `${at}: unknown key '${extra}'`
  if (!isStr(r.challenge) || !isStr(r.check)) return `${at}: needs 'challenge' and 'check' wording`
  if (!Number.isInteger(r.reviewers) || (r.reviewers as number) < 0) return `${at}.reviewers must be a whole number`
  if ('risk_reviewers' in r && !(Number.isInteger(r.risk_reviewers) && (r.risk_reviewers as number) >= 0)) {
    return `${at}.risk_reviewers must be a whole number`
  }
  if ('lenses' in r && retiredLens(r.lenses)) return retiredLensError(`${at}.lenses`)
  if ('epic_end' in r) {
    if (retiredLens(r.epic_end)) return retiredLensError(`${at}.epic_end`)
    if (!(Array.isArray(r.epic_end) && r.epic_end.length > 0 && r.epic_end.every(isStrs) && lensGroups(r.epic_end))) {
      return lensGroupsError(`${at}.epic_end`)
    }
  }
  if ('lenses' in r) {
    const groups = lensGroups(r.lenses)
    if (!groups) return lensGroupsError(`${at}.lenses`)
    if (groups.length !== r.reviewers) return `${at}.reviewers must equal the number of lens groups (${groups.length}); a flat list is one group`
  }
  if ('risk_reviewers' in r) {
    if ((r.risk_reviewers as number) < (r.reviewers as number) || r.risk_reviewers === 0) {
      return `${at}.risk_reviewers must not be below reviewers, nor 0`
    }
    if (!RISK_APPETITES.includes(at.replace('reviews.', ''))) return `${at}.risk_reviewers is for ${RISK_APPETITES.join(', ')} only`
  }
  if ('small_stage' in r) {
    const s = r.small_stage
    if (isObj(s) && retiredLens(s.lenses)) return retiredLensError(`${at}.small_stage.lenses`)
    // No reviewer is a valid small stage (D-3): `reviewers: 0` with `lenses: []`.
    const ok = isObj(s) && Object.keys(s).every(k => SMALL_STAGE_KEYS.includes(k)) && Number.isInteger(s.max_added_lines) && (s.max_added_lines as number) > 0 &&
      Number.isInteger(s.reviewers) && (s.reviewers as number) >= 0 && Array.isArray(s.lenses) && s.lenses.every(isStrs) &&
      (s.lenses.length === 0 || lensGroups(s.lenses) !== null) && s.lenses.length === s.reviewers
    if (!ok) return `${at}.small_stage must be {max_added_lines, reviewers (the number of groups, 0 for none), lenses: [[lens, ...], ...], exclude?}`
    if ('exclude' in s && !(Array.isArray(s.exclude) && s.exclude.every(e => typeof e === 'string' && TOP_FOLDER.test(e)))) {
      return `${at}.small_stage.exclude must be a list of top-level folders, each ending in '/' (like 'tests/')`
    }
  }
  if (typeof r.checker !== 'boolean') return `${at}.checker must be true or false`
  if (!(r.tester === null || isStr(r.tester))) return `${at}.tester must be its wording or null`
  const ux = r.ux
  if (!(ux === null || (isObj(ux) && isStr(ux.wording) && Number.isInteger(ux.extra_reviewers) && Object.keys(ux).length === 2))) {
    return `${at}.ux must be null or {wording, extra_reviewers}`
  }
  return null
}

function regexError(v: unknown): string | null {
  if (!isStr(v)) return 'must be a regular expression'
  try {
    new RegExp(v)
    return null
  } catch (e) {
    return `bad regular expression (${(e as Error).message})`
  }
}

/** Parse one file. The error names the file and its first problem. */
export function parseWorkflow(src: Source, origin: Origin): { workflow: Workflow } | { error: string } {
  let raw: unknown
  try {
    raw = JSON.parse(src.text)
  } catch (e) {
    return { error: `workflow file ${src.path}: not JSON (${(e as Error).message})` }
  }
  // A repository file with only a name overrides the default of that name: it extends it (design D-1).
  if (origin === 'repo' && isObj(raw) && Object.keys(raw).length === 1 && isStr(raw.name)) raw = { ...raw, extends: raw.name }
  const partial = isObj(raw) && 'extends' in raw
  let file = raw
  if (!partial) { // a file with `extends` expands after the merge (D-3)
    const x = expandReviews(raw)
    if ('error' in x) return { error: `workflow file ${src.path}: ${x.error}` }
    file = x.workflow
  }
  const error = workflowError(file, origin, partial)
  return error ? { error: `workflow file ${src.path}: ${error}` } : { workflow: file as Workflow }
}

export type Resolved = { workflows: Workflow[]; errors: string[]; mode: 'loose' | 'strict' }

/** Defaults, then repo files on top (design §4.3). A bad file is reported and skipped; its default stays.
 *  The mode is loose unless a valid repo file names strict (D-39); a repo file that is bad or cannot be read keeps it
 *  strict, and a bad file's text is never read. */
export function resolveWorkflows(defaults: Source[], repo: Source[]): Resolved {
  const errors: string[] = []
  const byName = new Map<string, Workflow>()
  for (const src of defaults) {
    const r = parseWorkflow(src, 'default')
    if ('error' in r) errors.push(r.error)
    else byName.set(r.workflow.name, { ...r.workflow, source: src.path })
  }
  const repoErrorsFloor = errors.length // an error after this point is a repository file's
  const modes: Workflow['mode'][] = []
  for (const src of repo) {
    const r = parseWorkflow(src, 'repo')
    if ('error' in r) {
      errors.push(r.error)
      continue
    }
    const { extends: base, ...own } = r.workflow
    let merged: Workflow = own
    if (base) {
      const from = byName.get(base)
      if (!from) {
        const nameOnly = base === own.name && Object.keys(own).length === 1
        errors.push(`workflow file ${src.path}: ${nameOnly ? `no default workflow named '${base}' to override` : `extends unknown workflow '${base}'`}`)
        continue
      }
      const { source: _, ...fields } = from
      merged = { ...fields, ...own } // shallow: `phases` and every other field wholesale
      const x = expandReviews(merged)
      if ('error' in x) {
        errors.push(`workflow file ${src.path}: ${x.error}`)
        continue
      }
      merged = x.workflow
      const error = workflowError(merged, 'repo')
      if (error) {
        errors.push(`workflow file ${src.path}: ${error}`)
        continue
      }
    }
    modes.push(merged.mode)
    byName.set(merged.name, { ...merged, source: src.path })
  }
  const unreadable = errors.length > repoErrorsFloor
  const mode: Resolved['mode'] = modes.includes('strict') || unreadable ? 'strict' : 'loose'
  return { workflows: [...byName.values()], errors, mode }
}

/** Every skill or agent name a workflow names, without a plugin prefix (TC-16). */
export function namesIn(w: Workflow): string[] {
  const acts = [w.activate, ...(w.variants ?? []).map(v => v.activate)]
  const names = [
    w.owner,
    ...acts.flatMap(a => [...(a.skills ?? []), ...(a.agents ?? [])]),
    ...w.phases.flatMap(p => [p.owner, ...p.expect.map(x => x.skill), ...(p.allow ?? []),
      ...(p.enter.skills ?? []), ...(p.enter.agents ?? [])]),
    ...Object.values(w.gates ?? {}).flatMap(g => (g.kind === 'skill' ? [g.skill] : [])),
    ...Object.values(w.roles ?? {}).flatMap(r => r?.agents ?? []),
    ...Object.entries(w.replaces ?? {}).flat(),
  ]
  return [...new Set(names.map(bare))]
}

/** `superpowers:test-driven-development` → `test-driven-development`. */
export const bare = (name: string) => name.slice(name.lastIndexOf(':') + 1)

// Commands are matched where a simple command starts, never inside a quoted string or a grep (DD-41). The shell
// normaliser reads the text (DD-21): wrappers (`sudo`, `time`, `bash -c`), assignments and git's global options are
// gone, a one-word quote is an argument as typed (`--base "develop"` is `--base develop`), any other quote is blanked.
/** Whether the matching text of one simple command matches a regex at its start (D-7). */
export const matchesText = (re: string, text: string) => new RegExp(`^(?:${re})`).test(text)
const anyCommand = (re: string, c: string) => { const r = new RegExp(`^(?:${re})`); return normalise(c).some(x => r.test(x.text)) }
/** Whether a command text holds a simple command that matches a regex of `activate.commands`, `match` or `before` (D-7). */
export const matchesCommand = (re: string, c: string) => anyCommand(re, c)
export const isCommit = (c: string) => anyCommand(String.raw`git commit(?=\s|$)`, c)
export const isArchive = (c: string) => anyCommand(String.raw`openspec archive(?=\s|$)`, c)
export const isShip = (c: string) => anyCommand(String.raw`(?:git push|gh pr create)(?=\s|$)`, c) || isArchive(c)
export const isPrMerge = (c: string) => anyCommand(String.raw`gh pr merge(?=\s|$)`, c)

/** A change id safe to put in a command line: never an option (DD-41). */
export const safeChangeId = (s: NavState) => (s.change && /^\w[\w.-]*$/.test(s.change.id) ? s.change.id : null)

/** The effective mode: the session's switch if set, else the repo's (DEC-5, DD-35). */
export const isStrict = (s: NavState) => (s.mode.session ?? s.mode.repo) === 'strict'

export function workflowOf(s: NavState): Workflow | undefined {
  return s.workflows.find(w => w.name === s.workflow)
}

/** A workflow's stage (DD-32); absent is building. */
export const stageOf = (w: Workflow) => w.stage ?? 'building'
/** The active workflow is a building one: its commit, ship and archive checks warn and never block (DD-32). */
export const isBuilding = (s: NavState) => { const w = workflowOf(s); return !!w && stageOf(w) === 'building' }

export function phasesOf(w: Workflow, variant: string | null): Phase[] {
  const v = w.variants?.find(v => v.name === variant)
  return v ? w.phases.filter(p => v.phases.includes(p.id)) : w.phases
}

/** The active workflow and the phase the session is in, if any. */
export function currentPhase(s: NavState): { w: Workflow; p: Phase } | undefined {
  const w = workflowOf(s)
  const p = w && phasesOf(w, s.variant).find(p => p.id === s.phase)
  return w && p ? { w, p } : undefined
}

/** `**` any folders, `*` and `?` within one name, `[..]` a class. Paths are repo-relative. */
export function globRegex(glob: string): RegExp {
  let re = ''
  for (let i = 0; i < glob.length; i++) {
    const c = glob[i]!
    if (glob.startsWith('**/', i)) { re += '(?:.*/)?'; i += 2 }
    else if (glob.startsWith('**', i)) { re += '.*'; i += 1 }
    else if (c === '*') re += '[^/]*'
    else if (c === '?') re += '[^/]'
    else if (c === '[' && glob.indexOf(']', i) > i) { const end = glob.indexOf(']', i); re += glob.slice(i, end + 1); i = end }
    else re += c.replace(/[.+^${}()|[\]\\]/g, '\\$&')
  }
  return new RegExp(`^${re}$`)
}

/** Whether a written path satisfies a file gate's glob. `{change}` is the followed change's id, as in a check gate's `run`
 *  (D-3): with no safe id it matches nothing. */
export function globMatches(glob: string, path: string, change: string | null): boolean {
  if (!glob.includes('{change}')) return globRegex(glob).test(path)
  return change !== null && /^\w[\w.-]*$/.test(change) && globRegex(glob.replaceAll('{change}', change)).test(path)
}

function globError(glob: string): string | null {
  try {
    globRegex(glob)
    return null
  } catch (e) {
    return `bad glob '${glob}' (${(e as Error).message})`
  }
}
