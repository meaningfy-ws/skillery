// The progress report of design D-12, the pure part: what the state says of the work as one record, the key that tells whether it
// changed since the last report, and the text `PostToolUse` hands the model. It is a core file (T-3, `boundary.test.ts`): what
// `actions.ts` and `view.ts` decide (the next step, the ordered open warnings, the one line) comes in as `Facts`, put together by
// `hook.ts`. The groups of `tasks.md` are already in the state (`change.ts`); the last reported key is kept by `hook.ts`.
// Advisory (RISK-4): nothing here gates a call.

import { currentPhase } from './workflow.ts'
import type { NavState } from './state.ts'

export type Report = {
  change: string | null
  phase: string
  /** `n of m`: the first `## <n>.` group of `tasks.md` with an open task, of the numbered groups; null when none is open. */
  stage: string | null
  tasks: string | null
  gates: { passed: number; failed: number; open: number }
  /** The most severe open warning, and how many others are open. */
  warning: string | null
  more: number
  next: string | null
}

/** What other modules decide: the next step, the open warnings' messages most severe first, and the one-line form of the state. */
export type Facts = { next: string | null; warnings: readonly string[]; line: string }

/** The report of the state; null when no workflow is active or it has no phase now. */
export function progressReport(s: NavState, facts: Pick<Facts, 'next' | 'warnings'>): Report | null {
  const here = currentPhase(s)
  if (!here) return null
  const gates = { passed: 0, failed: 0, open: 0 }
  for (const id of here.p.gates ?? []) {
    const state = s.gates[id]?.state
    gates[state === 'ok' ? 'passed' : state === 'fail' ? 'failed' : 'open'] += 1
  }
  return { change: s.change?.id ?? null, phase: here.p.id, stage: stageOf(s), tasks: s.change ? `${s.change.done}/${s.change.total}` : null,
    gates, warning: facts.warnings[0] ?? null, more: Math.max(0, facts.warnings.length - 1), next: facts.next }
}

/** `n of m`, n being the heading's own number; the groups without a number (Verification, a roll-out) are no stage. */
function stageOf(s: NavState): string | null {
  const numbered = (s.change?.groups ?? []).flatMap(g => { const n = /^(\d+)\./.exec(g.title)?.[1]; return n ? [{ n, g }] : [] })
  const open = numbered.find(x => x.g.done < x.g.total)
  return open ? `${open.n} of ${numbered.length}` : null
}

/** What makes two reports the same one: the phase, the gates' outcomes and the stage. Not the task count, not a warning. */
export const progressKey = (r: Report): string => JSON.stringify([r.phase, r.stage, r.gates.passed, r.gates.failed, r.gates.open])

/** The context for the model: the JSON line and how to show it, a card in Orca else the one line. */
export function progressText(r: Report, line: string, orca: boolean): string {
  const how = orca ? 'Show it to the person as an orca-chat-visuals card.' : `Show it to the person as one line: ${line}`
  return `Navigator progress (advisory): ${JSON.stringify(r)}\n${how}`
}
