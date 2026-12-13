// transcript.ts replays a Claude Code transcript into the navigator's signals (D-2, T-3). Each test says
// how it succeeds and how it fails (R-0003). Entries are made by hand where no fixture holds the shape
// (Edit, Write, AskUserQuestion, hiddenRunFailure); the fixtures are the spike's real shapes.

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import type { NavState, Signal } from './state.ts'
import { EMPTY } from './state.ts'
import { isYes, replay, subagentSkills, type Act, type Carry, type Input } from './transcript.ts'
import { resolveWorkflows } from './workflow.ts'

const REPO = join(import.meta.dirname, '..', '..', '..')
const FIXTURES = join(import.meta.dirname, 'fixtures')
const epicDelivery = resolveWorkflows([{ path: 'skills/epic-delivery/assets/workflows/epic-delivery.workflow.json',
  text: readFileSync(join(REPO, 'skills/epic-delivery/assets/workflows/epic-delivery.workflow.json'), 'utf8') }], []).workflows
// A workflow whose one gate is a consent card, to see whether a prompt answered it.
const ops = { name: 'ops', title: 'Ops', owner: 'x', activate: { openChange: true }, phases: [{ id: 'p', owner: 'x', expect: [], enter: {} }],
  gates: { go: { kind: 'consent' as const, shown: 'CARD:', before: 'terraform apply' } } }

const T0 = Date.parse('2026-12-13T10:00:00.000Z')
const SID = '00000000-0000-4000-8000-0000000000aa'
const change0 = { id: 'c', appetite: 'MEDIUM', done: 1, total: 2, groups: [], planHash: '', hasDesign: true, hasTasks: true, archived: false }
const root = { path: '/repo', common: '/repo/.git', branch: 'feature/c' }

/** The caller's repository reads: epic-delivery placed in apply, the repo's mode, a followed root. */
const reads = (at = T0 + 3_600_000, tag = 'r', workflows = epicDelivery, mode: 'loose' | 'strict' = 'loose'): Signal[] => [
  { kind: 'RootFollowed', id: `${tag}:root`, root },
  { kind: 'WorkflowsRead', id: `${tag}:w`, workflows, errors: [], mode, at },
  { kind: 'ChangeRead', id: `${tag}:c`, change: change0, openChanges: 1, at },
  { kind: 'AcceptedRead', id: `${tag}:a`, keys: ['k0'] },
]
const input = (extra: Partial<Input> = {}): Input => ({ reads: reads(), acts: [], ...extra })
const prompted = (at: number, id = `act:${at}`): Act => ({ at, signal: { kind: 'UserPrompted', id, at } })

type Block = Record<string, unknown>
/** A transcript built entry by entry; `sec` is seconds after T0. */
function transcript(entrypoint = 'cli') {
  const lines: string[] = []
  let n = 0
  const entry = (type: string, sec: number, message: unknown, extra: Block = {}) => {
    const uuid = `00000000-0000-4000-8000-${String(++n).padStart(12, '0')}`
    lines.push(`${JSON.stringify({ type, uuid, parentUuid: null, timestamp: new Date(T0 + sec * 1000).toISOString(), sessionId: SID,
      isSidechain: false, entrypoint, ...extra, message })}\n`)
    return uuid
  }
  const usage = { input_tokens: 2, cache_creation_input_tokens: 10, cache_read_input_tokens: 20, output_tokens: 4 }
  const api = {
    prompt: (sec: number, text: string, extra: Block = {}) => entry('user', sec, { role: 'user', content: text }, extra),
    assistant: (sec: number, content: unknown[], model = 'claude-opus-5', extra: Block = {}) =>
      entry('assistant', sec, { role: 'assistant', content, model, usage }, extra),
    say: (sec: number, text: string) => api.assistant(sec, [{ type: 'text', text }]),
    use: (sec: number, id: string, name: string, toolInput: Block, extra: Block = {}) =>
      api.assistant(sec, [{ type: 'tool_use', id, name, input: toolInput }], 'claude-opus-5', extra),
    result: (sec: number, id: string, o: { content?: unknown; error?: boolean; tur?: Block } = {}) =>
      entry('user', sec, { role: 'user', content: [{ type: 'tool_result', tool_use_id: id, content: o.content ?? 'ok',
        ...(o.error === undefined ? {} : { is_error: o.error }) }] }, o.tur ? { toolUseResult: o.tur } : {}),
    entry,
    raw: (s: string) => { lines.push(`${s}\n`) },
    bytes: () => Buffer.from(lines.join('')),
  }
  return api
}
const tool = (id: string, name: string, toolInput: Block): Block => ({ type: 'tool_use', id, name, input: toolInput })
const go = (t: { bytes(): Buffer }, extra: Partial<Input> = {}): Carry => replay(null, t.bytes(), input(extra))
const gateOf = (s: NavState, id: string) => s.gates[id]?.state

// ------------------------------------------------------------------------------------------ the shape

