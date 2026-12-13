// The in-app module (design D-1): events → signals → reduce → state, and the `/navigator` commands. It decides nothing: the
// command hooks (`hook.mjs`) judge every call and prompt (D-5..D-14), and the status line and the band are gone (D-13). Its I/O
// helpers are in io.ts; everything it decides is in lib/, pure and unit-tested.
import type { Register } from 'claude-code'

import { parseAccept } from './lib/deviations.ts'
import { SESSION_MOVES, accept, check, ensureRoot, lastDenial, readAcceptedSignal, checkPr, readChangeSignal, readPlanSignal,
  recordCall, rootSubagent, send, setMode, start, state, trackSkillCall, turnEndedSignal, validate } from './io.ts'

const USAGE = 'Usage: /navigator (the last denial) | validate | check | accept <key> "<reason>" | mode loose|strict'

export const register: Register = (on) => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'navigator',
      description: 'Navigator: the last denial, `validate`, `check` (archive), `accept <key> "<reason>"`, `mode loose|strict`',
      argumentHint: 'validate | check | accept | mode',
    })
    await start($, e.isInteractive)
    return next(e)
  }).catch(($, e, next) => next(e))

  on('command.run', { command: SESSION_MOVES }, async ($, e, next) => {
    const carried = (await state($)).root // the new session keeps the followed root (D-2)
    const result = await next(e)
    const s = await state($)
    if (s.sessionId !== (await $.session.id())) await start($, s.interactive, carried)
    return result
  }).catch(($, e, next) => next(e))

  on('command.run', { command: 'navigator' }, async ($, e) => {
    const [verb = '', arg = ''] = e.args.trim().split(/\s+/)
    const say = (text: string) => ({ text, isTextDisplayOnly: true as const })
    if (verb === '') return say(await lastDenial($)) // DD-5: where the person sees no systemMessage, this shows the accept line
    if (verb === 'accept') {
      const a = parseAccept(e.args)
      return say(a ? await accept($, a.key, a.reason) : 'Usage: /navigator accept <warning key> "<reason>"')
    }
    if (verb === 'check') return say(await check($))
    if (verb === 'mode' && (arg === 'loose' || arg === 'strict')) return say(await setMode($, arg))
    if (verb === 'validate') return say(await validate($, await state($)))
    return say(USAGE)
  }).catch(() => ({ text: 'Navigator could not run the command; see the debug log.', isTextDisplayOnly: true as const }))

  on('skill.prompt', async ($, e, next) => {
    const at = await $.clock.now()
    await send($, { kind: 'SkillLoaded', id: `skill:${e.skill}:${at}`, name: e.skill, at })
    return next(e)
  }).catch(($, e, next) => next(e))

  // Commands and edits feed the gates, the commit checks and the DevOps phases (design §5); the hook decides, this tracks.
  on('tool.call', async ($, e, next) => {
    // A subagent's root is its `cwd()` in its first call (D-16).
    if (e.agentId) await rootSubagent($, e.agentId)
    const result = await trackSkillCall($, e, () => next(e))
    if (result.deny !== undefined) return result
    await recordCall($, e, !!result.isError)
    return result
  }).catch(($, e, next) => next(e))

  // Only a person's own prompt answers a consent card: typed, or through Remote Control (DD-38).
  on('prompt.submit', async ($, e, next) => {
    if (e.origin.kind === 'composer' || e.origin.kind === 'bridge') await send($, { kind: 'UserPrompted', id: `prompt:${await $.clock.now()}`, at: await $.clock.now() })
    return next(e)
  }).catch(($, e, next) => next(e))

  on('agent.spawn', async ($, e, next) => {
    if (e.resume) return next(e) // waking a parked agent is not a spawn (DD-41)
    // Counted before it runs, so parallel spawns each see the ones before. A spawn the hook denies never reaches here.
    await send($, { kind: 'SpawnAsked', id: `ask:${e.tool_use_id}:${await $.clock.now()}:${e.name ?? e.description}`,
      type: e.subagentType, description: e.description, ...(e.parentAgentId ? { agentId: e.parentAgentId } : {}) })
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

  on('session.compact', async ($, e, next) => {
    await send($, { kind: 'Compacted', id: `compact:${await $.clock.now()}`, trigger: e.trigger })
    return next(e)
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
    }
    return result
  }).catch(($, e, next) => next(e))
}
