// Subagent rules (PD-6..PD-10) and session hygiene (design §6.3, §6.5), fed from signals. Pure:
// reduce() calls lean() after apply(); the rules and numbers are in dispatch.ts, hygiene.ts and the
// guardrails thresholds file.

import { creditLoad } from './attribution.ts'
import { groupDone } from './change.ts'
import { MAIN, inlineSpawn, modelAbove, overspawn, rank as rankOf, reportOversized, riskRecorded, roleOf, secondCheck, shipCommand, subagentName, unusedSkills,
  type Role } from './dispatch.ts'
import { checkMatches } from './gate-check.ts'
import { isWorkerSpawn, lastMark, missingMark } from './mark.ts'
import { offer, onCompact, thresholdsFrom, type HygieneEvent } from './hygiene.ts'
import { addWarnings } from './process-drift.ts'
import type { Change, NavState, Signal, Warning } from './state.ts'
import { isArchive, isCommit, isPrMerge, matchesCommand, workflowOf } from './workflow.ts'

/** D-5's bound when the thresholds file sets none. */
const DEFAULT_FIXER_MAX_RED_RUNS = 3

/** A per-agent count by own property only: an id like `constructor` must not read `Object.prototype`. */
const countOf = (counts: Record<string, number>, agentId: string) => Object.hasOwn(counts, agentId) ? counts[agentId]! : 0

const dropLast = <T>(xs: T[], hit: (x: T) => boolean): T[] => {
  const i = xs.findLastIndex(hit)
  return i < 0 ? xs : [...xs.slice(0, i), ...xs.slice(i + 1)]
}

const groupsDone =(c: Change | null) => c?.groups.filter(groupDone).length ?? 0

/** The hygiene events a signal makes (§6.5's fixed vocabulary). */
function eventsOf(prev: NavState, next: NavState, s: Signal): HygieneEvent[] {
  const out: HygieneEvent[] = []
  if (prev.phase !== null && next.phase !== prev.phase && prev.workflow === next.workflow) out.push('phase-left')
  if (prev.change && prev.change.id === next.change?.id && groupsDone(next.change) > groupsDone(prev.change)) out.push('task-group-done')
  if (s.kind === 'ToolRan' && s.ok && !s.agentId) {
    if (isCommit(s.command)) out.push('commit')
    if (isPrMerge(s.command)) out.push('pr-merged')
    if (isArchive(s.command)) out.push('archived')
  }
  return out
}