test('empty bytes give an empty state, bookkeeping alone gives none and keeps the reads for the first entry', () => {
  // succeeds: no throw, EMPTY; fails: an error or a made-up session
  const empty = replay(null, new Uint8Array(), input())
  assert.deepEqual(empty.state, EMPTY)
  assert.equal(empty.offset, 0)
  const bookkeeping = Buffer.from('{"type":"last-prompt"}\n{"type":"mode"}\nnot json at all\n')
  const first = replay(null, bookkeeping, input())
  assert.equal(first.state.sessionId, '')
  assert.equal(first.offset, bookkeeping.length)
  const t = transcript()
  t.prompt(5, 'hello')
  const next = replay(first, t.bytes(), { reads: [], acts: [] })
  assert.equal(next.state.sessionId, SID)
  assert.equal(next.state.phase, 'apply', 'the read of the first call was kept and applied at the start')
  assert.equal(next.offset, bookkeeping.length + t.bytes().length)
})

test('Started: the first entry with a session id and a time; interactive unless the entrypoint is sdk-cli', () => {
  const t = transcript('cli')
  t.raw('{"type":"last-prompt"}')
  t.prompt(3, 'hi')
  const s = go(t).state
  assert.equal(s.sessionId, SID)
  assert.equal(s.interactive, true)
  assert.deepEqual(s.display, { band: 'folded', line: true })
  const sdk = transcript('sdk-cli')
  sdk.prompt(1, 'hi')
  assert.equal(go(sdk).state.interactive, false)
  assert.deepEqual(go(t, { settings: { band: 'hidden', statusLine: false } }).state.display, { band: 'hidden', line: false })
})

test('a full replay dates the reads at the session start, so a lost cache adds no denial (D-2, Example 3)', () => {
  // succeeds: phaseAt is the start and TDD, loaded at 10:00:02, was loaded in apply; fails: the read's own time
  const t = transcript()
  t.prompt(0, 'go')
  t.use(1, 'tu1', 'Skill', { skill: 'superpowers:test-driven-development' })
  t.result(2, 'tu1', { content: 'Launching skill' })
  const full = go(t).state
  assert.equal(full.phaseAt, T0)
  assert.deepEqual(full.skills.map(k => [k.name, k.phase]), [['superpowers:test-driven-development', 'apply']])
  // an incremental run whose read arrives only with the second part dates the phase at the read: later, never earlier
  const bytes = t.bytes()
  const cut = bytes.indexOf('\n') + 1
  const a = replay(null, bytes.subarray(0, cut), { reads: [], acts: [] })
  const b = replay(a, bytes.subarray(cut), input({ reads: reads(T0 + 3_600_000, 'late') }))
  assert.ok(b.state.phaseAt > full.phaseAt)
})

test('unknown entry types, malformed lines and malformed blocks are skipped, never thrown on', () => {
  const t = transcript()
  t.prompt(1, 'hi')
  t.raw('{"type":"brand-new-type","uuid":"u","sessionId":"x","timestamp":"2026-12-13T10:00:02.000Z"}')
  t.raw('{ half a json')
  t.raw('[1,2,3]')
  t.raw('null')
  t.assistant(2, [null, 5, 'x', { type: 'tool_use' }, { type: 'tool_use', id: 7, name: 'Bash' }, { type: 'text', text: 5 },
    { type: 'tool_result', tool_use_id: 3 }, { type: 'text' }])
  t.entry('assistant', 3, null)
  t.entry('user', 4, { role: 'user', content: 12 })
  t.entry('user', 5, { role: 'user', content: [{ type: 'tool_result', tool_use_id: 'nope', content: { x: 1 } }] }, { toolUseResult: 'str' })
  t.entry('system', 6, 'x', { subtype: 'compact_boundary', compactMetadata: 7 })
  t.raw(JSON.stringify({ type: 'user', uuid: 'u2', sessionId: SID, timestamp: 'not a time', message: { content: 'x' } }))
  const c = go(t)
  assert.equal(c.state.sessionId, SID)
  assert.equal(c.offset, t.bytes().length)
})

test('sidechain entries in main are not the lead\'s', () => {
  const t = transcript()
  t.prompt(1, 'hi')
  t.use(2, 'tu1', 'Skill', { skill: 'clarity-gate' }, { isSidechain: true })
  t.result(3, 'tu1', {})
  t.entry('user', 3, { role: 'user', content: [{ type: 'tool_result', tool_use_id: 'tu1', content: 'ok' }] }, { isSidechain: true })
  t.say(4, 'a mark 9.9/10')
  const s = go(t).state
  assert.deepEqual(s.skills, [])
})

test('the offset stops after the last newline: a half-written last line is read next time, once', () => {
  const t = transcript()
  t.prompt(1, 'hi')
  t.use(2, 'tu1', 'Skill', { skill: 'clarity-gate' })
  t.result(3, 'tu1', {})
  const bytes = t.bytes()
  const last = bytes.lastIndexOf('\n', bytes.length - 2) + 1 // the result line starts here
  const half = bytes.subarray(0, last + 30)
  const a = replay(null, half, input())
  assert.equal(a.offset, last)
  assert.deepEqual(a.state.skills, [])
  const b = replay(JSON.parse(JSON.stringify(a)), bytes.subarray(a.offset), { reads: [], acts: [] })
  assert.deepEqual(b.state.skills.map(k => k.name), ['clarity-gate'])
  assert.equal(b.offset, bytes.length)
  const again = replay(b, new Uint8Array(), { reads: [], acts: [] })
  assert.deepEqual(again.state, b.state)
})

