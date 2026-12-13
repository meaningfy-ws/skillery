// The next step of the progress report and the lines `/navigator validate` runs. Pure.

import { runnerCommand } from './gate-check.ts'
import { missingExpect } from './process-drift.ts'
import type { NavState } from './state.ts'
import { bare, currentPhase, phasesOf, safeChangeId } from './workflow.ts'

/** The first `expect` skill of the phase not run since it was entered, else the next phase's owner. */
export function nextStep(s: NavState): string | null {
  const here = currentPhase(s)
  if (!here) return null
  const phases = phasesOf(here.w, s.variant)
  const after = phases[phases.indexOf(here.p) + 1]
  const unmet = here.p.expect.map(x => bare(x.skill)).find(k => [...missingExpect(s, here.p, 'commit'),
    ...missingExpect(s, here.p, 'exit')].includes(k))
  return unmet ?? (after ? bare(after.owner) : null)
}

/** The non-inline check gates of the phase: they run by their runner, never by their `run` (DD-17). */
const checkGates = (s: NavState) => {
  const here = currentPhase(s)
  return (here?.p.gates ?? []).filter(g => { const gate = here!.w.gates?.[g]; return gate?.kind === 'check' && !gate.inline })
}

/** The lines `/navigator validate` runs: the phase's command gates' `run`, `{change}` filled in, and each non-inline
 *  check gate's runner command, which needs the plugin root (DD-17). Without it a check gate has no line. */
export function validateRuns(s: NavState, pluginRoot?: string): string[] {
  const here = currentPhase(s)
  if (!here) return []
  // Only a safe change id goes into a command line; a `{change}` line with none is skipped (DD-38).
  const id = safeChangeId(s)
  return (here.p.gates ?? []).flatMap(g => {
    const gate = here.w.gates?.[g]
    if (gate?.kind === 'check') return pluginRoot && !gate.inline ? [runnerCommand(pluginRoot, here.w.name, g)] : []
    if (gate?.kind !== 'command' || !gate.run || (gate.run.includes('{change}') && !id)) return []
    return [gate.run.replaceAll('{change}', id ?? '')]
  })
}

/** What `/navigator validate` runs, or why it runs nothing (no repository is its own reply). */
export function validatePlan(s: NavState, pluginRoot?: string): { root: string; runs: string[] } | { reply: string } {
  if (!s.root) return { reply: 'Navigator: no repository; there is nothing to validate.' }
  const runs = validateRuns(s, pluginRoot)
  if (runs.length) return { root: s.root.path, runs }
  return checkGates(s).length && !pluginRoot
    ? { reply: 'Navigator: this phase has a check gate, but its runner cannot be named without the plugin root.' }
    : { reply: 'Navigator: this phase has no gate to run.' }
}
