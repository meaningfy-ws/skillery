// Strict mode (design §7, DEC-5): one rule per `hooks.yaml` `mod` intent; `id` equals the hook id
// (`mod_bindings_match` lint). Strict adds to loose, never replaces it. Pure: register.tsx asks.

import { runnerCommand } from './gate-check.ts'
import { isOpen, onCommit, openDrift, type Loaded } from './process-drift.ts'
import type { NavState, Warning } from './state.ts'
import { currentPhase, isBuilding, isStrict } from './workflow.ts'

export const STRICT_RULES = [
  { id: 'navigator-strict-commit' },
  { id: 'navigator-strict-archive' },
  { id: 'navigator-strict-spawn' },
  { id: 'navigator-strict-reminder' },
  { id: 'navigator-role-spawn-model' },
  { id: 'navigator-role-sandbox-bypass' },
  { id: 'navigator-role-denied-commands' },
] as const

export type RuleId = (typeof STRICT_RULES)[number]['id']
/** A denial has two texts (D-6): `deny` goes to the model and names no way out; `person` goes to the person.
 *  A warning (DD-32) lets the call run: `warn` goes to the model and the person, `keys` go to deviations.md. */
export type Warned = { allow: true; warn: string; keys: string[] }
export type Decision = { allow: true } | Warned | { deny: string; person: string }
/** A warning among decisions: `'warn' in d` does not narrow the union, this does. */
export const isWarned = (d: Decision): d is Warned => 'keys' in d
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

/** What a building workflow's warning adds to the reason (DD-32). */
export const WARN_TAIL = 'Allowed in the building phase with a warning: it is recorded in deviations.md; list it in the PR body and the acceptance demo.'

/** The deviations.md key a warning is recorded under: never one the gates read as accepted, so a merge or a
 *  publish at the same tree still denies and the next ship warns again (DD-32, review C1). */
export const warnedKey = (key: string) => `warned:${key}`

/** A building workflow warns where another denies (DD-32). */
const deny = (s: NavState, id: RuleId, open: Warning[], o: DenyOpts): Decision => {
  const keys = [...new Set(open.map(w => w.key))]
  if (isBuilding(s)) return { allow: true, warn: `navigator (strict, ${id}): ${[...new Set(open.map(w => w.message))].join('; ')}. ${WARN_TAIL}`, keys }
  return { deny: denyText(id, open[0]!, o.orca), person: personText(keys, o.slash) }
}

/** navigator-strict-commit: PD-1's condition now, before the commit runs, or an open gate warning of the phase. */
export function decideCommit(s: NavState, o: DenyOpts = {}, extra: Loaded[] = []): Decision {
  const here = isStrict(s) ? currentPhase(s) : undefined
  if (!here) return ALLOW
  const { p } = here
  const gate = s.warnings.filter(w => w.key.startsWith(`process:gate:${p.id}:`))
  const open = [...onCommit(s, p, extra), ...gate].filter(w => isOpen(s, w))
  return open.length ? deny(s, 'navigator-strict-commit', open, o) : ALLOW
}

/** navigator-strict-archive: any open plan or process drift. */
export function decideArchive(s: NavState, o: DenyOpts = {}): Decision {
  if (!isStrict(s)) return ALLOW
  const open = openDrift(s)
  return open.length ? deny(s, 'navigator-strict-archive', open, o) : ALLOW
}

/** navigator-strict-spawn (DD-32): an over-spawn (PD-8) or an explicit model above the caller's (PD-7, DEC-13) is denied in
 *  every mode, never rewritten and never accepted: the text names what is allowed, so the model retries on its own, and
 *  the person is asked nothing (`person` is empty). `lean.ts` decides both facts. */
export function decideSpawn(overspawn: Warning | null, above: { asked: string; allowed: string; unranked?: 'asked' | 'caller' } | null): Decision {
  if (overspawn) return { deny: `navigator (navigator-strict-spawn): ${overspawn.message}. Spawn no more than that.`, person: '' }
  if (above?.unranked === 'caller') return { deny: `navigator (navigator-strict-spawn): navigator cannot rank the caller's model (${above.allowed || 'not known yet'}), so it cannot judge ${above.asked}. Spawn it without a model: it runs on the caller's.`, person: '' }
  if (above?.unranked) return { deny: `navigator (navigator-strict-spawn): navigator cannot rank ${above.asked} against the caller's ${above.allowed}. Spawn a catalogue agent by name, without a model.`, person: '' }
  if (above) return { deny: `navigator (navigator-strict-spawn): the spawn asks for ${above.asked}, above the caller's model. Use ${above.allowed}, or a lower model.`, person: '' }
  return ALLOW
}

/** navigator-strict-reminder: built only from the workflow file's data, no rule prose (DEC-2). With `pluginRoot` it ends with the
 *  runner command of each stored `check` gate of the phase (D-14); an inline gate has none, the hook runs it. */
export function reminder(s: NavState, pluginRoot?: string): string | null {
  const here = isStrict(s) ? currentPhase(s) : undefined
  if (!here) return null
  const { w, p } = here
  const expected = p.expect.map(x => x.skill).join(', ') || 'none'
  const runs = pluginRoot ? (p.gates ?? []).flatMap(id => { const g = w.gates?.[id]; return g?.kind === 'check' && !g.inline ? [runnerCommand(pluginRoot, w.name, id)] : [] }) : []
  return `Phase ${p.id} of ${w.title} (owner skill: ${p.owner}). Expected: ${expected}. ` +
    `Gates: ${(p.gates ?? []).join(', ') || 'none'}. Workflow file: ${w.source ?? `${w.name}.workflow.json`}.` + (runs.length ? ` Run: ${runs.join('; ')}.` : '')
}