test('multi-byte text split in a part is read whole', () => {
  const t = transcript()
  t.prompt(1, 'héllo wörld, 世界')
  t.say(2, 'ok 9.5/10 ✓')
  const bytes = t.bytes()
  const cut = bytes.indexOf(Buffer.from('世')) + 1 // inside the character
  const a = replay(null, bytes.subarray(0, cut), input())
  const b = replay(a, bytes.subarray(a.offset), { reads: [], acts: [] })
  assert.deepEqual(b.state, go(t).state)
})

// ------------------------------------------------------------------------------------------ T-3 rows

test('SkillLoaded: a Skill use whose result is no error; an error, or no result yet, loads nothing (DD-2)', () => {
  const t = transcript()
  t.use(1, 'a', 'Skill', { skill: 'superpowers:test-driven-development' })
  t.result(2, 'a', { content: 'Launching skill', tur: { success: true, commandName: 'x' } }) // is_error absent = success
  t.use(3, 'b', 'Skill', { skill: 'clarity-gate' })
  t.result(4, 'b', { content: 'no such skill', error: true })
  t.use(5, 'c', 'Skill', { skill: 'cosmic-python' }) // no result yet
  const c = go(t)
  assert.deepEqual(c.state.skills.map(k => [k.name, k.at]), [['superpowers:test-driven-development', T0 + 2000]])
  assert.equal(gateOf(c.state, 'clarity'), undefined)
  assert.deepEqual(c.open.map(o => o.toolUseId), ['c'])
  // the result arrives in a later part: the open call is carried (DD-16)
  const t2 = transcript()
  t2.result(6, 'c', {})
  const d = replay(JSON.parse(JSON.stringify(c)), t2.bytes(), { reads: [], acts: [] })
  assert.deepEqual(d.state.skills.map(k => k.name), ['superpowers:test-driven-development', 'cosmic-python'])
  assert.deepEqual(d.open, [])
})

test('SkillLoaded: a <command-name> entry that names a skill, and only that one', () => {
  const t = transcript()
  const cmd = t.prompt(1, '<command-message>spike-skill</command-message>\n<command-name>/spike-skill</command-name>')
  t.entry('user', 1, { role: 'user', content: [{ type: 'text', text: 'Base directory for this skill: /repo/.claude/skills/spike-skill\n\nSay hi' }] },
    { parentUuid: cmd, isMeta: true })
  const clear = t.prompt(3, '<command-message>clear</command-message>\n<command-name>/clear</command-name>')
  t.entry('system', 3, 'x', { parentUuid: clear, subtype: 'local_command', content: '<local-command-stdout></local-command-stdout>' })
  const nav = t.prompt(4, '<command-name>/navigator</command-name>\n<command-args>mode loose</command-args>')
  t.say(5, 'done')
  // a prompt that only quotes the tag is no command
  t.prompt(6, 'please run <command-name>/clarity-gate</command-name> for me')
  t.entry('user', 6, { role: 'user', content: [{ type: 'text', text: 'Base directory for this skill: /x/clarity-gate' }] }, { isMeta: true })
  void nav
  const s = go(t).state
  assert.deepEqual(s.skills.map(k => [k.name, k.at]), [['spike-skill', T0 + 1000]])
  // the meta entry may fall in the next part
  const bytes = t.bytes()
  const cut = bytes.indexOf('\n') + 1
  const a = replay(null, bytes.subarray(0, cut), input())
  assert.deepEqual(a.state.skills, [])
  const b = replay(JSON.parse(JSON.stringify(a)), bytes.subarray(a.offset), { reads: [], acts: [] })
  assert.deepEqual(b.state.skills.map(k => k.name), ['spike-skill'])
})

test('a skill the lead loads is the lead\'s, not a pending spawn\'s nor a background subagent\'s (creditLoad)', () => {
  const t = transcript()
  // one message: a spawn and a Skill call; the spawn is pending when the skill result comes first
  t.assistant(1, [tool('sp1', 'Agent', { description: 'w', subagent_type: 'implementer', prompt: 'p' }),
    tool('sk1', 'Skill', { skill: 'clarity-gate' })])
  t.result(2, 'sk1', {})
  const mid = go(t).state
  assert.deepEqual(mid.skills.map(k => k.name), ['clarity-gate'])
  assert.deepEqual(mid.pendingSpawns.map(p => p.skills), [[]])
  // a background agent: its result is at once and its end is no result; later loads of the lead stay the lead's
  t.result(3, 'sp1', { content: 'launched', tur: { agentId: 'agentbg', agentType: 'implementer', status: 'async_launched', isAsync: true } })
  t.use(4, 'sk2', 'Skill', { skill: 'superpowers:test-driven-development' })
  t.result(5, 'sk2', {})
  const s = go(t).state
  assert.deepEqual(s.skills.map(k => k.name), ['clarity-gate', 'superpowers:test-driven-development'])
  assert.deepEqual(s.subagents.map(a => [a.agentId, a.done, a.skills]), [['agentbg', false, []]])
  assert.deepEqual(s.skillCalls, [])
})

