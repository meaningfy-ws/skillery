// The pure parts of the hook adapter (design D-1, D-2, DD-35): what the hook reads of stdin, what it answers, which
// cache it may trust and how a finished call is judged. `hook.ts` orchestrates and `hook-io.ts` touches the world; this
// file touches neither (R-0019), so each rule here is a unit test.

import { appendDeviation, parseAccept } from './deviations.ts'
import { revive } from './state.ts'
import { warnedKey } from './strict.ts'
import { isYes, type Act, type Carry } from './transcript.ts'
// Not imported from gate-check.ts: that file reads node modules, and the in-app module reaches this one. The type checker keeps the two equal.
type Reading = { state: 'ok' | 'fail' | 'open'; detail: string }

const SAFE = /^\w[\w.-]*$/
const isRec = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v)
const str = (v: unknown) => (typeof v === 'string' ? v : undefined)

// ---------------------------------------------------------------- the input

export type HookInput = {
  event: string
  sessionId: string
  transcriptPath: string | null
  cwd: string
  /** The person's prompt at `UserPromptSubmit`. */
  prompt: string
  tool: string
  toolInput: Record<string, unknown>
  /** Null when the event has none or it is no safe name (it names a file in the store). */
  toolUseId: string | null
  /** The model the hook reports for the session; the caller's model until main's own entry shows one. */
  model?: string
  agentId?: string
  agentType?: string
  /** At `Stop`: the turn was already held once by a hook, so it ends (D-10). */
  stopHookActive: boolean
  response: unknown
}

/** What a hook event holds (spike 1.2). A session id that is no plain name is an error: it names files in the store. */
export function parseInput(raw: Record<string, unknown>): HookInput | { error: string } {
  const sessionId = str(raw['session_id'])
  if (!sessionId || !SAFE.test(sessionId)) return { error: 'the hook input has no usable session_id' }
  const toolUseId = str(raw['tool_use_id'])
  const agentId = str(raw['agent_id'])
  const agentType = str(raw['agent_type'])
  return {
    event: str(raw['hook_event_name']) ?? '',
    sessionId,
    transcriptPath: str(raw['transcript_path']) ?? null,
    cwd: str(raw['cwd']) ?? '',
    prompt: str(raw['prompt']) ?? '',
    tool: str(raw['tool_name']) ?? '',
    toolInput: isRec(raw['tool_input']) ? raw['tool_input'] : {},
    toolUseId: toolUseId && SAFE.test(toolUseId) ? toolUseId : null,
    ...(str(raw['model']) ? { model: str(raw['model'])! } : {}),
    ...(agentId ? { agentId } : {}),
    ...(agentType ? { agentType } : {}),
    stopHookActive: raw['stop_hook_active'] === true,
    response: raw['tool_response'] ?? raw['error'],
  }
}

/** Main's transcript: a subagent's hook carries the lead's `transcript_path`, but a path under `subagents/` is mapped back (D-2). */
export function mainTranscript(path: string, sessionId: string): string {
  const m = /^(.*)\/[^/]+\/subagents\/[^/]+\.jsonl$/.exec(path)
  return m ? `${m[1]}/${sessionId}.jsonl` : path
}

/** `<session>/subagents` beside main's file: where the subagents' own transcripts are (spike 1.2). */
export const subagentsDir = (main: string) => `${main.replace(/\.jsonl$/, '')}/subagents`

// ---------------------------------------------------------------- the cache (D-2)

/** `mode` is for the launcher alone (`hook.mjs`, D-7): when the engine fails it reads the mode the last good call saw. */
export type CacheFile = { inode: number; offset: number; mode: 'loose' | 'strict'; carry: Carry }
export const cacheOf = (inode: number, carry: Carry): CacheFile =>
  ({ inode, offset: carry.offset, mode: (carry.state.mode.session ?? carry.state.mode.repo) === 'strict' ? 'strict' : 'loose', carry })

/** The carry of a cache file when it is whole, of this file and inside it; else null, which is a full replay. A speed-up only. */
export function reusableCache(raw: unknown, inode: number, size: number): Carry | null {
  if (!isRec(raw) || raw['inode'] !== inode || !Number.isInteger(raw['offset']) || (raw['offset'] as number) < 0 || (raw['offset'] as number) > size) return null
  const c = raw['carry']
  if (!isRec(c) || c['offset'] !== raw['offset'] || !isRec(c['state']) || !Array.isArray(c['open']) || typeof c['acts'] !== 'number' ||
    !Array.isArray(c['reads']) || typeof c['model'] !== 'string' || !(c['usage'] === null || isRec(c['usage'])) || !(c['command'] === null || isRec(c['command']))) return null
  return { ...(c as unknown as Carry), state: revive(c['state']) }
}

