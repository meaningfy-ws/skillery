// The hook launcher (design D-7, DD-4, DD-12): every navigator hook event runs through `node hook.mjs`.
// It imports `./hook.ts` and calls its `main(input): Promise<object>`, which returns the JSON to print. It wraps
// everything, the import included, in one deadline; it always exits 0 and prints one JSON object (exit 1 and Claude
// Code's own timeout both let the call through, so the launcher decides by itself).
// When hook.ts fails to load, throws or misses the deadline, the launcher falls back to a small built-in list of
// guarded actions (no import of lib/: the import may be what failed). On `PreToolUse` only, a guarded action in a
// repository with `openspec/` or `docs/navigator/` is denied naming the error, unless the repository is known to be
// loose; everything else is allowed. `NAVIGATOR_DISABLE=1` allows everything without loading anything.
// Test seams: NAVIGATOR_HOOK_MODULE (path or file URL of the module to load), NAVIGATOR_HOOK_DEADLINE_MS.
//
// "Known loose": `<git common dir>/meaningfy-navigator/sessions/<session_id>.json` holds `"mode": "loose"` (a cached
// strict there wins over the files); else (D-39) no repository workflow file `docs/navigator/*.workflow.json` names
// `"mode": "strict"`, and none is unreadable or names another mode: loose is the default.

import { execFile } from 'node:child_process'
import { existsSync } from 'node:fs'
import { readdir, readFile } from 'node:fs/promises'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { promisify } from 'node:util'

const exec = promisify(execFile)
const DEADLINE_MS = Number(process.env.NAVIGATOR_HOOK_DEADLINE_MS) > 0 ? Number(process.env.NAVIGATOR_HOOK_DEADLINE_MS) : 25_000