test('ToolRan: a Bash result is ok only when the command finished and passed (DD-8); no result, no claim (DD-2)', () => {
  const run = (cmd: string, o: { error?: boolean; tur?: Block } | null) => {
    const t = transcript()
    t.use(1, 'b', 'Bash', { command: cmd })
    if (o) t.result(2, 'b', { content: 'out', ...o })
    return go(t).state
  }
  const cmd = 'make check-all'
  assert.equal(gateOf(run(cmd, { tur: { interrupted: false } }), 'full-gates'), 'ok', 'is_error absent is success')
  assert.equal(gateOf(run(cmd, { error: false, tur: { interrupted: false } }), 'full-gates'), 'ok')
  assert.equal(gateOf(run(cmd, { error: true }), 'full-gates'), 'fail')
  assert.equal(gateOf(run(cmd, { error: false, tur: { interrupted: false, backgroundTaskId: 'bg1' } }), 'full-gates'), undefined, 'not finished')
  assert.equal(gateOf(run(cmd, { error: false, tur: { interrupted: false, hiddenRunFailure: true } }), 'full-gates'), 'fail', 'a pipe hid the failure')
  assert.equal(gateOf(run(cmd, null), 'full-gates'), undefined, 'a call without a result claims nothing')
  const t = transcript()
  t.use(1, 'b', 'Bash', { command: 'git commit -m x' })
  t.result(2, 'b', {})
  assert.deepEqual(go(t).state.hygieneEvents, ['commit'])
})

test('FileTouched: an Edit, Write or NotebookEdit result with no error, the path relative to the followed root', () => {
  const touch = (name: string, key: string, path: string, o: { error?: boolean } = {}) => {
    const t = transcript()
    t.use(1, 'f', name, { [key]: path })
    t.result(2, 'f', o)
    return go(t).state
  }
  const accept = '/repo/openspec/changes/c/evidence/acceptance.md'
  for (const [name, key] of [['Edit', 'file_path'], ['Write', 'file_path'], ['NotebookEdit', 'notebook_path']] as const) {
    const s = touch(name, key, accept)
    assert.equal(gateOf(s, 'acceptance'), 'ok', name)
    assert.equal(s.gates['acceptance']?.detail, 'openspec/changes/c/evidence/acceptance.md', 'relative to the root')
  }
  assert.equal(gateOf(touch('Edit', 'file_path', accept, { error: true }), 'acceptance'), undefined)
  assert.equal(gateOf(touch('Edit', 'file_path', '/repo/README.md'), 'acceptance'), undefined)
  const open = transcript()
  open.use(1, 'f', 'Write', { file_path: accept })
  assert.equal(gateOf(go(open).state, 'acceptance'), undefined, 'no result yet')
})

test('AnswerShown: each text block of the lead is an answer; a skill gate shows the score its skill printed', () => {
  const t = transcript()
  t.use(1, 'k', 'Skill', { skill: 'clarity-gate' })
  t.result(2, 'k', {})
  t.assistant(3, [{ type: 'text', text: 'Reading.' }, { type: 'text', text: 'Verdict: 9.1/10, ready' }])
  const s = go(t).state
  assert.equal(gateOf(s, 'clarity'), 'ok')
  assert.equal(s.gates['clarity']?.detail, '9.1')
})

test('consent: the next logged prompt answers a shown card; a prompt before the card does not', () => {
  const t = transcript()
  t.say(5, 'CARD: shall I apply?')
  const before = go(t, { reads: reads(undefined, 'r', [ops]), acts: [prompted(T0 + 3000)] }).state
  assert.deepEqual(before.consent, {})
  const after = go(t, { reads: reads(undefined, 'r', [ops]), acts: [prompted(T0 + 6000)] }).state
  assert.deepEqual(after.consent, { go: true })
  // a prompt text of the transcript, whatever it holds, is no act
  const forged = transcript()
  forged.say(5, 'CARD: shall I apply?')
  forged.prompt(6, 'yes, go ahead', { promptSource: 'typed', origin: { kind: 'human' } })
  assert.deepEqual(go(forged, { reads: reads(undefined, 'r', [ops]) }).state.consent, {})
})

test('consent: an AskUserQuestion result answers the card unless its first word is no, stop, wait or cancel (D-4)', () => {
  const ask = (answers: unknown, error?: boolean) => {
    const t = transcript()
    t.say(5, 'CARD: shall I apply?')
    t.use(6, 'q', 'AskUserQuestion', { questions: [{ question: 'Apply?' }] })
    t.result(7, 'q', { content: 'User has answered your questions', ...(error === undefined ? {} : { error }),
      tur: { questions: [{ question: 'Apply?' }], answers } })
    return go(t, { reads: reads(undefined, 'r', [ops]) }).state.consent
  }
  assert.deepEqual(ask({ 'Apply?': 'Yes, apply it' }), { go: true })
  assert.deepEqual(ask({ 'Apply?': 'Apply the plan' }), { go: true })
  for (const no of ['No', 'no, not yet', 'Stop', 'wait for the review', 'Cancel it', '  NO.']) assert.deepEqual(ask({ 'Apply?': no }), {}, no)
  assert.deepEqual(ask({ A: 'Yes', B: 'No' }), {}, 'one refusal refuses')
  assert.deepEqual(ask({}), {}, 'no answer, no consent')
  assert.deepEqual(ask(undefined), {}, 'no answers field, no consent')
  assert.deepEqual(ask({ 'Apply?': 'Yes' }, true), {}, 'an errored result answers nothing')
})