// ---------------------------------------------------------------- a finished call (DD-35)

export type Outcome = 'ran' | 'failed' | 'background'

/** Whether a call ran and did not fail. `PostToolUseFailure` is a failure by its name; a `PostToolUse` whose response says
 *  error, exit code, interruption or a hidden run failure is one too (DD-8); a background task has not finished. */
export function callOutcome(event: string, response: unknown): Outcome {
  if (event === 'PostToolUseFailure') return 'failed'
  if (!isRec(response)) return 'ran'
  const code = [response['exit_code'], response['exitCode'], response['returnCode']].find(c => typeof c === 'number')
  if (response['is_error'] === true || response['success'] === false || response['interrupted'] === true || response['hiddenRunFailure'] ||
    (response['error'] !== undefined && response['error'] !== null && response['error'] !== false) || (typeof code === 'number' && code !== 0)) return 'failed'
  return response['backgroundTaskId'] != null ? 'background' : 'ran'
}

// ---------------------------------------------------------------- the output (D-6, DD-5)

export type HookOutput = Record<string, unknown>

/** A denial: the reason for the model, and for the person the lines that let them go on (D-6); none when the person is asked nothing. */
export const denyOutput = (reason: string, person: string): HookOutput => ({
  hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: reason },
  ...(person ? { systemMessage: person } : {}),
})

/** The lead's turn is held: Claude Code's `Stop` contract, the reason goes to the model. */
export const blockOutput = (reason: string): HookOutput => ({ decision: 'block', reason })

/** A warning that lets the call run: text for the model as context, and the same for the person. */
export const contextOutput = (event: 'PreToolUse' | 'PostToolUse' | 'UserPromptSubmit', text: string): HookOutput =>
  ({ hookSpecificOutput: { hookEventName: event, additionalContext: text }, systemMessage: text })

/** `out` with `text` after the context it already holds, the person's message kept as it is: context for the model alone (the
 *  phase reminder, D-14, and the progress report, D-12), which the person is not shown on every prompt or call. */
export function withContext(out: HookOutput, event: 'SessionStart' | 'UserPromptSubmit' | 'PostToolUse', text: string): HookOutput {
  const held = (out['hookSpecificOutput'] as { additionalContext?: string } | undefined)?.additionalContext
  return { ...out, hookSpecificOutput: { hookEventName: event, additionalContext: held ? `${held}\n${text}` : text } }
}

// ---------------------------------------------------------------- inline checks and pull requests (D-3, T-1)

export const INLINE_LIMIT_MS = 10_000

/** An inline gate's live run as a reading: exit 0 passes; the output's tail says why another exit did not. */
export function inlineReading(r: { code: number | null; output: string; timedOut: boolean }): Reading {
  if (r.timedOut) return { state: 'fail', detail: `timeout after ${INLINE_LIMIT_MS / 1000} s` }
  if (r.code === 0) return { state: 'ok', detail: 'exit 0' }
  const tail = r.output.replace(/\s+/g, ' ').trim().slice(-200)
  return { state: 'fail', detail: tail ? `exit ${String(r.code)}: ${tail}` : `exit ${String(r.code)}` }
}

/** `gh pr view` for a pull request by number, by branch, or the current branch's; null for a name that reads as an option. */
export function ghViewArgs(pr: number | null, branch: string | null): string[] | null {
  const head = ['pr', 'view', '--json', 'headRefOid,number']
  if (pr !== null) return [...head, '--', String(pr)]
  if (branch === null) return head
  return branch.startsWith('-') || !branch ? null : [...head, '--', branch]
}

/** The head commit and number from `gh pr view --json headRefOid,number`; null when there is no commit id. */
export function parsePrView(text: string): { oid: string; number: number | null } | null {
  try {
    const v: unknown = JSON.parse(text)
    const oid = isRec(v) ? str(v['headRefOid']) : undefined
    if (!oid || !/^[0-9a-f]{40}(?:[0-9a-f]{24})?$/.test(oid)) return null
    const n = (v as Record<string, unknown>)['number']
    return { oid, number: typeof n === 'number' && Number.isInteger(n) && n > 0 ? n : null }
  } catch { return null }
}