// Coarse on purpose (plan-tables T-1): over-wide is acceptable, a missed guarded action is not.
const SHELL_ACTIONS = [
  ['ship', /\bgh\s+pr\s+create\b(?![^\n]*--draft)/],
  ['ship', /\bgh\s+pr\s+ready\b/],
  ['ship', /\bgit\s+push\b[^\n;&|]*(?:\b(?:main|master|develop)\b|--all\b|--mirror\b)/],
  ['merge', /\bgh\s+pr\s+merge\b/],
  ['merge', /\bgh\s+api\b[^\n]*\bpulls\/[^\s/]+\/merge\b/],
  ['publish', /\bgh\s+release\s+create\b/],
  ['publish', /\bgit\s+push\b[^\n;&|]*(?:--tags\b|--follow-tags\b|\sv\d)/],
  ['publish', /\bgh\s+api\b[^\n]*\breleases\b/],
  ['archive', /\bopenspec\s+archive\b/],
  ['archive', /\b(?:git\s+)?mv\b[^\n]*openspec\/changes\/archive\//],
]
const KILL = /\bkillall\b|\bpkill\b[^\n;&|]*\s(?:-\w*f\w*|--full)\b/

/** The guarded action a call is, as a short name, or null. `kill` counts only inside a subagent (DD-12). */
function recognise(input) {
  const name = String(input.tool_name ?? '')
  const tool = input.tool_input && typeof input.tool_input === 'object' ? input.tool_input : {}
  if (/merge_pull_request/.test(name)) return 'merge'
  if (/create_release/.test(name)) return 'publish'
  if (name === 'Skill') return /openspec-archive-change|opsx:archive/.test(String(tool.skill ?? '')) ? 'archive' : null
  if (name !== 'Bash') return null
  const command = String(tool.command ?? '')
  for (const [kind, pattern] of SHELL_ACTIONS) if (pattern.test(command)) return kind
  if (input.agent_id && KILL.test(command)) return 'kill'
  return null
}

const gitEnv = () => Object.fromEntries(Object.entries(process.env)
  .filter(([k]) => !/^GIT_(DIR|WORK_TREE|INDEX_FILE|COMMON_DIR|PREFIX|OBJECT_DIRECTORY)$/.test(k)))
const git = (cwd, args) => exec('git', args, { cwd, env: gitEnv(), timeout: 1500 }).then(r => r.stdout.trim())

const jsonOf = async path => { try { return JSON.parse(await readFile(path, 'utf8')) } catch { return null } }

/** The repository at `cwd` when it holds `openspec/` or `docs/navigator/`, with whether it is known to be loose. */
async function spineRepo(input) {
  const cwd = typeof input.cwd === 'string' && input.cwd ? input.cwd : process.cwd()
  const top = await git(cwd, ['rev-parse', '--show-toplevel']).catch(() => '')
  if (!top || !(existsSync(join(top, 'openspec')) || existsSync(join(top, 'docs', 'navigator')))) return null
  const common = await git(cwd, ['rev-parse', '--path-format=absolute', '--git-common-dir']).catch(() => '')
  const id = typeof input.session_id === 'string' && /^[\w.-]+$/.test(input.session_id) ? input.session_id : ''
  const cached = common && id ? await jsonOf(join(common, 'meaningfy-navigator', 'sessions', `${id}.json`)) : null
  if (cached?.mode === 'loose' || cached?.mode === 'strict') return { loose: cached.mode === 'loose' }
  const dir = join(top, 'docs', 'navigator')
  const names = (await readdir(dir).catch(() => [])).filter(n => n.endsWith('.workflow.json'))
  const files = await Promise.all(names.map(n => jsonOf(join(dir, n))))
  // D-39: loose unless a file names strict; a file that cannot be read, or names another mode, keeps it strict
  return { loose: files.every(w => w && typeof w === 'object' && (w.mode === undefined || w.mode === 'loose')) }
}

const allow = () => ({})

/** The answer when the engine failed: a denial naming the error for a guarded action in a spine repository. */
async function fallback(input, error) {
  if (input.hook_event_name !== 'PreToolUse') return allow()
  const kind = recognise(input)
  if (!kind) return allow()
  const repo = await spineRepo(input).catch(() => null)
  if (!repo || repo.loose) return allow()
  const reason = `navigator could not check this ${kind} action (${error}); it is denied until navigator works again. Tell the person.`
  return {
    hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision: 'deny', permissionDecisionReason: reason },
    systemMessage: `navigator: ${error}. A ${kind} action was denied. Restart the session with NAVIGATOR_DISABLE=1 to run without navigator.`,
  }
}

const readStdin = async () => {
  const chunks = []
  for await (const c of process.stdin) chunks.push(c)
  return Buffer.concat(chunks).toString('utf8')
}

async function run() {
  if (process.env.NAVIGATOR_DISABLE === '1') return allow()
  let input
  try {
    input = JSON.parse(await readStdin())
    if (!input || typeof input !== 'object' || Array.isArray(input)) return allow()
  } catch { return allow() } // no event name to read: nothing can be denied
  try {
    const spec = process.env.NAVIGATOR_HOOK_MODULE
    const url = !spec ? new URL('./hook.ts', import.meta.url).href : /^file:/.test(spec) ? spec : pathToFileURL(resolve(spec)).href
    const answer = await Promise.race([
      import(url).then(m => m.main(input)),
      new Promise((_, no) => setTimeout(() => no(new Error(`no answer within ${DEADLINE_MS} ms`)), DEADLINE_MS)), // not unref'd: it keeps the loop alive while the import hangs
    ])
    if (!answer || typeof answer !== 'object' || Array.isArray(answer)) throw new Error('hook.ts main returned no JSON object')
    return answer
  } catch (e) {
    return fallback(input, e instanceof Error ? e.message : String(e))
  }
}

// The deadline covers the import and the call; the outer timer bounds stdin and the fallback after it.
const answer = await Promise.race([
  run().catch(() => allow()),
  new Promise(done => setTimeout(() => done(allow()), DEADLINE_MS + 4000)), // the fallback's git lookups must end before Claude Code's 30 s
])
process.stdout.write(`${JSON.stringify(answer)}\n`, () => process.exit(0))
