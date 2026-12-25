// The I/O half of register.tsx (split at its size limit, DD-41): reading files, git and the
// engine, and sending signals. No decisions: those are in lib/.
import { atom, read, update } from 'claude-code'
import type { EngineInterface } from 'claude-code'

import { actLine, actsPath, denialPath, denialReport, storeOf } from './lib/adapter.ts'
import type { Act } from './lib/transcript.ts'
import { validatePlan } from './lib/actions.ts'
import { acceptTarget, appendDeviation, archiveCheck, archivedRefusal, parseDeviations } from './lib/deviations.ts'
import { contextTokens } from './lib/hygiene.ts'
import { PR_TIMEOUT_MS, prSignal, prViewArgs, shouldAskGh, type PrOutcome } from './lib/pr.ts'
import { reviewOf } from './lib/dispatch.ts'
import { parseDiffAdded, parseStatus, planDrift, smallAddedOf } from './lib/plan-drift.ts'
import { changeSignal, workflowsSignal, type FsPort } from './lib/repo-reads.ts'
import { decideFallback, decideRoot, dirOf, editRoot, needsRoot, parseRevParse, rebranched, relativeTo, startRoot,
  type Tree } from './lib/root.ts'
import { EMPTY, reduce, revive, type NavState, type Root, type Signal } from './lib/state.ts'
import { isPrMerge } from './lib/workflow.ts'

export const nav = atom({ plugin: 'meaningfy-navigator', key: 'state' } as const, EMPTY)
export const SESSION_MOVES = ['clear', 'resume', 'branch']

export async function send($: EngineInterface, signal: Signal) {
  await update($, nav, s => reduce(revive(s), signal))
}

/** The hook's store of this session's repository (D-2), or null outside one. */
async function storeFor($: EngineInterface): Promise<string | null> {
  const here = await rootOf($, await $.session.root())
  return here ? storeOf(here.common) : null
}

/** One line added to the acts log: the engine's `$.fs` has no append, so the file is read and written whole. */
async function appendAct($: EngineInterface, store: string, sessionId: string, at: number, signal: Act['signal']) {
  const path = actsPath(store, sessionId)
  const old = (await $.fs.exists(path)) ? await $.fs.read(path) : ''
  await $.fs.write(path, `${old}${actLine(at, signal)}\n`)
}

/** The session's last denial as `hook.ts` kept it; null when there is none. */
async function readDenial($: EngineInterface, store: string, sessionId: string): Promise<string | null> {
  const path = denialPath(store, sessionId)
  return (await $.fs.exists(path)) ? $.fs.read(path) : null
}

/** An act in the acts log, the same line `hook.ts` writes for the typed verb (DD-6). A log that cannot be written is said, not hidden. */
async function logAct($: EngineInterface, at: number, signal: Act['signal']): Promise<string | null> {
  try {
    const store = await storeFor($)
    if (store) await appendAct($, store, await $.session.id(), at, signal)
    return null
  } catch (err) {
    return (err as Error).message
  }
}

/** `/navigator mode loose|strict`: the atom now, the acts log as the hook writes it, so a replay agrees (DD-6). */
export async function setMode($: EngineInterface, mode: 'loose' | 'strict'): Promise<string> {
  const at = await $.clock.now()
  const id = `mode:${at}`
  const failed = await logAct($, at, { kind: 'SetMode', id, mode })
  await send($, { kind: 'SetMode', id, mode })
  return `Navigator: ${mode} for this session; the next session follows the repo again.${failed ? ` Not logged: ${failed}.` : ''}`
}

/** `/navigator` with no verb (DD-5): the session's last denial, with the lines that let the person go on. */
export async function lastDenial($: EngineInterface): Promise<string> {
  const store = await storeFor($)
  return denialReport(store ? await readDenial($, store, await $.session.id()) : null)
}

// A cache of git facts per directory, not state (D-2): only where the tree is and its repository, never the
// branch, which moves (D-21.1). A failure is not cached: the directory may appear later.
const trees = new Map<string, Tree>()

