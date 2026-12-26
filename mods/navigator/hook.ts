// The hook adapter (design D-1, D-2, D-5, D-6, DD-5, DD-11, DD-35): `hook.mjs` calls `main(input)` for every event and prints
// what it returns. This file is the orchestration, event to steps to JSON; every file, git and process access is in
// `hook-io.ts` and every decision in `lib/`. `PreToolUse` follows design.md "Algorithm / approach": store, state by replay
// (cached), role rules, the guarded actions of the call with the facts each needs, then one `decideCall`.
// An error escapes to the launcher, which fails closed on guarded actions only (D-7).

import { randomUUID } from 'node:crypto'
import { homedir } from 'node:os'
import { join } from 'node:path'
import { blockOutput, cacheOf, callOutcome, contextOutput, denyOutput, ghViewArgs, inlineReading, mainTranscript, parseActs, parseInput, parsePrompt,
  parsePrView, parseWarnedRecord, reusableCache, subagentsDir, withContext, appendWarned, type HookInput, type HookOutput, type WarnedRecord } from './lib/adapter.ts'
import { ARCHIVE_DIR, acceptTarget, appendDeviation, deviationsPath, parseDeviations } from './lib/deviations.ts'
import { fillPlaceholders, readResult, resultDir, resultPath, type Reading } from './lib/gate-check.ts'
import { treeKey } from './tree-key.ts'
import { askRoleRules, consentAction, decideCall, gatesGuarding, needs, orcaTail, recognise, roleCall, type Action, type Call, type Facts,
  type RepoFacts, type RoleRule, type TreeSpec } from './lib/guard.ts'
import { callerUnranked, modelAboveCaller, overspawnNow } from './lib/lean.ts'
import { ROLE_RULES } from './lib/role-rules.ts'
import { phaseLimit } from './lib/limits.ts'
import { progressKey, progressReport, progressText } from './lib/progress.ts'
import { progressFacts } from './lib/view.ts'
import { subagentLoads, type Loaded } from './lib/process-drift.ts'
import { protect, reach, rootsOf, type Facts as ProtectFacts } from './lib/protect.ts'
import { changeSignal, workflowsSignal } from './lib/repo-reads.ts'
import { decideRoot, dirOf, rebranched, relativeTo } from './lib/root.ts'
import { EMPTY, askedId, reduce, type NavState, type Root, type Signal } from './lib/state.ts'
import { latestOf, stopReason, stoppingChecks, type Latest } from './lib/stop.ts'
import { personText, isWarned, reminder, type Decision } from './lib/strict.ts'
import { replay, type Act, type Carry, type Usage } from './lib/transcript.ts'
import { isStrict, safeChangeId } from './lib/workflow.ts'
import { appendAct, appendLine, claimSpawn, clearSpawns, gh, readSpawns, releaseSpawn, type SpawnEntry, gitIn, gitOut, globHolds, nodeFs, readFrom, readRoleInput, readSubagentSkills, readText, readThresholds, realPaths, remove, repoFacts, rootAt,
  runInline, statFile, storeOf, writeAtomic } from './hook-io.ts'

/** Seams for tests and for the stages that follow; production passes none. */
export type Options = {
  pluginRoot?: string
  /** The role rules asked of every call (DD-11); production passes none and `lib/role-rules.ts` `ROLE_RULES` are asked. */
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  roleRules?: readonly RoleRule<any>[]
  env?: Readonly<Record<string, string | undefined>>
  now?: () => number
}
type Ctx = { pluginRoot: string; rules: readonly RoleRule<unknown>[]; env: Readonly<Record<string, string | undefined>>; now: () => number }

const NONE: HookOutput = {}
const PLUGIN_ROOT = join(import.meta.dirname, '..', '..')

export async function main(raw: object, opts: Options = {}): Promise<HookOutput> {
  const input = parseInput(raw as Record<string, unknown>)
  const event = (raw as Record<string, unknown>)['hook_event_name']
  if ('error' in input) {
    if (event === 'PreToolUse') throw new Error(input.error)
    return NONE
  }
  const ctx: Ctx = { pluginRoot: opts.pluginRoot ?? PLUGIN_ROOT, rules: (opts.roleRules ?? ROLE_RULES) as readonly RoleRule<unknown>[], env: opts.env ?? process.env, now: opts.now ?? Date.now }
  if (input.event === 'PreToolUse') return preToolUse(input, ctx)
  if (input.event === 'PostToolUse' || input.event === 'PostToolUseFailure') return postToolUse(input, ctx)
  if (input.event === 'UserPromptSubmit') return withReminder(input, ctx, await userPromptSubmit(input, ctx))
  if (input.event === 'SessionStart') return withReminder(input, ctx, NONE)
  if (input.event === 'Stop') return stop(input, ctx)
  return NONE // SubagentStop is never blocked (D-10)
}

