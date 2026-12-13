// What the progress report says (design D-12): the one line and the open warnings. Plain data; the status line and the
// band are gone (D-13).

import { nextStep } from './actions.ts'
import type { Facts } from './progress.ts'
import { isStrict, workflowOf } from './workflow.ts'
import type { Group, NavState, Warning } from './state.ts'

const LINE_MAX = 120
const NO_ROOT = 'no repository'

// Names come from folders and events: drop control characters so none reaches the terminal.
const clean = (text: string) => text.replace(/[\u0000-\u001f\u007f-\u009f]/g, '')

export function lineText(s: NavState): string {
  const w = workflowOf(s)
  // A workflow that is not about a change (DevOps, sales, architecting): its name, variant and phase.
  if (w && !w.activate.openChange) {
    return cut(clean([`${w.name}${w.provisional ? ' (provisional)' : ''}`, s.variant, s.phase,
      isStrict(s) ? '● strict' : null].filter(Boolean).join(' · ')))
  }
  if (!s.change) {
    return cut(clean(['navigator', s.root ? `no change for branch ${s.root.branch}` : NO_ROOT, s.phase,
      isStrict(s) ? '● strict' : null].filter(Boolean).join(' · ')))
  }
  const c = s.change
  const stage = currentGroup(c.groups)
  const step = `${s.phase ? `${s.phase} ` : ''}${stage ? `${stage.done}/${stage.total}` : `${c.done}/${c.total}`}`
  // Only what nothing else on screen shows (DD-35): no model, no plugin glyph, loose is not news.
  const parts = [
    c.id,
    ...(c.appetite ? [c.appetite] : []),
    stage ? `${bareTitle(stage.title)} ${step}` : step,
    ...(stage && c.groups.length > 1 ? [`${c.done}/${c.total}`] : []),
    ...(s.openChanges > 1 ? [`${s.openChanges - 1} more open`] : []),
    ...(isStrict(s) ? ['● strict'] : []),
  ]
  return cut(clean(parts.join(' · ')))
}

/** What the progress report (D-12, `progress.ts`) takes from here: the next step, the open warnings' messages most severe first
 *  (not accepted, and not the unused-skill notes) and the one line. */
export function progressFacts(s: NavState): Facts {
  const warnings = orderedWarnings(s).filter(w => !s.accepted.includes(w.key) && tierOf(w.key) <= 4).map(w => clean(w.message))
  return { next: nextStep(s), warnings, line: lineText(s) }
}

function cut(text: string, max = LINE_MAX): string {
  const chars = [...text] // whole characters, never half an emoji
  return chars.length > max ? `${chars.slice(0, max - 1).join('')}…` : text
}

/** The stage being worked: the first `##` group not finished, else the last one. */
export function currentGroup(groups: Group[]): Group | undefined {
  return groups.find(g => g.done < g.total) ?? groups.at(-1)
}

/** `1. Stage 1 — See it` → `Stage 1 — See it`: the heading without its list number. */
const bareTitle = (title: string) => title.replace(/^\d+\.\s*/, '')

/** Severity tier of a warning key, 1 (most severe) to 5 (D-10); an unknown prefix ranks 3. */
export function tierOf(key: string): 1 | 2 | 3 | 4 | 5 {
  if (/^(workflow:error|process:(gate|missing|elsewhere|external):)/.test(key)) return 1
  if (key.startsWith('plan:')) return 2
  if (key.startsWith('hygiene:unused:')) return 5
  if (key.startsWith('hygiene:')) return 4
  return 3 // process:inline, model, overspawn, second-check, and any unknown prefix
}

/** Every warning by tier; within a tier the newest first (the list is appended in arrival order). */
export function orderedWarnings(s: NavState): Warning[] {
  return s.warnings.map((w, i) => ({ w, i, t: tierOf(w.key) })).sort((a, b) => a.t - b.t || b.i - a.i).map(x => x.w)
}
