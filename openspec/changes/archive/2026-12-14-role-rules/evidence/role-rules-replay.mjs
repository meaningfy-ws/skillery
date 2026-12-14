// The replay before the rules are on (role-rules D-6). Kept with the evidence, not shipped.
// Run: node --experimental-strip-types openspec/changes/role-rules/evidence/role-rules-replay.mjs
// Reads the last 600 sessions (main and subagent transcripts) under ~/.claude/projects/, feeds each Agent, Task and bypassed
// Bash call through ROLE_RULES with the shipped inventory, and prints counts. It prints no text beyond the first word of a
// command named by a bypass warning.
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs'
import { homedir } from 'node:os'
import { join, basename } from 'node:path'
import { ROLE_RULES } from '../../../../mods/navigator/lib/role-rules.ts'
import { normalise } from '../../../../mods/navigator/lib/shell.ts'

const SESSIONS = 600
const root = join(homedir(), '.claude', 'projects')
const inventory = JSON.parse(readFileSync(new URL('../../../../skills/guardrails/assets/role-inventory.json', import.meta.url), 'utf8'))
const input = { shipped: { ok: true, value: inventory }, repo: null }

// every session: a main file, and the folder of the same name that may hold subagent files at any depth
const sessions = []
for (const project of readdirSync(root)) {
  const dir = join(root, project)
  if (!statSync(dir).isDirectory()) continue
  for (const name of readdirSync(dir)) {
    if (name.endsWith('.jsonl')) sessions.push({ main: join(dir, name), folder: join(dir, name.slice(0, -6)), mtime: statSync(join(dir, name)).mtimeMs })
  }
}
sessions.sort((a, b) => b.mtime - a.mtime)
const chosen = sessions.slice(0, SESSIONS)

function* subagentFiles(folder) {
  if (!existsSync(folder)) return
  for (const entry of readdirSync(folder, { withFileTypes: true })) {
    const path = join(folder, entry.name)
    if (entry.isDirectory()) yield* subagentFiles(path)
    else if (entry.name.startsWith('agent-') && entry.name.endsWith('.jsonl')) yield path
  }
}

function metaType(file) {
  try { return JSON.parse(readFileSync(file.replace(/\.jsonl$/, '.meta.json'), 'utf8')).agentType || 'general-purpose' } catch { return 'general-purpose' }
}

const byRule = {}
const byType = {}
const firstWords = {}
let files = 0
let calls = 0
const bump = (table, key, verdict) => { (table[key] ??= { warn: 0, deny: 0 })[verdict]++ }

function readFile(file, who) {
  files++
  for (const line of readFileSync(file, 'utf8').split('\n')) {
    if (!line.includes('"tool_use"')) continue
    let record
    try { record = JSON.parse(line) } catch { continue }
    const content = record?.message?.content
    if (record?.type !== 'assistant' || !Array.isArray(content)) continue
    for (const block of content) {
      if (block?.type !== 'tool_use' || typeof block.input !== 'object' || block.input === null) continue
      const bypassed = block.name === 'Bash' && block.input.dangerouslyDisableSandbox === true
      if (!(block.name === 'Agent' || block.name === 'Task' || bypassed)) continue
      calls++
      const command = bypassed ? block.input.command : undefined
      const call = { tool: block.name, input: block.input, commands: typeof command === 'string' ? normalise(command) : [], ...who }
      const type = who.agentType ?? 'lead'
      for (const rule of ROLE_RULES) {
        let verdict
        try { verdict = rule(call, input) } catch { continue }
        if (verdict.verdict === 'allow') continue
        const marker = /\[role-rule: ([^\]]+)\]\s*$/.exec(verdict.text)?.[1] ?? rule.name
        bump(byRule, marker, verdict.verdict)
        bump(byType, type, verdict.verdict)
        if (marker === 'sandbox-bypass') {
          const word = /^`([^\s`]+)/.exec(verdict.text)?.[1] ?? '(part unreadable)'
          firstWords[word] = (firstWords[word] ?? 0) + 1
        }
      }
    }
  }
}

for (const session of chosen) {
  readFile(session.main, {})
  for (const file of subagentFiles(session.folder)) {
    readFile(file, { agentId: basename(file, '.jsonl').replace(/^agent-/, ''), agentType: metaType(file) })
  }
}

const sorted = (table) => Object.entries(table).sort((a, b) => (typeof b[1] === 'number' ? b[1] - a[1] : b[1].warn + b[1].deny - a[1].warn - a[1].deny))
console.log(`date ${new Date().toISOString().slice(0, 10)}; sessions ${chosen.length}; files ${files}; calls ${calls}`)
console.log('per rule'); for (const [k, v] of sorted(byRule)) console.log(`  ${k}: warn ${v.warn}, deny ${v.deny}`)
console.log('per agent type'); for (const [k, v] of sorted(byType)) console.log(`  ${k}: warn ${v.warn}, deny ${v.deny}`)
console.log('bypass first words'); for (const [k, v] of sorted(firstWords)) console.log(`  ${k}: ${v}`)