/** The working tree `dir` belongs to, or null outside a repository (D-2). */
async function treeOf($: EngineInterface, dir: string): Promise<Tree | null> {
  const hit = trees.get(dir)
  if (hit) return hit
  const out = await git($, dir, ['rev-parse', '--show-toplevel', '--git-common-dir', '--abbrev-ref', 'HEAD'])
  const root = out === null ? null : parseRevParse(out, dir)
  if (!root) return null
  const tree = { path: root.path, common: root.common }
  trees.set(dir, tree)
  return tree
}

/** The branch checked out in a working tree, read now. */
async function branchOf($: EngineInterface, path: string): Promise<string | null> {
  return (await git($, path, ['rev-parse', '--abbrev-ref', 'HEAD']))?.trim() || null
}

/** The working tree `dir` belongs to, with its branch as it is now; null outside a repository. */
export async function rootOf($: EngineInterface, dir: string): Promise<Root | null> {
  const tree = await treeOf($, dir)
  const branch = tree && (await branchOf($, tree.path))
  return tree && branch ? { ...tree, branch } : null
}

// The branch and change last asked about: a turn end asks again only when either moved (D-26).
let lastAsked = ''

/** Is the followed branch's pull request merged (D-5)? Asks `gh` only when it can matter (D-25), after the
 *  change is read, then waits up to PR_TIMEOUT_MS; a failure or timeout says nothing. `force`: start, a merge. */
export async function checkPr($: EngineInterface, id: string, force: boolean) {
  const s = await state($)
  if (!s.root || !shouldAskGh(s)) return
  const branch = s.root.branch
  const key = `${s.root.path}\n${branch}\n${s.change?.id}`
  if (!force && key === lastAsked) return
  lastAsked = key
  let outcome: PrOutcome = null
  try {
    const r = await $.process.run(prViewArgs(branch), { cwd: s.root.path, timeoutMs: PR_TIMEOUT_MS })
    outcome = { exitCode: r.exitCode, stdout: r.stdout }
  } catch {
    // gh missing, offline or timed out: silent
  }
  const signal = prSignal(branch, outcome)
  if (signal) await send($, { ...signal, id: `pr:${id}` })
}

/** The lead follows `root`: its workflows are re-read from there (a worktree's own docs/navigator applies). */
async function followRoot($: EngineInterface, id: string, root: Root) {
  await send($, { kind: 'RootFollowed', id: `root:${id}`, root })
  await send($, await readWorkflowsSignal($, `workflows:${id}`))
}

/** A lead edit in another working tree of the same repository moves the root, before the edit is counted. */
export async function followEdit($: EngineInterface, toolUseId: string, file: string) {
  const to = decideRoot((await state($)).root, await treeOf($, dirOf(file)))
  const root = to && (await rootOf($, to.path))
  if (root) await followRoot($, toolUseId, root)
}

/** A subagent's root: its own `cwd()` read in its first call; the lead's is `session.root()`, never this (D-16). */
export async function rootSubagent($: EngineInterface, agentId: string) {
  if (!needsRoot(await state($), agentId)) return
  const root = await rootOf($, await $.session.cwd())
  if (root) await send($, { kind: 'AgentRooted', id: `rooted:${agentId}`, agentId, root: root.path })
}

/** At a main turn end a followed root that is gone falls back to the start root; one that is there has its
 *  branch re-read, the one source of the branch the change read uses (D-21.1). */
export async function ensureRoot($: EngineInterface, turnId: string) {
  const { root } = await state($)
  if (!root) return
  if (await $.fs.exists(root.path)) {
    const moved = rebranched(root, await branchOf($, root.path))
    if (moved) await send($, { kind: 'RootFollowed', id: `branch:${turnId}`, root: moved })
    return
  }
  const to = decideFallback(root, false, await rootOf($, await $.session.root()))
  if (to) await followRoot($, `fallback:${turnId}`, to)
}

/** The fields of a `tool.call` event the helpers below read; the engine's union satisfies it. */
type ToolCall = { tool: string; tool_use_id: string; agentId?: string; skill?: string; command?: string;
  run_in_background?: boolean; file_path?: string; notebook_path?: string }