// ---------------------------------------------------------------- the state of the session (D-2)

type Session = { store: string; state: NavState; model: string; root: Root; mainPath: string; usage: Usage | null }

/** Store, main's transcript, cache, reads and replay: the state this call decides on. The cache is saved before any decision. */
async function sessionOf(input: HookInput, ctx: Ctx, callId: string, lenient = false): Promise<Session | null> {
  const cwd = input.cwd || process.cwd()
  const here = await rootAt(cwd)
  if (!here) return null // outside a repository nothing is active (D-2)
  const store = storeOf(here.common)
  // DD-3: where a missing transcript is normal (`lenient`) the state is only what the repository's reads give
  if (!input.transcriptPath && !lenient) throw new Error('the hook input has no transcript_path')
  const mainPath = input.transcriptPath ? mainTranscript(input.transcriptPath, input.sessionId) : ''
  const file = mainPath ? await statFile(mainPath) : null
  if (!file && !lenient) throw new Error(`the transcript ${mainPath} is missing`)

  const cachePath = join(store, 'sessions', `${input.sessionId}.json`)
  const cached = file ? await readText(cachePath) : null
  let parsed: unknown = null
  try { parsed = cached === null ? null : JSON.parse(cached) } catch { /* corrupt: a full replay */ }
  const carry: Carry | null = file ? reusableCache(parsed, file.inode, file.size) : null
  const prior = carry?.state ?? EMPTY
  const at = ctx.now()

  const root = await followedRoot(prior.root, here, input)
  const reads: Signal[] = []
  if (!prior.root || prior.root.path !== root.path || prior.root.branch !== root.branch) reads.push({ kind: 'RootFollowed', id: `root:${callId}`, root })
  const workflows = await workflowsSignal(nodeFs, { id: `workflows:${callId}`, root: root.path, pluginRoot: ctx.pluginRoot, at })
  reads.push(workflows, { kind: 'ThresholdsRead', id: `thresholds:${callId}`, raw: await readThresholds(ctx.pluginRoot) })
  const change = await changeSignal(nodeFs, { id: `change:${callId}`, root, lastChangeId: prior.lastChangeId,
    workflows: workflows.kind === 'WorkflowsRead' ? workflows.workflows : [], at })
  reads.push(change)
  if (change.kind === 'ChangeRead' && change.change) {
    const text = change.change.archived ? null : await readText(deviationsPath(root.path, change.change.id))
    reads.push({ kind: 'AcceptedRead', id: `accepted:${callId}`, keys: text === null ? [] : [...parseDeviations(text)] })
  }
  if (!file) return { store, state: reads.reduce(reduce, EMPTY), model: '', root, mainPath, usage: null }
  const acts = parseActs((await readText(join(store, 'acts', `${input.sessionId}.jsonl`))) ?? '')

  const bytes = await readFrom(mainPath, carry?.offset ?? 0)
  const next = replay(carry, bytes, { reads, acts })
  await writeAtomic(cachePath, JSON.stringify(cacheOf(file.inode, next))).catch(() => {}) // a speed-up only
  return { store, state: next.state, model: next.model, root, mainPath, usage: next.usage }
}

/** The followed root: the one carried, else this folder's; a lead's edit in another tree of the repository moves it (D-2), and the
 *  branch is the one now. A subagent's edit never moves it. */
async function followedRoot(carried: Root | null, here: Root, input: HookInput): Promise<Root> {
  let root = carried ?? here
  const file = typeof input.toolInput['file_path'] === 'string' ? input.toolInput['file_path'] : typeof input.toolInput['notebook_path'] === 'string' ? input.toolInput['notebook_path'] : null
  if (carried && file && !input.agentId && ['Edit', 'Write', 'NotebookEdit'].includes(input.tool)) {
    const to = decideRoot(carried, await rootAt(dirOf(file)))
    if (to) root = to
  }
  const branch = root.path === here.path ? here.branch : null
  return rebranched(root, branch === 'HEAD' ? null : branch) ?? root
}

