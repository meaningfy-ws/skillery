// adapter.ts: the pure parts of the hook adapter (task 3.2): what the hook reads of stdin, what it writes back, the cache
// it may trust, how a finished call is judged. Each test says how it succeeds and how it fails (R-0003).

import { test } from 'node:test'
import assert from 'node:assert/strict'
import { EMPTY } from './state.ts'
import { actLine, appendWarned, callOutcome, denialReport, cacheOf, contextOutput, denyOutput, ghViewArgs, globBase, inlineReading, mainTranscript, parseActs,
  parseInput, parsePrompt, parsePrView, parseWarnedRecord, reusableCache, subagentsDir } from './adapter.ts'
import type { Carry } from './transcript.ts'

const base = { hook_event_name: 'PreToolUse', session_id: 's-1', transcript_path: '/t/p/s-1.jsonl', cwd: '/r', tool_name: 'Bash',
  tool_input: { command: 'ls' }, tool_use_id: 'toolu_1' }

test('parseInput reads the event; a session id or tool use id that is no safe name is refused, an agent id is optional', () => {
  const ok = parseInput(base)
  assert.ok(!('error' in ok))
  if ('error' in ok) return
  assert.deepEqual([ok.event, ok.sessionId, ok.tool, ok.toolUseId, ok.agentId], ['PreToolUse', 's-1', 'Bash', 'toolu_1', undefined])
  const sub = parseInput({ ...base, agent_id: 'a1', agent_type: 'tester' })
  assert.ok(!('error' in sub) && sub.agentId === 'a1' && sub.agentType === 'tester')
  for (const bad of [{ session_id: '../x' }, { session_id: '' }, { session_id: 7 }, { session_id: '.' }]) assert.ok('error' in parseInput({ ...base, ...bad }), JSON.stringify(bad))
  const odd = parseInput({ ...base, tool_use_id: 'a/b', tool_input: 'text' })
  assert.ok(!('error' in odd) && odd.toolUseId === null && Object.keys(odd.toolInput).length === 0)
})

test('mainTranscript: the lead\'s file from a subagent\'s path, by the session id (D-2); subagentsDir sits beside it', () => {
  assert.equal(mainTranscript('/t/p/s-1.jsonl', 's-1'), '/t/p/s-1.jsonl')
  assert.equal(mainTranscript('/t/p/s-1/subagents/agent-a1.jsonl', 's-1'), '/t/p/s-1.jsonl')
  assert.equal(subagentsDir('/t/p/s-1.jsonl'), '/t/p/s-1/subagents')
})

const carry = (over: Partial<Carry> = {}): Carry => ({ offset: 10, state: EMPTY, open: [], acts: 0, usage: null, reads: [], command: null, model: 'm', ...over })

test('the cache is trusted only for the same file and an offset inside it; anything else is a full replay', () => {
  const file = cacheOf(77, carry())
  assert.equal(file.mode, 'loose', 'D-39: loose is the default')
  assert.equal(cacheOf(77, carry({ state: { ...EMPTY, mode: { repo: 'strict', session: null } } })).mode, 'strict')
  assert.equal(cacheOf(77, carry({ state: { ...EMPTY, mode: { repo: 'loose', session: 'strict' } } })).mode, 'strict', 'the person\'s switch wins')
  assert.ok(reusableCache(JSON.parse(JSON.stringify(file)), 77, 10))
  assert.equal(reusableCache(file, 78, 10), null, 'another inode')
  assert.equal(reusableCache(file, 77, 9), null, 'offset beyond the file')
  for (const junk of [null, 'x', 5, [], {}, { inode: 77, offset: 10 }, { inode: 77, offset: 10, carry: {} }, { ...file, offset: -1 },
    { ...file, carry: { ...file.carry, state: 'no' } }, { ...file, carry: { ...file.carry, offset: 3 } }, { ...file, carry: { ...file.carry, model: undefined } }]) {
    assert.equal(reusableCache(junk, 77, 10), null, JSON.stringify(junk)?.slice(0, 60))
  }
})