/** A `Skill` call is in flight until `run` settles, however it ends: its `skill.prompt` belongs to the caller (D-4, D-21.4). */
export async function trackSkillCall<R>($: EngineInterface, e: ToolCall, run: () => Promise<R>): Promise<R> {
  if (e.tool !== 'Skill') return run()
  await send($, { kind: 'SkillCallStarted', id: `skillcall:${e.tool_use_id}`, toolUseId: e.tool_use_id, name: e.skill ?? '',
    agentId: e.agentId ?? null, at: await $.clock.now() })
  try {
    return await run()
  } finally {
    await send($, { kind: 'SkillCallEnded', id: `skillend:${e.tool_use_id}`, toolUseId: e.tool_use_id })
  }
}

/** A finished call feeds the gates: a subagent's call counts for PD-6; a command runs through them; an edit is a touched path. */
export async function recordCall($: EngineInterface, e: ToolCall, isError: boolean) {
  const at = await $.clock.now()
  const agent = e.agentId ? { agentId: e.agentId } : {}
  // Every tool call of a subagent counts for PD-6, whatever the tool (DD-41).
  if (e.agentId) await send($, { kind: 'AgentCalled', id: `call:${e.tool_use_id}`, agentId: e.agentId })
  // Any tool but Skill is the agent's use of the skills it loaded (D-9).
  if (e.tool !== 'Skill') await send($, { kind: 'ToolUsed', id: `used:${e.tool_use_id}`, ...agent })
  // A background call has not run yet when it returns: it passes no gate (DD-38).
  if (e.tool === 'Bash' && !e.run_in_background) {
    await send($, { kind: 'ToolRan', id: `tool:${e.tool_use_id}`, command: e.command ?? '', ok: !isError, at, ...agent })
    // `--auto` exits ok without merging: the check then answers OPEN and adds nothing (D-5).
    if (!isError && isPrMerge(e.command ?? '')) await checkPr($, `merge:${e.tool_use_id}`, true)
  } else if (e.tool === 'Edit' || e.tool === 'Write' || e.tool === 'NotebookEdit') {
    await recordEdit($, e, e.tool === 'NotebookEdit' ? e.notebook_path : e.file_path, at)
  }
}

/** The lead's edit may move its root first, so it counts against the new one (D-2); a subagent's never does. */
async function recordEdit($: EngineInterface, e: ToolCall, file: string | undefined, at: number) {
  if (!file) return
  if (!e.agentId) await followEdit($, e.tool_use_id, file)
  await send($, { kind: 'FileTouched', id: `tool:${e.tool_use_id}`, path: await touchedPath($, file, e.agentId), at })
}

/** The path a tool call touched, relative to its own agent's root (the lead's, or the subagent's). */
export async function touchedPath($: EngineInterface, file: string, agentId: string | undefined): Promise<string> {
  return relativeTo(editRoot(await state($), agentId), file)
}

// The file reads are written once, in lib/repo-reads.ts, over a port. The engine lets `$.fs` only be called, never passed
// as a value, so each reader builds the port from three calls (DD-30 F-6).
// Defaults ship in the bundle's data/ (from the host skills); a repo's own files override (design §4.3).
export async function readWorkflowsSignal($: EngineInterface, id: string): Promise<Signal> {
  const fs: FsPort = { exists: p => $.fs.exists(p), list: d => $.fs.list(d), read: p => $.fs.read(p) }
  return workflowsSignal(fs, { id, root: (await state($)).root?.path ?? null, pluginRoot: $.plugin.root, at: await $.clock.now() })
}

export async function readChangeSignal($: EngineInterface, id: string): Promise<Signal> {
  const s = await state($)
  const fs: FsPort = { exists: p => $.fs.exists(p), list: d => $.fs.list(d), read: p => $.fs.read(p) }
  return changeSignal(fs, { id, root: s.root, lastChangeId: s.lastChangeId, workflows: s.workflows, at: await $.clock.now() })
}

export async function state($: EngineInterface): Promise<NavState> {
  return revive(await read($, nav))
}