// ---------------------------------------------------------------- PreToolUse

async function preToolUse(input: HookInput, ctx: Ctx): Promise<HookOutput> {
  const callId = input.toolUseId ?? `${input.tool}:${ctx.now()}`
  const session = await sessionOf(input, ctx, callId)
  if (!session) return NONE
  const { store } = session
  const s = session.state
  const call: Call = { tool: input.tool, input: input.toolInput }
  const orca = !!ctx.env['ORCA_CHAT_SCRATCH_DIR']
  // D-8 decides first, in strict mode with or without a workflow, then D-9, the active phase's limits. Neither is a gate, so
  // neither is softened to a warning (DD-32), and both answer through `answer`.
  const barred = isStrict(s) ? await protectedOrLimited(input, ctx, session) : null
  if (barred) return answer(input, ctx, session, barred, null, callId, orca)

  // DD-11: the role rules run with or without an active workflow; loose turns a deny into a warn (closes F-3)
  const asking = { ...roleCall(call, { agentId: input.agentId, agentType: input.agentType }), callerUnranked: callerUnranked(s, session.model || input.model || '') }
  const role = askRoleRules(ctx.rules, asking, await readRoleInput(ctx.pluginRoot, session.root.path), isStrict(s))

  const cwd = input.cwd || process.cwd()
  const actions: Action[] = await guardedActions(call, cwd)
  let facts = new Map<Action, Facts>()
  let evaluated = s
  if (input.tool === 'Bash') { const consent = consentAction(call); if (consent) actions.push(consent) }
  const spawning = actions.some(a => a.kind === 'spawn')
  if (spawning) {
    // The call may not be in the transcript yet (DD-2), nor the calls of its parallel batch: the turn's ledger holds the spawns
    // the hook let through, and each is told by its tool_use id, so the one the transcript holds too counts once (DD-42).
    const own: SpawnEntry = { toolUseId: callId, type: String(input.toolInput['subagent_type'] ?? ''),
      description: String(input.toolInput['description'] ?? ''), ...(input.agentId ? { agentId: input.agentId } : {}) }
    await claimSpawn(store, input.sessionId, own)
    for (const e of [...await readSpawns(store, input.sessionId), own]) {
      evaluated = reduce(evaluated, { kind: 'SpawnAsked', id: askedId(e.toolUseId), type: e.type, description: e.description, ...(e.agentId ? { agentId: e.agentId } : {}) })
    }
  }
  if (actions.length) facts = await gatherFacts(ctx, store, evaluated, session, actions, input)

  const decision: Decision = actions.length ? decideCall(evaluated, actions, a => facts.get(a)!, { orca, slash: false }) : { allow: true }
  const out = await answer(input, ctx, session, decision, role.verdict === 'allow' && !role.notes.length ? null : role, callId, orca)
  if (spawning && (out['hookSpecificOutput'] as { permissionDecision?: string } | undefined)?.permissionDecision === 'deny') await releaseSpawn(store, input.sessionId, callId) // a refused spawn does not count
  return out
}

/** The guarded actions of a call (ship, merge, publish, archive, spawn, commit), with the git facts of the folders each names. */
async function guardedActions(call: Call, cwd: string): Promise<Action[]> {
  const guarded = needs(call, cwd)
  if (!guarded.guarded) return []
  const repos = new Map(await Promise.all(guarded.folders.map(async (f): Promise<[string, RepoFacts | null]> => [f, await repoFacts(f)])))
  const repoOf = (folder: string) => { if (!repos.has(folder)) throw new Error(`the folder ${folder} was not read`); return repos.get(folder)! }
  return recognise(call, cwd, repoOf)
}

/** D-8: the denial of a call that writes a protected path, runs the hook or sends a navigator verb to a session; else D-9: the
 *  denial of the active phase's limits; else null. The symlinks of the paths it reaches are resolved here, the only I/O;
 *  `lib/protect.ts` and `lib/limits.ts` judge. */
