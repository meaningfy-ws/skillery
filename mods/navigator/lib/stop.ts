// The `Stop` check (design D-10): in strict mode a `check` gate of the current phase whose latest result failed after the
// person's last prompt stops the lead's turn from ending, once. Pure: the caller reads the result files of each gate (the only
// I/O) and the state holds the time of the last prompt. The text follows D-6: it names the gate and its exit, never a way out.

import type { NavState } from './state.ts'
import { currentPhase, isStrict } from './workflow.ts'

/** The newest stored result of a gate: when it was written, and why it failed (`null`: it passed). */
export type Latest = { at: number; failed: string | null }

const isRec = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v)

/** One stored record, or null when it is not a usable one: no time, or an exit that is no integer or null. */
function readRecord(text: string | null): Latest | null {
  if (text === null) return null
  let r: unknown
  try { r = JSON.parse(text) } catch { return null }
  if (!isRec(r) || typeof r['at'] !== 'string') return null
  const at = Date.parse(r['at'])
  const exit = r['exit']
  if (Number.isNaN(at) || !(exit === null || Number.isInteger(exit))) return null
  const reason = r['reason']
  if (reason === 'timeout' || reason === 'tree changed') return { at, failed: reason }
  return { at, failed: exit === 0 ? null : `exit ${String(exit)}` }
}

/** The newest of a gate's stored records (one per tree): a pass after a failure is a pass. Null when none is usable. */
export function latestOf(texts: readonly (string | null)[]): Latest | null {
  let latest: Latest | null = null
  for (const t of texts) {
    const r = readRecord(t)
    if (r && (!latest || r.at > latest.at)) latest = r
  }
  return latest
}

/** The ids of the stored checks of the current phase: a `check` gate that is not run inline. */
export function stoppingChecks(s: NavState): { workflow: string; ids: string[] } | null {
  const here = currentPhase(s)
  if (!here || !isStrict(s)) return null
  const ids = (here.p.gates ?? []).filter(id => { const g = here.w.gates?.[id]; return g?.kind === 'check' && !g.inline })
  return { workflow: here.w.name, ids }
}

/** The block of the lead's turn end, or null: the checks of the phase whose latest result failed after the last prompt. */
export function stopReason(s: NavState, latest: Readonly<Record<string, Latest | null | undefined>>): string | null {
  const checks = stoppingChecks(s)
  if (!checks || s.lastPromptAt <= 0) return null // no known prompt (no transcript, nothing logged): no boundary, so no block
  const failed = checks.ids.flatMap(id => { const l = latest[id]; return l && l.failed !== null && l.at > s.lastPromptAt ? [`${checks.workflow}/${id} failed (${l.failed})`] : [] })
  if (!failed.length) return null
  return `navigator (strict, stop): ${failed.join('; ')} after the person's last prompt. Fix it and run it again before ending the turn.`
}
