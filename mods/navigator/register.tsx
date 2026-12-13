// The only module that hooks events (design §1): events → signals → reduce → state; draws the line
// and the band. Its I/O helpers are in io.ts; everything it decides is in lib/, pure and unit-tested.
import type { Register } from 'claude-code'

import { modelAboveCaller, overspawnNow } from './lib/lean.ts'
import { subagentLoads } from './lib/process-drift.ts'
import { settingsFrom, type BandDisplay } from './lib/state.ts'
import { decideArchive, decideCommit, decideSpawn, isWarned, reminder, type Warned } from './lib/strict.ts'
import { parseAccept } from './lib/deviations.ts'
import { bandView, toneOf, type BandAction, type Tone } from './lib/view.ts'
import { isArchive, isCommit } from './lib/workflow.ts'
import { BAND_ARGS, SESSION_MOVES, accept, acceptFromBand, act, check, commandNames, denied, denyOpts, ensureRoot, readAcceptedSignal,
  checkPr, homeDir, readChangeSignal, readPlanSignal, reconcileFromBand, recordCall, rootSubagent, send, start, state, trackSkillCall,
  turnEndedSignal, validate, warned } from './io.ts'


// Colour says state only (done, current, to do, failed, warning); cost and counts stay neutral.
const STYLE: Record<NonNullable<Tone>, { color?: string; bold?: boolean; dimColor?: boolean }> = {
  done: { color: 'success' }, now: { color: 'claude', bold: true }, todo: { dimColor: true },
  fail: { color: 'error' }, warn: { color: 'warning' },
}
const style = (item: string) => { const t = toneOf(item); return t ? STYLE[t] : {} }