async function protectedOrLimited(input: HookInput, ctx: Ctx, session: Session): Promise<Decision | null> {
  const facts: ProtectFacts = { cwd: input.cwd || process.cwd(), home: ctx.env['HOME'] || homedir(), store: session.store, pluginRoot: ctx.pluginRoot, repoRoot: session.root.path }
  const reached = reach({ tool: input.tool, input: input.toolInput }, facts) // one reading of the call serves D-8 and D-9
  if (!reached.refuse && !reached.paths.length && !reached.relative.length) return null
  const tail = ctx.env['ORCA_CHAT_SCRATCH_DIR'] ? orcaTail : ''
  const denied = protect(reached, facts, await realPaths([...reached.paths, ...rootsOf(facts)]))
  if (denied) return { deny: denied.deny + tail, person: personText([]) }
  const limited = phaseLimit(session.state, { tool: input.tool, paths: reached.paths }, session.root.path)
  return limited ? { deny: limited + tail, person: personText([]) } : null
}

async function answer(input: HookInput, ctx: Ctx, session: Session, d: Decision, role: ReturnType<typeof askRoleRules> | null, callId: string, orca: boolean): Promise<HookOutput> {
  const { store } = session
  const denyRole = role?.verdict === 'deny'
  const roleTexts = role ? [...role.warn, ...role.notes] : [] // D-1: the model surely sees a deny reason, so these ride in it
  if ('deny' in d || denyRole) {
    const reasons = [...('deny' in d ? [d.deny] : []), ...(denyRole ? [role!.deny.join('\n') + (orca && !('deny' in d) ? orcaTail : '')] : []), ...roleTexts]
    const reason = reasons.join('\n')
    const person = 'deny' in d && d.person ? d.person : denyRole ? personText([]) : ''
    // the session's last denial, for `/navigator` to print its accept line where the person sees no systemMessage (DD-5; read by 3.9)
    await writeAtomic(join(store, 'denials', `${input.sessionId}.json`), JSON.stringify({ at: ctx.now(), toolUseId: input.toolUseId, tool: input.tool,
      ...(input.agentId ? { agentId: input.agentId } : {}), reason, person })).catch(() => {})
    return denyOutput(reason, person)
  }
  const notes: string[] = roleTexts.length ? [roleTexts.join('\n')] : []
  if (isWarned(d)) {
    // DD-35: the call runs; its keys are written only if it ran and did not fail, so PostToolUse does it
    const target = acceptTarget(session.state)
    const record: WarnedRecord = { keys: d.keys, warn: d.warn, path: target.kind === 'file' ? target.path : null,
      refusal: target.kind === 'archived' ? target.refusal : target.kind === 'session' ? 'no change is followed, so there is no deviations.md' : null }
    if (!input.toolUseId) notes.push(`${d.warn}\nNot recorded: the call has no id to keep the warning under.`)
    else {
      try { await writeAtomic(join(store, 'warned', `${input.toolUseId}.json`), JSON.stringify(record)) } // a warning never becomes a denial (DD-32)
      catch (e) { notes.push(`${d.warn}\nNot recorded: the store could not be written (${(e as Error).message}).`) }
    }
  }
  return notes.length ? contextOutput('PreToolUse', notes.join('\n')) : NONE
}

// ---------------------------------------------------------------- the facts of each action (D-3, D-5, DD-15)

async function gatherFacts(ctx: Ctx, store: string, s: NavState, session: Session, actions: Action[], input: HookInput): Promise<Map<Action, Facts>> {
  const out = new Map<Action, Facts>()
  const base = (): Facts => ({ tree: { why: 'no tree was read for it' }, gates: {}, files: {}, subagentSkills: [], pluginRoot: ctx.pluginRoot })
  let loaded: Promise<Loaded[]> | null = null
  const subagentLoaded = () => (loaded ??= readSubagentSkills(subagentsDir(session.mainPath)).then(f => [...subagentLoads(s), ...f]))
  await Promise.all(actions.map(async action => {
    const f = base()
    out.set(action, f)
    if (action.kind === 'spawn') {
      f.spawn = { overspawn: overspawnNow(s), above: modelAboveCaller(s, action.model, session.model || input.model || '') }
    } else if (action.kind === 'commit') {
      f.subagentSkills = await subagentLoaded()
    } else if (action.kind !== 'consent') {
      const { tree, pr } = await treeOf(action.tree)
      f.tree = tree
      const key = 'key' in tree ? tree.key : null
      const change = safeChangeId(s)
      const repoRoot = (await repoFacts(action.folder))?.root ?? session.root.path
      const common = (await repoFacts(action.folder))?.common
      const results = common ? storeOf(common) : store
      await Promise.all(gatesGuarding(s, action.kind as 'ship' | 'merge' | 'publish' | 'archive').map(async ({ id, gate, w }) => {
        if (gate.kind === 'file') {
          const glob = fillPlaceholders(gate.glob, { change })
          f.files[id] = 'text' in glob ? await globHolds(repoRoot, glob.text) : false
        } else if (gate.inline) {
          if (!key) return // no tree, no judgement: the denial says why
          const run = fillPlaceholders(gate.run, { change, pr: action.pr ?? pr })
          f.gates[id] = 'text' in run ? inlineReading(await runInline(repoRoot, run.text)) : { state: 'open', detail: run.reason }
        } else if (key) {
          const path = resultPath(results, w.name, id, key)
          f.gates[id] = readResult(path ? await readText(path) : null, key, gate.run)
        }
      }))
    }
  }))
  return out
}

