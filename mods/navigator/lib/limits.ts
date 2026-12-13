// Per-phase tool limits (design D-9): a phase's `deny` rules refuse a named tool on the paths of the repository that the rule's
// globs match and its `except` globs do not. Pure: the caller gives the absolute paths a call writes (`reach` of `protect.ts`),
// strict mode having been checked. A path outside the repository is not limited. The text follows D-6: it names what and says to
// ask the person, never the way out.

import { currentPhase, globRegex } from './workflow.ts'
import type { NavState } from './state.ts'

const inside = (abs: string, root: string) => (abs === root ? '' : abs.startsWith(`${root}/`) ? abs.slice(root.length + 1) : null)

/** The denial of a call by the active phase's rules, or null. */
export function phaseLimit(s: NavState, call: { tool: string; paths: readonly string[] }, repoRoot: string): string | null {
  const here = currentPhase(s)
  if (!here) return null
  for (const rule of here.p.deny ?? []) {
    if (!rule.tools.includes(call.tool)) continue
    for (const abs of call.paths) {
      const rel = inside(abs, repoRoot)
      if (rel === null || !rule.paths.some(g => globRegex(g).test(rel)) || (rule.except ?? []).some(g => globRegex(g).test(rel))) continue
      return `navigator (strict, phase-limit): phase ${here.p.id} of ${here.w.title} does not allow ${call.tool} on ${rel}. Ask the person.`
    }
  }
  return null
}