test('callOutcome: a PostToolUseFailure, an error response and a hidden run failure failed; a background task has not finished; else ran', () => {
  assert.equal(callOutcome('PostToolUse', { stdout: 'x', stderr: '' }), 'ran')
  assert.equal(callOutcome('PostToolUse', 'plain text'), 'ran')
  assert.equal(callOutcome('PostToolUse', undefined), 'ran')
  for (const r of [{ is_error: true }, { success: false }, { error: 'boom' }, { interrupted: true }, { exit_code: 1 }, { exitCode: 2 }, { hiddenRunFailure: true }]) {
    assert.equal(callOutcome('PostToolUse', r), 'failed', JSON.stringify(r))
  }
  assert.equal(callOutcome('PostToolUseFailure', { stdout: 'x' }), 'failed')
  assert.equal(callOutcome('PostToolUseFailure', undefined), 'failed')
  assert.equal(callOutcome('PostToolUse', { backgroundTaskId: 'b1' }), 'background')
  assert.equal(callOutcome('PostToolUse', { exit_code: 0, stdout: 'x' }), 'ran')
})

test('the outputs: a denial carries the reason for the model and the person\'s lines; a notice is context and a message', () => {
  assert.deepEqual(denyOutput('no', 'type this'), { hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: 'no' }, systemMessage: 'type this' })
  assert.deepEqual(denyOutput('no', ''), { hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: 'no' } })
  assert.deepEqual(contextOutput('PostToolUse', 'w'), { hookSpecificOutput: { hookEventName: 'PostToolUse', additionalContext: 'w' }, systemMessage: 'w' })
})

test('inlineReading: exit 0 is ok, another exit fails with the output tail, a timeout fails naming the limit', () => {
  assert.deepEqual(inlineReading({ code: 0, output: 'APPROVED', timedOut: false }), { state: 'ok', detail: 'exit 0' })
  const f = inlineReading({ code: 1, output: `x\n${'y'.repeat(500)}\nREVIEW_REQUIRED`, timedOut: false })
  assert.equal(f.state, 'fail')
  assert.match(f.detail, /^exit 1: .*REVIEW_REQUIRED$/)
  assert.ok(f.detail.length < 260)
  assert.deepEqual(inlineReading({ code: null, output: '', timedOut: true }), { state: 'fail', detail: 'timeout after 10 s' })
  assert.equal(inlineReading({ code: 127, output: '', timedOut: false }).detail, 'exit 127')
})

test('the pull request head: gh is asked by number, branch or nothing; the answer must hold a commit id', () => {
  assert.deepEqual(ghViewArgs(412, null), ['pr', 'view', '--json', 'headRefOid,number', '--', '412'])
  assert.deepEqual(ghViewArgs(null, 'feature/x'), ['pr', 'view', '--json', 'headRefOid,number', '--', 'feature/x'])
  assert.deepEqual(ghViewArgs(null, null), ['pr', 'view', '--json', 'headRefOid,number'])
  assert.equal(ghViewArgs(null, '-bad'), null)
  const oid = 'a'.repeat(40)
  assert.deepEqual(parsePrView(JSON.stringify({ headRefOid: oid, number: 9 })), { oid, number: 9 })
  for (const bad of ['', 'x', '{}', JSON.stringify({ headRefOid: '--upload-pack=x', number: 1 }), JSON.stringify({ headRefOid: oid, number: 'x' })]) {
    const r = parsePrView(bad)
    assert.ok(r === null || r.number === null, bad)
    assert.ok(r === null || r.oid === oid)
  }
})

test('globBase: the folder a glob starts from, up to its first wildcard', () => {
  assert.equal(globBase('openspec/changes/x/evidence/acceptance.md'), 'openspec/changes/x/evidence/acceptance.md')
  assert.equal(globBase('openspec/changes/*/evidence/*.md'), 'openspec/changes')
  assert.equal(globBase('**/x.md'), '')
  assert.equal(globBase('docs/[ab]/x'), 'docs')
})

test('actLine is the one format of the acts log: parseActs reads back what it wrote; the log ends each act with a newline', () => {
  const act = { at: 5, signal: { kind: 'SetMode' as const, id: 'mode:5:ab', mode: 'loose' as const } }
  const line = actLine(act.at, act.signal)
  assert.ok(!line.includes('\n'))
  assert.deepEqual(parseActs(`${line}\n${actLine(6, { kind: 'Accepted', id: 'accept:6:k', keys: ['k'] })}\n`).map(a => a.signal.kind), ['SetMode', 'Accepted'])
  assert.deepEqual(parseActs(line), [act])
})