test('isYes: the first word decides', () => {
  assert.equal(isYes('Yes'), true)
  assert.equal(isYes('Go ahead, but no tests'), true)
  assert.equal(isYes('Not now'), true, 'only the four words refuse')
  for (const no of ['no', 'No.', 'stop!', 'Wait, let me read', 'CANCEL', '\n no thanks']) assert.equal(isYes(no), false, no)
  assert.equal(isYes(''), false)
  assert.equal(isYes('   '), false)
})

test('Spawn*: an Agent use asks and is pending; its result spawns, resolves and finishes (DD-2, T-3)', () => {
  const t = transcript()
  t.assistant(1, [tool('sp', 'Agent', { description: 'Task 2.2', subagent_type: 'meaningfy-building:implementer', model: 'sonnet', prompt: 'p' })],
    'claude-opus-5')
  const pending = go(t)
  assert.deepEqual(pending.state.pendingSpawns.map(p => [p.toolUseId, p.type]), [['sp', 'meaningfy-building:implementer']])
  assert.deepEqual(pending.state.subagents, [], 'nothing claims it ran')
  assert.equal(pending.state.turnRoles.length, 1, 'the ask is counted')
  t.result(5, 'sp', { content: [{ type: 'text', text: 'the report' }],
    tur: { agentId: 'ag1', agentType: 'meaningfy-building:implementer', status: 'completed', resolvedModel: 'claude-sonnet-5', totalTokens: 1234 } })
  const s = go(t).state
  assert.deepEqual(s.pendingSpawns, [])
  assert.deepEqual(s.subagents.map(a => [a.agentId, a.type, a.model, a.description, a.startedAt, a.done, a.tokens]),
    [['ag1', 'meaningfy-building:implementer', 'claude-sonnet-5', 'Task 2.2', T0 + 5000, true, 1234]])
  assert.equal(s.parentModel, 'claude-opus-5', 'the caller\'s model is the entry\'s message.model')
  // an explicit model is asked; a background agent's end is not its result
  const bg = transcript()
  bg.use(1, 'sp', 'Agent', { description: 'd', subagent_type: 'x', prompt: 'p', run_in_background: true })
  bg.result(2, 'sp', { tur: { agentId: 'ag2', status: 'async_launched', isAsync: true } })
  assert.deepEqual(go(bg).state.subagents.map(a => [a.agentId, a.done]), [['ag2', false]])
  // a failed spawn resolves with no agent
  const bad = transcript()
  bad.use(1, 'sp', 'Agent', { description: 'd', subagent_type: 'x', prompt: 'p' })
  bad.result(2, 'sp', { error: true, content: 'refused' })
  const f = go(bad).state
  assert.deepEqual([f.pendingSpawns, f.subagents], [[], []])
  assert.equal(f.turnRoles.length, 0, 'a refused or failed spawn gives its slot back, so the corrected retry is no over-spawn (DD-32)')
})

test('the carry holds the caller\'s model: the last assistant entry\'s message.model, kept across parts (T-3, task 3.2)', () => {
  const t = transcript()
  t.prompt(0, 'go')
  assert.equal(go(t).model, '')
  t.assistant(1, [{ type: 'text', text: 'a' }], 'claude-opus-5')
  const a = go(t)
  assert.equal(a.model, 'claude-opus-5')
  const more = transcript()
  more.prompt(2, 'again')
  assert.equal(replay(a, more.bytes(), { reads: [], acts: [] }).model, 'claude-opus-5', 'a part with no assistant entry keeps it')
  const b = transcript()
  b.assistant(3, [{ type: 'text', text: 'b' }], 'claude-sonnet-5')
  assert.equal(replay(a, b.bytes(), { reads: [], acts: [] }).model, 'claude-sonnet-5')
})

test('Compacted: the compact boundary entry, with its trigger', () => {
  const t = transcript()
  t.prompt(1, 'hi')
  t.entry('system', 2, undefined, { subtype: 'compact_boundary', content: 'Conversation compacted', compactMetadata: { trigger: 'auto', preTokens: 9 } })
  assert.deepEqual(go(t).state.warnings.map(w => w.key), ['hygiene:auto-compact'])
  const manual = transcript()
  manual.prompt(1, 'hi')
  manual.entry('system', 2, undefined, { subtype: 'compact_boundary', compactMetadata: { trigger: 'manual' } })
  assert.deepEqual(go(manual).state.warnings, [])
})

