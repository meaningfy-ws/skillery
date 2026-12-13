// Strict mode (design §7, DEC-5): one rule per `hooks.yaml` `mod` intent; `id` equals the hook id
// (`mod_bindings_match` lint). Strict adds to loose, never replaces it. Pure: register.tsx asks.

import { isOpen, onCommit, openDrift, type Loaded } from './process-drift.ts'
import type { NavState, Warning } from './state.ts'
import { currentPhase, isStrict } from './workflow.ts'

export const STRICT_RULES = [
  { id: 'navigator-strict-commit' },
  { id: 'navigator-strict-archive' },
  { id: 'navigator-strict-spawn' },
  { id: 'navigator-strict-reminder' },
] as const

export type RuleId = (typeof STRICT_RULES)[number]['id']
/** A denial has two texts (D-6): `deny` goes to the model and names no way out; `person` goes to the person. */
export type Decision = { allow: true } | { deny: string; person: string }
/** `orca`: the client is Orca, where the person does not see the hook's message (DD-5). `slash`: also give the person
 *  the `/navigator` lines the in-app module understands until its typed verbs land (DD-18); never for the hook. */
export type DenyOpts = { orca?: boolean; slash?: boolean }

const ALLOW: Decision = { allow: true }

/** The reason for the model (D-6): the rule, what failed, and the command to run or "ask the person". No way out. */
export function denyText(id: RuleId, w: Warning, orca = false): string {
  const what = `navigator (strict, ${id}): ${w.message}.`
  if (orca) return `${what} ${w.remedy ? `Run /${w.remedy}, or ask` : 'Ask'} the person; they can type \`/navigator\``
  return `${what} ${w.remedy ? `Run /${w.remedy}.` : 'Ask the person.'}`
}

/** The message for the person (D-6): the exact accept line of each open key, and the line that drops to loose. */
export function personText(keys: string[], slash = false): string {
  const typed = [...keys.map(k => `navigator: accept ${k} "<reason>"`), 'navigator: loose']
  const here = slash ? ['In this app you can also type:', ...keys.map(k => `/navigator accept ${k} "<reason>"`), '/navigator mode loose'] : []
  return ['navigator (strict): to go on anyway, the person types one of these lines:', ...typed, ...here].join('\n')
}

const deny = (id: RuleId, open: Warning[], o: DenyOpts): Decision =>
  ({ deny: denyText(id, open[0]!, o.orca), person: personText([...new Set(open.map(w => w.key))], o.slash) })

/** navigator-strict-commit: PD-1's condition now, before the commit runs, or an open gate warning of the phase. */
export function decideCommit(s: NavState, o: DenyOpts = {}, extra: Loaded[] = []): Decision {
  const here = isStrict(s) ? currentPhase(s) : undefined
  if (!here) return ALLOW
  const { p } = here
  const gate = s.warnings.filter(w => w.key.startsWith(`process:gate:${p.id}:`))
  const open = [...onCommit(s, p, extra), ...gate].filter(w => isOpen(s, w))
  return open.length ? deny('navigator-strict-commit', open, o) : ALLOW
}

/** navigator-strict-archive: any open plan or process drift. */
export function decideArchive(s: NavState, o: DenyOpts = {}): Decision {
  if (!isStrict(s)) return ALLOW
  const open = openDrift(s)
  return open.length ? deny('navigator-strict-archive', open, o) : ALLOW
}

/** navigator-strict-spawn: an over-spawn (PD-8) is denied; so is an explicit model above the caller's (PD-7, DEC-13),
 *  never rewritten: the text names the model that is allowed. `lean.ts` decides both facts. */
export function decideSpawn(s: NavState, overspawn: Warning | null, above: { asked: string; allowed: string } | null, o: DenyOpts = {}): Decision {
  if (!isStrict(s)) return ALLOW
  if (overspawn && !s.accepted.includes(overspawn.key)) return deny('navigator-strict-spawn', [overspawn], o)
  if (!above) return ALLOW
  const what = `navigator (strict, navigator-strict-spawn): the spawn asks for ${above.asked}, above the caller's model. Use ${above.allowed}, or a lower model.`
  return { deny: o.orca ? `${what} Ask the person; they can type \`/navigator\`` : what, person: personText([], o.slash) }
}

/** navigator-strict-reminder: built only from the workflow file's data, no rule prose (DEC-2). */
export function reminder(s: NavState): string | null {
  const here = isStrict(s) ? currentPhase(s) : undefined
  if (!here) return null
  const { w, p } = here
  const expected = p.expect.map(x => x.skill).join(', ') || 'none'
  return `Phase ${p.id} of ${w.title} (owner skill: ${p.owner}). Expected: ${expected}. ` +
    `Gates: ${(p.gates ?? []).join(', ') || 'none'}. Workflow file: ${w.source ?? `${w.name}.workflow.json`}.`
}