export function lean(prev: NavState, after: NavState, s: Signal): NavState {
  let n: NavState = { ...after, hygieneEvents: [...after.hygieneEvents, ...eventsOf(prev, after, s)] }
  if (prev.change?.id !== n.change?.id) n = { ...n, shipLog: [] }
  const add = (ws: Warning[]) => { n = { ...n, warnings: addWarnings(n, ws) } }
  const t = thresholdsFrom(n.thresholds)
  // The review set lives in the workflow that has one (epic-delivery), whichever is active (DD-21).
  const reviews = n.workflows.find(w => w.reviews)
  const appetite = n.change?.appetite ?? null
  switch (s.kind) {
    case 'ThresholdsRead':
      return { ...n, thresholds: s.raw }
    case 'SkillLoaded': { // a load credited to the lead or to a subagent is that agent's turn event (D-4, D-9)
      const c = creditLoad(prev, s.name)
      const agent = c.kind === 'lead' ? MAIN : c.kind === 'subagent' ? c.agentId : null
      return agent ? { ...n, turnEvents: [...n.turnEvents, { kind: 'skill', name: s.name, agent }] } : n
    }
    case 'AgentCalled': // every tool call of a subagent counts for PD-6, not only Bash (DD-41)
      return { ...n, agentCalls: { ...n.agentCalls, [s.agentId]: countOf(n.agentCalls, s.agentId) + 1 } }
    case 'ToolUsed': // any tool but Skill, by its agent (D-9)
      return { ...n, turnEvents: [...n.turnEvents, { kind: 'tool', agent: s.agentId ?? MAIN }] }
    case 'ToolRan': { // not a tool event: the call's ToolUsed is (one event per call)
      if (s.agentId) return t.ok ? fixerRun(n, t.thresholds.fixer_max_red_runs ?? DEFAULT_FIXER_MAX_RED_RUNS, s.agentId, s.command) : n
      if (s.ok && shipCommand(s.command)) {
        n = { ...n, shipLog: [...n.shipLog, { kind: 'ship' }] }
        if (reviews && n.change) add(secondCheck(reviews, appetite, n.change.id, n.shipLog))
      }
      return n
    }
    case 'SpawnAsked': { // before the spawn runs: parallel spawns each see the ones before (DD-41)
      const role = roleIn(n, s.type, s.description)
      const worker = isWorkerSpawn(s.type, s.agentId)
      n = { ...n, workerThisTurn: n.workerThisTurn || worker, turnRoles: [...n.turnRoles, role],
        shipLog: [...n.shipLog, { kind: 'spawn', role }],
        turnEvents: [...n.turnEvents, { kind: 'spawn', agent: s.agentId ?? MAIN }] }
      if (reviews) add(overspawn(reviews, appetite, n.turnId || 'start', n.turnRoles, riskRecorded(n)))
      return n
    }
    case 'SpawnRefused': { // the guard denied it, so it never ran: give back what SpawnAsked counted (DD-32, review W1)
      const role = roleIn(n, s.type, s.description), agent = s.agentId ?? MAIN
      // ponytail: drops the last matching entry, not this spawn's own; the counts are the same. workerThisTurn stays set.
      n = { ...n, turnRoles: dropLast(n.turnRoles, r => r === role),
        shipLog: dropLast(n.shipLog, e => e.kind === 'spawn' && e.role === role),
        turnEvents: dropLast(n.turnEvents, e => e.kind === 'spawn' && e.agent === agent) }
      return reviews && overspawn(reviews, appetite, n.turnId || 'start', n.turnRoles, riskRecorded(n)).length ? n
        : { ...n, warnings: n.warnings.filter(w => !w.key.startsWith('process:overspawn:')) }
    }
    case 'SubagentSpawned': {
      n = { ...n, parentModel: s.parentModel ?? n.parentModel }
      // shortcut: the event does not say whether the agent declares a model, so an explicit ask is
      // taken as undeclared (DD-40); upgrade by reading the agent's frontmatter.
      if (t.ok && s.asked) add(modelAbove(t.thresholds, { agentId: s.agentId, model: s.asked, declared: false, who: subagentName(n.subagents, s.agentId) }, n.parentModel))
      return n
    }
    case 'SubagentFinished':
      if (t.ok) {
        const who = subagentName(n.subagents, s.agentId)
        add([...inlineSpawn(t.thresholds, s.agentId, countOf(n.agentCalls, s.agentId), who),
          ...reportOversized(t.thresholds, s.agentId, s.answer ?? '', who)])
      }
      add(unusedSkills(n.turnEvents, s.agentId))
      // the fixer-bound warning goes with the count it was made from (D-32 W1)
      return { ...n, gateRuns: Object.fromEntries(Object.entries(n.gateRuns).filter(([a]) => a !== s.agentId)),
        warnings: n.warnings.filter(w => w.key !== `hygiene:fixer-bound:${s.agentId}`),
        turnEvents: n.turnEvents.filter(e => e.agent !== s.agentId) }
    case 'AnswerShown': {
      const mark = lastMark(s.text)
      return mark ? { ...n, marked: true, mark } : n
    }
    case 'TurnEnded': {
      const missing = missingMark(n) // D-9: never at the spawn, the answer comes after it
      add(missing)
      n = { ...n, markWarned: n.markWarned || missing.length > 0, workerThisTurn: false }
      add(unusedSkills(n.turnEvents, MAIN)) // only the lead's; a background subagent's events wait for its finish (D-9)
      // shortcut: idle resets are not offered; the gap is only known once the person has typed (DD-40).
      const r = offer(t, { events: n.hygieneEvents, contextPercent: s.contextPercent, contextTokens: s.contextTokens, idleMinutes: 0,
        cleanTree: s.cleanTree, openUnticked: !!n.change && n.change.done < n.change.total })
      const kept = n.warnings.filter(w => w.key !== 'hygiene:context' && w.key !== 'hygiene:thresholds-missing')
      n = { ...n, warnings: kept }
      add(r.warnings)
      return { ...n, offer: r.offer, hygieneEvents: r.point ? [] : n.hygieneEvents,
        sessionTokens: n.sessionTokens + (s.tokens ?? 0), usd: s.usd ?? n.usd,
        turnId: s.turnId, turnRoles: [],
        // The lead's events end with its turn; a subagent's stay only while it runs (D-27.5).
        turnEvents: n.turnEvents.filter(e => n.subagents.some(a => a.agentId === e.agent && !a.done)) }
    }
    case 'Compacted':
      add(onCompact(s.trigger))
      return n
    case 'UserPrompted':
      return { ...n, offer: null }
    default:
      return n
  }
}

