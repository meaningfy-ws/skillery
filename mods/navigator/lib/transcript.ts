// Replays a Claude Code transcript into the navigator's signals (D-2, T-3). Pure: bytes in, a carry out. The
// caller reads the file from `carry.offset` and brings what is not in it: the repository's reads and the
// person's acts (D-4). Mode and acceptances never come from the transcript, whatever its text holds (INV-2).

import { relativeTo } from './root.ts'
import { EMPTY, reduce, type NavState, type Settings, type Signal } from './state.ts'

export type Usage = { input_tokens: number; output_tokens: number; cache_read_input_tokens: number; cache_creation_input_tokens: number }

/** A signal with the time the hook logged it (D-4): the person's UserPrompted, SetMode or Accepted, and the lead's TurnEnded (D-14). */
export type Act = { at: number; signal: Extract<Signal, { kind: 'UserPrompted' | 'SetMode' | 'Accepted' | 'TurnEnded' }> }

/** A tool use whose result has not come yet (DD-16): it raises nothing that claims it ran until it does (DD-2). */
export type OpenCall = {
  toolUseId: string
  tool: string
  command?: string
  path?: string
  skill?: string
  spawn?: { type: string; description: string; asked?: string; parentModel: string }
}

/** Everything a later call needs; plain data, it survives JSON. */
export type Carry = {
  /** Bytes consumed: it stops after the last newline, so a half-written last line is read next time. */
  offset: number
  state: NavState
  open: OpenCall[]
  /** How many acts of the log are applied; the caller passes the whole log. */
  acts: number
  /** The last assistant usage, for the turn's figures (T-3, `TurnEnded`). */
  usage: Usage | null
  /** Reads given before the session had a first entry: applied, dated at its start, when it has (D-2). */
  reads: Signal[]
  /** A `<command-name>` entry waiting for the entry that shows it was a skill. */
  command: { uuid: string; name: string; at: number } | null
  /** The last assistant entry's `message.model`: the caller's model for a spawn that is not in the transcript yet (T-3). */
  model: string
}

export type Input = {
  /** Repository signals: WorkflowsRead, ThresholdsRead, ChangeRead, AcceptedRead, and a RootFollowed if known. */
  reads: Signal[]
  /** The whole acts log, in log order. */
  acts: Act[]
  settings?: Settings
}

type Rec = Record<string, unknown>
const isRec = (v: unknown): v is Rec => typeof v === 'object' && v !== null && !Array.isArray(v)
const str = (v: unknown): string | undefined => (typeof v === 'string' ? v : undefined)
const OPEN_MAX = 200
const DECODER = new TextDecoder()

/** D-4: an answer consents unless its first word is no, stop, wait or cancel. */
export function isYes(text: string): boolean {
  const first = text.trim().split(/\s+/)[0]?.toLowerCase().replace(/[^\p{L}\p{N}]+$/u, '') ?? ''
  return first !== '' && !['no', 'stop', 'wait', 'cancel'].includes(first)
}

/** The complete lines of `bytes` as parsed values (a line that is no JSON is null) and how many bytes they took. */
function linesOf(bytes: Uint8Array): { records: unknown[]; end: number } {
  const end = bytes.lastIndexOf(10) + 1
  const records: unknown[] = []
  for (let from = 0; from < end;) {
    const nl = bytes.indexOf(10, from)
    try {
      records.push(JSON.parse(DECODER.decode(bytes.subarray(from, nl))))
    } catch {
      records.push(null)
    }
    from = nl + 1
  }
  return { records, end }
}

const blocksOf = (e: Rec): unknown[] => {
  const content = isRec(e['message']) ? e['message']['content'] : undefined
  return Array.isArray(content) ? content : []
}

const textOf = (content: unknown): string =>
  typeof content === 'string' ? content
    : Array.isArray(content) ? content.filter(isRec).map(b => str(b['text']) ?? '').filter(Boolean).join('\n') : ''

const COMMAND = /^\s*(?:<command-message>[^<]*<\/command-message>\s*)?<command-name>\/?([^<\s]+)<\/command-name>/

/** What a subagent loaded: its `Skill` uses whose result is no error, dated at the result (T-3). */
export function subagentSkills(bytes: Uint8Array): { name: string; at: number }[] {
  const uses = new Map<string, string>()
  const out: { name: string; at: number }[] = []
  for (const e of linesOf(bytes).records) {
    if (!isRec(e)) continue
    const at = Date.parse(str(e['timestamp']) ?? '')
    for (const b of blocksOf(e)) {
      if (!isRec(b)) continue
      const id = str(b['tool_use_id']) ?? str(b['id'])
      if (b['type'] === 'tool_use' && id && b['name'] === 'Skill' && isRec(b['input']) && str(b['input']['skill'])) uses.set(id, str(b['input']['skill'])!)
      if (b['type'] === 'tool_result' && id && uses.has(id) && b['is_error'] !== true && !Number.isNaN(at)) {
        out.push({ name: uses.get(id)!, at })
        uses.delete(id)
      }
    }
  }
  return out
}