/** The folder a glob starts from: the segments before the first wildcard (a glob with none names the path itself). */
export const globBase = (glob: string) => {
  const parts = glob.split('/')
  const i = parts.findIndex(p => /[*?[]/.test(p))
  return (i < 0 ? parts : parts.slice(0, i)).join('/')
}

// ---------------------------------------------------------------- the acts log and the warning record

const ACTS = ['UserPrompted', 'SetMode', 'Accepted', 'TurnEnded']

/** The acts log (D-4, written by 3.3): one `Act` per line; a line that is none is skipped. */
export function parseActs(text: string): Act[] {
  const out: Act[] = []
  for (const line of text.split('\n')) {
    if (!line.trim()) continue
    try {
      const v: unknown = JSON.parse(line)
      const s = isRec(v) ? v['signal'] : null
      if (isRec(v) && typeof v['at'] === 'number' && Number.isFinite(v['at']) && isRec(s) && typeof s['kind'] === 'string' && ACTS.includes(s['kind']) && typeof s['id'] === 'string') out.push(v as unknown as Act)
    } catch { /* skipped */ }
  }
  return out
}

/** The one line of the acts log: written by the hook (3.3) and by the in-app module's `mode` and `accept` verbs (DD-6). */
export const actLine = (at: number, signal: Act['signal']): string => JSON.stringify({ at, signal })

/** The hook's store inside a repository's git folder (D-2); pure, so both adapters share it. */
export const storeOf = (common: string): string => `${common.replace(/\/+$/, '')}/meaningfy-navigator`
/** The session's acts log in a store (D-4). */
export const actsPath = (store: string, sessionId: string): string => `${store}/acts/${sessionId}.jsonl`
/** The session's last denial in a store (DD-5). */
export const denialPath = (store: string, sessionId: string): string => `${store}/denials/${sessionId}.json`

/** What `/navigator` prints (DD-5): the session's last denial as `answer` kept it, with the person's lines that let them go on. */
export function denialReport(kept: string | null): string {
  const none = 'Navigator: no denial in this session.'
  let v: unknown
  try { v = kept ? JSON.parse(kept) : null } catch { return none }
  if (!isRec(v) || typeof v['reason'] !== 'string') return none
  const tool = typeof v['tool'] === 'string' ? v['tool'] : 'a call'
  const person = typeof v['person'] === 'string' && v['person'] ? `\n${v['person']}` : ''
  return `Navigator: the last denial (${tool}):\n${v['reason']}${person}`
}

export type Prompt =
  | { kind: 'skip' }
  | { kind: 'plain'; declined: boolean }
  | { kind: 'mode'; mode: 'loose' | 'strict' }
  | { kind: 'accept'; key: string; reason: string }
  | { kind: 'badAccept' }

/** What a prompt is to the acts log (D-4): a notice that starts with `<` is skipped; a verb counts only at the start, as
 *  `navigator: loose|strict|accept …` or `/navigator mode loose|strict` and `/navigator accept …`; any other prompt is plain,
 *  declined when its first word refuses (`isYes`). */
export function parsePrompt(text: string): Prompt {
  const t = text.trim()
  if (t.startsWith('<')) return { kind: 'skip' }
  const mode = /^(?:navigator:\s*|\/navigator\s+mode\s+)(loose|strict)\s*$/i.exec(t)
  if (mode) return { kind: 'mode', mode: mode[1]!.toLowerCase() as 'loose' | 'strict' }
  const accept = /^(?:navigator:\s*|\/navigator\s+)(accept(?:\s[\s\S]*)?)$/i.exec(t)
  if (accept) {
    const a = parseAccept(accept[1]!.replace(/^accept/i, 'accept'))
    return a ? { kind: 'accept', ...a } : { kind: 'badAccept' }
  }
  return { kind: 'plain', declined: !isYes(t) }
}

/** What `PreToolUse` keeps for `PostToolUse` of the same call (DD-35): the warning, its keys and where they are recorded. */
export type WarnedRecord = { keys: string[]; warn: string; path: string | null; refusal: string | null }

export function parseWarnedRecord(text: string): WarnedRecord | null {
  try {
    const v: unknown = JSON.parse(text)
    if (!isRec(v) || !Array.isArray(v['keys']) || !v['keys'].every(k => typeof k === 'string') || typeof v['warn'] !== 'string') return null
    if (!(v['path'] === null || typeof v['path'] === 'string') || !(v['refusal'] === null || typeof v['refusal'] === 'string')) return null
    return { keys: v['keys'] as string[], warn: v['warn'], path: v['path'] as string | null, refusal: v['refusal'] as string | null }
  } catch { return null }
}

const WARN_REASON = 'allowed with a warning in the building phase (DD-32)'

/** deviations.md with each warning's key added once as `warned:<key>`; null when every key is already there. */
export function appendWarned(text: string | null, keys: string[], date: string): string | null {
  let cur = text
  let changed = false
  for (const key of new Set(keys)) {
    const next = appendDeviation(cur, warnedKey(key), WARN_REASON, date)
    if (next !== null) { cur = next; changed = true }
  }
  return changed ? cur : null
}