/** D-5: one subagent ran the active workflow's `full-gates` command more than `max` times: a warning, never a deny. */
function fixerRun(s: NavState, max: number, agentId: string, command: string): NavState {
  const w = workflowOf(s)
  const g = w?.gates?.['full-gates']
  // A check gate counts as typed (its `run`) and as its runner command; both read by the command matcher (DD-17).
  const ran = g?.kind === 'command' ? matchesCommand(g.match, command)
    : g?.kind === 'check' ? checkMatches(w!.name, 'full-gates', g, command) : false
  if (!ran) return s
  const runs = countOf(s.gateRuns, agentId) + 1
  const next = { ...s, gateRuns: { ...s.gateRuns, [agentId]: runs } }
  if (runs <= max) return next
  return { ...next, warnings: addWarnings(next, [{ key: `hygiene:fixer-bound:${agentId}`, remedy: null, owner: 'guardrails',
    message: `${subagentName(s.subagents, agentId)} ran full-gates ${runs} times (limit ${max}); end it and decide per the bounded fixer` }]) }
}

/** The role of a spawn, from the active workflow's roles, else the one with a review set. */
function roleIn(s: NavState, type: string, description: string): Role {
  const w = workflowOf(s) ?? s.workflows.find(x => x.reviews)
  return w ? roleOf(w, type, description) : 'other'
}

/** Strict, after `SpawnAsked` recorded this spawn: the over-spawn it makes, if any. */
export function overspawnNow(s: NavState): Warning | null {
  const reviews = s.workflows.find(w => w.reviews)
  return (reviews && overspawn(reviews, s.change?.appetite ?? null, s.turnId || 'start', s.turnRoles, riskRecorded(s))[0]) || null
}

/** No ranking, or a caller's model outside it (not known yet, `<synthetic>`): no explicit model can be judged against it. */
export function callerUnranked(s: NavState, parentModel: string): boolean {
  const t = thresholdsFrom(s.thresholds)
  return !t.ok || rankOf(t.thresholds, parentModel) < 0
}

/** Strict: the model asked and the caller's, when the spawn asks one ranked above it (PD-7); the guard denies it. */
export function modelAboveCaller(s: NavState, asked: string | undefined, parentModel: string): { asked: string; allowed: string; unranked?: 'asked' | 'caller' } | null {
  if (!asked || asked === parentModel) return null // no model asked: the spawn runs on the caller's
  const t = thresholdsFrom(s.thresholds)
  // DD-32 fails closed: a model that cannot be ranked is refused; when it is the caller's, the spawn-model rule lets a spawn without one run
  if (!t.ok || callerUnranked(s, parentModel)) return { asked, allowed: parentModel, unranked: 'caller' }
  if (rankOf(t.thresholds, asked) < 0) return { asked, allowed: parentModel, unranked: 'asked' }
  return modelAbove(t.thresholds, { agentId: 'next', model: asked, declared: false }, parentModel).length ? { asked, allowed: parentModel } : null
}