type Tree = Facts['tree']
const FETCH = 'run `git fetch`'

/** The key of the tree an action acts on, or why there is none (D-3, T-1); the pull request's number comes along. */
async function treeOf(spec: TreeSpec): Promise<{ tree: Tree; pr: number | null }> {
  if (spec.kind === 'none') return { tree: { why: 'the action has no tree' }, pr: null }
  if (spec.kind === 'unknown') return { tree: { why: spec.why }, pr: null }
  const git = gitIn(spec.folder)
  if (spec.kind === 'ref') {
    for (const ref of spec.refs) {
      try { return { tree: { key: await treeKey(git, { commit: ref }) }, pr: null } } catch { /* the next candidate */ }
    }
    return { tree: { why: `${spec.refs[0] ?? 'the ref'} is not in this repository; ${FETCH}` }, pr: null }
  }
  const args = ghViewArgs(spec.pr, spec.branch)
  if (!args) return { tree: { why: 'the pull request is named like an option' }, pr: null }
  const viewed = await gh(spec.folder, args)
  if (!viewed.ok) return { tree: { why: `gh could not read the pull request (${viewed.why})` }, pr: spec.pr }
  const head = parsePrView(viewed.out)
  if (!head) return { tree: { why: 'gh gave no head commit for the pull request' }, pr: spec.pr }
  const pr = spec.pr ?? head.number
  try { return { tree: { key: await treeKey(git, { commit: head.oid }) }, pr } } catch {
    return { tree: { why: `the head commit ${head.oid.slice(0, 12)} of the pull request is not in this repository; ${FETCH}` }, pr }
  }
}

// ---------------------------------------------------------------- UserPromptSubmit (D-4, DD-3, DD-6, DD-7)

/** Each prompt is appended to the acts log (a notice that starts with `<` is not), and its verb, if any, after it. The prompt is
 *  never blocked; a verb adds a line for the model and the person. A write that fails records nothing and says why. */
async function userPromptSubmit(input: HookInput, ctx: Ctx): Promise<HookOutput> {
  const here = await rootAt(input.cwd || process.cwd())
  if (!here) return NONE // outside a repository nothing is active (D-2)
  const p = parsePrompt(input.prompt)
  if (p.kind === 'skip') return NONE
  const at = ctx.now()
  const nonce = randomUUID().slice(0, 8)
  const append = (signal: Act['signal']) => appendAct(storeOf(here.common), input.sessionId, at, signal)
  const say = (text: string) => contextOutput('UserPromptSubmit', text)
  try {
    await append({ kind: 'UserPrompted', id: `prompt:${at}:${nonce}`, at, ...(p.kind === 'plain' && p.declined ? { declined: true as const } : {}) })
  } catch (e) {
    return { systemMessage: `Navigator: the prompt was not logged: ${(e as Error).message}` }
  }
  if (p.kind === 'mode') {
    try { await append({ kind: 'SetMode', id: `mode:${at}:${nonce}`, mode: p.mode }) } catch (e) { return say(`Navigator: the mode was not changed: ${(e as Error).message}`) }
    return say(`Navigator: this session is now ${p.mode}.`)
  }
  if (p.kind === 'badAccept') return say('Usage: navigator: accept <warning key> "<reason>"')
  if (p.kind === 'plain' && ARCHIVE_PROMPT.test(input.prompt)) return archivePrompt(input, ctx, nonce)
  if (p.kind !== 'accept') return NONE
  const session = await sessionOf(input, ctx, `prompt:${nonce}`, true)
  const target = acceptTarget(session?.state ?? EMPTY)
  if (target.kind === 'archived') return say(target.refusal)
  try {
    if (target.kind === 'file') {
      const next = appendDeviation(await readText(target.path), p.key, p.reason, new Date(at).toISOString().slice(0, 10))
      if (next !== null) await writeAtomic(target.path, next) // a key already there writes nothing (TC-20)
    }
    await append({ kind: 'Accepted', id: `accept:${at}:${p.key}`, keys: [p.key] })
  } catch (e) {
    return say(`Navigator: ${p.key} not accepted: ${(e as Error).message}`)
  }
  return say(`Navigator: ${p.key} accepted${target.kind === 'file' ? ` in ${relativeTo(session?.state.root?.path ?? null, target.path)}` : ' for this session'}.`)
}