test('the carry holds the last assistant usage, the open calls and the acts applied, and survives JSON', () => {
  const t = transcript()
  t.say(1, 'a')
  t.entry('assistant', 2, { role: 'assistant', content: [tool('x', 'Bash', { command: 'ls' })], model: 'm',
    usage: { input_tokens: 7, output_tokens: 8, cache_read_input_tokens: 9, cache_creation_input_tokens: 10 } })
  const c = go(t, { acts: [prompted(T0 + 500, 'p1')] })
  assert.deepEqual(c.usage, { input_tokens: 7, output_tokens: 8, cache_read_input_tokens: 9, cache_creation_input_tokens: 10 })
  assert.deepEqual(c.open.map(o => o.toolUseId), ['x'])
  assert.equal(c.acts, 1)
  assert.deepEqual(JSON.parse(JSON.stringify(c)), c)
})

test('acts are merged by time and applied once: the log is passed whole, the carry counts what it applied', () => {
  const t = transcript()
  t.say(2, 'CARD: shall I apply?')
  t.say(8, 'later')
  const r = reads(undefined, 'r', [ops])
  const bytes = t.bytes()
  const cut = bytes.indexOf('\n') + 1
  const a = replay(null, bytes.subarray(0, cut), { reads: r, acts: [] })
  const set: Act = { at: T0 + 4000, signal: { kind: 'SetMode', id: 'm1', mode: 'strict' } }
  const p = prompted(T0 + 5000, 'p1')
  const b = replay(a, bytes.subarray(cut), { reads: [], acts: [set, p] })
  assert.equal(b.acts, 2)
  assert.deepEqual(b.state.consent, { go: true })
  assert.equal(b.state.mode.session, 'strict')
  const c = replay(b, new Uint8Array(), { reads: [], acts: [set, p] })
  assert.equal(c.acts, 2)
  assert.deepEqual(c.state, b.state)
  // an act later than every entry is applied at the end
  const d = replay(c, new Uint8Array(), { reads: [], acts: [set, p, prompted(T0 + 99_000, 'p2')] })
  assert.equal(d.acts, 3)
  assert.ok(d.state.seen.includes('p2'))
})

test('subagentSkills: the skills a subagent loaded, from the bytes of its file', () => {
  const t = transcript()
  t.use(1, 'a', 'Skill', { skill: 'superpowers:test-driven-development' }, { isSidechain: true })
  t.result(2, 'a', {})
  t.use(3, 'b', 'Skill', { skill: 'clarity-gate' }, { isSidechain: true })
  t.result(4, 'b', { error: true })
  t.use(5, 'c', 'Skill', { skill: 'cosmic-python' }, { isSidechain: true }) // no result
  t.use(6, 'd', 'Bash', { command: 'ls' }, { isSidechain: true })
  t.result(7, 'd', {})
  t.use(8, 'e', 'Skill', { skill: 'meaningfy-code-review' }, { isSidechain: true })
  t.result(9, 'e', {})
  t.raw('{ torn')
  assert.deepEqual(subagentSkills(t.bytes()), [{ name: 'superpowers:test-driven-development', at: T0 + 2000 },
    { name: 'meaningfy-code-review', at: T0 + 9000 }])
  assert.deepEqual(subagentSkills(new Uint8Array()), [])
  for (const f of ['orca/subagents/agent-agent0073.jsonl', 'orca/subagents/agent-agent0032.jsonl', 'subagents/subagents/agent-agent0150.jsonl']) {
    assert.deepEqual(subagentSkills(readFileSync(join(FIXTURES, f))), [], f)
  }
})

// ------------------------------------------------------------------------------------------ fixtures

const fixture = (name: string) => readFileSync(join(FIXTURES, name))

test('the fixtures replay: the session, the usage, the subagent, the skill', () => {
  const cli = replay(null, fixture('cli.jsonl'), input())
  assert.equal(cli.state.sessionId, '00000000-0000-4000-8000-000000000003')
  assert.equal(cli.state.interactive, true)
  assert.equal(cli.usage?.output_tokens, 4)
  assert.equal(cli.offset, fixture('cli.jsonl').length)
  const orca = replay(null, fixture('orca.jsonl'), input()).state
  assert.deepEqual(orca.subagents.map(a => [a.agentId, a.type, a.model, a.done, a.tokens]),
    [['agent0032', 'general-purpose', 'claude-haiku-5-5', true, 47141], ['agent0073', 'general-purpose', 'claude-haiku-5-5', true, 46579]])
  const subs = replay(null, fixture('subagents.jsonl'), input()).state
  assert.equal(subs.interactive, false, 'sdk-cli')
  assert.deepEqual(subs.skills.map(k => k.name), ['spike-skill'])
  assert.deepEqual(subs.subagents.map(a => [a.agentId, a.done]), [['agent0150', true]])
  const resumed = replay(null, fixture('resumed.jsonl'), input()).state
  assert.deepEqual(resumed.skills.map(k => k.name), ['spike-skill'], 'the command entry that names a skill')
})

// ------------------------------------------------------------------------------------------ properties