export const register: Register = (on, options) => {
  const settings = settingsFrom(options)

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'navigator',
      description: 'Navigator: `band`, `line`, `validate`, `check` (archive), `accept <key> "<reason>"`, `mode loose|strict`',
      argumentHint: 'band | line | validate | check | accept | mode',
    })
    await start($, settings, e.isInteractive)
    return next(e)
  }).catch(($, e, next) => next(e))

  on('command.run', { command: SESSION_MOVES }, async ($, e, next) => {
    const carried = (await state($)).root // the new session keeps the followed root (D-2)
    const result = await next(e)
    const s = await state($)
    if (s.sessionId !== (await $.session.id())) await start($, settings, s.interactive, carried)
    return result
  }).catch(($, e, next) => next(e))

  on('command.run', { command: 'navigator' }, async ($, e) => {
    const [verb = '', arg = ''] = e.args.trim().split(/\s+/)
    if (verb === 'accept') {
      const a = parseAccept(e.args)
      return { text: a ? await accept($, a.key, a.reason) : 'Usage: /navigator accept <warning key> "<reason>"', isTextDisplayOnly: true }
    }
    if (verb === 'check') return { text: await check($), isTextDisplayOnly: true }
    if (verb === 'mode' && (arg === 'loose' || arg === 'strict')) {
      await send($, { kind: 'SetMode', id: `mode:${await $.clock.now()}`, mode: arg })
      return { text: `Navigator: ${arg} for this session; the next session follows the repo again.`, isTextDisplayOnly: true }
    }
    const id = `cmd:${await $.clock.now()}`
    const band = BAND_ARGS[arg]
    if (verb === 'band' && !arg) await send($, { kind: 'ToggleBand', id })
    else if (verb === 'band' && band) await send($, { kind: 'SetBand', id, band })
    else if (verb === 'line' && !arg) await send($, { kind: 'ToggleLine', id })
    else if (verb === 'line' && (arg === 'show' || arg === 'hide')) await send($, { kind: 'SetLine', id, line: arg === 'show' })
    else if (verb === 'validate') return { text: await validate($, await state($)), isTextDisplayOnly: true }
    else return { text: 'Usage: /navigator band [fold|unfold|hide|show] | line [show|hide] | validate | check | accept <key> "<reason>" | mode loose|strict', isTextDisplayOnly: true }
    const s = await state($)
    return { text: `Navigator: band ${s.display.band}, line ${s.display.line ? 'shown' : 'hidden'}.`, isTextDisplayOnly: true }
  }).catch(() => ({ text: 'Navigator could not change the display; see the debug log.', isTextDisplayOnly: true as const }))

  on('skill.prompt', async ($, e, next) => {
    const at = await $.clock.now()
    await send($, { kind: 'SkillLoaded', id: `skill:${e.skill}:${at}`, name: e.skill, at })
    return next(e)
  }).catch(($, e, next) => next(e))

  // Commands and edits feed the gates, the commit checks and the DevOps phases (design §5).
  on('tool.call', async ($, e, next) => {
    // A subagent's root is its `cwd()` in its first call (D-16).
    if (e.agentId) await rootSubagent($, e.agentId)
    // Strict mode decides before the command runs (design §7); loose never blocks; a building workflow warns (DD-32).
    let warn: Warned | null = null
    if (e.tool === 'Bash') {
      const s = await state($)
      const o = await denyOpts($)
      const d = isCommit(e.command) ? decideCommit(s, o, subagentLoads(s)) : isArchive(e.command) ? decideArchive(s, o) : null
      if (d && 'deny' in d) return denied($, d)
      if (d && isWarned(d)) warn = d
    }
    const result = await trackSkillCall($, e, () => next(e))
    if (result.deny !== undefined) return result
    await recordCall($, e, !!result.isError)
    if (!warn) return result
    // recorded once the call ran; the model reads the warning after the tool's result
    return { ...result, context: [...(result.context ?? []), await warned($, warn)] }
  }).catch(($, e, next) => next(e))

  // Only a person's own prompt answers a consent card: typed, or through Remote Control (DD-38).
  on('prompt.submit', async ($, e, next) => {
    if (e.origin.kind === 'composer' || e.origin.kind === 'bridge') await send($, { kind: 'UserPrompted', id: `prompt:${await $.clock.now()}`, at: await $.clock.now() })
    return next(e)
  }).catch(($, e, next) => next(e))

  on('agent.spawn', async ($, e, next) => {
    if (e.resume) return next(e) // waking a parked agent is not a spawn (DD-41)
    // Counted before it runs, so parallel spawns each see the ones before; strict reads the count after.
    await send($, { kind: 'SpawnAsked', id: `ask:${e.tool_use_id}:${await $.clock.now()}:${e.name ?? e.description}`,
      type: e.subagentType, description: e.description, ...(e.parentAgentId ? { agentId: e.parentAgentId } : {}) })
    const s = await state($)
    const d = decideSpawn(overspawnNow(s), modelAboveCaller(s, e.model, e.parentModel))
    if ('deny' in d) { // it never runs: give its slot back, so the corrected retry is not an over-spawn (DD-32)
      await send($, { kind: 'SpawnRefused', id: `refused:${e.tool_use_id}:${await $.clock.now()}`, type: e.subagentType,
        description: e.description, ...(e.parentAgentId ? { agentId: e.parentAgentId } : {}) })
      return denied($, d)
    }
    // Pending until it resolves: a skill prompt in between is that subagent's preload (D-4).
    await send($, { kind: 'SpawnStarted', id: `spawnpending:${e.tool_use_id}`, toolUseId: e.tool_use_id, type: e.subagentType,
      at: await $.clock.now() })
    let agentId: string | null = null
    try {
      const result = await next(e)
      if (!result.deny && result.agentId) {
        agentId = result.agentId
        await send($, {
          kind: 'SubagentSpawned', id: `spawn:${e.tool_use_id}:${result.agentId}`, agentId: result.agentId, type: e.subagentType,
          model: result.model, description: e.description, at: await $.clock.now(), parentModel: e.parentModel,
          ...(e.model ? { asked: e.model } : {}),
        })
      }
      return result
    } finally { // denied, failed or resolved: the spawn is no longer pending, and its preloads move onto the subagent
      await send($, { kind: 'SpawnResolved', id: `spawnresolved:${e.tool_use_id}`, toolUseId: e.tool_use_id, agentId })
    }
  }).catch(($, e, next) => next(e))

  on('command.run', { command: 'opsx:archive' }, async ($, e, next) => {
    const d = decideArchive(await state($), await denyOpts($))
    // The person typed this command and the text is display-only: it shows the person both the reason and the way out.
    if ('deny' in d) return { text: `${d.deny}\n${d.person}`, isTextDisplayOnly: true }
    if ('warn' in d) await warned($, d) // DD-32: a building workflow records it and goes on
    return next(e)
  }).catch(($, e, next) => next(e))

  on('session.compact', async ($, e, next) => {
    await send($, { kind: 'Compacted', id: `compact:${await $.clock.now()}`, trigger: e.trigger })
    return next(e)
  }).catch(($, e, next) => next(e))

  // Strict mode reminds the model of the phase, from the workflow file's data only (design §7).
  on('prompt.compose', async ($, e, next) => {
    const result = await next(e)
    const text = reminder(await state($))
    return text ? { sections: [...result.sections, { id: 'navigator-phase', text, scope: 'session' as const }] } : result
  }).catch(($, e, next) => next(e))

  on('turn.complete', async ($, e, next) => {
    const result = await next(e)
    const u = result.usage
    const tokens = u ? u.input_tokens + u.output_tokens + u.cache_read_input_tokens + u.cache_creation_input_tokens : 0
    if (e.agentId) {
      await send($, { kind: 'SubagentFinished', id: e.turnId, agentId: e.agentId, tokens, answer: result.text })
    } else {
      // Git and file reads run once per main turn, never per subagent turn (design §5).
      await send($, { kind: 'AnswerShown', id: `answer:${e.turnId}`, text: result.text, at: await $.clock.now() })
      await ensureRoot($, e.turnId)
      await send($, await readChangeSignal($, `change:${e.turnId}`))
      await checkPr($, `turn:${e.turnId}`, false) // after the change read: a re-root's new change decides (D-26)
      const accepted = await readAcceptedSignal($, `accepted:${e.turnId}`)
      if (accepted) await send($, accepted)
      const plan = await readPlanSignal($, `plan:${e.turnId}`)
      if (plan) await send($, plan)
      await send($, await turnEndedSignal($, e.turnId, tokens))
      // Reconcile EPIC's second step runs once the first one's turn has ended (DD-16).
      const { pending } = await state($)
      // Only after a turn that answered; an aborted or failed one drops it (DD-41).
      if (pending) {
        await send($, { kind: 'SetPending', id: `pending-done:${e.turnId}`, line: null })
        if (e.reason === 'answer') await act($, pending)
      }
    }
    return result
  }).catch(($, e, next) => next(e))

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const s = await state($)
    const below = await next(e)
    if (e.props.hasSurvey) return below
    const { Box, Text, Button } = $.ui.resolve(e)
    const set = (band: BandDisplay) => async () => send($, { kind: 'SetBand', id: `press:${await $.clock.now()}`, band })
    // Hidden leaves one button, so a person who pressed Hide can bring the band back (DD-32).
    if (s.display.band === 'hidden') {
      return (
        <Box flexDirection="column">
          <Button key="show" label="⎈ navigator" onPress={set('folded')} />
          {below}
        </Box>
      )
    }
    const v = bandView(s, { now: await $.clock.now(), home: await homeDir($), commands: await commandNames($) })
    const open = s.display.band === 'unfolded'
    // bandView decides which buttons apply and what they run; this only turns them into widgets.
    const press = (a: BandAction) => () => ('steps' in a ? reconcileFromBand($, a.steps) : act($, a.line))
    const button = (a: BandAction | null, variant?: 'primary') =>
      a && <Button key={a.label} label={a.label} {...(variant ? { variant } : {})} onPress={press(a)} />
    const detailButtons = v.details.actions.map(a => button(a))
    // One line per row, cut at the edge; items coloured by their glyph, labels and separators dim.
    const row = (key: string, label: string | null, items: string[]) => (
      <Text key={key} wrap="truncate-end">
        {label !== null && <Text dimColor>{label.padEnd(10)}</Text>}
        {items.flatMap((it, i) => [
          ...(i ? [<Text key={`s${i}`} dimColor> · </Text>] : []),
          <Text key={`i${i}`} {...style(it)}>{it}</Text>,
        ])}
      </Text>
    )
    return (
      <Box flexDirection="column">
        <Text key="now" wrap="truncate-end">{v.now}</Text>
        {(v.next || v.hygieneAction) && (
          <Box>
            {v.next && <Text key="next-text" wrap="truncate-end">{v.next}</Text>}
            {button(v.nextAction, 'primary')}
            {button(v.hygieneAction)}
          </Box>
        )}
        <Box>
          {v.warning && <Text key="warning" color="warning" wrap="truncate-end">{v.warning}</Text>}
          {button(v.backAction)}
          {!open && <Button key="details" label="Details" dimColor onPress={set('unfolded')} />}
          <Button key="hide" label="Hide" dimColor onPress={set('hidden')} />
        </Box>
        {open && v.details.reading && <Text key="reading" dimColor wrap="truncate-end">{v.details.reading}</Text>}
        {open && v.details.rows.filter(r => r.items.length > 0).map(r => row(r.label, r.label, r.items))}
        {open && v.details.warnings.map(w => (
          <Box key={`warning:${w.key}`}>
            {w.accept
              ? <Button key="accept" label={w.label} onPress={() => acceptFromBand($, w.key, w.message)} />
              : <Text wrap="truncate-end" {...(w.accepted ? STYLE.done : STYLE.warn)}>{`${w.accepted ? '✓ accepted: ' : '⚠ '}${w.message}`}</Text>}
          </Box>
        ))}
        {open && row('mode', 'mode', [v.details.mode])}
        {open && (
          <Box>
            {detailButtons}
            <Button key="less" label="Less" dimColor onPress={set('folded')} />
          </Box>
        )}
        {below}
      </Box>
    )
  }).catch(($, e, next) => next(e))
}