const ARCHIVE_PROMPT = /^\s*\/(?:openspec-archive-change|opsx:archive)(?:\s|$)/

/** DD-36: a person's own `/openspec-archive-change` (or the older `/opsx:archive`, D-30) is judged as the model's `Skill` call for it would be. A warning or a refusal is said to
 *  the model (context) and to the person (message); the prompt itself is never blocked, and nothing is recorded here: the model's
 *  call goes through `PreToolUse`, which records. */
async function archivePrompt(input: HookInput, ctx: Ctx, nonce: string): Promise<HookOutput> {
  const session = await sessionOf(input, ctx, `prompt:${nonce}`, true) // DD-3: a first prompt may come before the transcript
  if (!session) return NONE
  const call: Call = { tool: 'Skill', input: { skill: 'openspec-archive-change' } }
  const actions = await guardedActions(call, input.cwd || process.cwd())
  if (!actions.length) return NONE
  const facts = await gatherFacts(ctx, session.store, session.state, session, actions, input)
  const d = decideCall(session.state, actions, a => facts.get(a)!, { orca: !!ctx.env['ORCA_CHAT_SCRATCH_DIR'], slash: false })
  if ('deny' in d) return { hookSpecificOutput: { hookEventName: 'UserPromptSubmit', additionalContext: d.deny }, systemMessage: d.person ? `${d.deny}\n${d.person}` : d.deny }
  return isWarned(d) ? contextOutput('UserPromptSubmit', d.warn) : NONE
}

// ---------------------------------------------------------------- the phase reminder (D-14)

/** `out` plus the phase reminder as context for the model, on `SessionStart` and on a prompt that is not a notice: the current
 *  phase's data and the runner command of each stored check gate. No workflow, loose mode or no repository: `out` as it is. */
async function withReminder(input: HookInput, ctx: Ctx, out: HookOutput): Promise<HookOutput> {
  const event = input.event === 'SessionStart' ? 'SessionStart' : 'UserPromptSubmit'
  if (event === 'UserPromptSubmit' && parsePrompt(input.prompt).kind === 'skip') return out
  const session = await sessionOf(input, ctx, `reminder:${ctx.now()}`, true) // DD-3: a first event may come before the transcript
  const text = session ? reminder(session.state, ctx.pluginRoot) : null
  return text ? withContext(out, event, text) : out
}

// ---------------------------------------------------------------- PostToolUse

/** The recorded warning of the call (DD-35), then the progress report (D-12) after it. */
async function postToolUse(input: HookInput, ctx: Ctx): Promise<HookOutput> {
  const here = await rootAt(input.cwd || process.cwd())
  if (!here) return NONE
  const out = input.toolUseId ? await recordWarned(input, ctx, here.common) : NONE
  return withProgress(input, ctx, out)
}

/** D-12: when the phase, a gate outcome or the stage differs from the last report of this session, `out` plus the report as context
 *  for the model. The lead's calls only; no workflow, no report. The last key is a file of its own beside the session cache, so a
 *  cache loss reports once more. A read or write that fails never fails the call. */
async function withProgress(input: HookInput, ctx: Ctx, out: HookOutput): Promise<HookOutput> {
  if (input.agentId) return out
  const session = await sessionOf(input, ctx, `post:${input.toolUseId ?? ctx.now()}`, true) // DD-3: a first call may come before the transcript; the id differs from PreToolUse's, whose reads are older
  const facts = session ? progressFacts(session.state) : null
  const report = session && facts && progressReport(session.state, facts)
  if (!session || !facts || !report) return out
  const key = progressKey(report)
  const path = join(session.store, 'progress', `${input.sessionId}.json`)
  if ((await readText(path).catch(() => null)) === key) return out
  await writeAtomic(path, key).catch(() => {})
  return withContext(out, 'PostToolUse', progressText(report, facts.line, !!ctx.env['ORCA_CHAT_SCRATCH_DIR']))
}

