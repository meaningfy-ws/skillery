// Session hygiene (design §6.5): when to offer a compaction or a fresh session. Pure. Every number
// and every rule comes from the guardrails data file (DD-9, DD-30); this module holds only the event
// vocabulary and one labelled shortcut.

import type { Warning } from './state.ts'

/** The events the mod recognises from signals (mechanism, not rule). */
export const EVENTS = ['commit', 'phase-left', 'task-group-done', 'pr-merged', 'archived'] as const
export type HygieneEvent = (typeof EVENTS)[number]

export type Thresholds = {
  compact_offer_context_percent: number
  context_warn_percent: number
  fresh_offer_min_context_percent: number
  idle_reset_minutes: number
  subagent_report_max_lines: number
  lookup_max_tool_calls: number
  // D-1: tokens decide when the engine reports a count; the percent keys above are the fallback.
  fresh_offer_min_tokens?: number
  compact_offer_tokens?: number
  context_warn_tokens?: number
  fixer_max_red_runs?: number // D-5
  model_rank: string[]
  safe_point: { after: HygieneEvent; and_any: HygieneEvent[] }
  task_boundary: { any: HygieneEvent[] }
  idle_reset: { requires_clean_tree: boolean }
  fresh_offer_at?: { any: HygieneEvent[] } // D-3: events that offer a fresh session with no token floor
}
export type ParsedThresholds = { ok: true; thresholds: Thresholds } | { ok: false; error: string }

const NUMBERS = ['compact_offer_context_percent', 'context_warn_percent', 'fresh_offer_min_context_percent',
  'idle_reset_minutes', 'subagent_report_max_lines', 'lookup_max_tool_calls'] as const
const OPTIONAL_NUMBERS = ['fresh_offer_min_tokens', 'compact_offer_tokens', 'context_warn_tokens', 'fixer_max_red_runs'] as const
const isCount = (v: unknown) => typeof v === 'number' && Number.isFinite(v) && v >= 0

const isObj = (v: unknown): v is Record<string, unknown> => !!v && typeof v === 'object' && !Array.isArray(v)
const isEvent = (v: unknown): v is HygieneEvent => (EVENTS as readonly unknown[]).includes(v)
const isEvents = (v: unknown) => Array.isArray(v) && v.every(isEvent)

/** The guardrails data file, checked key by key; the error names the first bad key. Unknown keys are kept. */
export function thresholdsFrom(raw: unknown): ParsedThresholds {
  if (!isObj(raw)) return { ok: false, error: 'no thresholds file' }
  const bad = (error: string): ParsedThresholds => ({ ok: false, error })
  for (const k of NUMBERS) {
    const v = raw[k]
    if (!isCount(v)) return bad(k)
  }
  for (const k of OPTIONAL_NUMBERS) if (raw[k] !== undefined && !isCount(raw[k])) return bad(k)
  const rank = raw['model_rank']
  if (!Array.isArray(rank) || rank.length === 0 || !rank.every(m => typeof m === 'string' && m)) return bad('model_rank')
  const sp = raw['safe_point']
  if (!isObj(sp) || !isEvent(sp['after'])) return bad('safe_point.after')
  if (!isEvents(sp['and_any'])) return bad('safe_point.and_any')
  const tb = raw['task_boundary']
  if (!isObj(tb) || !isEvents(tb['any'])) return bad('task_boundary.any')
  const ir = raw['idle_reset']
  if (!isObj(ir) || typeof ir['requires_clean_tree'] !== 'boolean') return bad('idle_reset.requires_clean_tree')
  const fa = raw['fresh_offer_at']
  if (fa !== undefined && (!isObj(fa) || !isEvents(fa['any']))) return bad('fresh_offer_at.any')
  return { ok: true, thresholds: raw as Thresholds }
}

/** The context size in tokens (D-1): `tokens`, else `window × percent / 100`, else none. Read defensively: the
 *  engine typing available to this repository does not declare these fields. */
export function contextTokens(context: unknown): number | undefined {
  const c = (isObj(context) ? context : {}) as { tokens?: unknown; window?: unknown; percent?: unknown }
  const ok = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v) && v >= 0
  if (ok(c.tokens)) return c.tokens
  return ok(c.window) && c.window > 0 && ok(c.percent) ? Math.round(c.window * c.percent / 100) : undefined // a window of 0 is no window
}