/** The guardrails thresholds, unparsed: lib/hygiene.ts reports a missing or bad file (TC-19). */
export async function readThresholdsSignal($: EngineInterface, id: string): Promise<Signal> {
  try {
    return { kind: 'ThresholdsRead', id, raw: JSON.parse(await $.fs.read(`${$.plugin.root}/data/session-thresholds.json`)) }
  } catch {
    return { kind: 'ThresholdsRead', id, raw: null }
  }
}

export async function readAcceptedSignal($: EngineInterface, id: string): Promise<Signal | null> {
  const target = acceptTarget(await state($))
  if (target.kind === 'session') return null // outside a change, accepted keys live in the session only
  // A change with no deviations.md (or an archived one) has none: a switch drops the old change's keys (DD-41).
  if (target.kind === 'archived' || !(await $.fs.exists(target.path))) return { kind: 'AcceptedRead', id, keys: [] }
  return { kind: 'AcceptedRead', id, keys: [...parseDeviations(await $.fs.read(target.path))] }
}

export async function git($: EngineInterface, root: string, args: string[]): Promise<string | null> {
  const r = await $.process.run(['git', ...args], { cwd: root })
  return r.exitCode === 0 ? r.stdout : null
}

// Plan drift reads the branch's diff against its base once per main turn (design §6.4).
export async function readPlanSignal($: EngineInterface, id: string): Promise<Signal | null> {
  const s = await state($)
  if (!s.change || !s.root) return null
  // An archived change has no PLAN folder left to drift from.
  if (s.change.archived) return { kind: 'PlanRead', id, warnings: [], truncated: false, added: 0, smallAdded: 0 }
  const root = s.root.path
  let base = 'HEAD'
  let baseFound = false
  for (const ref of ['origin/develop', 'origin/main', 'develop', 'main']) {
    const mb = (await git($, root, ['merge-base', 'HEAD', ref]))?.trim()
    // Only one full commit id becomes a git argument; any other answer counts as no base.
    if (mb && /^[0-9a-f]{40,64}$/.test(mb)) { base = mb; baseFound = true; break }
  }
  const names = (await git($, root, ['diff', '--name-only', `${base}...HEAD`])) ?? ''
  const status = (await git($, root, ['status', '--porcelain'])) ?? ''
  const { added, truncated } = parseDiffAdded((await git($, root, ['diff', '-U0', `${base}...HEAD`])) ?? '')
  const dir = `${root}/openspec/changes/${s.change.id}`
  const text = async (f: string) => ((await $.fs.exists(`${dir}/${f}`)) ? $.fs.read(`${dir}/${f}`) : '')
  const changed = [...new Set([...names.split('\n').filter(Boolean), ...parseStatus(status)])]
  const ignore = s.workflows.find(w => w.planDrift)?.planDrift?.ignore ?? []
  const warnings = planDrift({ changed, added, tasks: await text('tasks.md'), design: await text('design.md'),
    proposal: await text('proposal.md'), ignore, changeId: s.change.id })
  // D-2: the small-stage count, uncapped, on the same merge base, outside the folders the review set excludes.
  // Fail safe: no base, a failed numstat or unreadable output is `null` (not small), never 0.
  const numstat = await git($, root, ['diff', '--numstat', `${base}...HEAD`])
  const smallAdded = numstat === null || !baseFound ? null : smallAddedOf(numstat, reviewOf(s)?.small_stage?.exclude)
  return { kind: 'PlanRead', id, warnings, truncated, added: added.length, smallAdded }
}

export async function turnEndedSignal($: EngineInterface, turnId: string, tokens: number): Promise<Signal> {
  const usage = await $.session.usage()
  const root = (await state($)).root?.path
  const status = root ? await git($, root, ['status', '--porcelain']) : null
  return { kind: 'TurnEnded', id: `turn:${turnId}`, turnId, contextPercent: usage.context.percent ?? 0,
    contextTokens: contextTokens(usage.context), cleanTree: status !== null && status.trim() === '', at: await $.clock.now(), tokens, usd: usage.cost?.usd ?? null }
}