/** DD-35: the warning of a call that was allowed with one is recorded now, if the call ran and did not fail, and shown to the model
 *  and the person. A key that could not be written says so. */
async function recordWarned(input: HookInput, ctx: Ctx, common: string): Promise<HookOutput> {
  const path = join(storeOf(common), 'warned', `${input.toolUseId}.json`)
  const text = await readText(path)
  if (text === null) return NONE
  await remove(path)
  const record = parseWarnedRecord(text)
  if (!record) return NONE
  const outcome = callOutcome(input.event, input.response)
  if (outcome === 'failed') return NONE // an errored call records no deviation (nit 1 of the #474 review)
  let missed = outcome === 'background' ? 'the command runs in the background and may still fail' : record.refusal
  if (!missed && record.path) {
    try {
      const old = await readText(record.path)
      const date = new Date(ctx.now()).toISOString().slice(0, 10)
      const next = appendWarned(old, record.keys, date)
      if (next !== null) await writeAtomic(record.path, next)
    } catch (e) {
      missed = (e as Error).message
    }
  }
  return contextOutput('PostToolUse', missed ? `${record.warn}\nNot recorded: ${missed}. Record it by hand in deviations.md.` : record.warn)
}

// ---------------------------------------------------------------- Stop (D-10)

/** The lead's turn end, held once when a check of the current phase failed since the person's last prompt. A subagent, a hook that
 *  already held the turn, loose mode and no failure all end it. Reads only the gates' result files; `lib/stop.ts` judges.
 *  A lead's turn that ends is logged as `TurnEnded` (D-14); a held one is not, its retry is. */
async function stop(input: HookInput, ctx: Ctx): Promise<HookOutput> {
  if (input.agentId) return NONE
  const session = await sessionOf(input, ctx, `stop:${ctx.now()}`, true) // DD-3: no transcript is no state, so the stop is allowed
  if (!session) return NONE
  const held = input.stopHookActive ? null : await heldReason(session)
  if (held) return blockOutput(held)
  await logTurnEnd(input, ctx, session)
  return NONE
}

/** The reason a failed check of the phase holds the stop, or null. */
async function heldReason(session: Session): Promise<string | null> {
  const checks = stoppingChecks(session.state)
  if (!checks?.ids.length) return null
  const latest: Record<string, Latest | null> = {}
  await Promise.all(checks.ids.map(async id => {
    const dir = resultDir(session.store, checks.workflow, id)
    const names = dir ? (await nodeFs.list(dir).catch(() => [])).filter(e => e.kind === 'file' && e.name.endsWith('.json')).map(e => `${dir}/${e.name}`) : []
    latest[id] = latestOf(await Promise.all(names.map(readText)))
  }))
  return stopReason(session.state, latest)
}

/** The lead's turn is over: one `TurnEnded` in the acts log, so a replay after a cache loss applies it (D-14). The figures are
 *  the transcript's last usage (its tokens; the hook knows no window, so no percent) and one `git status --porcelain`. The
 *  reminders it raises reach the model at the next prompt. A write that fails is a missed reset, never a failed stop. */
async function logTurnEnd(input: HookInput, ctx: Ctx, session: Session): Promise<void> {
  const at = ctx.now()
  const status = await gitOut(session.root.path, ['status', '--porcelain'])
  const u = session.usage
  const turnId = `stop:${at}:${randomUUID().slice(0, 8)}`
  const signal = { kind: 'TurnEnded' as const, id: `turn:${turnId}`, turnId, contextPercent: 0, cleanTree: status === '', at,
    ...(u ? { contextTokens: u.input_tokens + u.output_tokens + u.cache_read_input_tokens + u.cache_creation_input_tokens } : {}) }
  await appendLine(join(session.store, 'acts', `${input.sessionId}.jsonl`), JSON.stringify({ at, signal })).catch(() => {})
  await clearSpawns(session.store, input.sessionId) // the turn's spawns end with it (DD-42)
}

export { ARCHIVE_DIR }