const warning = (key: string, message: string): Warning => ({ key, message, remedy: null, owner: 'guardrails' })

export type HygieneInput = {
  events: HygieneEvent[] // since the last safe point or task boundary, oldest first
  contextPercent: number
  contextTokens?: number // the engine's count, when it gives one (D-1)
  idleMinutes: number // now − lastUserPromptAt
  cleanTree: boolean
  openUnticked: boolean // a change is open and has an unticked task
}
export type Offer = 'compact' | 'fresh' | null
/** `point` tells the caller a safe point or task boundary was reached: start a new event list. */
export type HygieneResult = { offer: Offer; point: 'safe-point' | 'task-boundary' | null; warnings: Warning[] }

/** Evaluated at each main TurnEnded. Offers carry provenance `guardrails`, as do the warnings. */
export function offer(parsed: ParsedThresholds, i: HygieneInput): HygieneResult {
  if (!parsed.ok) {
    return { offer: null, point: null,
      warnings: [warning('hygiene:thresholds-missing', `hygiene checks off: guardrails thresholds unreadable (${parsed.error})`)] }
  }
  const t = parsed.thresholds
  const has = (e: HygieneEvent) => i.events.includes(e)
  // shortcut: §6 says "for the next, unrelated task", which no event shows; a bare commit counts as a
  // task boundary only when no unticked task is open, else it falls through to the compact rule (DD-30).
  // A merged PR is the same inside an open EPIC; there `fresh_offer_at` (D-3) still offers a fresh session.
  const boundary = t.task_boundary.any.some(e => has(e) && !((e === 'commit' || e === 'pr-merged') && i.openUnticked))
  const safe = has(t.safe_point.after) && t.safe_point.and_any.some(has)
  const idle = i.idleMinutes >= t.idle_reset_minutes && (i.cleanTree || !t.idle_reset.requires_clean_tree)
  const point = boundary ? 'task-boundary' : safe ? 'safe-point' : null
  // D-1: tokens decide when the engine gave a count and the file has the token keys, else the percent.
  const tokens = typeof i.contextTokens === 'number' && Number.isFinite(i.contextTokens) ? i.contextTokens : null
  const byTokens = tokens !== null && t.fresh_offer_min_tokens !== undefined && t.compact_offer_tokens !== undefined
    && t.context_warn_tokens !== undefined
  const reaches = (tokenKey: 'fresh_offer_min_tokens' | 'compact_offer_tokens' | 'context_warn_tokens',
    percentKey: 'fresh_offer_min_context_percent' | 'compact_offer_context_percent' | 'context_warn_percent') =>
    byTokens ? tokens! >= t[tokenKey]! : i.contextPercent >= t[percentKey]
  // D-3: a stage merge inside an open EPIC (unticked task) or a phase left with the work committed offers a
  // fresh session whatever the size; a merge then archive is one event list, so it offers once.
  const freshAt = (t.fresh_offer_at?.any ?? []).some(e => has(e)
    && (e !== 'pr-merged' || i.openUnticked) && (e !== 'phase-left' || i.cleanTree))
  // The offer is a boundary of its own: the caller starts a new event list, so it is made once (D-3).
  if (freshAt) return { offer: 'fresh', point: point ?? 'task-boundary', warnings: [] }
  if ((boundary && reaches('fresh_offer_min_tokens', 'fresh_offer_min_context_percent')) || idle) return { offer: 'fresh', point, warnings: [] }
  if (safe && !boundary && reaches('compact_offer_tokens', 'compact_offer_context_percent')) return { offer: 'compact', point, warnings: [] }
  if (point || !reaches('context_warn_tokens', 'context_warn_percent')) return { offer: null, point, warnings: [] }
  const said = byTokens ? `${Math.round(tokens!).toLocaleString('en-US')} tokens mid-step`
    : `${Math.round(i.contextPercent)}% mid-step${t.context_warn_tokens !== undefined ? ' (no token count)' : ''}`
  return { offer: null, point, warnings: [warning('hygiene:context', `context ${said}`)] }
}

/** `session.compact`: an automatic one landed where the rule says not to. */
export const onCompact = (trigger: string): Warning[] =>
  trigger === 'auto' ? [warning('hygiene:auto-compact', 'the context was compacted automatically, mid-step')] : []