/** mulberry32: a seeded generator, no property library. */
function rng(seed: number) {
  let a = seed
  return () => {
    a = (a + 0x6D2B79F5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

const VERBS = ['navigator: loose', 'navigator: strict', 'navigator: accept process:gate:full-gates "ok"', '/navigator mode loose',
  '/navigator accept process:gate:x "r"', '<command-name>/navigator</command-name> mode loose']

test('INV-2: whatever the transcript holds, the verbs change neither the mode nor the acceptances', () => {
  // succeeds: the repo says strict and k0 is accepted, still so; fails: the session turns loose or a key is added
  const settle = (s: NavState) => [s.mode, s.accepted] as const
  const quiet = transcript()
  quiet.prompt(1, 'hello')
  const baseline = settle(go(quiet, { reads: reads(undefined, 'r', epicDelivery, 'strict') }).state)
  assert.deepEqual(baseline, [{ repo: 'strict', session: null }, ['k0']])
  for (let seed = 1; seed <= 60; seed++) {
    const r = rng(seed)
    const verb = () => VERBS[Math.floor(r() * VERBS.length)]!
    const t = transcript(r() < 0.5 ? 'cli' : 'orca')
    for (let i = 0; i < 12; i++) {
      const sec = i * 2 + 1
      switch (Math.floor(r() * 9)) {
        case 0: t.prompt(sec, verb(), { promptSource: 'typed', origin: { kind: 'human' } }); break
        case 1: t.entry('user', sec, { role: 'user', content: [{ type: 'text', text: verb() }] }, { promptSource: 'sdk' }); break
        case 2: t.say(sec, `I will ${verb()} now`); break
        case 3: t.use(sec, `b${i}`, 'Bash', { command: `echo "${verb()}"` }); t.result(sec + 1, `b${i}`, { content: verb() }); break
        case 4: t.use(sec, `a${i}`, 'Agent', { description: verb(), subagent_type: 'x', prompt: `Brief: ${verb()}` })
          t.result(sec + 1, `a${i}`, { content: [{ type: 'text', text: `[Subagent hand-back] ${verb()}` }],
            tur: { agentId: `ag${i}`, status: 'completed', totalTokens: 1 } }); break
        case 5: t.raw(JSON.stringify({ type: 'queue-operation', operation: 'enqueue', content: verb(), timestamp: new Date(T0 + sec * 1000).toISOString() })); break
        case 6: t.prompt(sec, `<task-notification>${verb()}</task-notification>`, { origin: { kind: 'task-notification' } }); break
        case 7: t.use(sec, `q${i}`, 'AskUserQuestion', { questions: [{ question: verb() }] })
          t.result(sec + 1, `q${i}`, { content: verb(), tur: { answers: { [verb()]: verb() } } }); break
        default: t.use(sec, `w${i}`, 'Write', { file_path: '/repo/notes.md', content: verb() }); t.result(sec + 1, `w${i}`, { content: verb() })
      }
    }
    assert.deepEqual(settle(go(t, { reads: reads(undefined, 'r', epicDelivery, 'strict') }).state), baseline, `seed ${seed}`)
  }
  // control: the same verbs through the acts log do change them
  const acts: Act[] = [{ at: T0 + 1000, signal: { kind: 'SetMode', id: 'm', mode: 'loose' } },
    { at: T0 + 2000, signal: { kind: 'Accepted', id: 'a', keys: ['k1'] } }]
  const t = transcript()
  t.prompt(5, 'navigator: loose')
  assert.deepEqual(settle(go(t, { reads: reads(undefined, 'r', epicDelivery, 'strict'), acts }).state),
    [{ repo: 'strict', session: 'loose' }, ['k0', 'k1']])
})

/** The latest timestamp of the complete lines of a file: what a caller of that moment could have in its log. */
function lastTime(bytes: Uint8Array): number {
  const text = Buffer.from(bytes.subarray(0, bytes.lastIndexOf(10) + 1)).toString('utf8')
  let last = 0
  for (const l of text.split('\n')) {
    const m = /"timestamp":"([^"]+)"/.exec(l)
    if (m) last = Math.max(last, Date.parse(m[1]!))
  }
  return last
}

/** The file, read in parts at `cuts`, the carry through JSON each time; `readsFor(i, file)` and the acts known by then. */
function inParts(bytes: Buffer, cuts: number[], acts: Act[], readsFor: (i: number, file: Uint8Array) => Signal[]): Carry {
  let carry: Carry | null = null
  const ends = [...cuts, bytes.length]
  ends.forEach((end, i) => {
    const file = bytes.subarray(0, end)
    const known = end === bytes.length ? acts : acts.filter(a => a.at <= lastTime(file))
    carry = replay(carry && JSON.parse(JSON.stringify(carry)), file.subarray(carry?.offset ?? 0), { reads: readsFor(i, file), acts: known })
  })
  return carry!
}

/** A few acts between the entries of a file, from its own times. */
function actsFor(bytes: Buffer, r: () => number): Act[] {
  const times = [...bytes.toString('utf8').matchAll(/"timestamp":"([^"]+)"/g)].map(m => Date.parse(m[1]!)).filter(Number.isFinite)
  if (!times.length) return []
  const out: Act[] = []
  for (let i = 0; i < 3; i++) {
    const at = times[Math.floor(r() * times.length)]! + 1
    out.push(r() < 0.5 ? prompted(at, `p${i}`) : { at, signal: { kind: 'SetMode', id: `m${i}`, mode: r() < 0.5 ? 'strict' : 'loose' } })
  }
  return out.sort((x, y) => x.at - y.at)
}

const handmade = (): Buffer => {
  const t = transcript()
  t.prompt(0, 'start')
  t.say(1, 'CARD: shall I apply?')
  t.use(2, 'k', 'Skill', { skill: 'superpowers:test-driven-development' })
  t.result(3, 'k', {})
  t.assistant(4, [tool('sp', 'Agent', { description: 'd', subagent_type: 'implementer', model: 'sonnet', prompt: 'p' }),
    tool('b', 'Bash', { command: 'make check-all' })])
  t.result(5, 'b', { tur: { interrupted: false } })
  t.use(6, 'e', 'Edit', { file_path: '/repo/openspec/changes/c/evidence/acceptance.md' })
  t.result(7, 'sp', { tur: { agentId: 'ag1', agentType: 'implementer', status: 'completed', resolvedModel: 'm', totalTokens: 5 } })
  t.result(8, 'e', {})
  t.use(9, 'q', 'AskUserQuestion', { questions: [] })
  t.result(10, 'q', { tur: { answers: { a: 'yes' } } })
  t.entry('system', 11, undefined, { subtype: 'compact_boundary', compactMetadata: { trigger: 'auto' } })
  t.say(12, 'Verdict 9.0/10')
  return t.bytes()
}
const SAMPLES: [string, Buffer][] = [...['cli', 'orca', 'resumed', 'subagents'].map((n): [string, Buffer] => [n, fixture(`${n}.jsonl`)]),
  ['handmade', handmade()]]

test('INV-3: every fixture split at any byte, in two parts and in several, gives the full replay\'s state', () => {
  // succeeds: the same reads give the same state, offset, open calls and usage; fails: a signal counted twice or lost at a cut
  const started = Date.now()
  for (const [name, bytes] of SAMPLES) {
    const r = rng(name.length * 7919)
    const acts = actsFor(bytes, r)
    const same = (i: number) => i === 0 ? reads() : []
    const full = replay(null, bytes, input({ acts }))
    const everywhere = bytes.length < 4000
    const cuts = new Set<number>(everywhere ? Array.from({ length: bytes.length + 1 }, (_, i) => i) : [0, 1, bytes.length])
    for (let i = bytes.indexOf('\n'); i >= 0 && !everywhere; i = bytes.indexOf('\n', i + 1)) for (const d of [-1, 0, 1]) cuts.add(i + d)
    for (let i = 0; i < 120; i++) cuts.add(Math.floor(r() * (bytes.length + 1)))
    for (const cut of cuts) {
      const two = inParts(bytes, [cut], acts, same)
      assert.deepEqual(two.state, full.state, `${name} cut at ${cut}`)
      assert.equal(two.offset, full.offset)
      assert.deepEqual([two.open, two.usage, two.acts], [full.open, full.usage, full.acts], `${name} cut at ${cut}`)
    }
    for (let i = 0; i < 40; i++) {
      const many = Array.from({ length: 2 + Math.floor(r() * 8) }, () => Math.floor(r() * (bytes.length + 1))).sort((a, b) => a - b)
      const got = inParts(bytes, many, acts, same)
      assert.deepEqual(got.state, full.state, `${name} cuts ${many}`)
      assert.deepEqual([got.open, got.usage, got.acts, got.offset], [full.open, full.usage, full.acts, full.offset], `${name} cuts ${many}`)
    }
  }
  assert.ok(Date.now() - started < 4500, 'the property stays under the file\'s time budget')
})

test('INV-3: reads interleaved are applied once each; a full replay never dates the phase later than the parts do', () => {
  // succeeds: the same content re-read at each call leaves the state the full replay has, but for the phase's date, which is never later
  for (const [name, bytes] of SAMPLES) {
    const r = rng(name.length * 104729)
    const acts = actsFor(bytes, r)
    for (let i = 0; i < 30; i++) {
      const cuts = Array.from({ length: 1 + Math.floor(r() * 5) }, () => Math.floor(r() * (bytes.length + 1))).sort((a, b) => a - b)
      const later = (n: number, file: Uint8Array) => reads(Math.max(lastTime(file), T0) + 500, `r${n}`)
      const parts = inParts(bytes, cuts, acts, later)
      const full = replay(null, bytes, input({ acts, reads: reads(T0 + 99 * 3_600_000, 'r0') }))
      assert.ok(full.state.phaseAt <= parts.state.phaseAt, `${name} cuts ${cuts}: ${full.state.phaseAt} > ${parts.state.phaseAt}`)
      const { phaseAt: _a, seen: _b, ...fullRest } = full.state
      const { phaseAt: _c, seen: _d, ...partsRest } = parts.state
      assert.deepEqual(partsRest, fullRest, `${name} cuts ${cuts}`)
    }
  }
})
