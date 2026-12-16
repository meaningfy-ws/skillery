// The hook's budget (D-2, DD-4): a full replay of a 10 MB transcript under 2 s, and an unguarded call under 300 ms at p95 with a
// warm cache. Success: both hold on this machine. Failure: either budget is missed, which turns the test red. The transcript
// is built here from the shapes of the fixtures, never committed. The numbers print so a report can quote them.

import { test, after } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

const made: string[] = []
after(() => { for (const d of made) rmSync(d, { recursive: true, force: true }) }) // a test run leaves no folder in /tmp
const scratch = (prefix: string) => { const d = mkdtempSync(join(tmpdir(), prefix)); made.push(d); return d }
import { main } from './hook.ts'
import { EMPTY } from './lib/state.ts'
import { replay } from './lib/transcript.ts'

const SID = '00000000-0000-4000-8000-0000000000cc'
const T0 = Date.parse('2026-12-13T10:00:00.000Z')

/** About `bytes` of transcript: a prompt, then tool calls with their results and some text, every id unique. */
function build(bytes: number): string {
  const out: string[] = []
  let size = 0
  let n = 0
  const push = (type: string, sec: number, message: unknown, extra: object = {}) => {
    const line = `${JSON.stringify({ type, uuid: `00000000-0000-4000-8000-${String(++n).padStart(12, '0')}`, parentUuid: null,
      timestamp: new Date(T0 + sec * 1000).toISOString(), sessionId: SID, isSidechain: false, entrypoint: 'cli', ...extra, message })}\n`
    out.push(line)
    size += line.length
  }
  push('user', 0, { role: 'user', content: 'work' })
  const usage = { input_tokens: 2, cache_creation_input_tokens: 10, cache_read_input_tokens: 20, output_tokens: 4 }
  const filler = 'x'.repeat(1500)
  for (let i = 0; size < bytes; i++) {
    const id = `toolu_${i}`
    push('assistant', 1 + i, { role: 'assistant', model: 'claude-opus-5', usage, content: [{ type: 'text', text: filler },
      { type: 'tool_use', id, name: i % 3 === 0 ? 'Bash' : 'Read', input: i % 3 === 0 ? { command: `echo ${i}` } : { file_path: `/f/${i}` } }] })
    push('user', 1 + i, { role: 'user', content: [{ type: 'tool_result', tool_use_id: id, content: filler }] })
  }
  return out.join('')
}

test('a full replay of a 10 MB transcript takes under 2 s', () => {
  const text = build(10 * 1024 * 1024)
  const bytes = new TextEncoder().encode(text)
  assert.ok(bytes.length >= 10 * 1024 * 1024)
  const start = performance.now()
  const carry = replay(null, bytes, { reads: [], acts: [] })
  const ms = performance.now() - start
  console.log(`full replay of ${(bytes.length / 1048576).toFixed(1)} MB: ${ms.toFixed(0)} ms`)
  assert.equal(carry.state.sessionId, SID)
  assert.notEqual(carry.state, EMPTY)
  assert.ok(ms < 2000, `${ms.toFixed(0)} ms`)
})

test('an unguarded call with a warm cache takes under 300 ms at p95', async () => {
  const dir = scratch('nav-perf-')
  const root = join(dir, 'repo')
  mkdirSync(root)
  for (const args of [['init', '-q', '-b', 'main'], ['-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-q', '--allow-empty', '-m', 'init']]) {
    execFileSync('git', args, { cwd: root })
  }
  const transcript = join(dir, 's', `${SID}.jsonl`)
  mkdirSync(join(dir, 's'))
  writeFileSync(transcript, build(10 * 1024 * 1024))
  const plugin = join(dir, 'plugin')
  mkdirSync(join(plugin, 'data'), { recursive: true })
  copyFileSync(join(import.meta.dirname, '..', '..', 'skills', 'guardrails', 'assets', 'role-inventory.json'), join(plugin, 'data', 'role-inventory.json'))
  mkdirSync(join(root, 'docs', 'navigator'), { recursive: true }) // task 1.10: the role rules read both inventories on every call
  writeFileSync(join(root, 'docs', 'navigator', 'role-inventory.json'), JSON.stringify({ roles: { builder: { deny_commands: [] } } }))
  const raw = (i: number) => ({ hook_event_name: 'PreToolUse', session_id: SID, transcript_path: transcript, cwd: root, tool_name: 'Read',
    tool_input: { file_path: '/x' }, tool_use_id: `toolu_p${i}` })
  const opts = { pluginRoot: plugin, env: {}, now: () => T0 + 3_600_000 }
  const cold = performance.now()
  await main(raw(0), opts) // the cold call writes the cache
  console.log(`unguarded cold call: ${(performance.now() - cold).toFixed(0)} ms`)
  assert.ok(existsSync(join(root, '.git', 'meaningfy-navigator', 'sessions', `${SID}.json`)), 'the call ran and cached the state')
  const times: number[] = []
  for (let i = 1; i <= 30; i++) {
    const start = performance.now()
    await main(raw(i), opts)
    times.push(performance.now() - start)
  }
  times.sort((a, b) => a - b)
  const p95 = times[Math.floor(times.length * 0.95) - 1]!
  console.log(`unguarded warm call: p50 ${times[15]!.toFixed(0)} ms, p95 ${p95.toFixed(0)} ms`)
  assert.ok(p95 < 300, `${p95.toFixed(0)} ms`)
})