/** `carry` is the root of the session this one moves on from (`/clear`, `/resume`, `/branch`). */
export async function start($: EngineInterface, interactive: boolean, carry: Root | null = null) {
  const sessionId = await $.session.id()
  await send($, { kind: 'Started', id: sessionId, sessionId, interactive })
  const root = startRoot(carry, await rootOf($, await $.session.root()))
  if (root) await send($, { kind: 'RootFollowed', id: `root:start:${sessionId}`, root })
  await send($, await readThresholdsSignal($, `thresholds:${sessionId}`))
  await send($, await readWorkflowsSignal($, `workflows:${sessionId}`))
  await send($, await readChangeSignal($, `change:${sessionId}`))
  await checkPr($, `start:${sessionId}`, true)
  const accepted = await readAcceptedSignal($, `accepted:${sessionId}`)
  if (accepted) await send($, accepted)
}

/** `/navigator accept <key> "<reason>"`: one line in the change's deviations.md, once per key (DD-12);
 *  outside a change, this session only. */
export async function accept($: EngineInterface, key: string, reason: string): Promise<string> {
  const s = await state($)
  if (!key || !reason) return 'Usage: /navigator accept <warning key> "<reason>"'
  const id = `accept:${await $.clock.now()}:${key}`
  const target = acceptTarget(s)
  if (target.kind === 'archived') return target.refusal
  if (target.kind === 'file') {
    // A failed write names its reason and records nothing: the warning stays open (§13).
    try {
      const path = target.path
      const old = (await $.fs.exists(path)) ? await $.fs.read(path) : null
      const date = new Date(await $.clock.now()).toISOString().slice(0, 10)
      const text = appendDeviation(old, key, reason, date)
      if (text !== null) await $.fs.write(path, text)
    } catch (err) {
      const text = `Navigator: ${key} not accepted: ${(err as Error).message}`
      $.ui.toast(text)
      return text
    }
  }
  const failed = await logAct($, await $.clock.now(), { kind: 'Accepted', id, keys: [key] }) // the line `hook.ts` writes (DD-6)
  await send($, { kind: 'Accepted', id, keys: [key] })
  return `Navigator: ${key} accepted${target.kind === 'file' ? ` in ${relativeTo(s.root?.path ?? null, target.path)}` : ' for this session'}.${failed ? ` Not logged: ${failed}.` : ''}`
}

/** `/navigator check`: the Archive check (design §8). */
export async function check($: EngineInterface): Promise<string> {
  const s = await state($)
  if (!s.change || !s.root) return 'Navigator: no open change to check.'
  const refused = archivedRefusal(s)
  if (refused) return refused
  const r = archiveCheck(s.warnings, new Set(s.accepted))
  const v = await $.process.run(['openspec', 'validate', s.change.id, '--strict'], { cwd: s.root.path })
  const gates = Object.entries(s.gates).map(([g, x]) => `${g} ${x.state}`).join(', ') || 'none run'
  return [`Archive check for ${s.change.id}: ${r.ok && v.exitCode === 0 ? 'passes' : 'fails'}`,
    ...r.open.map(w => `  open: ${w.key} — ${w.message}`),
    ...r.accepted.map(k => `  accepted: ${k}`),
    `  gates: ${gates}`, `  openspec validate --strict: ${v.exitCode === 0 ? 'valid' : 'invalid'}`].join('\n')
}

/** `/navigator validate`: run the phase's gate commands; their results update the gates. */
export async function validate($: EngineInterface, s: NavState): Promise<string> {
  const plan = validatePlan(s, $.plugin.root)
  if ('reply' in plan) return plan.reply
  const out: string[] = []
  for (const line of plan.runs) {
    const r = await $.process.run(['sh', '-c', line], { cwd: plan.root })
    const at = await $.clock.now()
    await send($, { kind: 'ToolRan', id: `validate:${at}:${line}`, command: line, ok: r.exitCode === 0, at })
    out.push(`${r.exitCode === 0 ? '✓' : '✗'} ${line} (exit ${r.exitCode})`, ...r.stdout.trim().split('\n').slice(-5))
  }
  return out.join('\n')
}