test('denialReport: the session\'s last denial with its accept line; none kept, or a kept file that is no denial, says so plainly', () => {
  const kept = JSON.stringify({ at: 1, toolUseId: 't', tool: 'Bash', reason: 'ops/g has no passing result', person: 'navigator (strict): to go on anyway\nnavigator: accept process:gate:p:g "<reason>"' })
  const text = denialReport(kept)
  assert.match(text, /Bash/)
  assert.match(text, /ops\/g has no passing result/)
  assert.match(text, /navigator: accept process:gate:p:g "<reason>"/)
  for (const none of [null, '', 'not json', '{"reason":3}', '[]']) assert.match(denialReport(none), /no denial/i, String(none))
  assert.ok(!denialReport(JSON.stringify({ reason: 'r', tool: 'Edit' })).includes('undefined')) // a denial without a person text
})

test('parseActs keeps well-formed acts of the log in order and skips the rest', () => {
  const a = { at: 5, signal: { kind: 'UserPrompted', id: 'p1', at: 5 } }
  const b = { at: 9, signal: { kind: 'SetMode', id: 'm1', mode: 'loose' } }
  const text = [JSON.stringify(a), 'not json', JSON.stringify({ at: 'x', signal: {} }), JSON.stringify({ at: 6, signal: { kind: 'Other', id: 'x' } }), '', JSON.stringify(b)].join('\n')
  assert.deepEqual(parseActs(text), [a, b])
  assert.deepEqual(parseActs(''), [])
})

test('a warning record is read back only whole; the deviations lines are appended once per key', () => {
  const rec = { keys: ['process:gate:apply:g@abc'], warn: 'w', path: '/r/openspec/changes/c/deviations.md', refusal: null }
  assert.deepEqual(parseWarnedRecord(JSON.stringify(rec)), rec)
  for (const bad of ['', 'x', '{}', JSON.stringify({ ...rec, keys: 'k' }), JSON.stringify({ ...rec, keys: [1] }), JSON.stringify({ ...rec, warn: 3 })]) assert.equal(parseWarnedRecord(bad), null, bad)
  const first = appendWarned(null, ['k1', 'k2', 'k1'], '2026-12-13')
  assert.ok(first && first.includes('warned:k1') && first.includes('warned:k2'))
  assert.equal(first.split('warned:k1').length, 2, 'one line per key')
  assert.equal(appendWarned(first, ['k1', 'k2'], '2026-12-13'), null, 'nothing new')
  const more = appendWarned(first, ['k1', 'k3'], '2026-12-14')
  assert.ok(more?.includes('warned:k3') && more.split('warned:k1').length === 2)
})

test('parsePrompt: verbs count only at the start; a prompt starting with < is skipped; a refusing first word is declined (D-4)', () => {
  const table: [string, unknown][] = [
    ['<task-notification>done</task-notification>', { kind: 'skip' }],
    ['navigator: loose', { kind: 'mode', mode: 'loose' }],
    ['  Navigator: strict ', { kind: 'mode', mode: 'strict' }],
    ['/navigator mode loose', { kind: 'mode', mode: 'loose' }],
    ['/navigator mode strict', { kind: 'mode', mode: 'strict' }],
    ['navigator: accept process:gate:p:g@abc "owner agreed"', { kind: 'accept', key: 'process:gate:p:g@abc', reason: 'owner agreed' }],
    ['/navigator accept k "why not"', { kind: 'accept', key: 'k', reason: 'why not' }],
    ['navigator: accept k', { kind: 'badAccept' }],
    ['navigator: accept', { kind: 'badAccept' }],
    ['please say navigator: loose', { kind: 'plain', declined: false }],
    ['navigator: looser', { kind: 'plain', declined: false }],
    ['/navigator mode fast', { kind: 'plain', declined: false }],
    ['yes, go on', { kind: 'plain', declined: false }],
    ['No. not that', { kind: 'plain', declined: true }],
    ['stop', { kind: 'plain', declined: true }],
    ['', { kind: 'plain', declined: true }],
  ]
  for (const [text, want] of table) assert.deepEqual(parsePrompt(text), want, text)
})