const usageOf = (u: unknown): Usage | null => {
  if (!isRec(u)) return null
  const n = (k: string) => (typeof u[k] === 'number' ? u[k] : 0)
  return { input_tokens: n('input_tokens'), output_tokens: n('output_tokens'),
    cache_read_input_tokens: n('cache_read_input_tokens'), cache_creation_input_tokens: n('cache_creation_input_tokens') }
}

/** The repository reads made after the session started are dated at its start, so losing the cache adds no denial (D-2). */
const redate = (s: Signal, at: number): Signal => (s.kind === 'WorkflowsRead' || s.kind === 'ChangeRead' ? { ...s, at } : s)

/** Carry on from `carry` (null: from the start) with the bytes after `carry.offset`. */
export function replay(carry: Carry | null, bytes: Uint8Array, input: Input): Carry {
  let state = carry?.state ?? EMPTY
  let open = [...(carry?.open ?? [])]
  let applied = carry?.acts ?? 0
  let usage = carry?.usage ?? null
  let command = carry?.command ?? null
  let model = carry?.model ?? ''
  let held = [...(carry?.reads ?? [])]
  const queue = input.acts.slice(applied)
  const settings = input.settings ?? { band: EMPTY.display.band, statusLine: EMPTY.display.line }
  const send = (s: Signal) => { state = reduce(state, s) }
  const started = () => state.sessionId !== ''
  /** The acts logged up to `time` happened before what comes next. */
  const actsUntil = (time: number) => {
    while (queue.length > 0 && queue[0]!.at <= time) {
      send(queue.shift()!.signal)
      applied++
    }
  }

  if (started()) input.reads.forEach(send)
  else held.push(...input.reads)

  /** A skill the lead loaded: its own call opens and closes around the load, so no spawn pending in the same message gets it. */
  const loaded = (id: string, block: number, toolUseId: string, name: string, at: number) => {
    send({ kind: 'SkillCallStarted', id: `${id}:${block}:SkillCallStarted`, toolUseId, name, agentId: null, at })
    send({ kind: 'SkillLoaded', id: `${id}:${block}:SkillLoaded`, name, at })
    send({ kind: 'SkillCallEnded', id: `${id}:${block}:SkillCallEnded`, toolUseId })
  }

  const useOf = (uuid: string, i: number, at: number, b: Rec, parentModel: string) => {
    const id = str(b['id'])
    const name = str(b['name'])
    if (!id || !name) return
    const args = isRec(b['input']) ? b['input'] : {}
    const call: OpenCall = { toolUseId: id, tool: name }
    if (name === 'Bash') call.command = str(args['command']) ?? ''
    else if (name === 'Edit' || name === 'Write') call.path = str(args['file_path'])
    else if (name === 'NotebookEdit') call.path = str(args['notebook_path'])
    else if (name === 'Skill') call.skill = str(args['skill'])
    else if (name === 'Agent' || name === 'Task') {
      const type = str(args['subagent_type']) ?? ''
      const description = str(args['description']) ?? ''
      call.spawn = { type, description, parentModel, ...(str(args['model']) ? { asked: str(args['model'])! } : {}) }
      send({ kind: 'SpawnAsked', id: `${uuid}:${i}:SpawnAsked`, type, description })
      send({ kind: 'SpawnStarted', id: `${uuid}:${i}:SpawnStarted`, toolUseId: id, type, at })
    } else if (name !== 'AskUserQuestion') return
    if (!open.some(o => o.toolUseId === id)) open = [...open, call].slice(-OPEN_MAX)
  }

  const resultOf = (uuid: string, i: number, at: number, b: Rec, tur: Rec | null) => {
    const k = open.findIndex(o => o.toolUseId === str(b['tool_use_id']))
    if (k < 0) return
    const call = open[k]!
    open = open.filter((_, j) => j !== k)
    const failed = b['is_error'] === true
    const id = `${uuid}:${i}`
    if (call.tool === 'Bash') {
      // DD-8: a background task is not finished, so nothing ran yet; a hidden run failure failed
      if (tur?.['backgroundTaskId'] != null) return
      const ok = !failed && !tur?.['hiddenRunFailure']
      send({ kind: 'ToolRan', id: `${id}:ToolRan`, command: call.command ?? '', ok, at })
    } else if (call.tool === 'Edit' || call.tool === 'Write' || call.tool === 'NotebookEdit') {
      if (!failed && call.path) send({ kind: 'FileTouched', id: `${id}:FileTouched`, path: relativeTo(state.root?.path ?? null, call.path), at })
    } else if (call.tool === 'Skill') {
      if (!failed && call.skill) loaded(id, 0, call.toolUseId, call.skill, at)
    } else if (call.tool === 'AskUserQuestion') {
      const a = tur?.['answers']
      const answers = isRec(a) ? Object.values(a) : Array.isArray(a) ? a : []
      const texts = answers.map(v => (typeof v === 'string' ? v : Array.isArray(v) ? v.filter(x => typeof x === 'string').join(' ') : ''))
      if (!failed && texts.length > 0 && texts.every(isYes)) send({ kind: 'UserPrompted', id: `${id}:UserPrompted`, at })
    } else if (call.spawn) {
      const agentId = failed ? undefined : str(tur?.['agentId'])
      if (agentId) {
        send({ kind: 'SubagentSpawned', id: `${id}:SubagentSpawned`, agentId, type: call.spawn.type || str(tur?.['agentType']) || '?',
          model: str(tur?.['resolvedModel']) ?? call.spawn.asked ?? '', description: call.spawn.description, at,
          parentModel: call.spawn.parentModel, ...(call.spawn.asked ? { asked: call.spawn.asked } : {}) })
      }
      // a spawn that failed or was refused never ran: its slot goes back, so the corrected retry is no over-spawn (DD-32)
      if (!agentId && failed) send({ kind: 'SpawnRefused', id: `${id}:SpawnRefused`, type: call.spawn.type, description: call.spawn.description })
      send({ kind: 'SpawnResolved', id: `${id}:SpawnResolved`, toolUseId: call.toolUseId, agentId: agentId ?? null })
      // a background agent's result comes at once: its end is not this result (spikes, 1.2)
      if (agentId && tur?.['status'] === 'completed') {
        const tokens = typeof tur['totalTokens'] === 'number' ? tur['totalTokens'] : 0
        send({ kind: 'SubagentFinished', id: `${id}:SubagentFinished`, agentId, tokens, answer: textOf(b['content']) })
      }
    }
  }

  const entry = (e: Rec) => {
    const uuid = str(e['uuid'])
    const at = Date.parse(str(e['timestamp']) ?? '')
    if (!uuid || Number.isNaN(at) || e['isSidechain'] === true) return // bookkeeping, or a subagent's entry in main
    if (!started()) {
      const sessionId = str(e['sessionId'])
      if (!sessionId) return
      send({ kind: 'Started', id: `${uuid}:0:Started`, sessionId, ...settings, interactive: e['entrypoint'] !== 'sdk-cli' })
      held.forEach(r => send(redate(r, at)))
      held = []
    }
    actsUntil(at)
    const blocks = blocksOf(e)
    if (e['type'] === 'assistant') {
      command = null
      const message = isRec(e['message']) ? e['message'] : {}
      usage = usageOf(message['usage']) ?? usage
      model = str(message['model']) ?? model
      blocks.forEach((b, i) => {
        if (!isRec(b)) return
        const text = str(b['text'])
        if (b['type'] === 'text' && text) send({ kind: 'AnswerShown', id: `${uuid}:${i}:AnswerShown`, text, at })
        else if (b['type'] === 'tool_use') useOf(uuid, i, at, b, str(message['model']) ?? '')
      })
    } else if (e['type'] === 'user') {
      const results = blocks.flatMap((b, i) => (isRec(b) && b['type'] === 'tool_result' ? [[b, i] as const] : []))
      // one entry holding several results has no single toolUseResult to read
      const tur = results.length === 1 && isRec(e['toolUseResult']) ? e['toolUseResult'] : null
      results.forEach(([b, i]) => resultOf(uuid, i, at, b, tur))
      const content = isRec(e['message']) ? e['message']['content'] : undefined
      const texts = typeof content === 'string' ? [content] : blocks.map(b => (isRec(b) && b['type'] === 'text' ? str(b['text']) : undefined))
      const pending = command
      command = null
      if (e['isMeta'] === true) {
        if (pending && e['parentUuid'] === pending.uuid && texts.some(t => t?.startsWith('Base directory for this skill')))
          loaded(uuid, 0, `command:${pending.uuid}`, pending.name, pending.at)
      } else {
        const name = texts.map(t => (t ? COMMAND.exec(t)?.[1] : undefined)).find(Boolean)
        if (name) command = { uuid, name, at }
      }
    } else if (e['type'] === 'system' && e['subtype'] === 'compact_boundary') {
      const meta = e['compactMetadata']
      send({ kind: 'Compacted', id: `${uuid}:0:Compacted`, trigger: (isRec(meta) && str(meta['trigger'])) || 'unknown' })
    }
  }

  const { records, end } = linesOf(bytes)
  for (const e of records) if (isRec(e)) entry(e)
  if (started()) actsUntil(Infinity) // an act newer than every entry read
  return { offset: (carry?.offset ?? 0) + end, state, open, acts: applied, usage, reads: held, command, model }
}
